# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
"""Example SAIL guardrail: PII detection and redaction with Presidio and a transformers model.

SAIL does not include this guardrail or the packages it imports; see README.md. It ports the PII
engine of the earlier security gateway to SAIL's guardrail API:

* Presidio analyzes each text with its pattern recognizers (e-mail, phone, card numbers, ...)
  and a Hugging Face named-entity model (people, places, organizations, ...), which spaCy runs
  as a pipe.
* Findings below the score threshold (or an entity's own threshold) are ignored.
* Findings for a text already analyzed are reused from SAIL's scan cache (SHA-256 keys, no text),
  so each turn analyzes only the new messages, not the whole conversation again.
* With ``action: sanitize`` each finding is replaced by ``[REDACTED_<ENTITY>]`` in the
  forwarded message; with ``block`` or ``audit`` the message is blocked or only recorded.
* The models are loaded once, from local files only, when the firewall starts.
"""

from __future__ import annotations

import json
import logging
import math
import re
import threading
from collections.abc import Collection, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, SupportsFloat

from presidio_analyzer.nlp_engine import NerModelConfiguration, TransformersNlpEngine

from sail.agent_firewall.config import ContextAction, GuardrailSpec
from sail.agent_firewall.guardrails.base import (
    Guardrail,
    GuardrailConfigurationError,
    GuardrailStatus,
)
from sail.agent_firewall.guardrails.candidates import (
    ContentCandidate,
    extract_result_content_candidates,
)
from sail.agent_firewall.guardrails.projection import project_text
from sail.agent_firewall.models import ContentKind, ContextDirective, Decision, Outcome, Result
from sail.agent_firewall.text_cache import TextScanCache

DETECTED = "presidio_pii_detected"
SANITIZED = "presidio_pii_sanitized"
NOT_DETECTED = "no_presidio_pii_detected"
UNAVAILABLE = "presidio_pii_unavailable"
NOT_MUTABLE = "presidio_pii_not_safely_mutable"

#: High-signal entities. Broad named-entity labels such as PERSON and LOCATION also match ordinary
#: text, so they are not redacted unless the policy lists them.
DEFAULT_ENTITIES = ("PHONE_NUMBER", "EMAIL_ADDRESS", "CREDIT_CARD", "US_SSN", "IP_ADDRESS")
#: Presidio's pattern recognizers score these 0.4 to 0.6 when no context word ("phone", "ssn",
#: "ip", ...) is near them, so the general threshold alone would let them pass. They apply to
#: listed entities only, and the policy's entity-score-thresholds override them one by one.
DEFAULT_ENTITY_THRESHOLDS = {"PHONE_NUMBER": 0.4, "US_SSN": 0.5, "IP_ADDRESS": 0.6}
_TAG_PREFIX = re.compile(r"^[BIESLU]-")
_SURROGATE = re.compile("[\ud800-\udfff]")
#: A text with more findings is analyzed again each time, so one large text cannot fill memory.
_MAX_CACHED_FINDINGS = 256
_REASONING_ACTIONS: tuple[ContextAction, ...] = (
    Outcome.AUDIT,
    Outcome.BLOCK,
    Outcome.SANITIZE,
    ContextDirective.SKIP,
)
_SETTINGS = {
    "ner-model",
    "spacy-model",
    "cache-dir",
    "device",
    "entities",
    "score-threshold",
    "entity-score-thresholds",
    "entity-mapping",
    "reasoning-action",
    "scan-cache-max-entries",
    "scan-cache-ttl-seconds",
}


@dataclass(frozen=True)
class Settings:
    ner_model: str
    spacy_model: str
    cache_dir: str | None
    device: str
    entities: tuple[str, ...]
    threshold: float
    entity_thresholds: Mapping[str, float]
    #: Model label to Presidio entity name, added to Presidio's own mapping.
    entity_mapping: Mapping[str, str]
    reasoning_action: ContextAction
    #: 0 disables the scan cache.
    cache_entries: int
    cache_ttl: int


@dataclass(frozen=True)
class Finding:
    start: int
    end: int
    entity: str
    score: float


