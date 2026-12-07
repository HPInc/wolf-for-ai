# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
"""OpenClaw configuration script (declared in this layer's ``manifest.yaml`` under ``scripts``).

SAIL syntax-checks this file on the host (never runs it there), stages it over SFTP, and the guest
runs it as the desktop user after the harness is installed and after every configuration apply
(initial creation and selected configuration updates). It must therefore stay idempotent. ``python3`` is a
``prerequisites`` entry of the openclaw-npm template, so the guest always has it.

Three steps live here because they cannot be represented as static configuration:

1. ``_disable_conflicting_gateway_service`` -- stops/disables a systemd *service*, not a file.
2. ``_list_catalog_models`` -- fills `models.providers` in the live `openclaw.json` from the
   model catalogues of the installed release's bundled provider plugins, so `/models` lists
   models before sign-in.
3. ``_allow_fake_ip_device_logins`` -- patches the installed bundle so the GitHub Copilot and
   OpenAI device-code sign-ins accept the agent firewall's synthetic DNS answers (OpenClaw has no
   config option for them).

Static, non-secret `openclaw.json` defaults are handled separately as a file in this same
layer's `manifest.yaml`; step 2 only changes the `models.providers` entries it wrote itself.
"""

from __future__ import annotations

import contextlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

# Known/likely unit names `openclaw doctor` may register for its own Gateway service across
# versions; stopping/disabling a name that doesn't exist is a harmless no-op.
_GATEWAY_SERVICE_UNIT_NAMES = ("openclaw-gateway", "openclaw")


def _disable_conflicting_gateway_service() -> None:
    """Best-effort: stop and disable any systemd user service running OpenClaw's own Gateway.

    This template intentionally runs only `openclaw tui --local`, which requires exclusive
    ownership of the OpenClaw state directory. A gateway service a user previously opted into via
    `openclaw doctor` (outside SAIL's own lifecycle) would otherwise keep conflicting with that on
    every boot. Failures here (missing systemctl, no active user session bus, unit not found) are
    swallowed -- this is a defensive cleanup, not a required step, and must never block the rest
    of this script or the harness's own launch.
    """
    for unit in _GATEWAY_SERVICE_UNIT_NAMES:
        for action in ("stop", "disable"):
            with contextlib.suppress(OSError, subprocess.SubprocessError):
                subprocess.run(
                    ["systemctl", "--user", action, unit],
                    check=False,
                    capture_output=True,
                    timeout=10,
                )


# Catalogue providers that `/auth` cannot sign in to inside a micro-VM: claude-cli needs a signed-in
# Claude Code CLI, google-vertex needs gcloud credentials.
_UNLISTED_PROVIDERS = frozenset({"claude-cli", "google-vertex"})
# Provider ids this script wrote into `models.providers`, so later runs refresh or remove only
# those and never touch providers the user added.
_LISTED_PROVIDERS_STATE = Path("~/.local/state/sail/openclaw-listed-providers.json")


def merge_catalog_providers(
    config: dict, catalog: dict[str, list[dict]], owned: set[str]
) -> set[str]:
    """Merge `catalog` ({provider: [{id, name}]}) into `config["models"]["providers"]` in place.

    Providers the user added (present but not in `owned`) are left alone; previously listed
    providers that left the catalogue are removed. Returns the provider ids now owned."""
    providers = config.setdefault("models", {}).setdefault("providers", {})
    for provider in owned - catalog.keys():
        providers.pop(provider, None)
    listed = set()
    for provider, models in catalog.items():
        if provider in providers and provider not in owned:
            continue
        providers[provider] = {**providers.get(provider, {}), "models": models}
        listed.add(provider)
    return listed


def _find_package_dir() -> Path | None:
    """The installed `openclaw` npm package: the template's portable Node build first (it is not
    on PATH during configuration updates), then the `openclaw` on PATH. Both are symlinks to
    `openclaw.mjs` at the package root."""
    launchers = sorted(Path.home().glob(".local/sail-node-*/bin/openclaw"), reverse=True)
    if openclaw := shutil.which("openclaw"):
        launchers.append(Path(openclaw))
    for launcher in launchers:
        package_dir = launcher.resolve().parent
        if (package_dir / "dist" / "extensions").is_dir():
            return package_dir
    return None


def _plugin_enabled(manifest: dict, plugins: dict) -> bool:
    """OpenClaw's enablement rules for a bundled plugin: `plugins.enabled`, `plugins.deny`,
    `plugins.entries.<id>.enabled` and `plugins.allow` can switch it off; otherwise it is on when
    its manifest sets `enabledByDefault` or `plugins.entries.<id>.enabled` is true."""
    plugin_id = str(manifest.get("id", "")).lower()
    entry = plugins.get("entries", {}).get(plugin_id, {})
    allow = plugins.get("allow", [])
    if plugins.get("enabled") is False or plugin_id in plugins.get("deny", []):
        return False
    if entry.get("enabled") is False or (allow and plugin_id not in allow):
        return False
    return manifest.get("enabledByDefault") is True or entry.get("enabled") is True


