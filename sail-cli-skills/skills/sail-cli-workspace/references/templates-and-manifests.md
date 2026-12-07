# Harness templates and configuration manifests

[Prepare and validate a Wolf for AI workspace](../SKILL.md)

For packaging a harness Wolf for AI doesn't ship, or customizing a built-in one. Start from a copy of the closest built-in template in `.sail/agent-templates/<id>/` (selected with `local/<id>`), then `sail verify --template` and `sail verify --agent NAME`. A template change takes effect only on a **new** VM; updates never rerun the installer.

## Template (`<id>/<id>.yaml`)

| Field | Notes |
|---|---|
| `version`, `template-id` (matches the folder), `display-name` | Required. |
| `description`, `next-steps` | Optional; `start` prints `next-steps` after creating a VM, for example how to sign in. |
| `install.method` | `npm`, `pip`, `bash`, or `deferred` (refused with exit `7`). |
| `install.package` | npm or pip specifier; pin exact versions. |
| `install.installer-tool`, `install.installer-args` | `pip` (default) or `uv`; extra installer arguments, each quoted. |
| `install.script`, `install.script-args` | `bash` only: a script bundled in the template folder, staged over SFTP, never run on the host. |
| `install.entry-point`, `install.args`, `install.interpreter` | Guest executable (may use a literal `$HOME`), fixed launch arguments, and `none`, `node`, or `python3` for non-executable entry points. |
| `install.interactive-shell`, `install.working-directory` | For command-style CLIs that print and exit: open a guest shell afterwards in a home-relative folder. |
| `install.env` | Fixed, **non-secret** variables exported before launch. |
| `install.allowed-install-scripts` | npm only: package names whose install scripts may run; all others are blocked. |
| `install.node-version` | npm only: exact Node `MAJOR.MINOR.PATCH` for install and runtime. |
| `prerequisites` | Debian packages apt-installs before the install step (for example `python3`). |
| `install-hooks` | Lifecycle hooks such as `after-install` (entries with `source` and `interpreter`, for example `sh`) that run once at creation and are never rerun by updates. Pairing `install-hooks.after-install` with a custom `install.entry-point` lets a local template keep a pinned harness package while customizing the micro-VM window's startup behavior (for example, launching a focused task wrapper or visual sandbox banner instead of the default interactive UI). |
| `window.title-format` | Default `{display_name} - {agent_name}`. |

An optional `common/template-configuration.yaml` declares `profiles` (name → manifest, `required`), a `default-profile`, and `defaults` for agents using the template (`memory-mb`, `agent-folder-default`, `agent-install.configuration.profile`, `agent-firewall`). An agent's own `agent-firewall.templates` list replaces a template default list.

Bash installers that download from the internet are only as trustworthy as their source: pin a commit, and remember that creation runs before the firewall with direct networking. Disable harness auto-update and pre-install anything the harness would otherwise fetch at run time, so the enforcing policy needs fewer destinations.

## Configuration manifest (`manifest.yaml`)

| Field | Notes |
|---|---|
| `version`, `name` | Required; `name` matches `^[a-z][a-z0-9_-]{1,63}$`. |
| `description` | Optional; no secrets. |
| `files[]` | `source` (relative to the manifest), `destination` (relative to `/home/bromine`; no leading `/` or `~`, backslash, `.`/`..` or duplicate in the layer), `mode` as a **quoted** octal string such as `"0600"`, `policy` `create-if-missing` or `replace`. |
| `scripts[]` | `source`, `interpreter` (`python3` default, `sh`, `bash`), `run-as` (`user` default or `root`). Run in the guest in layer order; the first failure stops them; must be idempotent. |

At least one of `files` or `scripts` is required; unknown keys are rejected. `create-if-missing` preserves an existing guest file, including user edits; use `replace` only for a file the layer must fully own. Layers apply common → template default or selected profile → agent override; a later layer wins per destination, reported as a note. `--update agent-install` reapplies all layers' files and scripts. A failed update leaves the VM stopped with partial guest changes; fix and rerun.

Never put tokens, keys or passwords in manifests, assets or `env`; signing in belongs inside the guest. `copy-from-vm` retrieves raw files but doesn't rebuild a managed layer: review retrieved files and write the manifest yourself.