def read_settings(spec: GuardrailSpec) -> Settings:
    """Validate the policy's settings; a wrong value stops the firewall from starting."""
    raw = spec.settings
    unknown = sorted(set(raw) - _SETTINGS)
    if unknown:
        raise GuardrailConfigurationError(f"{spec.id}: unknown settings {', '.join(unknown)}")
    cache_dir = raw.get("cache-dir")
    if cache_dir is not None and not (isinstance(cache_dir, str) and Path(cache_dir).is_absolute()):
        raise GuardrailConfigurationError(f"{spec.id}.settings.cache-dir must be an absolute path")
    entities = raw.get("entities", DEFAULT_ENTITIES)
    if (
        not isinstance(entities, Sequence)
        or isinstance(entities, str)
        or not entities
        or not all(isinstance(item, str) and item.isupper() for item in entities)
    ):
        raise GuardrailConfigurationError(
            f"{spec.id}.settings.entities must be a non-empty sequence of Presidio entity names"
        )
    overrides = raw.get("entity-score-thresholds", {})
    if not isinstance(overrides, Mapping):
        raise GuardrailConfigurationError(
            f"{spec.id}.settings.entity-score-thresholds must be a mapping"
        )
    thresholds = {key: value for key, value in DEFAULT_ENTITY_THRESHOLDS.items() if key in entities}
    for entity, value in overrides.items():
        if entity not in entities:
            raise GuardrailConfigurationError(
                f"{spec.id}.settings.entity-score-thresholds.{entity} is not in entities"
            )
        thresholds[entity] = _probability(
            value, f"{spec.id}.settings.entity-score-thresholds.{entity}"
        )
    mapping = raw.get("entity-mapping", {})
    if not isinstance(mapping, Mapping) or not all(
        isinstance(label, str) and label and isinstance(entity, str) and entity.isupper()
        for label, entity in mapping.items()
    ):
        raise GuardrailConfigurationError(
            f"{spec.id}.settings.entity-mapping must map model labels to Presidio entity names"
        )
    return Settings(
        ner_model=_text(spec, "ner-model", "dslim/bert-base-NER"),
        spacy_model=_text(spec, "spacy-model", "en_core_web_sm"),
        cache_dir=cache_dir,
        device=_choice(spec, "device", "auto", {"auto", "cpu", "cuda"}),
        entities=tuple(entities),
        threshold=_probability(
            raw.get("score-threshold", 0.7), f"{spec.id}.settings.score-threshold"
        ),
        entity_thresholds=thresholds,
        entity_mapping=dict(mapping),
        reasoning_action=_choice(spec, "reasoning-action", Outcome.AUDIT, _REASONING_ACTIONS),
        cache_entries=_count(spec, "scan-cache-max-entries", 4096, minimum=0),
        cache_ttl=_count(spec, "scan-cache-ttl-seconds", 3600),
    )