def read_catalog(package_dir: Path, plugins: dict) -> dict[str, list[dict]]:
    """Collect `modelCatalog.providers.<provider>.models` from the enabled bundled provider
    plugins' `dist/extensions/*/openclaw.plugin.json` manifests, as {provider: [{id, name}]}.

    Without a running Gateway, `openclaw models list` can show only an empty local cache,
    so the manifests are read directly. Unreadable manifests are skipped."""
    catalog: dict[str, list[dict]] = {}
    for manifest_path in sorted(
        (package_dir / "dist" / "extensions").glob("*/openclaw.plugin.json")
    ):
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            if not _plugin_enabled(manifest, plugins):
                continue
            providers = (manifest.get("modelCatalog") or {}).get("providers") or {}
            for provider, entry in providers.items():
                models = [
                    {"id": model["id"], "name": model.get("name") or model["id"]}
                    for model in entry.get("models") or []
                ]
                if models and provider not in _UNLISTED_PROVIDERS:
                    catalog[provider] = models
        except (OSError, ValueError, AttributeError, KeyError, TypeError) as error:
            print(
                f"configure-openclaw: skipped unreadable plugin manifest {manifest_path}: {error}",
                file=sys.stderr,
            )
    return catalog


def _write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".sail-tmp")
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    os.replace(temporary, path)


def _list_catalog_models() -> None:
    """Fill `models.providers` from the installed catalogue so `/models` works before sign-in.

    The entries carry only `id` and `name`: they don't restrict models (that is what
    `agents.defaults.models` does) or change provider endpoints. Skipped when the package or its
    catalogue can't be found or the config isn't plain JSON."""
    state_dir = Path(os.environ.get("OPENCLAW_STATE_DIR", "~/.openclaw")).expanduser()
    config_path = state_dir / "openclaw.json"
    if not config_path.exists():
        return
    package_dir = _find_package_dir()
    if package_dir is None:
        print(
            "configure-openclaw: OpenClaw package not found; model list unchanged", file=sys.stderr
        )
        return
    config = json.loads(config_path.read_text(encoding="utf-8"))
    catalog = read_catalog(package_dir, config.get("plugins") or {})
    if not catalog:
        print(f"configure-openclaw: no model catalogue in {package_dir}", file=sys.stderr)
        return
    state_path = _LISTED_PROVIDERS_STATE.expanduser()
    owned: set[str] = set()
    with contextlib.suppress(OSError, ValueError):
        owned = set(json.loads(state_path.read_text(encoding="utf-8")))
    before = json.dumps(config, sort_keys=True)
    listed = merge_catalog_providers(config, catalog, owned)
    if json.dumps(config, sort_keys=True) != before:
        _write_json(config_path, config)
    if listed != owned:
        _write_json(state_path, sorted(listed))


# The agent firewall's DNS answers with synthetic RFC 2544 addresses (198.18.0.0/15), which
# OpenClaw's SSRF guard rejects unless a policy opts in. OpenClaw's own OpenAI OAuth token and
# model requests opt in, but its two device-code sign-ins do not, so they fail with "resolves to
# private/internal/special-use IP address". Each patch adds only that opt-in and keeps the sign-in
# host allowlist. Match the minified 2026.12.1 bundles.
_OPENAI_ANCHOR = "auditContext:`openai-chatgpt-device-code`"
_OPENAI_PATCHED = (
    'policy: { allowRfc2544BenchmarkRange: true, hostnameAllowlist: ["auth.openai.com"] }, '
    + _OPENAI_ANCHOR
)
_DEVICE_LOGIN_PATCHES = (
    (
        "login-*.mjs",  # GitHub Copilot device login
        "const githubAuthSsrfPolicy=e=>({hostnameAllowlist:[e]});",
        "const githubAuthSsrfPolicy=e=>({allowRfc2544BenchmarkRange:true,hostnameAllowlist:[e]});",
    ),
    ("extensions/openai/openai-chatgpt-device-code.js", _OPENAI_ANCHOR, _OPENAI_PATCHED),
    ("extensions/openai/.setup/openai-chatgpt-device-code-*.mjs", _OPENAI_ANCHOR, _OPENAI_PATCHED),
)


def allow_fake_ip_device_logins(package_dir: Path) -> list[Path]:
    """Let OpenClaw's device-code sign-ins reach their host through the agent firewall.

    Returns the bundles patched. Idempotent, and a no-op (with a warning) for bundles that don't
    contain the known text (another OpenClaw release)."""
    patched = []
    for glob, original, replacement in _DEVICE_LOGIN_PATCHES:
        matched = False
        for bundle in sorted((package_dir / "dist").glob(glob)):
            text = bundle.read_text(encoding="utf-8")
            if replacement in text:
                matched = True
            elif original in text:
                matched = True
                temporary = bundle.with_name(bundle.name + ".sail-tmp")
                temporary.write_text(text.replace(original, replacement), encoding="utf-8")
                shutil.copymode(bundle, temporary)
                os.replace(temporary, bundle)
                patched.append(bundle)
        if not matched:
            print(
                f"configure-openclaw: no dist/{glob} contains the expected device-code sign-in "
                "code; left unpatched",
                file=sys.stderr,
            )
    return patched


def _allow_fake_ip_device_logins() -> None:
    package_dir = _find_package_dir()
    if package_dir is not None and (patched := allow_fake_ip_device_logins(package_dir)):
        names = ", ".join(bundle.name for bundle in patched)
        print(
            f"configure-openclaw: allowed device-code sign-in through the agent firewall: {names}"
        )


def main() -> None:
    """Entry point run inside the guest, as the `bromine` user, after every configuration apply.

    Service cleanup, catalogue refresh and the device-login patch are best-effort."""
    for step in (
        _disable_conflicting_gateway_service,
        _list_catalog_models,
        _allow_fake_ip_device_logins,
    ):
        try:
            step()
        except Exception as error:  # noqa: BLE001 - best-effort; must never fail the install
            print(f"configure-openclaw: {step.__name__} skipped: {error}", file=sys.stderr)


if __name__ == "__main__":
    main()
