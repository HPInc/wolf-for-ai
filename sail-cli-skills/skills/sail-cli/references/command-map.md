# Public command map

[Use the SAIL CLI](../SKILL.md)

Run `sail --version` to identify the installed CLI. Use `sail --help` and `sail COMMAND --help` to confirm the commands and options available. Put the global `--debug` flag before the command (`sail --debug start`). Debug output can contain sensitive details. Errors print `error: …` with optional `cause: …` lines on stderr. Use the exit code to handle failures in scripts.

| Command | Paths through the command and important side effects | Owner |
|---|---|---|
| `start` | `--agent NAME` creates if needed (printing the password), re-creates a VM whose disk is missing, or starts an existing one; a running VM is left alone. `--init [simple\|advanced]` (no value prompts) or `--template NAME` (repeatable) run setup; `--no-launch` writes setup only. `--update [AREA]` reapplies configuration and then starts the VM. `--headless` hides the window for that launch. `--copy-files` uploads project files once running. `--capture-tools` applies to one start and needs TLS interception. `--dashboard [--dashboard-port PORT]` opens the audit viewer; `--run-db` starts the log service alone; `--logs-port PORT` saves the port even if the service is stopped. | workspace, lifecycle, transfer, firewall, diagnostics |
| `force-start` | Recovery only; its parser requires `--agent`. Bypasses the firewall and provisioning checks. Recognize it via `sail force-start --help`; exclude it from protected workflows, automation and enforcement evidence. | lifecycle, diagnostics |
| `status` | `--list` lists local registered VMs; add `--all-machine` (requires `--list`, not with `--agent`) for all of the user's VMs and their workspaces. `--agent NAME` with no other view prints the password; any view flag suppresses it. Views: `--agent-firewall` (named: readiness checks, exit `10` on failure), `--firewall-log`, `--logs`, `--dashboard`, `--tools`, `--tools-policy`. `--firewall-log` runs alone and follows until Ctrl+C; `--tools`/`--tools-policy` run before other views; the rest combine. | lifecycle, firewall, diagnostics |
| `verify` | `--agent [NAME]`, `--template`, `--agent-firewall`, `--guardrail`, `--all`, `-v`/`--verbose`. Checks selected workspace categories and references without starting a VM or executing user sources. Exit `3` for issues, `4` without a workspace. | workspace, firewall |
| `copy-to-vm` | Host file/directory to guest directory with `--agent`, `--source`, `--dest`; preserve conflicts or choose one of `--timestamp`, `--backup`, `--overwrite`. Requires a registered, running VM (else exit `5`). | transfer |
| `copy-from-vm` | Guest file/directory to host directory with `--agent`, `--source`, `--dest`. Choose at most one of `--timestamp`, `--backup`, `--overwrite`. By default the guest's `agent-folder-default` goes to the host project root, including dot-prefixed files. Prefer explicit source and staging destination. | transfer |
| `catalog` | Exactly one action: list all (no flag) or `--agent`, `--agent-template`, `--agent-firewall`; `--path`; `--init` (adds missing built-ins); `--publish agents\|agent-templates\|agent-firewalls\|all [--overwrite]`; `--move PATH`. `--overwrite` only with `--publish`. A failed publish item gives exit `3` while other items may have published. | workspace |
| `stop` | `--agent NAME` stops a VM from its owner workspace and keeps its disk. `--stop-db` stops the log service; not with `--agent`, and refused (exit `2`) while any VM runs. | lifecycle, diagnostics |
| `delete` | Exactly one of `--agent NAME`, `--all` (this workspace), or `--all-machine` (all of the current user's VMs). Removes VM, disk, credential and per-VM CA key; keeps the definition and audit records. `--force` skips confirmation; without it an unattended run exits `2`. Any failed VM in a bulk delete gives exit `5`. | lifecycle |
| `duplicate` | `--agent NAME --name NEW_NAME [--dest PATH] [--overwrite]`. Needs a free slot, may stop the source, leaves the copy stopped. `--overwrite` replaces differing destination definition files (the temporary backup isn't kept). Not a fresh guest identity. | lifecycle |
| `addons` | One action: `--list` (default), `--path` (exit `4` when nothing is installed), `--install [PACKAGE …]` (no names reinstalls the saved set), `--remove PACKAGE …`. With `--install` only: `--index-url`, `--extra-index-url`, `--find-links`, `--reset-sources`, which change saved sources. Packages execute on the host. | workspace, firewall |
| `collect-logs` | `--path HOST_DIR` (default: current directory, created if missing) writes a unique `sail_logs_<UTC>.zip`. Includes Wolf for AI logs, session logs, a full log-store snapshot (all VMs, forensic payloads included) and the whole current `.sail`; excludes the firewall debug log and first-boot appdefs. Inspect before sharing. Keeps the originals unless `--clear`, which then deletes the user's SAIL logs, session logs and log store (all VMs and workspaces) but keeps `.sail`, service logs, disks and log-service settings. `--clear` is refused (exit `2`, nothing written) while any VM runs; exit `12` if a file can't be deleted, for example while the log service still runs. Avoid `--clear` in this release: it also deletes every existing VM's firewall record (those VMs then fail `start`, `stop` and `delete` with `Unknown agent-firewall instance`), and its running check misses VMs that are being created, updated or force-started. | diagnostics |

## Option rules for `start`

Running `sail start` in an empty workspace starts setup and launches a VM. Use a setup option with `--no-launch` to prepare the workspace without booting.

These combinations exit `2` before anything changes:

- `--headless` with `--no-launch`, `--dashboard`, `--logs-port`, `--run-db`, or a non-empty `SAIL_DEBUG`.
- `--no-launch` with `--update`, `--dashboard`, `--logs-port`, `--run-db`, `--copy-files` or `--capture-tools`, or outside setup (`--no-launch` needs `--init`, `--template` or a folder without definitions).
- More than one of setup, update, dashboard and log service.
- `--dashboard-port` without `--dashboard`; `--dashboard` or the log-service options with `--agent` or `--copy-files`.
- `--template` with `--agent`; `--init advanced` with `--agent` or `--template`; `--update all` with another area.

Update areas: `all`, `pre-install`, `agent-install`, `post-install`, `agent-firewall`, `guardrails`. `agent-firewall` always includes `guardrails`. Ports are 1–65535.