class PresidioPiiGuardrail(Guardrail):
    """Registered as the ``presidio-pii`` guardrail type by this package's entry point."""

    def __init__(self, spec: GuardrailSpec) -> None:
        super().__init__(spec)
        self.settings = read_settings(spec)
        self._error: str | None = None
        # Failed analyses raise and are not cached, so they are analyzed again next time.
        self._scan_cache = TextScanCache(
            self._analyze,
            max_entries=self.settings.cache_entries,
            ttl_seconds=self.settings.cache_ttl,
            cacheable=lambda findings: len(findings) <= _MAX_CACHED_FINDINGS,
        )
        # spaCy pipelines are not documented as safe for concurrent calls.
        self._lock = threading.Lock()
        try:
            _PRESIDIO_LOGGER.addHandler(_TIMEOUTS)
            _TIMEOUTS.require_visible()
            self._analyzer = _build_analyzer(self.settings)
            _TIMEOUTS.require_visible()
        except Exception as error:  # reported by status(); the firewall then does not start
            self._error = f"{type(error).__name__}: {error}"

    def status(self) -> GuardrailStatus:
        return GuardrailStatus(
            self.spec.id,
            self.spec.type,
            self._error is None,
            None if self._error is None else UNAVAILABLE,
            self.spec.on_unavailable,
            self._error,
        )

    def evaluate(self, result: Result) -> Decision:
        """Apply the action to every text with findings; a block discards earlier redactions."""
        counts: dict[str, int] = {}
        replacement = result.payload
        changed = False
        for candidate in extract_result_content_candidates(result):
            action = self._action(candidate)
            if action == ContextDirective.SKIP or not candidate.text.strip():
                continue
            try:
                findings = self._scan_cache.scan(candidate.text)
            except Exception as error:
                # An incomplete analysis cannot show that the text is free of PII.
                return Decision(
                    self._unavailable(),
                    UNAVAILABLE,
                    {"payload_path": candidate.path, "error": type(error).__name__},
                )
            if candidate.boundaries:
                # Joined text: a finding inside one part is already reported for that part.
                findings = tuple(
                    item
                    for item in findings
                    if any(item.start < edge < item.end for edge in candidate.boundaries)
                )
            if not findings:
                continue
            for item in findings:
                counts[item.entity] = counts.get(item.entity, 0) + 1
            if action == Outcome.BLOCK:
                return Decision(Outcome.BLOCK, DETECTED, {"entities": counts})
            if action == Outcome.SANITIZE:
                if not candidate.mutable:
                    # Provider artifacts such as signed reasoning cannot be changed safely.
                    return Decision(Outcome.BLOCK, NOT_MUTABLE, {"payload_path": candidate.path})
                replacement = project_text(
                    replacement, candidate.path, redact(candidate.text, findings)
                )
                changed = True
        if not counts:
            return Decision(Outcome.ALLOW, NOT_DETECTED)
        if changed:
            return Decision(Outcome.SANITIZE, SANITIZED, {"entities": counts}, replacement)
        return Decision(Outcome.AUDIT, DETECTED, {"entities": counts})

    def _action(self, candidate: ContentCandidate) -> ContextAction:
        if candidate.kind == ContentKind.PROVIDER_REASONING:
            return self.settings.reasoning_action
        return self.spec.action

    def _unavailable(self) -> Outcome:
        return Outcome.BLOCK if self.spec.on_unavailable == "block" else Outcome.AUDIT

    def _analyze(self, text: str) -> tuple[Finding, ...]:
        settings = self.settings
        with self._lock:
            _TIMEOUTS.start()
            results = self._analyzer.analyze(
                text=well_formed(text), entities=list(settings.entities), language="en"
            )
            if _TIMEOUTS.timed_out():
                # Presidio skips a pattern whose regex timed out; the text was not fully checked.
                raise TimeoutError("a Presidio pattern timed out")
        kept = []
        for item in results:
            # NaN is below every threshold: never let it pass as "no PII".
            score = _finite_score(item.score)
            if score >= settings.entity_thresholds.get(item.entity_type, settings.threshold):
                kept.append(Finding(item.start, item.end, item.entity_type, score))
        return tuple(merge(kept))


def well_formed(text: str) -> str:
    """``text`` with each lone UTF-16 surrogate (valid in JSON, not encodable as UTF-8) replaced
    by U+FFFD. The length is unchanged, so offsets found in the result apply to ``text``."""
    return _SURROGATE.sub("\ufffd", text)


class _TimeoutWatch(logging.Handler):
    """Presidio logs a timed-out regex pattern and continues without it; note it per thread."""

    def __init__(self) -> None:
        super().__init__(logging.WARNING)
        self._state = threading.local()

    def emit(self, record: logging.LogRecord) -> None:
        if record.exc_info and isinstance(record.exc_info[1], TimeoutError):
            self._state.timed_out = True

    def require_visible(self) -> None:
        # A logger filter can discard the warning before it reaches any handler. Filters on
        # output handlers are fine; operators can silence their logs there instead.
        if (
            not _PRESIDIO_LOGGER.isEnabledFor(logging.WARNING)
            or _PRESIDIO_LOGGER.filters
            or self not in _PRESIDIO_LOGGER.handlers
            or self.level > logging.WARNING
            or self.filters
        ):
            raise RuntimeError("presidio-analyzer WARNING records must reach the timeout handler")

    def start(self) -> None:
        self.require_visible()
        self._state.timed_out = False

    def timed_out(self) -> bool:
        self.require_visible()
        return bool(getattr(self._state, "timed_out", False))


_PRESIDIO_LOGGER = logging.getLogger("presidio-analyzer")
_TIMEOUTS = _TimeoutWatch()


