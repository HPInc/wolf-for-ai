# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
"""GitHub Copilot sign-in and model list for the CrewAI template's ``new-crew`` command.

Runs inside the VM with the CrewAI tool environment's Python. The GitHub token is saved where
LiteLLM's ``github_copilot`` provider reads it, and never leaves the VM. LiteLLM can sign in by
itself, but it stops polling after a minute and fails while the guest network is still starting,
so ``new-crew`` signs in first.
"""

from __future__ import annotations

import os
import tempfile
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx

#: LiteLLM's defaults, so its github_copilot provider accepts the saved token.
CLIENT_ID = "Iv1.b507a08c87ecfe98"
DEVICE_CODE_URL = "https://github.com/login/device/code"
ACCESS_TOKEN_URL = "https://github.com/login/oauth/access_token"
SESSION_URL = "https://api.github.com/copilot_internal/v2/token"
DEFAULT_API_BASE = "https://api.githubcopilot.com"
CONNECT_RETRY_SECONDS = 30
GITHUB_HEADERS = {
    "accept": "application/json",
    "content-type": "application/json",
    "editor-version": "vscode/1.85.1",
    "editor-plugin-version": "copilot/1.155.0",
    "user-agent": "GithubCopilot/1.155.0",
}
COPILOT_HEADERS = {
    "editor-version": "vscode/1.95.0",
    "editor-plugin-version": "copilot-chat/0.26.7",
    "copilot-integration-id": "vscode-chat",
    "user-agent": "GitHubCopilotChat/0.26.7",
}


class LoginError(Exception):
    """A failure to report as one plain line."""


def token_dir() -> Path:
    return Path(
        os.environ.get("GITHUB_COPILOT_TOKEN_DIR", "~/.config/litellm/github_copilot")
    ).expanduser()


def token_path() -> Path:
    return token_dir() / os.environ.get("GITHUB_COPILOT_ACCESS_TOKEN_FILE", "access-token")


def save_token(path: Path, token: str) -> None:
    """Write *token* readable by its owner only, replacing any earlier one in one step."""
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(prefix=".access-token-", dir=path.parent)
    pending = Path(name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(token)
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)
    # LiteLLM caches a Copilot session for the previous token; drop it so the new one is used.
    (path.parent / os.environ.get("GITHUB_COPILOT_API_KEY_FILE", "api-key.json")).unlink(
        missing_ok=True
    )


def _request(send: Callable[[], httpx.Response]) -> httpx.Response:
    """Send, retrying connection failures while the guest network starts."""
    deadline = time.monotonic() + CONNECT_RETRY_SECONDS
    while True:
        try:
            return send()
        except httpx.TransportError as error:
            if time.monotonic() >= deadline:
                raise LoginError(f"Could not reach GitHub: {error}") from error
            time.sleep(2)


def _json_object(response: httpx.Response) -> dict[str, Any]:
    """The JSON object GitHub answered with; anything else ends the sign-in."""
    if not response.is_success:
        raise LoginError(
            f"GitHub could not complete the sign-in (HTTP {response.status_code}). Try again later."
        )
    try:
        body = response.json()
    except ValueError:
        body = None
    if not isinstance(body, dict):
        raise LoginError("GitHub sent an unexpected sign-in reply. Try again later.")
    return body


def sign_in(client: httpx.Client) -> str:
    start = _request(
        lambda: client.post(
            DEVICE_CODE_URL,
            headers=GITHUB_HEADERS,
            json={"client_id": CLIENT_ID, "scope": "read:user"},
        )
    )
    code = _json_object(start)
    print(f"Open {code['verification_uri']} and enter code  {code['user_code']}", flush=True)
    print("Waiting for sign-in...", flush=True)
    interval = int(code.get("interval", 5))
    deadline = time.monotonic() + int(code.get("expires_in", 900))
    while time.monotonic() < deadline:
        time.sleep(interval)
        reply = _json_object(
            _request(
                lambda: client.post(
                    ACCESS_TOKEN_URL,
                    headers=GITHUB_HEADERS,
                    json={
                        "client_id": CLIENT_ID,
                        "device_code": code["device_code"],
                        "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                    },
                )
            )
        )
        if reply.get("access_token"):
            return str(reply["access_token"])
        error = reply.get("error")
        if error == "slow_down":
            interval += 5
        elif error == "expired_token":
            break
        elif error == "access_denied":
            raise LoginError("The sign-in was cancelled in GitHub. Run new-crew again.")
        elif error != "authorization_pending":
            raise LoginError(f"Sign-in was not completed ({error}).")
    raise LoginError("The sign-in code expired. Run new-crew again.")


def fetch_models(client: httpx.Client, github_token: str) -> list[dict[str, Any]]:
    session = _request(
        lambda: client.get(
            SESSION_URL, headers={**GITHUB_HEADERS, "authorization": f"token {github_token}"}
        )
    )
    if session.status_code in (401, 403, 404):
        raise LoginError(
            "This GitHub account has no Copilot access, or the sign-in expired. "
            "Run new-crew --sign-in-again."
        )
    session.raise_for_status()
    data = session.json()
    api = str(data.get("endpoints", {}).get("api") or DEFAULT_API_BASE).rstrip("/")
    reply = _request(
        lambda: client.get(
            f"{api}/models", headers={**COPILOT_HEADERS, "authorization": f"Bearer {data['token']}"}
        )
    )
    reply.raise_for_status()
    payload = reply.json()
    models = payload.get("data") if isinstance(payload, dict) else payload
    return [model for model in models or [] if isinstance(model, dict)]


def crew_models(models: list[dict[str, Any]]) -> tuple[list[str], list[str]]:
    """Copilot's picker models that crews can use: chat models that call tools.

    Returns the IDs the account can use now, and those it must first enable in GitHub.
    """
    enabled: list[str] = []
    disabled: list[str] = []
    for model in models:
        capabilities = model.get("capabilities") or {}
        if not (
            model.get("model_picker_enabled") is True
            and capabilities.get("type") == "chat"
            and (capabilities.get("supports") or {}).get("tool_calls") is True
            and isinstance(model.get("id"), str)
        ):
            continue
        state = (model.get("policy") or {}).get("state", "enabled")
        (enabled if state == "enabled" else disabled).append(model["id"])
    return enabled, disabled
