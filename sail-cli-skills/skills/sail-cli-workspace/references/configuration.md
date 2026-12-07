# Configuration and catalog reference

[Prepare and validate a Wolf for AI workspace](../SKILL.md)

Read only the relevant section; none requires a source checkout.

## Contents

- [AppPack and first use](#apppack-and-first-use)
- [Agent file fields](#agent-file-fields)
- [References and precedence](#references-and-precedence)
- [User catalog](#user-catalog)
- [Host guardrail add-ons](#host-guardrail-add-ons)

## AppPack and first use

The HP Wolf for AI Community Edition MSI, also called the AppPack, installs HP Wolf for AI (`sail`), the micro-VM runtime, the Linux parent image, and Wolf for AI’sown Python environment under `%ProgramData%\HP\SAIL\<version>\`, and puts `bin\sail.exe` on the machine PATH; open a new terminal after installing. Use the official MSI installer so the CLI and log store's pinned SQLite version match. Distinguish the MSI (AppPack), CLI, and harness versions. Confirm the intended Windows user before troubleshooting keyring, SFTP, firewall, or log-store problems. If a component is missing, report it; installing an MSI is a separate job.

Wolf for AI sends its loopback firewall readiness checks directly, including when Windows uses a manual proxy. Its requests to the local log service still follow the Windows proxy settings. If Windows uses a manual proxy, add `localhost;127.0.0.1;::1;[::1]` to its exceptions, with the user's authority; otherwise commands can fail with exit `9`.

## Agent file fields

One versioned file per VM in `.sail\` (any filename; the `agent-name` field is the identity, and two files with the same name are rejected). Use dash-spelled keys; underscore spellings fail with "use dashes in Wolf for AI field names".

| Field | Required | Notes |
|---|---|---|
| `version` | yes | `1`. |
| `agent-name` | yes | `^[a-z][a-z0-9_-]{1,63}$`; unique among the user's registered VMs. |
| `display-name`, `description` | no | Shown in titles and the Simple setup list. |
| `memory-mb` | no | Default 3072; below host RAM. Applies to an existing VM with `--update post-install`. |
| `agent-folder-default` | no | Guest folder for copies without `--dest`; inside `/home/bromine`. Fallback `/home/bromine/sail-transfers/<agent-name>`. |
| `clipboard-filter` | no | Module or confined `.py` path; `null` clears an inherited filter. See [guest environment](../../sail-cli/references/guest-environment.md#clipboard). |
| `vm-border-color` | no | `red`, `green`, `blue` or `null`; applied on every start. |
| `pre-install` | no | `apt-packages`, `pip-packages` (a dedicated guest venv), `uv-packages`, `npm-packages`, and `scripts` (`{source, interpreter: sh\|bash\|python3, run-as: agent\|root}`; defaults `sh`, `agent`). Runs before the harness install. Packages are additive: removing one never uninstalls it. |
| `agent-install` | yes | `template` (catalog or path reference) and optional `configuration`: `profile` (replaces the template's default layer) and/or `manifest` (agent override layer). |
| `post-install` | no | `scripts` like `pre-install.scripts` but `interpreter` defaults to `python3`. Runs last; must be safe to re-run. |
| `agent-firewall` | yes | `templates` (list; replaces the default list), `certificate` (`host` or a list of named CAs) and policy settings. See [firewall references](../../sail-cli-firewall/references/policy-and-tools.md). |

Scripts and packages run **in the guest**, during creation or a selected `--update` area, before protected activation; `run-as: root` has full root rights in the VM. SAIL validates syntax and paths but never runs them on the host or inspects their behavior. Review them like any code.

## References and precedence

| Reference form | Resolves to |
|---|---|
| `name` or `template/name` | User catalog, then built-in. A workspace copy never replaces it. |
| `local/name` | Only `.sail/agent-templates/` or `.sail/agent-firewalls/`. |
| `./…` or `../…` | Relative to the declaring file's root (`.sail` for a workspace agent); must stay inside it. Bare `x.yaml` is rejected. |
| Absolute drive path | Exactly that file or folder. Network, device, drive-relative and root-relative paths are rejected. |

Agent defaults apply in order: built-in `agent-defaults.yaml`, the user catalog's copy, the harness template's `defaults`, then the agent file. Configuration layers apply common → template default **or** selected profile → agent override → `post-install`; a later layer wins per guest destination. Firewall policy applies common defaults → the harness template's firewall defaults → each listed firewall template → the agent's own settings; see [effective policy](../../sail-cli-firewall/references/policy-and-tools.md#effective-policy).

Setup copies the catalog definition and its relative assets, not referenced catalog templates; customize a template by copying it to `.sail/agent-templates/` and selecting `local/<name>`. Setup reuses identical files and stops rather than replacing a conflict. A later VM failure keeps the prepared `.sail` for retry. A changed harness template, installer, or base image takes effect only on a new VM.

## User catalog

`%USERPROFILE%\.config\sail` by default; `SAIL_CONFIG_HOME` overrides it. `catalog --path` shows the active location. It may not exist until `catalog --init` runs; only an interactive install runs it. `catalog --move` needs an empty or new target and no active override, and saves the location in `%LOCALAPPDATA%\SAIL\settings.json`; it doesn't move VM disks or projects.

`catalog --init` fills missing defaults and built-ins without replacing anything, so upgrades don't update items you already have. `catalog --publish all` covers **agents**, **agent-templates** and **agent-firewalls**: not standalone guardrails, registrations or disks, and publishing agents doesn't publish their templates. A published agent's templates must be `template/<name>` references; publish a local template first. Review relative references and secrets first. Conflicts are preserved unless `--overwrite`; inspect per-item results before retrying.

## Host guardrail add-ons

`sail addons --install PACKAGE` installs a reviewed package into the user's **host** firewall environment (`%LOCALAPPDATA%\SAIL\python-addons`), for Python-file and package guardrails only: not the guest, and not model adapters. Confirm the publisher, exact version or wheel and dependencies.

- Wolf for AI’s own dependency versions win; a package Wolf for AI already ships (such as `numpy`) can't be installed, and conflicts are explained by `uv`. Compiled packages need a wheel for SAIL's Python.
- Omit names to reinstall the saved set, for example after an AppPack upgrade. `--remove` re-resolves the rest. A failed change leaves the previous set active; space for two installs is needed.
- `--index-url`, `--extra-index-url`, `--find-links` and `--reset-sources` change saved sources for later installs. URLs containing credentials are refused; give credentials to `uv` through a `.netrc` file.
- A running firewall keeps its packages. Restart only the authorized VMs that use them, then recheck readiness.
