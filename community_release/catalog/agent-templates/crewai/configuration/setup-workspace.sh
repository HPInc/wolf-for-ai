#!/bin/sh
# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
# Configuration script: runs after the install and after each configuration update. It creates
# the projects folder, loads crewai-shell.sh from ~/.bashrc once and points CrewAI's cloud
# (CrewAI AMP) settings at an address that refuses connections. It never touches projects.
set -eu
mkdir -p "$HOME/crewai"
# CrewAI's builder runs `git init`; a default branch name keeps git's long naming hint away.
if command -v git >/dev/null 2>&1 && ! git config --global --get init.defaultBranch >/dev/null; then
    git config --global init.defaultBranch main
fi
LINE='[ -f "$HOME/.local/share/sail-crewai/crewai-shell.sh" ] && . "$HOME/.local/share/sail-crewai/crewai-shell.sh"'
if ! grep -qxF "$LINE" "$HOME/.bashrc" 2>/dev/null; then
    printf '\n%s\n' "$LINE" >> "$HOME/.bashrc"
fi
python3 - <<'PY'
import json
import os
from pathlib import Path

path = Path.home() / ".config" / "crewai" / "settings.json"
try:
    settings = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
except ValueError:
    settings = {}
if not isinstance(settings, dict):
    settings = {}
settings.update({"enterprise_base_url": "http://127.0.0.1:9", "oauth2_domain": "127.0.0.1:9"})
path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
path.write_text(json.dumps(settings, indent=4) + "\n", encoding="utf-8")
os.chmod(path, 0o600)
PY
