#!/bin/sh
# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
# OpenClaw root setup: a configuration script declared in manifest.yaml with `run-as: root`, so
# HP Wolf for AI Community Edition runs it as root (via the guest's sudo) after every configuration apply. Must stay
# idempotent.
#
# OpenClaw's plugin-recovery logic unconditionally scandirs `/root/.openclaw/npm/projects` as a
# legacy candidate location, regardless of the invoking user. On a standard Debian root home
# (mode 0700) that throws EACCES rather than the ENOENT it handles, crashing OpenClaw's whole CLI
# (including `openclaw tui --local`) as the desktop user. Pre-creating a minimally traversable
# directory resolves it: only traversal is granted (0701 on the intermediate directories, 0705 on
# the always-empty leaf so `readdir` can list it) -- nothing else under `/root` becomes readable or
# writable.
#
# Best-effort: a failure here must never block the harness, so errors are reported on stderr and
# the script always exits 0.
set -u

PROJECTS=/root/.openclaw/npm/projects

if mkdir -p "$PROJECTS" \
    && chmod 0701 /root /root/.openclaw /root/.openclaw/npm \
    && chmod 0705 "$PROJECTS"; then
    :
else
    echo "openclaw root-setup: could not prepare $PROJECTS (continuing)" >&2
fi
exit 0
