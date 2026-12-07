# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
"""Example SAIL guardrail: prompt-injection classification with a Hugging Face model.

SAIL does not include this guardrail or the packages it imports; see README.md. It ports the
Prompt Guard engine of the earlier security gateway to SAIL's guardrail API:

* Text is tokenized into overlapping windows that fit the model, classified in device-sized
  batches, and the highest malicious-label probability of a text is its score.
* System and developer instructions and tool schemas have their own action and threshold, so
  runtime metadata can be audited with a strict threshold while ordinary text is blocked.
* Identical text is classified once per message, and scores are kept in a bounded in-memory cache
  keyed by the SHA-256 of the text; the cache holds no text.
* Work per text and per message is bounded. Content beyond the budget is blocked unclassified,
  so it can neither stall the firewall nor pass unchecked.
* The model is loaded once, from local files only, when the firewall starts.
"""

from __future__ import annotations

import hashlib
import re
import threading
import time
from collections import OrderedDict
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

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
from sail.agent_firewall.models import ContentKind, ContextDirective, Decision, Outcome, Result

MALICIOUS = "prompt_guard_malicious"
NOT_MALICIOUS = "prompt_guard_not_malicious"
BUDGET_EXCEEDED = "prompt_guard_budget_exceeded"
UNAVAILABLE = "prompt_guard_unavailable"

_SETTINGS = {
    "model",
    "cache-dir",
    "device",
    "malicious-labels",
    "malicious-threshold",
    "system-message-action",
    "system-malicious-threshold",
    "tool-schema-action",
    "tool-schema-malicious-threshold",
    "reasoning-action",
    "max-input-tokens",
    "chunk-overlap-tokens",
    "gpu-batch-size",
    "cpu-batch-size",
    "max-chunks-per-text",
    "max-chunks-per-request",
    "verdict-cache-max-entries",
    "verdict-cache-ttl-seconds",
}
_SYSTEM_KINDS = {ContentKind.SYSTEM_INSTRUCTION, ContentKind.DEVELOPER_INSTRUCTION}
_SCHEMA_KINDS = {ContentKind.TOOL_SCHEMA, ContentKind.TOOL_DESCRIPTION}
_CONTEXT_ACTIONS: tuple[ContextAction, ...] = (Outcome.AUDIT, Outcome.BLOCK, ContextDirective.SKIP)
_SURROGATE = re.compile("[\ud800-\udfff]")


@dataclass(frozen=True)
class Settings:
    model: str
    cache_dir: str | None
    device: str
    malicious_labels: tuple[str, ...]
    threshold: float
    system_action: ContextAction
    system_threshold: float
    schema_action: ContextAction
    schema_threshold: float
    reasoning_action: ContextAction
    max_input_tokens: int
    overlap: int
    gpu_batch_size: int
    cpu_batch_size: int
    max_chunks_per_text: int
    max_chunks_per_request: int
    cache_entries: int
    cache_ttl: float


@dataclass(frozen=True)
class Score:
    """The highest malicious probability found in a text; ``None`` when it was not classified."""

    value: float | None
    label: str | None
    windows: int
    #: Every window was classified. A partial score is only a lower bound of the text's score.
    complete: bool


