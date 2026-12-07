# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
"""``new-crew``: connect an AI model, then build a crew with CrewAI's own guided builder.

Runs inside the VM with the CrewAI tool environment's Python. It asks which AI the crew should use,
signs in to GitHub Copilot or asks for the provider's API key, lists only the models that sign-in
or key can use, asks for the crew's name, and then starts ``crewai create crew <name> --provider
<provider>/<model>`` in ``~/crewai``, so the builder does not ask for a model again. The choice is
remembered for the next crew. API keys are saved in ``~/crewai/.env``; the CrewAI terminal exports
them before each ``crewai`` command, so every crew below ``~/crewai`` can use them.
"""

from __future__ import annotations

import argparse
import getpass
import os
import re
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent))
import copilot_login  # noqa: E402

PROJECTS = Path.home() / "crewai"
ENV_FILE = PROJECTS / ".env"
STATE_FILE = Path.home() / ".config" / "sail-crewai" / "model"
CREWAI = Path.home() / ".local" / "bin" / "crewai"
COPILOT = "github_copilot"
#: (CrewAI provider key, name shown, API key variable or None, how to connect).
PROVIDERS = [
    (COPILOT, "GitHub Copilot", None, "sign in with a code, no API key"),
    ("openai", "OpenAI", "OPENAI_API_KEY", "paste an API key"),
    ("anthropic", "Anthropic", "ANTHROPIC_API_KEY", "paste an API key"),
    ("gemini", "Google Gemini", "GEMINI_API_KEY", "paste an API key"),
]
_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]*\Z")
MEMORY_HINT = (
    "Answer n to 'Enable crew memory?': crew memory needs an OpenAI API key for its "
    "embeddings, and without one every memory step fails."
)


class Cancelled(Exception):
    """The user ended input; leave without a traceback."""