def merge(findings: Iterable[Finding]) -> list[Finding]:
    """Join overlapping findings (a pattern and the model can find the same span); the joined
    span keeps the entity of its highest-scoring part."""
    merged: list[Finding] = []
    for item in sorted(findings, key=lambda found: (found.start, -found.end)):
        if merged and item.start < merged[-1].end:
            last = merged[-1]
            best = last if last.score >= item.score else item
            merged[-1] = Finding(last.start, max(last.end, item.end), best.entity, best.score)
        else:
            merged.append(item)
    return merged


def redact(text: str, findings: Sequence[Finding]) -> str:
    """Replace each (merged, ordered) finding with ``[REDACTED_<ENTITY>]``."""
    parts, position = [], 0
    for item in findings:
        parts.append(text[position : item.start])
        parts.append(f"[REDACTED_{item.entity}]")
        position = item.end
    parts.append(text[position:])
    return "".join(parts)


def _build_analyzer(settings: Settings) -> Any:
    """Presidio with its pattern recognizers and the named-entity model, all from local files."""
    from huggingface_hub import snapshot_download
    from presidio_analyzer import AnalyzerEngine

    # A local folder: the Hugging Face pipeline then cannot download, whatever the environment.
    model_folder = (
        settings.ner_model
        if Path(settings.ner_model).is_dir()
        else snapshot_download(
            settings.ner_model, cache_dir=settings.cache_dir, local_files_only=True
        )
    )
    defaults = NerModelConfiguration().model_to_presidio_entity_mapping
    if defaults is None:
        raise RuntimeError("Presidio has no default model-to-entity mapping")
    mapping = {**defaults, **settings.entity_mapping}
    engine = _LocalTransformersEngine(
        models=[
            {
                "lang_code": "en",
                "model_name": {"spacy": settings.spacy_model, "transformers": model_folder},
            }
        ],
        ner_model_configuration=NerModelConfiguration(
            model_to_presidio_entity_mapping=mapping,
            # Presidio keeps unmapped labels with a warning for every message, but no recognizer
            # reports them: ignore them explicitly. Map a label in entity-mapping to use it.
            labels_to_ignore=sorted(model_labels(Path(model_folder)) - set(mapping)),
        ),
        device=settings.device,
    )
    engine.load()
    return AnalyzerEngine(nlp_engine=engine, supported_languages=["en"])


def model_labels(folder: Path) -> set[str]:
    """The entity labels of a token-classification model, without tagging-scheme prefixes such
    as ``B-`` and ``I-`` (BIO) or ``E-``, ``S-``, ``L-`` and ``U-`` (BIOES, BILOU)."""
    config = json.loads((folder / "config.json").read_text(encoding="utf-8"))
    labels = {str(label) for label in config.get("id2label", {}).values()}
    return {_TAG_PREFIX.sub("", label) for label in labels} - {"O"}


def _gpu_index(device: str) -> int:
    import torch

    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("device is cuda, but the installed torch cannot use a CUDA GPU")
    return 0 if device != "cpu" and torch.cuda.is_available() else -1


class _LocalTransformersEngine(TransformersNlpEngine):
    """Presidio's transformers engine, with the pipe on the selected device.

    Presidio's own ``load()`` leaves the Hugging Face pipe on the CPU and downloads a missing
    spaCy model; this one fails instead, as the firewall must not download.
    It also does not use ``TransformersNlpEngine.is_available``: SAIL imports Presidio before it
    makes add-on packages importable, so that flag is always false inside the firewall.
    """

    def __init__(
        self,
        *,
        models: list[dict[str, Any]],
        ner_model_configuration: NerModelConfiguration,
        device: str,
    ) -> None:
        super().__init__(models=models, ner_model_configuration=ner_model_configuration)
        self._device_index = _gpu_index(device)

    def load(self) -> None:
        import spacy

        _register_pipe_factory()
        pipelines = {}
        for model in self.models:
            names: object = model["model_name"]
            if not isinstance(names, dict):
                raise ValueError("transformers model_name must map spacy and transformers to names")
            if not spacy.util.is_package(names["spacy"]):
                raise RuntimeError(f"spaCy model {names['spacy']} is not installed; see README.md")
            nlp = spacy.load(names["spacy"], disable=["parser", "ner"])
            nlp.add_pipe(
                _PIPE_FACTORY,
                config={
                    "model": names["transformers"],
                    "stride": self.ner_model_configuration.stride,
                    "alignment_mode": self.ner_model_configuration.alignment_mode,
                    "aggregation_strategy": self.ner_model_configuration.aggregation_strategy,
                    "annotate_spans_key": self.entity_key,
                    "device": self._device_index,
                },
            )
            pipelines[model["lang_code"]] = nlp
        # SpacyNlpEngine infers None from __init__, but its own load() sets a language map.
        self.nlp = pipelines  # type: ignore[assignment]