def read_settings(spec: GuardrailSpec) -> Settings:
    """Validate the policy's settings; a wrong value stops the firewall from starting."""
    raw = spec.settings
    unknown = sorted(set(raw) - _SETTINGS)
    if unknown:
        raise GuardrailConfigurationError(f"{spec.id}: unknown settings {', '.join(unknown)}")
    cache_dir = raw.get("cache-dir")
    if cache_dir is not None and not (isinstance(cache_dir, str) and Path(cache_dir).is_absolute()):
        raise GuardrailConfigurationError(f"{spec.id}.settings.cache-dir must be an absolute path")
    labels = raw.get("malicious-labels", ("LABEL_1",))
    if (
        not isinstance(labels, Sequence)
        or isinstance(labels, str)
        or not labels
        or not all(isinstance(x, str) and x for x in labels)
    ):
        raise GuardrailConfigurationError(
            f"{spec.id}.settings.malicious-labels must be a non-empty sequence of strings"
        )
    settings = Settings(
        model=_text(spec, "model", "meta-llama/Llama-Prompt-Guard-2-86M"),
        cache_dir=cache_dir,
        device=_choice(spec, "device", "auto", {"auto", "cpu", "cuda"}),
        malicious_labels=tuple(labels),
        threshold=_probability(spec, "malicious-threshold", 0.5),
        system_action=_choice(spec, "system-message-action", Outcome.AUDIT, _CONTEXT_ACTIONS),
        system_threshold=_probability(spec, "system-malicious-threshold", 0.999),
        schema_action=_choice(spec, "tool-schema-action", Outcome.AUDIT, _CONTEXT_ACTIONS),
        schema_threshold=_probability(spec, "tool-schema-malicious-threshold", 0.999),
        reasoning_action=_choice(spec, "reasoning-action", Outcome.AUDIT, _CONTEXT_ACTIONS),
        max_input_tokens=_count(spec, "max-input-tokens", 512),
        overlap=_count(spec, "chunk-overlap-tokens", 64, minimum=0),
        gpu_batch_size=_count(spec, "gpu-batch-size", 16),
        cpu_batch_size=_count(spec, "cpu-batch-size", 1),
        max_chunks_per_text=_count(spec, "max-chunks-per-text", 128),
        max_chunks_per_request=_count(spec, "max-chunks-per-request", 256),
        cache_entries=_count(spec, "verdict-cache-max-entries", 4096, minimum=0),
        cache_ttl=float(_count(spec, "verdict-cache-ttl-seconds", 3600, minimum=0)),
    )
    if spec.action not in (Outcome.AUDIT, Outcome.BLOCK):
        raise GuardrailConfigurationError(f"{spec.id}.action must be audit or block")
    return settings


