# Guest environment and access

[Use the SAIL CLI](../SKILL.md)

What runs inside a micro-VM, how people and harnesses get work done there, and which access paths sit outside the public CLI.

## The guest

- Debian (trixie) with an XFCE desktop, shown in the VM window. The desktop user is `bromine` (UID 1000), home `/home/bromine`. Each VM has its own generated password in Windows Credential Manager (service `SAIL.vm.<uuid>`, account `bromine`); Wolf for AI uses it for SFTP and sudo. There is no passwordless sudo.
- The base image guarantees `node`, `npm` and a terminal. Anything else, including `python3`, must come from a template's `prerequisites` or the agent's `pre-install`; see [templates and manifests](../../sail-cli-workspace/references/templates-and-manifests.md).
- Each VM has a child disk over the shared parent image. Package caches and large outputs can fill it; a full disk shows up as SFTP write failures. Retained stopped VMs keep their disks.
- The window title follows the template's `window.title-format` (default `{display_name} - {agent_name}`). `vm-border-color: red|green|blue` in the agent file draws a colored border to tell VMs apart; it applies on every start.

## Signing in to a provider

Most harnesses need a model provider. Sign-in happens **inside the guest**, after the protected start, with the harness's own flow (for example a device code entered in a host browser). Then:

1. The effective policy must allow the provider's sign-in and model hosts at that point. They are general-purpose APIs, so treat them as a possible data path; prefer a dedicated, low-value account.
2. Never put tokens or API keys in agent YAML, manifests, template `env`, transfers or transcripts. The token stays on that VM's disk, and `duplicate` copies it.
3. After creation, `start` prints the template's `next-steps` hint if it has one; follow it. Some harnesses show no models until a provider is signed in.
4. Before relying on a VM, confirm the harness lists its provider and answers a trivial, non-sensitive prompt. If it doesn't, the sign-in may have expired.

## Getting work done in the guest

The CLI starts, stops and transfers files; it does not run guest commands. Use one of:

- **Attended:** a person works in the VM window. Clicks reach the window, but synthetic keystrokes and pasted text from host automation may not; test first, and plan for a person to type when needed.
- **Configured at provisioning:** template `install.args`, configuration scripts and `post-install` scripts run during creation or `--update`, before protected activation; see [templates and manifests](../../sail-cli-workspace/references/templates-and-manifests.md).
- **A separately supplied integration** whose authority and tool schema you have validated. Don't invent one.

`status --agent` shows a loopback **Debug/SFTP port**. Wolf for AI itself uses it only for SFTP. Opening an SSH shell on it with the guest password is a development path outside the public CLI. Use it only with explicit authorization, never print the password, keep it on loopback, and expect a new host key per disk.

Downloads inside the guest can lose roughly their last 100–160 KB, often with no error, when the server closes the connection at the end of the response (for example Python `urllib`). `npm`, `apt` and `uv` downloads, which keep the connection open, completed in testing. Verify the size or checksum of downloaded files; if one is short, download it again with a keep-alive client, or download it on the host and copy it in with `copy-to-vm`.

## Clipboard

Without a `clipboard-filter`, the host and guest share the clipboard in both directions. For untrusted content set `clipboard-filter: sail.clipboard.filters.deny_all`. Built-in alternatives are `host_to_guest_only`, `guest_to_host_only` and `redact_passwords_demo` (literal substitution only, not real password detection). Filters run as trusted code in the host, and a running VM keeps its filter until it is stopped and started.

## Guest status files

When an install or configuration step fails, these show the guest-side result. Retrieve them from a running VM with `copy-from-vm` into a private staging folder:

```text
/home/bromine/.local/state/pvm-agent-bootstrap/<agent-name>.status
/home/bromine/.local/state/pvm-agent-bootstrap/<agent-name>.check
/home/bromine/.local/state/pvm-agent-bootstrap/<agent-name>.configuration.status
/home/bromine/.local/state/pvm-agent-bootstrap/<agent-name>.configuration-scripts.status
```
