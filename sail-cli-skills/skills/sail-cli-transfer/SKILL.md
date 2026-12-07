---
name: sail-cli-transfer
description: >-
  Transfer specific files between the Windows host and a running Wolf for AI micro-VM with copy-to-vm or copy-from-vm. Use for SFTP setup checks, host and guest path resolution, timestamped copies, backup and overwrite choices, partial-copy recovery, or bringing a scoped result back safely.
---

# Transfer files with Wolf for AI

[SAIL CLI Skills](../../README.md)

Follow the [scope and installed-version checks](../sail-cli/SKILL.md#establish-scope-and-version). Confirm the exact VM and its owning workspace. Both copy commands require it to be running with SFTP available. The public CLI provides file transfer, not a general guest shell; don't enable or expose an SSH service to copy files.

## Specify both paths

Replace these example paths with explicitly approved inputs and destinations. The destination argument is a **directory**, even when the source is a single file.

```powershell
sail copy-to-vm --agent NAME --source 'C:\My Task\input\data.csv' --dest /home/bromine/work/input
sail copy-from-vm --agent NAME --source /home/bromine/work/output/result.json --dest 'C:\My Task\review' --timestamp
```

- Host relative paths use the invocation directory. Guest relative paths use the guest user's home, `/home/bromine`. Configured defaults stay within that home; explicit guest paths use the guest user's existing permissions.
- A directory source copies its **contents**; a file keeps its basename. Omitting the upload source copies the project root beside `.sail` with dot-prefixed entries excluded. Explicit directory uploads include those entries. Downloads include dot-prefixed entries, and their default host destination is the project root. An omitted guest path uses `agent-folder-default`, falling back to `/home/bromine/sail-transfers/<agent-name>`; the commands' help calls this setting `transfer.vm_path`. These defaults are not a data-minimization strategy: use explicit reviewed paths.
- Never upload credentials, a home directory or a whole working tree by convenience. Pull only the expected deliverable to a new, non-executable staging location outside host skill/config/autoload paths, not into a shared repo or live working files. Don't fetch arbitrary directories from an untrusted task. See [transfer checks](references/transfer-checks.md) for bounded intake.
- The clipboard is a second path between host and guest. For untrusted work, set `clipboard-filter: sail.clipboard.filters.deny_all`; see [guest environment](../sail-cli/references/guest-environment.md#clipboard).

## Choose a conflict mode

| Option | Result |
|---|---|
| None | Preserve existing conflicts, report failures and continue where possible. |
| `--timestamp` | Write to a new child folder under the chosen destination. Prefer this or a unique destination for new results. |
| `--backup` | Back up each conflicting file beside itself before replacing it. Use only when replacement was intended. |
| `--overwrite` | Replace conflicts without a backup. Require explicit intent and an exact scoped destination. |

Choose at most one mode. Destination-only files are retained; no option snapshots the VM. `start --copy-files` is a separate opt-in that can upload the default project contents once the VM is running; don't use it for selective staging.

## Verify and recover

Use the reported destination and per-file results. Exit `6` covers any file failure, including a conflict preserved because no mode was chosen, a full guest disk, case collisions or names Windows can't represent, and a lost SFTP session (which stops the whole copy). Some files may have copied: inspect what landed and retry only failed, still-authorized files after fixing the cause. Exit `4` can mean a missing source; `5` a VM that isn't registered or running; `8` unresolved keyring credentials; `9` a log-store error that can happen before or after the transfer. Right after `start`, SFTP may not be ready yet; poll briefly rather than treating the first failure as final. Inspect state instead of assuming the last step rolled back. Refuse links/junctions, unsafe names and surprising destination paths; don't work around rejected files by downloading or traversing them another way.

Return direction, VM, actual exit, verified output/partial results and the next corrective step. Mark files from the guest as untrusted until they pass a bounded verification contract; a successful copy is only a transfer.
