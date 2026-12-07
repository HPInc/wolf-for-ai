# Build facts

[Use the SAIL CLI](../SKILL.md)

Use the installed CLI help and effective catalog to confirm the defaults below. The user catalog and `%LOCALAPPDATA%\SAIL\config.yaml` can override packaged settings.

## Contents

- [Built-in catalog](#built-in-catalog)
- [Defaults and limits](#defaults-and-limits)
- [Environment variables](#environment-variables)
- [File locations](#file-locations)
- [Prompts and unattended runs](#prompts-and-unattended-runs)
- [Known limitations](#known-limitations)

## Built-in catalog

The user catalog (`%USERPROFILE%\.config\sail` by default) may not exist: only an interactive install runs `sail catalog --init`. Without it, everything resolves from the built-ins; `catalog --init` (a write) copies missing items so you can edit them.

The packaged agent definitions select `template/audit-only` and default to 3072 MB of memory and the guest folder `/home/bromine/sail-transfers/<agent-name>`. Run `sail catalog --agent` to list the agent definitions and `sail catalog --agent-template` to list harness templates available in your installation.

The catalog also contains a hidden template with a deferred installer. `sail start` reports exit `7` for that template.

**Firewall templates:**

| Template | Audit-only internet | TLS interception | Egress rules |
|---|---|---|---|
| `audit-only` | **true** (internal and host-local stay enforced) | on | none |
| `default-deny` | false | off | none |
| `crewai-copilot` | false | off (inherited) | GitHub/Copilot and PyPI hosts, generic |
| `openclaw-copilot` | **true** | on | GitHub/Copilot hosts plus `real-dns` entries |

No built-in template defines a `purpose: model` route, so no built-in policy inspects model traffic with guardrails. The common defaults (`agent-firewall.yaml`) set TLS interception off, opaque bodies blocked, public logging 10 MB × 5, and **forensic logging enabled** (50 MB × 5).

## Defaults and limits

| Setting | Default | Where to change |
|---|---|---|
| Concurrent micro-VM slots | 3 per Windows user, across workspaces | `pvm.max_concurrent` in `%LOCALAPPDATA%\SAIL\config.yaml` |
| Memory | 3072 MB; must be below host RAM | `memory-mb` in the agent; apply with `--update post-install` |
| Install verification timeout | 1800 s (check 600 s, poll 5 s) | `pvm.install_verify_timeout_seconds`, `pvm.install_check_timeout_seconds`, `pvm.install_verify_poll_interval_seconds` |
| Debug/SFTP port range | 5000–5999 (loopback) | `sftp.debug_port_range`; `sftp.connect_timeout_seconds` (15) |
| Log service port | 18798 (loopback) | `sail start --logs-port PORT` |
| Guest transfer folder | `/home/bromine/sail-transfers/<agent-name>` | `agent-folder-default` |
| VM name rule | `^[a-z][a-z0-9_-]{1,63}$`, unique among the user's registered VMs | `agent-name` |

A slot is held by a confirmed running VM, by a launch in progress whose `sail` process is alive, and by any `running` or `failed` record whose state Wolf for AI cannot confirm. `duplicate` also needs a slot. Separately, the platform runs at most one instance per VM. Change `config.yaml` only when authorized: it affects every workspace for that user.

## Environment variables

| Variable | Effect |
|---|---|
| `CI` | Any value except empty, `0` or `false` makes every prompt non-interactive (exit `2` when an answer is needed). |
| `SAIL_DEBUG` | Shows normally hidden setup/maintenance windows, waits for install status without a timeout, and blocks `--headless`. Debug only. |
| `AGENT_FIREWALL_DEBUG` | Must be set in the environment that starts the VM to write the firewall debug log. |
| `SAIL_CONFIG_HOME` | Overrides the user catalog location. |
| `SAIL_LOGSTORE_DIR`, `SAIL_LOGSTORE_DB` | Override the log store location. |
| `SAIL_AGENT_FIREWALL_STATE_DIR`, `SAIL_AGENT_FIREWALL_CERTIFICATES_DIR` | Override firewall state and the shared trusted-certificate folder. |
| `SAIL_APPPACK_DIR` | Where add-on installs look for the AppPack's `uv.exe` when it isn't in the standard location. |
| `PYTHONIOENCODING=utf-8` | Lets output that the console encoding can't represent be printed instead of reported as unavailable. |

## File locations

All under `%LOCALAPPDATA%\SAIL` unless noted. Treat them as read-only diagnostics; never edit registry or credential state by hand.

| Path | Contents |
|---|---|
| `logs\sail.log` (rotated ×3) | CLI log; `--debug` mirrors it to the console. |
| `state\pvm_state.yaml` | VM registry (owner workspace, status, credential ID). |
| `state\keel\<app_type>\` | Per-VM child disk and session logs (`app_type` is `com.sail.pvm.<agent-name>`). |
| `state\dashboards\` | Audit viewer snapshots. |
| `config.yaml`, `settings.json` | Application settings; remembered catalog path. |
| `python-addons\` | Host guardrail add-ons. |
| `agent-firewall\logstore\agent_firewall.db` | Per-user firewall and lifecycle log store (plus `logstore.log`, `daemon.pid`). |
| `agent-firewall\instances\<id>\protected\mitmproxy-debug.log` | Firewall debug log (only with `AGENT_FIREWALL_DEBUG`; full request URLs). |
| `agent-firewall\certificates\` | Per-VM CAs and the shared `trusted` folder. |
| `%ProgramData%\HP\SAIL\<version>\` | CLI `bin`, its Python environment, and the immutable parent disk image. |
| Windows Credential Manager | Guest passwords: service `SAIL.vm.<uuid>`, account `bromine`. |

## Prompts and unattended runs

These need an answer and exit `2` without one: choosing setup mode or catalog entries, Advanced setup questions, a name conflict, choosing which new VM to launch, updating a running VM, and `delete` without `--force`. Unattended setup needs exactly one `--template NAME` or `--init simple --agent NAME`. If every slot is taken, setup still writes `.sail`, skips the launch and exits `5`. Reading the keyring can itself prompt on some backends.

## Known limitations

- Windows host only; the guest is Debian Linux, so Windows-only behavior is never exercised.
- To update Wolf for AI, install the AppPack MSI manually, then run `sail addons --install` to rebuild saved add-ons. `catalog --init` leaves existing user catalog items in place.
- Creation and `--update` maintenance run before the firewall with direct (or upstream-proxy) networking.
- `tls-interception.enabled: false` still terminates and re-signs allowed HTTPS with the per-VM CA; certificate pinning in the guest fails.
- Provider credentials live inside the guest; there is no firewall credential injection. Sign-in and token hosts are general-purpose APIs.
- Content guardrails read text. They don't stop deliberate encoding by a program in the guest; raw TCP to `generic` destinations is never inspected; provider-hosted tools bypass the tool allowlist.
- The log store endpoint and the audit viewer are loopback-only and unauthenticated: any process running as that user can read them. No CLI command stops the viewer, and uninstall doesn't stop the viewer, log daemon or firewalls.
- `copy-to-vm --help` and `copy-from-vm --help` say "default: transfer.vm_path"; the real setting is `agent-folder-default`.
- Live end-to-end acceptance of protected flows is an open gate in the product documentation. Test the flows you depend on.
