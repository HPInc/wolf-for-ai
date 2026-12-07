# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
"""Allow text into the guest, but never replace the host clipboard."""


def host_to_guest_text(clipboard_contents: str) -> str | None:
    return clipboard_contents


def guest_to_host_text(clipboard_contents: str) -> str | None:
    return None
