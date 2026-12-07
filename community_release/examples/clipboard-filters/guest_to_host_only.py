# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
"""Allow text out of the guest, but never send host clipboard text into it."""


def host_to_guest_text(clipboard_contents: str) -> str | None:
    return None


def guest_to_host_text(clipboard_contents: str) -> str | None:
    return clipboard_contents
