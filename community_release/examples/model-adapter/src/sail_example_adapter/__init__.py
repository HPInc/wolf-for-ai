# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
"""A separately packaged adapter for a small example JSON/SSE API.

The example API accepts {"text": "...", "stream": false} and replies with {"answer": "..."}.
This illustrates the extension contract; it does not implement a real model service.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from copy import deepcopy

from sail.agent_firewall.errors import ProtocolErrorReason, ProtocolPayloadError
from sail.agent_firewall.models import ContentKind, NormalizedModelEnvelope
from sail.agent_firewall.protocols.base import EnvelopeBuilder, ModelProtocolAdapter
from sail.agent_firewall.protocols.sse import iter_sse_data, load_stream_event
from sail.agent_firewall.protocols.validation.common import check_stream_flag, require_text


class ExampleAdapter:
    name = "example_api"

    def check_headers(self, headers: Mapping[str, str]) -> None:
        """This example API has no version header."""

    def validate_request(self, route: str, payload: Mapping[str, object]) -> None:
        check_stream_flag(payload)
        require_text(payload.get("text"), "text", ProtocolErrorReason.MODEL_REQUEST_SCHEMA_INVALID)

    def validate_response(self, payload: Mapping[str, object], *, streaming: bool = False) -> None:
        require_text(payload.get("answer"), "answer", ProtocolErrorReason.MODEL_REPLY_INVALID)

    def extract_envelope(
        self, direction: str, payload: Mapping[str, object]
    ) -> NormalizedModelEnvelope:
        builder = EnvelopeBuilder()
        if direction == "outbound":
            builder.add_text(payload.get("text"), "text", "user", ContentKind.USER_CONTENT)
        elif direction == "inbound":
            builder.add_text(
                payload.get("answer"), "answer", "assistant", ContentKind.ASSISTANT_CONTENT
            )
        else:
            raise ProtocolPayloadError(f"unsupported example direction: {direction}")
        return builder.build(self.name, direction, payload)

    def project_envelope(self, envelope: NormalizedModelEnvelope) -> Mapping[str, object]:
        return deepcopy(dict(envelope.native_payload))

    def parse_stream(
        self,
        text: str,
        *,
        max_events: int | None = None,
        max_bytes: int | None = None,
    ) -> Mapping[str, object]:
        """Read one complete reply followed by the API's terminal marker."""
        payload: dict[str, object] | None = None
        done = False
        for raw in iter_sse_data(text, max_events=max_events, max_bytes=max_bytes):
            if done:
                raise ProtocolPayloadError(
                    "example stream contains data after [DONE]",
                    reason_code=ProtocolErrorReason.MODEL_STREAM_INVALID,
                )
            if raw == "[DONE]":
                if payload is None:
                    raise ProtocolPayloadError(
                        "example stream completed before its reply",
                        reason_code=ProtocolErrorReason.MODEL_STREAM_INVALID,
                    )
                done = True
                continue
            if payload is not None:
                raise ProtocolPayloadError(
                    "example streams require one complete reply",
                    reason_code=ProtocolErrorReason.MODEL_STREAM_INVALID,
                )
            payload = load_stream_event(raw, max_bytes=max_bytes)
            self.validate_response(payload, streaming=True)
        if payload is None or not done:
            raise ProtocolPayloadError(
                "example stream ended without a reply followed by [DONE]",
                reason_code=ProtocolErrorReason.MODEL_STREAM_INVALID,
            )
        return payload

    def render_stream(self, payload: Mapping[str, object]) -> bytes:
        return f"data: {json.dumps(dict(payload))}\n\ndata: [DONE]\n\n".encode()

    def block_response(
        self,
        request: Mapping[str, object],
        reason_code: str,
        message: str = "HP Wolf for AI Community Edition blocked this action.",
    ) -> Mapping[str, object]:
        return {"answer": message, "agent_firewall": {"reason_code": reason_code}}


def create_adapter() -> ModelProtocolAdapter:
    """Return an adapter instance; SAIL registers and retains it."""
    return ExampleAdapter()
