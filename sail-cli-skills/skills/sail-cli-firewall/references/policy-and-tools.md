# Firewall policy and tool capture

[Configure and verify the Wolf for AI agent firewall](../SKILL.md)

## Effective policy

Layers, lowest first: the built-in common defaults (`agent-firewall.yaml`), the user catalog's copy, the harness template's `defaults.agent-firewall`, each template in the agent's `agent-firewall.templates` list (in order), then the agent's own `agent-firewall` settings. Mappings merge by field; scalars replace. In inherited layers, `egress-policies` combine by `id` (a repeated ID must be the identical rule, or loading fails), guardrails merge by `id`, and pipeline IDs append without duplicates, so an empty list there removes nothing. In the agent's own settings, `egress-policies` **replaces** the inherited list, including with `[]`. Disable an inherited guardrail by supplying its full entry with `enabled: false`. The merged result sets the policy hash; editing a common file changes every agent that inherits it, but only after `--update agent-firewall`.

Common defaults use `version: 1` and may not set `id`; a firewall template uses `version: 3`, with `id` matching its folder and file name.

## Audit-only

`audit-only.internet`, `.internal` and `.host-local` each permit and record would-be network denials in that address scope. If **any** is true, content checks (guardrails, opaque bodies) also only record instead of blocking, for every destination; configured redaction still applies. Status then reports `NOT ENFORCING (audit-only: …)`, and records carry outcome `audit` (`would_block` in their evidence); unlisted traffic is attributed to the policy ID `sail:audit-only`. `host-local: true` lets the guest reach services on the Windows host, including other VMs' debug ports and the unauthenticated log store: avoid it. Some refusals stay enforced in every mode: `host_header_mismatch`, `raw_tcp_not_inspectable` (to model or MCP hosts) and `mcp_upgrade_blocked`.

Use audit-only only for expressly authorized observation of benign fixtures with no sensitive data, never as an automatic next step for unknown content. Before a protected workload, confirm all three are false.

## Example: no destinations during the protected workload

An **excerpt of an agent definition**, not a complete file. It doesn't constrain the creation or maintenance boot, which runs before the firewall.

```yaml
agent-firewall:
  templates: [template/default-deny]
  audit-only:
    internet: false
    internal: false
    host-local: false
  egress-policies: []
  logging:
    forensic:
      enabled: false
```

When the task needs an approved provider, add the minimum: exact host and port, `purpose: model`, the model routes for its API, `tls-interception.enabled: true`, and any sign-in hosts the harness needs; see [model routes](routes-and-guardrails.md#model-routes). Don't turn on audit-only to make a model work.

## Certificates and proxies

- **Corporate TLS inspection.** `agent-firewall.certificate: host` (default) trusts every currently valid CA this Windows host trusts for server authentication; a list of `{name, thumbprint}` entries (up to 16; quote thumbprints) trusts only those. Wolf for AI reads the current user's and machine's root, intermediate, Group Policy and Enterprise stores, never private keys. The certificates are used in the guest only during the install, and by the firewall to verify upstream servers. A missing CA shows up as install failures such as "unable to download Node". Checks depend on this host's stores. A shared folder `%LOCALAPPDATA%\SAIL\agent-firewall\certificates\trusted` adds PEM/CRT/CER files for every agent.
- **Upstream proxy.** `routing.upstream-proxy` (an unauthenticated HTTP proxy URL: scheme `http`, host and optional port; no PAC, authentication or IPv6) sends protected HTTP/HTTPS through that proxy after Wolf for AI’s checks; failures never fall back to direct. It is also passed to install and update scripts, but third-party installers may ignore it, so keep network-level egress controls. `routing.upstream-proxy-resolution: proxy` lets the proxy resolve names, and hands final address-scope enforcement to it. The proxy grants no access; every destination still needs a rule.
- **Windows proxy.** Wolf for AI connects directly to its loopback readiness listener, bypassing Windows and environment proxy settings for those checks. Its log service client still follows those settings, so with a manual Windows proxy, add `localhost;127.0.0.1;::1;[::1]` to the exceptions, with the user's authority, or `sail start` and later commands can fail with exit `9`.

## Tool capture

1. Confirm the installed `start --help` lists `--capture-tools`, the right VM and policy, permission to launch and stop, that the VM is stopped, and that the policy sets `tls-interception.enabled: true` (otherwise start refuses with exit `10`; `default-deny` leaves it off, `audit-only` turns it on). Unrecognized requests follow the policy and may reach the provider: use a non-sensitive synthetic message.
2. Run `sail start --agent NAME --capture-tools` and send the message in the harness. A firewall capture notice (not a model reply) shows success. Capture also works when creating a new VM or with `--update`.
3. Stop with `sail stop --agent NAME`. `sail status --agent NAME --tools` lists the captured tools and their arguments (no descriptions or values, at most 512 tools, reason code `model_request_captured`). `sail status --agent NAME --tools-policy` prints commented `tool-allowlist` and `tool-argument-policy` starters. Both work while stopped. If nothing was captured, `--tools` names the hosts the agent last contacted.
4. The next start without the flag is normal. A new capture replaces the previous one. Capture again after the harness, plugins or MCP servers change. Enable only reviewed tools and arguments.