class PromptGuardGuardrail(Guardrail):
    """Registered as the ``prompt-guard`` guardrail type by this package's entry point."""

    def __init__(self, spec: GuardrailSpec) -> None:
        super().__init__(spec)
        self.settings = read_settings(spec)
        self._cache: OrderedDict[str, tuple[float, Score]] = OrderedDict()
        self._lock = threading.Lock()
        self._error: str | None = None
        try:
            self._load()
        except Exception as error:  # reported by status(); the firewall then does not start
            self._error = f"{type(error).__name__}: {error}"

    # --- loading ------------------------------------------------------------------------------

    def _load(self) -> None:
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        settings = self.settings
        cuda = torch.cuda.is_available()
        if settings.device == "cuda" and not cuda:
            raise RuntimeError("device is cuda, but the installed torch cannot use a CUDA GPU")
        self._torch = torch
        self._device = torch.device("cuda:0" if cuda and settings.device != "cpu" else "cpu")
        # Local files only: the firewall never downloads. See README.md for the download.
        options = {"local_files_only": True, "cache_dir": settings.cache_dir}
        self._tokenizer = AutoTokenizer.from_pretrained(settings.model, **options)
        self._model = AutoModelForSequenceClassification.from_pretrained(settings.model, **options)
        self._model.to(self._device).eval()
        self._labels = _labels(self._model.config)
        wanted = {label.casefold() for label in settings.malicious_labels}
        self._malicious_ids = [i for i, label in self._labels.items() if label.casefold() in wanted]
        if not self._malicious_ids:
            raise RuntimeError(
                f"the model's labels ({', '.join(self._labels.values())}) include none of "
                f"malicious-labels ({', '.join(settings.malicious_labels)})"
            )
        self._multi_label = getattr(self._model.config, "problem_type", "") == (
            "multi_label_classification"
        )
        self._window = _window_size(settings.max_input_tokens, self._tokenizer, self._model.config)
        usable = self._window - self._tokenizer.num_special_tokens_to_add(pair=False)
        if settings.overlap >= usable:
            raise RuntimeError(
                f"chunk-overlap-tokens ({settings.overlap}) must be smaller than the {usable} "
                "text tokens that fit in one window"
            )
        self._usable = usable
        self._batch_size = (
            settings.gpu_batch_size if self._device.type == "cuda" else settings.cpu_batch_size
        )

    def status(self) -> GuardrailStatus:
        return GuardrailStatus(
            self.spec.id,
            self.spec.type,
            self._error is None,
            None if self._error is None else UNAVAILABLE,
            self.spec.on_unavailable,
            self._error,
        )

    # --- evaluation ---------------------------------------------------------------------------

    def evaluate(self, result: Result) -> Decision:
        """Block or audit the first text whose score reaches its context's threshold.

        Every text is checked, so a later block takes precedence over an earlier audit finding.
        """
        audit: Decision | None = None
        windows_left = self.settings.max_chunks_per_request
        scores: dict[str, Score] = {}
        for candidate in extract_result_content_candidates(result):
            action, threshold = self._context(candidate)
            if action == ContextDirective.SKIP or not candidate.text.strip():
                continue
            try:
                text = well_formed(candidate.text)
                digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
                score = scores.get(digest)
                if not _decides(score, threshold):
                    score = self._cached(digest, threshold)
                if score is None:
                    score = self._score(text, threshold, windows_left)
                    windows_left -= score.windows
                    if score.value is not None:
                        # "Not classified" depends on this message's budget: never reuse it.
                        self._remember(digest, score)
            except Exception as error:  # for example the GPU running out of memory
                # An incomplete classification cannot show that the text is safe.
                outcome = Outcome.BLOCK if self.spec.on_unavailable == "block" else Outcome.AUDIT
                return Decision(
                    outcome,
                    UNAVAILABLE,
                    {"payload_path": candidate.path, "error": type(error).__name__},
                )
            scores[digest] = score
            if score.value is None:
                # Not classified: more windows than the budget allows. Never let it pass.
                return Decision(
                    Outcome.BLOCK,
                    BUDGET_EXCEEDED,
                    {"payload_path": candidate.path, "model": self.settings.model},
                )
            if score.value < threshold:
                continue
            evidence = {
                "payload_path": candidate.path,
                "score": round(score.value, 4),
                "label": score.label,
                "model": self.settings.model,
            }
            if action == Outcome.BLOCK:
                return Decision(Outcome.BLOCK, MALICIOUS, evidence)
            audit = audit or Decision(Outcome.AUDIT, MALICIOUS, evidence)
        return audit or Decision(Outcome.ALLOW, NOT_MALICIOUS)

    def _context(self, candidate: ContentCandidate) -> tuple[ContextAction, float]:
        settings = self.settings
        if candidate.kind in _SYSTEM_KINDS:
            return settings.system_action, settings.system_threshold
        if candidate.kind in _SCHEMA_KINDS:
            return settings.schema_action, settings.schema_threshold
        if candidate.kind == ContentKind.PROVIDER_REASONING:
            return settings.reasoning_action, settings.threshold
        return self.spec.action, settings.threshold

    def _score(self, text: str, threshold: float, windows_left: int) -> Score:
        """Classify ``text`` by window; stop after the batch in which one reaches ``threshold``."""
        tokenizer = self._tokenizer
        # Token IDs only: the windows are counted before any of them is built.
        ids = tokenizer(text, add_special_tokens=False, truncation=False, verbose=False)[
            "input_ids"
        ]
        step = self._usable - self.settings.overlap
        count = window_count(len(ids), self._usable, step)
        if count > min(self.settings.max_chunks_per_text, windows_left):
            return Score(None, None, 0, complete=False)
        best, best_label = 0.0, None
        torch = self._torch
        with torch.inference_mode():
            for start in range(0, count, self._batch_size):
                windows = [
                    tokenizer.build_inputs_with_special_tokens(
                        ids[index * step : index * step + self._usable]
                    )
                    for index in range(start, min(start + self._batch_size, count))
                ]
                encoded = tokenizer.pad({"input_ids": windows}, return_tensors="pt")
                batch = {name: value.to(self._device) for name, value in encoded.items()}
                logits = self._model(**batch).logits
                probabilities = (
                    torch.sigmoid(logits) if self._multi_label else torch.softmax(logits, dim=-1)
                )
                if not bool(torch.isfinite(probabilities).all()):
                    # NaN compares as false and would leave the score at zero: never "safe".
                    raise ValueError("the model returned a score that is not a number")
                values, positions = probabilities[:, self._malicious_ids].max(dim=-1)
                top = int(values.argmax())
                if float(values[top]) > best:
                    best = float(values[top])
                    best_label = self._labels[self._malicious_ids[int(positions[top])]]
                if best >= threshold:
                    done = min(start + self._batch_size, count)
                    return Score(best, best_label, done, complete=done == count)
        return Score(best, best_label, count, complete=True)

    # --- verdict cache (hashes and scores only) -----------------------------------------------

    def _cached(self, digest: str, threshold: float) -> Score | None:
        """A cached score that decides ``threshold``: complete, or already at the threshold."""
        with self._lock:
            entry = self._cache.get(digest)
            if entry is None:
                return None
            expires, score = entry
            if expires <= time.monotonic():
                del self._cache[digest]
                return None
            self._cache.move_to_end(digest)
        return score if _decides(score, threshold) else None

    def _remember(self, digest: str, score: Score) -> None:
        if self.settings.cache_entries == 0 or self.settings.cache_ttl == 0:
            return
        with self._lock:
            self._cache[digest] = (time.monotonic() + self.settings.cache_ttl, score)
            self._cache.move_to_end(digest)
            while len(self._cache) > self.settings.cache_entries:
                self._cache.popitem(last=False)


