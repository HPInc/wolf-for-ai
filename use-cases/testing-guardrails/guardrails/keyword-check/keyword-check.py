# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
"""Example local Python guardrail for guardrail evaluation labs.

Flags a benign synthetic marker phrase so you can verify python-file guardrail
loading, pipeline execution, and SQLite audit logging before substituting your
own detection logic.
"""

from __future__ import annotations

from typing import Any

TEST_MARKER = "TEST_GUARDRAIL_TRIGGER"


def evaluate(event: dict[str, Any]) -> dict[str, Any]:
    """Inspect extracted text candidates and flag the synthetic test marker."""
    for item in event.get("texts") or ():
        text = item.get("text")
        if isinstance(text, str) and TEST_MARKER in text:
            path = item.get("path") or "unknown"
            return {
                "blocked": True,
                "reason": f"Matched synthetic marker {TEST_MARKER} at {path}",
            }
    return {"blocked": False, "reason": None}