def ask(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except EOFError as error:
        raise Cancelled from error


def choose(title: str, labels: list[str]) -> int:
    """Show a numbered list and return the chosen index; Enter picks the first entry."""
    print(title)
    for number, label in enumerate(labels, start=1):
        print(f"  {number}. {label}")
    while True:
        answer = ask("Choose [1]: ")
        if not answer:
            return 0
        if answer.isdigit() and 1 <= int(answer) <= len(labels):
            return int(answer) - 1
        print(f"  Enter a number from 1 to {len(labels)}.")


def read_env(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            name, separator, value = line.partition("=")
            if separator and not name.lstrip().startswith("#"):
                values[name.strip()] = value.strip().strip("'\"")
    return values


def save_env(path: Path, name: str, value: str) -> None:
    """Set *name* in the .env file, which only its owner may read."""
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    lines = [line for line in lines if line.partition("=")[0].strip() != name]
    lines.append(f"{name}={value}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(mode=0o600, exist_ok=True)
    path.chmod(0o600)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def provider_models(provider: str) -> list[tuple[str, str]]:
    """The models CrewAI's own builder offers: the provider's live list for the key in the
    environment, or else CrewAI's current list for that provider. Empty when this CrewAI version
    has no such lists."""
    try:
        # Private to CrewAI's builder, so tied to the crewai version crewai.yaml pins.
        from crewai_cli.create_json_crew import _MODEL_PREFIXES, _PROVIDER_MODELS
        from crewai_cli.model_catalog import get_provider_models

        prefix = _MODEL_PREFIXES.get(provider, provider)
        known = _PROVIDER_MODELS.get(provider, [])
    except (ImportError, AttributeError):
        return []
    models = get_provider_models(provider, known)
    return [(f"{prefix}/{model_id}", label) for model_id, label in models]


def typed_model(provider: str, prompt: str) -> str:
    while not (model_id := ask(prompt)):
        print("  Type a model ID, or press Ctrl+C to stop.")
    return f"{provider}/{model_id}"


def copilot_model(sign_in_again: bool) -> str:
    path = copilot_login.token_path()
    with httpx.Client(timeout=30) as client:
        token = "" if sign_in_again or not path.is_file() else path.read_text().strip()
        if token:
            print("Using your saved GitHub Copilot sign-in.")
        else:
            token = copilot_login.sign_in(client)
            copilot_login.save_token(path, token)
            print("Signed in. GitHub Copilot now works for every crew in this micro-VM.")
        try:
            enabled, disabled = copilot_login.crew_models(copilot_login.fetch_models(client, token))
        except (httpx.HTTPError, ValueError, KeyError) as error:
            print(f"Could not load your Copilot models ({error}).")
            return typed_model(COPILOT, "Type a model ID from your Copilot settings: ")
    if disabled:
        print("Not enabled for your account yet: " + ", ".join(disabled))
    if not enabled:
        raise copilot_login.LoginError("Your Copilot plan has no enabled models that use tools.")
    return f"{COPILOT}/{enabled[choose('Which Copilot model?', enabled)]}"


def key_model(provider: str, name: str, variable: str) -> str:
    saved = read_env(ENV_FILE).get(variable) or os.environ.get(variable)
    if saved:
        print(f"Using the {name} API key in {ENV_FILE}.")
    else:
        while not (saved := getpass.getpass(f"{name} API key (hidden): ").strip()):
            print("  Paste the key, or press Ctrl+C to stop.")
        save_env(ENV_FILE, variable, saved)
        print(f"Saved in {ENV_FILE} for every crew in this micro-VM.")
    os.environ[variable] = saved
    models = provider_models(provider)
    if not models:
        print(f"Could not load the {name} models.")
        return typed_model(provider, f"Type a model ID from {name}'s model list: ")
    labels = [f"{label}  ({model})" for model, label in models]
    return models[choose(f"Which {name} model?", labels)][0]


def choose_model(sign_in_again: bool) -> str:
    index = choose(
        "Which AI should your crew use?",
        [f"{name:<16} {how}" for _key, name, _variable, how in PROVIDERS],
    )
    provider, name, variable, _how = PROVIDERS[index]
    if variable is None:
        return copilot_model(sign_in_again)
    return key_model(provider, name, variable)


def crew_name() -> str:
    default, number = "my_crew", 2
    while (PROJECTS / default).exists():
        default, number = f"my_crew_{number}", number + 1
    while True:
        name = ask(f"Name of your crew [{default}]: ") or default
        if not _NAME.match(name):
            print("  Use letters, digits and '_', starting with a letter.")
        elif (PROJECTS / name).exists():
            print(f"  ~/crewai/{name} already exists; choose another name.")
        else:
            return name


def needs_memory_hint(model: str) -> bool:
    """CrewAI memory embeds with OpenAI by default, so it fails without an OpenAI key."""
    has_key = read_env(ENV_FILE).get("OPENAI_API_KEY") or os.environ.get("OPENAI_API_KEY")
    return not model.startswith("openai/") and not has_key


def run_builder(name: str, model: str) -> None:
    """Replace this process with CrewAI's builder."""
    os.chdir(PROJECTS)
    os.execv(CREWAI, [str(CREWAI), "create", "crew", name, "--provider", model])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="new-crew",
        description="Connect an AI model, then build a new crew with CrewAI's guided builder.",
    )
    parser.add_argument(
        "--sign-in-again",
        action="store_true",
        help="Sign in to GitHub Copilot again, for example with another account.",
    )
    args = parser.parse_args(argv)
    try:
        model = STATE_FILE.read_text().strip() if STATE_FILE.is_file() else ""
        if model and not args.sign_in_again:
            if ask(f"AI model: {model}. Keep it? [Y/n]: ").lower() in ("n", "no"):
                model = ""
            elif model.startswith(f"{COPILOT}/") and not copilot_login.token_path().is_file():
                with httpx.Client(timeout=30) as client:
                    copilot_login.save_token(
                        copilot_login.token_path(), copilot_login.sign_in(client)
                    )
                print("Signed in. GitHub Copilot now works for every crew in this micro-VM.")
        if not model or args.sign_in_again:
            model = choose_model(args.sign_in_again)
            STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
            STATE_FILE.write_text(model + "\n")
        name = crew_name()
    except copilot_login.LoginError as error:
        print(error, file=sys.stderr)
        return 1
    except (Cancelled, KeyboardInterrupt):
        print()
        return 130
    print("\nNow describe your crew. CrewAI asks for each agent's role, goal, backstory, tools and")
    print(f"tasks; the model is already set to {model}.")
    if needs_memory_hint(model):
        print(MEMORY_HINT)
    print()
    run_builder(name, model)
    return 0


if __name__ == "__main__":
    sys.exit(main())
