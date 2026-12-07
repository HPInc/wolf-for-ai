# Configuring network access

[Firewall guides](../README.md#configure-an-agent-firewall)

An egress rule allows outbound connections from the agent's micro-VM to specific hosts and ports. A rule's `purpose` tells HP Wolf for AI whether to inspect the traffic: use `purpose: model` with model routes for a model API, `purpose: mcp` for a Model Context Protocol (MCP) server that the harness contacts directly, and `purpose: generic` for a service that only needs a destination check.

Add each egress rule to your policy's `agent-firewall.egress-policies` list. Keep the existing entries you need. After changing the policy, [verify, apply and check it](README.md#verify-apply-and-check-a-policy).

## Allow access to a domain

Add the exact hostname, port, and address scope of the service the agent needs. This example permits HTTPS to a public service without model or MCP content inspection.

```yaml
- id: project-docs
  purpose: generic
  hosts: [docs.example.com]
  ports: [443]
  destination-scopes: [internet]
```

An allowed name can resolve to addresses in different scopes. A matching hostname and port do not grant a connection outside the rule's permitted scopes. See [network access](../reference/820-agent-firewall-yaml.md#network-access) for an egress rule's fields, hostname patterns and address types.

## Allow access to a model API

Set `purpose: model` and list the method, path and adapter that match the agent's provider API. This example permits OpenAI Chat Completions over HTTPS.

```yaml
- id: openai-chat
  purpose: model
  hosts: [api.openai.com]
  ports: [443]
  destination-scopes: [internet]
  model-routes:
    - method: POST
      path: /v1/chat/completions
      adapter: openai_chat
```

Enable `tls-interception.enabled` in the policy. Configure the endpoint in the agent's harness as well. The egress rule lets traffic reach the configured endpoint. Use [model routes](../reference/820-agent-firewall-yaml.md#model-routes) to find the path and adapter for a different API. A provider's sign-in services may need separate destination rules.

### Allow access to a local model server on the host

A model server running on the host uses the same egress rule format as a cloud-hosted model API.

1. Start the local model server bound to an IPv4 address of the host that the micro-VM can reach. For example, set `--host <host-ip>` in the `llama-server` command. The guest's `127.0.0.1` points back to the guest. Binding to this address can also make the server reachable from other devices on that network. If the server supports an API key, such as `--api-key` for `llama-server`, set one and configure it in the harness.
2. In the firewall YAML file, add an entry under `agent-firewall.egress-policies` with the host IP address in `hosts`, the server port in `ports`, and the matching scope in `destination-scopes`. Use `internal` for a private network address or `internet` for a publicly routable address. Use the [model route and adapter](#allow-access-to-a-model-api) that the server supports.
3. Configure the agent's provider URL to point to that address and port. For a server with an OpenAI or Anthropic compatible interface, use `http://<host-ip>:<port>/v1` if that matches its endpoint.
4. [Verify, apply and check the policy](README.md#verify-apply-and-check-a-policy).

## Allow access to a direct MCP server

Set `purpose: mcp` for an HTTP or HTTPS server that the harness contacts directly. Replace the example hostname and scope with the server's details. Set `tls-interception.enabled: true`. HP Wolf for AI requires that setting for both HTTP and HTTPS model or MCP rules.

```yaml
- id: project-mcp
  purpose: mcp
  hosts: [mcp.internal.example]
  ports: [443]
  destination-scopes: [internal]
```

Use [tool rules](630-tools.md) to restrict the calls and arguments on inspected routes. The YAML reference explains [direct MCP traffic](../reference/820-agent-firewall-yaml.md#direct-mcp) and the separate setting for [MCP that the model provider runs itself](../reference/820-agent-firewall-yaml.md#provider-run-mcp).

## Use real DNS for a host

For a permitted hostname lookup from the micro-VM, HP Wolf for AI normally returns a synthetic IPv4 address. When a program connects to that address, the firewall maps it back to the original hostname to check the connection policy.

Add an exact hostname to `agent-firewall.real-dns` when a client needs an actual IPv4 answer. The supplied `openclaw-copilot` template uses real DNS for selected GitHub and Copilot hosts because OpenClaw's network checks reject synthetic addresses. The template lists hostnames and the firewall resolves their IPv4 addresses through DNS at runtime.

```yaml
real-dns:
  - api.github.com
```

Keep a separate egress rule for every destination the policy should permit. See [real DNS](../reference/820-agent-firewall-yaml.md#real-dns) for static answers, restrictions and how to clear inherited entries.

## Configure an upstream proxy

If your network requires an HTTP proxy, set `agent-firewall.routing.upstream-proxy` to the proxy's URL, for example `http://proxy.example.com:8080`. The firewall still applies the policy to the destination. See [upstream proxy](../reference/820-agent-firewall-yaml.md#upstream-proxy) for DNS resolution and supported URL options.

HP Wolf for AI also passes the proxy to supported setup and update tools, such as `apt` and `npm`. Other installer traffic may require separate network controls. See [when the firewall does not check traffic](610-policy.md#when-the-firewall-does-not-check-traffic).
