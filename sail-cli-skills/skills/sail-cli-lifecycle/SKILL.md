---
name: sail-cli-lifecycle
description: >-
  Operate a specific Wolf for AI micro-VM. Use to inventory VMs, create or start a protected VM, use headless or visible launch, reapply configuration, change memory, stop and retain it, duplicate a trusted VM, delete an explicitly selected disk, or recover a stuck, failed or vanished VM record.
---

# Manage a Wolf for AI micro-VM

[SAIL CLI Skills](../../README.md)

Use [the scope and version checks](../sail-cli/SKILL.md#establish-scope-and-version). First confirm the owning workspace and the registered or intended `agent-name`. If only preparing `.sail`, use [workspace](../sail-cli-workspace/SKILL.md).

## Inspect and start

- `sail status --list` lists the workspace's registered VMs; `sail status --list --all-machine` lists all of the current user's VMs with their workspaces. Plain `status --agent NAME` prints the password; add a view flag such as `--agent-firewall`. A definition without a registration is normal before first start.
- From the owner project, run `sail verify --agent NAME`, then `sail start --agent NAME`. It creates the VM if needed (printing the password), re-creates one whose disk is missing (printing a new password), or starts an existing one; a running VM is left alone. Capture stdout and stderr **inside** your wrapper and emit only approved fields; redaction after output reaches an agent transcript is too late. Otherwise use an attended private console without recording.
- Check capacity first. By default each Windows user has **3 slots** across all workspaces (configurable; see [build facts](../sail-cli/references/build-facts.md#defaults-and-limits)). Slots are held by running VMs, launches in progress, and `running` or `failed` records Wolf for AI can't confirm, so a crashed VM can still hold one. `duplicate` needs a slot too. On exit `5`, inspect inventory; don't stop someone else's VM to make room.
- Creation installs the harness and can take many minutes (the install check allows up to 30). `start` can exit `0` before the guest desktop or SFTP is reachable: poll `status --list` and a harmless check (or the window) with a timeout before the first copy, rather than retrying start. Exit `9` means the log service failed, possibly **after** the VM started; inspect state before any relaunch.
- The VM window is the guest UI. `--headless` applies to one launch, still runs the desktop, and can hide a prompt someone must answer; it can't be combined with a non-empty `SAIL_DEBUG`. Immediately after `sail start`, confirm protection with `sail status --agent NAME --agent-firewall` and the [firewall workflow](../sail-cli-firewall/SKILL.md) before running untrusted work; if startup or readiness fails, stop without running the workload and do not call `sail start` twice for the same run.
- If an agent tool launches `sail start` and tears down its whole process tree when the call returns, the VM's host process can go with it, leaving a record without a VM. Afterwards confirm the VM still runs; for long-lived VMs launch from a persistent terminal or job and set environment such as `AGENT_FIREWALL_DEBUG` there.

## Update, stop, duplicate, or delete

- **Update:** `sail start --agent NAME --update AREA` on a VM with an existing disk. Repeat `--update` for several areas; `all` stands alone; `agent-firewall` also applies `guardrails`. It prompts before stopping a running VM (unattended: exit `2`; stop it first), reapplies even unchanged settings, and **starts the VM afterwards** even if it was stopped. It never reinstalls the harness or changes the base image. Memory changes need `--update post-install` or `all`. There is no disk-resize command. See [update areas and recovery](references/lifecycle-notes.md#update-areas).
- **Stop and retain:** `sail stop --agent NAME` from the owner workspace stops the guest (allowing it time to shut down) and keeps its disk, definition, and files. An already-stopped VM or a never-launched definition returns `0`. Running `sudo shutdown` or `systemctl poweroff` inside the VM can leave Wolf for AI showing it as running (and holding a concurrency slot) after the guest has shut down. If that happens, run `sail stop --agent NAME` from the VM's workspace on the host to update its status and release the slot. Always run `sail stop --agent NAME` in cleanup paths even after a timeout or error, and confirm the result with `sail status --list`. Don't close the window or kill processes instead, which is an abrupt power-off.
- **Duplicate a trusted source only:** `sail duplicate --agent SOURCE --name NEW_NAME` needs a free slot, can stop the source and leaves the copy stopped with its own firewall CA but the **same** disk content and password. Never use it as a fresh trust boundary. Read the [duplication notes](references/lifecycle-notes.md#duplication) first.
- **Delete only if intended:** `sail delete --agent NAME` removes the VM, disk, credential and per-VM CA key; it keeps the definition and the audit records. Bulk scopes and `--force` are not routine cleanup; require explicit targets and authority. If state is uncertain, Wolf for AI keeps recovery metadata.

`force-start` is for recovery: it bypasses the agent firewall and provisioning checks. Don't use it to get a protected run past a firewall failure or for an untrusted workload; collect [diagnostics](../sail-cli-diagnostics/SKILL.md) instead. If a step partly happened, resume from observed state. For stuck or failed records, see [recovery](references/lifecycle-notes.md#stuck-failed-or-busy).
