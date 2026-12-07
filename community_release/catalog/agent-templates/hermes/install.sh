#!/bin/sh
# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
# Staged and transferred by HP Wolf for AI Community Edition via SFTP; HP Wolf for AI Community Edition never executes this script itself -- it only runs
# when the guest's own XFCE autostart entry invokes it.
#
# Source: the upstream installer (scripts/install.sh in NousResearch/hermes-agent, the script
# https://hermes-agent.nousresearch.com/install.sh serves), fetched at HERMES_COMMIT. --commit pins
# the Hermes checkout to the same commit, so the installer and the checkout cannot drift apart.
# Bump HERMES_COMMIT to a newer stable release and re-verify a live install.
#
# HP Wolf for AI Community Edition's generated wrapper appends this template's install.script-args to the invocation of this
# script; `"$@"` forwards them verbatim to the upstream installer. The template's
# `prerequisites` list covers the upstream installer's system-package needs, so no sudo password
# prompt is ever reached.
set -eu
HERMES_COMMIT=a6d60eda2aa6d0bf59189a79647ca8e35600a141 # tag v0.23.6
INSTALLER=$(mktemp)
trap 'rm -f "$INSTALLER"' EXIT
# Download first: piped into bash, a failed download would run an empty script and succeed.
curl -fsSL -o "$INSTALLER" "https://raw.githubusercontent.com/NousResearch/hermes-agent/${HERMES_COMMIT}/scripts/install.sh"
bash -s -- --commit "$HERMES_COMMIT" "$@" < "$INSTALLER"
