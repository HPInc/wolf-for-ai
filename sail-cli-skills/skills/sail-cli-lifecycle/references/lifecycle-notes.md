# Lifecycle notes

[Manage a Wolf for AI micro-VM](../SKILL.md)

## Scope and observed state

Normal start, update, stop and copy select local definitions from the enclosing `.sail` project. With several definitions, pass `--agent NAME` even if only one has a disk; an unreadable agent file blocks automatic selection. Named status, duplicate's source and named delete can address registered VMs outside the current workspace. Confirm the owner before any change. Never repair by editing the registry, deleting files or addressing the first process; the parent disk image is immutable, and each VM's child disk lives under `%LOCALAPPDATA%\SAIL\state\keel\com.sail.pvm.<agent-name>\`.

`start` re-creates a VM whose disk is missing only when it can confirm the VM has stopped; a running or uncertain VM is left alone with its recovery metadata. Missing credentials fail closed (exit `8`); never substitute a password or attach the disk elsewhere. A restored keyring entry must match the password already on that disk.

## Update areas

| Area | Reapplies |
|---|---|
| `all` (also bare `--update`) | Every area below; never the harness installer. |
| `pre-install` | The agent's pre-install packages and scripts. |
| `agent-install` | Files and scripts from the common layer, template default or selected profile, and agent override. |
| `post-install` | Post-install scripts, display name and memory. |
| `agent-firewall` | Effective policy, certificate trust and guardrails (always includes `guardrails`). |
| `guardrails` | Referenced guardrails and their model assets. |

Verify before maintenance. On a running VM the update asks for confirmation; declining exits `0` and changes nothing, and unattended use exits `2`. Maintenance stops the VM, reapplies the selected actions **before** the firewall protects it, then restarts it protected. Don't introduce untrusted material during maintenance. A failed update can leave guest changes applied and the VM stopped; check status and the guest status files before rerunning.

## Stuck, failed or busy

| Symptom | What it means | Safe next step |
|---|---|---|
| `status` shows running but there is no VM window or the named firewall report's `Pvm State` isn't `ready` | The guest powered itself off (`sudo shutdown` or `systemctl poweroff`) or the host process ended without a clean stop (window closed, tool process tree killed, crash). The record can still hold a slot. | `sail stop --agent NAME` lets Wolf for AI confirm the stop and release the slot. If stop or delete exits `5` with the record kept, collect logs and escalate; don't edit state files or delete other VMs. |
| "busy with another Wolf for AI operation", "slots are reserved", access denied on the registry | Another `sail` command holds that VM's or the registry's lock. Commands on different VMs still contend for the registry. | Wait, check state, then retry with bounded backoff. Stagger parallel launches by a few seconds. |
| Failed creation | Wolf for AI stops the half-made VM and removes what that attempt created; the prepared `.sail` remains. If anything is left registered, remove only that exact owned VM, with authority. | Fix the cause (see the install status files), then retry once. |
| SFTP write failures on a long-lived VM | The child disk may be full of caches or outputs. | Free space in the guest or recreate the VM. |

A VM whose owner process has gone (for example an orchestrator closed mid-run) keeps running. Record which run owns each VM, and at the next start stop only VMs your run owns.

## Duplication

Use `--dest PATH` for a different project. The source is validated before it is stopped. Cross-workspace duplication rejects absolute references to install scripts, clipboard filters and configuration assets; use reviewed relative ones. Differing destination definition files are refused unless `--overwrite`, whose backup is only kept for rollback during the command. The copy gets its own registration, credential ID and per-VM CA, boots once in quarantine, and stays stopped. A stopped source needs a clean-disk receipt from the current Wolf for AI; if refused, start and stop the source normally, then retry.

## Stop versus remove

`stop` keeps the disk; stopped VMs still use disk space. `delete` stops the VM, removes its disk, session files, credential and per-VM CA key, and keeps `.sail` definitions and audit history. `--all` means this workspace; `--all-machine` means every VM of the current user. `--force` only skips the prompt. If a stop can't be confirmed or files stay locked, Wolf for AI keeps the record and credential for a later retry; report each VM's result.