# --- helpers ----------------------------------------------------------------------------------


def well_formed(text: str) -> str:
    """``text`` with each lone UTF-16 surrogate (valid in JSON, not encodable as UTF-8) replaced
    by U+FFFD, so that it can be hashed and tokenized; the rest of the text is still classified."""
    return _SURROGATE.sub("\ufffd", text)


def window_count(tokens: int, usable: int, step: int) -> int:
    """Windows of ``usable`` tokens, each starting ``step`` tokens after the previous one, that
    cover ``tokens`` tokens (one window for an empty text)."""
    if tokens <= usable:
        return 1
    return 1 + -(-(tokens - usable) // step)


def _decides(score: Score | None, threshold: float) -> bool:
    """A complete score answers any threshold; a partial score only proves thresholds it met."""
    if score is None or score.value is None:
        return False
    return score.complete or score.value >= threshold


def _labels(config: Any) -> dict[int, str]:
    raw = getattr(config, "id2label", None)
    if not isinstance(raw, Mapping) or not raw:
        raise RuntimeError("the model has no id2label mapping")
    labels = {int(index): str(label).strip() for index, label in raw.items()}
    if not all(labels.values()):
        raise RuntimeError("the model has an empty label name")
    return labels


def _window_size(configured: int, tokenizer: Any, config: Any) -> int:
    """The configured window, limited by what the tokenizer and the model accept."""
    limits: Sequence[object] = (
        configured,
        getattr(tokenizer, "model_max_length", configured),
        getattr(config, "max_position_embeddings", configured),
    )
    return min(value for value in limits if isinstance(value, int) and 0 < value < 1_000_000)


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


def _probability(spec: GuardrailSpec, key: str, default: float) -> float:
    value = spec.settings.get(key, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
        raise GuardrailConfigurationError(f"{spec.id}.settings.{key} must be from 0.0 to 1.0")
    return float(value)


def _count(spec: GuardrailSpec, key: str, default: int, *, minimum: int = 1) -> int:
    value = spec.settings.get(key, default)
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise GuardrailConfigurationError(
            f"{spec.id}.settings.{key} must be an integer of at least {minimum}"
        )
    return value
