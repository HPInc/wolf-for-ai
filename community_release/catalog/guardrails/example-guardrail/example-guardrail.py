# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
"""Example local guardrail implementation.

Contract (see "Python file guardrails" in the firewall configuration reference): define a
top-level ``evaluate`` function taking an event mapping and returning a decision.
``sail verify --agent-firewall`` only parses this file statically; it is executed only when an
agent-firewall policy references it through a ``python_file`` guardrail.
"""

from __future__ import annotations

from typing import Any


def evaluate(event: dict[str, Any]) -> dict[str, Any]:
    """Return a guardrail decision for *event*.

    Called by the host-side agent firewall when a policy references this file through a
    ``python_file`` guardrail. This example never blocks; replace the logic with your own checks.
    """
    blocked = False
    reason = None
    return {"blocked": blocked, "reason": reason}
