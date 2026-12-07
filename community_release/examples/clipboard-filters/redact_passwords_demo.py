# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
"""Literal redaction demonstration, not a general password detector."""

_DEMO_PASSWORD = "Secret_Password"
_REDACTED_PASSWORD = "*" * len(_DEMO_PASSWORD)


def host_to_guest_text(clipboard_contents: str) -> str | None:
    return clipboard_contents.replace(_DEMO_PASSWORD, _REDACTED_PASSWORD)


def guest_to_host_text(clipboard_contents: str) -> str | None:
    return clipboard_contents.replace(_REDACTED_PASSWORD, _DEMO_PASSWORD)
