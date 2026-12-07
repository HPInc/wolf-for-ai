# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
"""``crew-model``: connect an AI model to the CrewAI project in the current folder.

Runs inside the VM with the CrewAI tool environment's Python. It connects the AI the same way
``new-crew`` does (GitHub Copilot sign-in or a provider API key, then only the models that sign-in
or key can use), writes ``MODEL=<provider>/<model>`` to the project's ``.env``, which CrewAI uses
for every agent that names no model of its own, names the agents that do, and offers to add the
``crewai`` extra the model needs, such as ``crewai[litellm]`` for GitHub Copilot.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import copilot_login  # noqa: E402
import new_crew  # noqa: E402

UV = Path.home() / ".local" / "bin" / "uv"
_CREWAI_DEPENDENCY = re.compile(r"crewai(?:\[(?P<extras>[^\]]*)\])?(?P<spec>\s*(?:[<>=!~;].*)?)")
_JSON_LLM = re.compile(r'^\s*"llm"\s*:\s*"(?P<model>[^"]+)"', re.MULTILINE)
_YAML_AGENT = re.compile(r"^(?P<name>[A-Za-z_][\w-]*):\s*$")
_YAML_LLM = re.compile(r"^\s+llm:\s*['\"]?(?P<model>[^'\"#\s]+)")


_CREWAI_REQUIREMENT = re.compile(r'"crewai(?:\[[^\]]*\])?\s*(?:[<>=!~;][^"]*)?"')


def is_crew_project(folder: Path) -> bool:
    """A JSON crew, or a Python project that is marked as a CrewAI project or depends on crewai."""
    pyproject = folder / "pyproject.toml"
    if (folder / "crew.jsonc").is_file():
        return True
    if not pyproject.is_file():
        return False
    text = pyproject.read_text(encoding="utf-8")
    return "[tool.crewai]" in text or _CREWAI_REQUIREMENT.search(text) is not None


def agents_with_own_model(folder: Path) -> list[tuple[str, str]]:
    """(agent, model) for each agent whose definition names a model, which MODEL does not change."""
    found: list[tuple[str, str]] = []
    for path in sorted((folder / "agents").glob("*.json*")):
        match = _JSON_LLM.search(path.read_text(encoding="utf-8"))
        if match:
            found.append((path.stem, match["model"]))
    for path in sorted(folder.glob("src/*/config/agents.yaml")):
        agent = ""
        for line in path.read_text(encoding="utf-8").splitlines():
            if heading := _YAML_AGENT.match(line):
                agent = heading["name"]
            elif (setting := _YAML_LLM.match(line)) and agent:
                found.append((agent, setting["model"]))
    return found


_JSON_MEMORY_ON = re.compile(r'^(\s*"memory"\s*:\s*)true\b', re.MULTILINE)
_PYTHON_MEMORY_ON = re.compile(r"\bmemory\s*=\s*True\b")


def memory_switched_on(folder: Path) -> tuple[Path | None, list[Path]]:
    """The crew.jsonc that turns memory on, and the Python files that do."""
    crew = folder / "crew.jsonc"
    json_file = crew if crew.is_file() and _JSON_MEMORY_ON.search(crew.read_text("utf-8")) else None
    python_files = [
        path
        for path in sorted(folder.glob("src/*/crew.py"))
        if _PYTHON_MEMORY_ON.search(path.read_text(encoding="utf-8"))
    ]
    return json_file, python_files


def check_memory(folder: Path, model: str) -> None:
    """Crew memory embeds with OpenAI by default; without an OpenAI key every memory step fails."""
    if not new_crew.needs_memory_hint(model):
        return
    json_file, python_files = memory_switched_on(folder)
    if json_file is None and not python_files:
        return
    print("This crew uses memory, which needs an OpenAI API key for its embeddings; without one")
    print("every memory step fails and the crew may end without an answer.")
    question = "Turn memory off in crew.jsonc? [Y/n]: "
    if json_file is not None and new_crew.ask(question).lower() not in ("n", "no"):
        text = json_file.read_text(encoding="utf-8")
        json_file.write_text(_JSON_MEMORY_ON.sub(r"\1false", text), encoding="utf-8")
        print("  Memory is off.")
    for path in python_files:
        print(f"  Set memory=False in {path.relative_to(folder)} to turn it off.")


def missing_extras(folder: Path, model: str) -> tuple[str, str] | None:
    """The project's crewai requirement and the same requirement with the extras *model* needs,
    or ``None`` when nothing is missing."""
    from crewai_cli.constants import crewai_extras_for_model

    pyproject = folder / "pyproject.toml"
    if not pyproject.is_file():
        return None
    try:
        pyproject_data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        dependencies = pyproject_data["project"]["dependencies"]
    except (tomllib.TOMLDecodeError, KeyError, TypeError):
        return None
    matches = (_CREWAI_DEPENDENCY.fullmatch(str(entry).strip()) for entry in dependencies)
    match = next((found for found in matches if found is not None), None)
    if match is None:
        return None
    present = {extra.strip() for extra in (match["extras"] or "").split(",") if extra.strip()}
    needed = set(crewai_extras_for_model(model))
    if needed <= present:
        return None
    extras = ",".join(sorted(present | needed))
    return match.group(0), f"crewai[{extras}]{match['spec']}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="crew-model",
        description="Connect an AI model to the CrewAI project in the current folder.",
    )
    parser.add_argument(
        "--sign-in-again",
        action="store_true",
        help="Sign in to GitHub Copilot again, for example with another account.",
    )
    args = parser.parse_args(argv)
    project = Path.cwd()
    if not is_crew_project(project):
        print(
            "Run crew-model in a CrewAI project folder (one with crew.jsonc, or a pyproject.toml "
            "that uses crewai). To start a new crew, run new-crew.",
            file=sys.stderr,
        )
        return 2
    try:
        remembered = (
            new_crew.STATE_FILE.read_text().strip() if new_crew.STATE_FILE.is_file() else ""
        )
        model = ""
        question = f"AI model: {remembered}. Use it for this project? [Y/n]: "
        if (
            remembered
            and not args.sign_in_again
            and new_crew.ask(question).lower() not in ("n", "no")
        ):
            model = remembered
        if not model:
            model = new_crew.choose_model(args.sign_in_again)
            new_crew.STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
            new_crew.STATE_FILE.write_text(model + "\n")
        new_crew.save_env(project / ".env", "MODEL", model)
        print(f"Set MODEL={model} in {project / '.env'}.")
        check_memory(project, model)
        for agent, own in agents_with_own_model(project):
            print(f"  Agent '{agent}' names its own model ({own}) and keeps it.")
        change = missing_extras(project, model)
        if change is not None:
            current, wanted = change
            answer = new_crew.ask(
                f"The model needs {wanted} (now {current}). Add it to pyproject.toml? [Y/n]: "
            )
            if answer.lower() not in ("n", "no"):
                subprocess.run([str(UV), "add", wanted], cwd=project, check=True)
    except copilot_login.LoginError as error:
        print(error, file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as error:
        print(f"uv add failed ({error.returncode}); add the extra yourself.", file=sys.stderr)
        return 1
    except (new_crew.Cancelled, KeyboardInterrupt):
        print()
        return 130
    print("Ready. Run: crewai install && crewai run")
    return 0


if __name__ == "__main__":
    sys.exit(main())