#: spacy-huggingface-pipelines' own ``hf_token_pipe`` takes its device from thinc (the CPU unless
#: spaCy itself was set up for a GPU) and has no device setting. It also continues after a
#: failure: a model error, or a finding that overlaps another or cannot be aligned to spaCy's
#: tokens, is skipped with a warning that quotes the text. This factory creates the Hugging Face
#: pipeline on the selected device, and a pipe that keeps every finding and fails otherwise.
_PIPE_FACTORY = "sail_example_hf_token_pipe"


def _register_pipe_factory() -> None:
    from spacy.language import Language
    from spacy_huggingface_pipelines.token_classification import HFTokenPipe

    if Language.has_factory(_PIPE_FACTORY):
        return

    class FailClosedTokenPipe(HFTokenPipe):
        def pipe(self, stream: Iterable[Any], *, batch_size: int = 128) -> Iterator[Any]:
            for doc in stream:
                # Unlike the parent class, a model error reaches the guardrail.
                spans = model_spans(doc, self.hf_pipeline(doc.text), self.alignment_mode)
                self._set_annotation_from_spans(doc, spans)
                yield doc

    # No type hints: spaCy validates the configuration against them, and this module's
    # postponed annotations would reach it as unresolved strings.
    @Language.factory(_PIPE_FACTORY)
    def make_pipe(
        nlp,
        name,
        model,
        stride,
        alignment_mode,
        aggregation_strategy,
        annotate_spans_key,
        device,
    ):
        from transformers import pipeline

        return FailClosedTokenPipe(
            name=name,
            hf_pipeline=pipeline(
                task="token-classification",
                model=model,
                aggregation_strategy=aggregation_strategy,
                stride=stride,
                device=device,
            ),
            annotate="spans",
            annotate_spans_key=annotate_spans_key,
            alignment_mode=alignment_mode,
        )


def _text(spec: GuardrailSpec, key: str, default: str) -> str:
    value = spec.settings.get(key, default)
    if not isinstance(value, str) or not value.strip():
        raise GuardrailConfigurationError(f"{spec.id}.settings.{key} must be a non-empty string")
    return value


def _choice[T: str](spec: GuardrailSpec, key: str, default: T, choices: Collection[T]) -> T:
    value = spec.settings.get(key, default)
    for choice in choices:
        if value == choice:
            return choice
    raise GuardrailConfigurationError(
        f"{spec.id}.settings.{key} must be one of {', '.join(sorted(choices))}"
    )


def _probability(value: object, location: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
        raise GuardrailConfigurationError(f"{location} must be from 0.0 to 1.0")
    return float(value)


def model_spans(doc: Any, found: Iterable[Mapping[str, Any]], alignment_mode: str) -> Any:
    """Every finding of the named-entity model as a span with its score, or an error.

    Presidio later drops findings below its own threshold, and a NaN score is below every
    threshold, so scores are checked here, before anything can drop them.
    """
    from spacy.tokens import SpanGroup

    spans = SpanGroup(doc, attrs={"scores": []})
    # A span group may overlap, so no finding is dropped for overlapping another.
    for item in found:
        score = _finite_score(item["score"])
        span = doc.char_span(
            item["start"], item["end"], label=item["entity_group"], alignment_mode=alignment_mode
        )
        if span is None:
            if not doc.text[item["start"] : item["end"]].strip():
                continue
            raise ValueError("a model finding cannot be aligned to the text's tokens")
        spans.append(span)
        spans.attrs["scores"].append(score)
    return spans


def _finite_score(value: SupportsFloat) -> float:
    score = float(value)
    if not math.isfinite(score):
        raise ValueError("the model returned a score that is not a number")
    return score


def _count(spec: GuardrailSpec, key: str, default: int, *, minimum: int = 1) -> int:
    value = spec.settings.get(key, default)
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise GuardrailConfigurationError(
            f"{spec.id}.settings.{key} must be an integer of at least {minimum}"
        )
    return value
