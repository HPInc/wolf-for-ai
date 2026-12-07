# How the agent firewall policy works

[Firewall guides](../README.md#configure-an-agent-firewall)

Each micro-VM has its own agent firewall, which runs on the Windows host. During a normal protected run, the firewall checks outbound network traffic from the micro-VM, including traffic from other programs. For exceptions, see [When the firewall does not check traffic](#when-the-firewall-does-not-check-traffic).

The firewall checks the destination and port of each connection and forwards only approved TCP traffic. A **firewall policy** is defined in YAML and sets what the firewall permits and what it checks. Egress rules accept hostnames and IPv4 addresses. The policy rejects IPv6 addresses in these rules. See [how the firewall handles DNS lookups](620-network.md#use-real-dns-for-a-host).

The firewall can also inspect the content of model traffic, and of Model Context Protocol (MCP) traffic that the harness sends directly to an MCP server over HTTP or HTTPS. It does this when the policy selects the traffic for inspection and HP Wolf for AI recognizes the format. To check HTTPS content, the firewall needs Transport Layer Security (TLS) interception.

See [Configuring an agent firewall](README.md) for the commands to select, verify and apply a policy. You configure the separate [clipboard filter](../agents/330-clipboard.md) during Advanced setup or in the agent definition.

## Firewall templates

Built-in agents in Simple setup select the `audit-only` template. In the shipped configuration, it lets public internet connections through and records the ones it would otherwise block. Rules for the internal network and the Windows host stay enforced. The template adds no egress rules of its own and supplies no guardrails for personally identifiable information (PII), prompt injection, or tool calls. The policy also inherits shared settings, for example from your user catalog, so changes there can change the policy that applies. Check the firewall summary before creating the micro-VM and use [firewall status](README.md#verify-apply-and-check-a-policy) after launch.

Use `sail catalog --agent-firewall` to see the templates available in your installation. Advanced setup offers templates that apply to the chosen harness. The Community Edition templates include:

| Template | Use with | Starting policy |
| --- | --- | --- |
| `audit-only` | Any harness | Audits public internet egress, with internal and host-local scopes enforced. |
| `default-deny` | Any harness | Starts with no permitted egress destinations. Add rules for the destinations the agent needs. |
| `openclaw-copilot` | OpenClaw with GitHub Copilot | Includes OpenClaw's GitHub sign-in and GitHub Copilot API destinations. It audits other public internet egress: the firewall records those hosts, but does not block them. See [real DNS for GitHub and Copilot hosts](620-network.md#use-real-dns-for-a-host). |
| `openclaw-openai` | OpenClaw with OpenAI, when listed by `sail catalog --agent-firewall` | Includes OpenAI sign-in and model destinations for OpenClaw. It audits other public internet egress: the firewall records those hosts, but does not block them. |
| `crewai-copilot` | CrewAI with GitHub Copilot | Permits GitHub Copilot and Python package destinations for CrewAI. The firewall blocks all other hosts. |

To select one of these templates for an agent, see [Use an included firewall template](600-config-firewalls-custom.md#use-an-included-firewall-template). To copy `default-deny` into a template of your own, see [Create your own firewall template](600-config-firewalls-custom.md#create-your-own-firewall-template).

## How HP Wolf for AI builds the policy

HP Wolf for AI combines firewall settings in this order. A later setting takes precedence according to the rules in [What each layer changes](#what-each-layer-changes).

1. The [common firewall defaults](#set-shared-firewall-defaults). HP Wolf for AI reads the packaged file first and then the user catalog’s copy.
2. The `defaults.agent-firewall` section of the harness template.
3. The firewall templates in the agent's `agent-firewall.templates` list, in order.
4. The other settings in the agent's own `agent-firewall` section.

Use a workspace template for policies shared within the workspace. Set agent-specific overrides in the agent file. After changing a shared source, verify and apply the change for each existing micro-VM that inherits it. The hash shown in firewall status represents the effective policy. See [policy structure and defaults](../reference/820-agent-firewall-yaml.md#policy-structure).

Each agent has an agent file, `.sail\<AGENT_NAME>.yaml`. The `agent-firewall` section of this file
lists the firewall templates that the agent uses. For example:

```yaml
agent-firewall:
  templates:
    - template/audit-only
    - local/my-firewall
```

Do not copy this example. It keeps the included template `audit-only` in the list, to show how the
settings combine. `local/my-firewall` is the template that you create in
[Create your own firewall template](600-config-firewalls-custom.md#create-your-own-firewall-template).

### Where the files are

`templates` is a list in the agent file. It is not a file or a folder. Each line below `templates`
names one firewall template. The word before the `/` says where the template is:

| Name | File |
| --- | --- |
| `local/NAME` | `.sail\agent-firewalls\NAME\NAME.yaml`, in your workspace |
| `template/NAME` | `agent-firewalls\NAME\NAME.yaml`, in your user catalog |

Your user catalog is a folder for the items that all your workspaces can use. By default, it is
`%USERPROFILE%\.config\sail`. To see where it is, run `sail catalog --path`. This section uses
`<user catalog>` for this folder. For more information, see
[Using the configuration catalog](../agents/500-catalog.md).

* An upgrade does not change the templates in your user catalog. To get the new version of a
  built-in template, move your copy to a backup folder, then run `sail catalog --init`.
* If a template is not in your user catalog, HP Wolf for AI uses its own copy, in its installation
  folder. Do not change this copy.

### The order of the layers

The firewall builds its settings from layers. A higher layer wins over the layers below it. This
example has four layers. If the harness template sets `defaults.agent-firewall`, HP Wolf for AI applies
those settings between layer 1 and layer 2.

| Layer | Contents | File |
| --- | --- | --- |
| 4 (highest) | The agent file: other settings in `agent-firewall` | `.sail\<AGENT_NAME>.yaml` |
| 3 | Second template in the list: `local/my-firewall` | `.sail\agent-firewalls\my-firewall\my-firewall.yaml` |
| 2 | First template in the list: `template/audit-only` | `<user catalog>\agent-firewalls\audit-only\audit-only.yaml` |
| 1 (lowest) | Shared default settings | `<user catalog>\agent-firewall.yaml` |

* Layers 2 and 3 are the templates in the list. A template that comes later in the list is a
  higher layer, so it wins.
* Layer 1 starts from the `agent-firewall.yaml` in the installation folder. If your user catalog
  also has an `agent-firewall.yaml`, its settings win.
* Layer 4 holds settings for this agent only. For example, `internet: false` under `audit-only` in
  layer 4 turns off audit-only mode for this agent. For the steps, see
  [Use an included firewall template](600-config-firewalls-custom.md#use-an-included-firewall-template).
  In this example, layer 4 is empty.

### What each layer changes

A layer changes only the settings that it contains. All other settings keep their values from the
layers below. If two layers contain the same setting, the result depends on the setting.

**Most settings: the higher layer wins.** The firewall uses only the value from the higher layer.
Mappings, such as `routing` and `audit-only`, merge field by field. For example:

* `audit-only` (layer 2) sets `opaque-body-action: audit`. `my-firewall` (layer 3) sets `block`.
  The firewall uses `block`.
* `audit-only` sets `internet: true` under `audit-only`. `my-firewall` does not set it. So
  `internet: true` stays, and audit-only mode stays on.
* `real-dns` names the hosts that get real DNS answers. See
  [Use real DNS for a host](620-network.md#use-real-dns-for-a-host). If `my-firewall` contains
  `real-dns` and comes after `template/openclaw-copilot`, the firewall uses only the hosts in
  `my-firewall`. It does not use the 12 hosts in `openclaw-copilot`.

**Egress policies, guardrails, and pipelines: the firewall uses those of all the layers.** A higher
layer adds its own. It does not remove those of the layers below:

* `egress-policies`: if one template permits `github.com` and a later template permits
  `api.openai.com`, the agent can connect to both. Two layers can contain an egress policy with
  the same `id` only if the two egress policies are the same. If they are different, `sail verify`
  shows `egress policy '<id>' is defined differently`.
* `guardrails`: if two layers contain a guardrail with the same `id`, the firewall uses the one in
  the higher layer. That entry replaces the complete earlier entry. Its fields are not combined.
* `pipelines`: sets which guardrails run, and where. For example, the guardrails in
  `model-outbound` check the requests that the agent sends to the LLM provider. In each pipeline,
  the guardrails of the lower layers run first. A higher layer appends its guardrail IDs, without
  duplicates.

So you can add checks to a firewall with one more template. Add the template at the end of
`templates`, for example `template/prompt-guard`. The egress policies and guardrails of
`my-firewall` stay. See
[Add checks that use a machine-learning model](600-config-firewalls-custom.md#add-checks-that-use-a-machine-learning-model).

In these three settings, an empty value removes nothing. For example, `my-firewall` contains
`guardrails: []`. This does not remove the guardrails of the layers below.

To disable an inherited guardrail, supply its full definition with `enabled: false`. Keep the ID
out of your own pipeline lists. HP Wolf for AI removes disabled IDs inherited from common pipelines.

**Exception: egress policies in layer 4.** If the agent file contains `egress-policies`, the
firewall uses only those egress policies. It does not use the egress policies of the layers below.
For example, `egress-policies: []` in the agent file removes all the egress policies.

### Set shared firewall defaults

Run `sail catalog --path` and create or edit `agent-firewall.yaml` directly in the folder it prints. Use `version: 1` and put the shared settings under `agent-firewall`. Upgrades can replace the packaged file, so keep your changes in the user catalog.

The [catalog guide](../agents/500-catalog.md#find-the-user-catalog-folder) lists the other shared defaults you can edit in this folder.

## Enforcing and audit-only mode

An enforcing policy blocks connections that its egress rules do not permit. In audit-only mode, the firewall lets these connections through instead and records them. Three switches turn on audit-only mode for connections to each address scope: `internet` for public addresses, `internal` for private network addresses such as your home or office network, and `host-local` for the Windows host itself. For example, turning on `internet` lets through and records connections to public internet addresses that would otherwise be blocked, while the other scopes keep their existing settings.

Keep `internal` and `host-local` off. Turning on `internal` lets the agent reach any address on your local or corporate network. Turning on `host-local` lets it reach services on the Windows host, such as other micro-VMs' debug ports and the log service, and link-local addresses such as cloud metadata services. To reach one specific service, add an [egress rule](620-network.md#allow-access-to-a-local-model-server-on-the-host) for its address and port instead.

If any audit-only switch is on, a would-be content block is recorded and allowed on all scopes. Configured sanitization still runs. Some checks remain enforced in all modes, including whether the HTTP Host header names the expected destination, whether model and MCP traffic uses HTTP rather than a raw TCP stream, and whether a direct MCP request attempts a WebSocket upgrade. The firewall records a reason for each of these blocks, for example `mcp_upgrade_blocked`. In audit-only mode, a WebSocket upgrade to a model host is only recorded, and its traffic is not inspected. See [Audit-only mode](../reference/820-agent-firewall-yaml.md#audit-only-mode) for settings and defaults.

When the firewall starts in audit-only mode, `sail start` prints a warning, and `sail status --agent NAME --agent-firewall` shows `NOT ENFORCING`. The firewall records its decisions in a local SQLite database. To view the audit records, open the [SQLite dashboard](../operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard) and check the `outcome` column for `audit`.

## How the firewall checks an agent's work

The harness is the software that connects the agent to a large language model (LLM) and runs its tools. It sends a request to the model. The model can return text, tool calls or both. If the harness runs a tool, it can include the result in a later model request.

For traffic the firewall inspects, four *pipelines* control which checks run at each step. A pipeline runs its configured checks, called guardrails, in order.

| Pipeline | What it checks |
| --- | --- |
| `model-outbound` | A request from the harness to the model, including any prompts, conversation history, tool descriptions and returned tool results it carries. |
| `model-inbound` | The model reply, including supported tool arguments that text guardrails can inspect. |
| `tool-outbound` | An executable tool call in a model reply before the harness can act on it. It also checks a separate tool request that the harness sends to a direct MCP server over HTTP or HTTPS. |
| `tool-inbound` | An inspected reply from a direct MCP server to the harness. |

Guardrails check only traffic on an egress rule with `purpose: model` or `purpose: mcp`. Other permitted traffic does not pass through these pipelines. The firewall templates that HP Wolf for AI includes have no such egress rule, so with them a guardrail checks nothing. To add one, see [Allow access to a model API](620-network.md#allow-access-to-a-model-api) or [Allow access to a direct MCP server](620-network.md#allow-access-to-a-direct-mcp-server).

For an allowed model reply, the firewall runs `tool-outbound` on each executable tool call before passing the reply to the harness. Tool name and argument policies run at this stage. For direct HTTP or HTTPS MCP calls, `tool-outbound` also checks the request sent to the server. The two calls can differ. If the model proposes reading `draft.txt` and the harness requests `archive.txt`, the second check evaluates the request for `archive.txt`.

Shell and file tools and local MCP servers can run inside the micro-VM. The firewall can check a call to one of these tools in the model reply. The local execution itself is outside the firewall's inspection. Its result is available to `model-outbound` if the harness includes it in a later inspected model request.

Some model APIs offer hosted tools such as web search. These tools run on the model provider's servers, outside the agent's tool allowlist and argument checks. On an inspected model route, the firewall can log recognized tool-use events and run `model-inbound` checks on readable results included in the reply. [Provider-run MCP](../reference/820-agent-firewall-yaml.md#provider-run-mcp) has a separate policy setting.

## When the firewall does not check traffic

The firewall policy applies during a normal protected run. During the installation boot for a new micro-VM and the maintenance boot during `sail start --update`, the install and update scripts can download software before the protected run. These scripts include the harness installer and the `pre-install` and `post-install` scripts in your agent file. You can send supported installer traffic through an [upstream proxy](620-network.md#configure-an-upstream-proxy). Scripts can still make direct connections, so use your organization's network firewall or proxy if the installation or maintenance environment requires it. A micro-VM started with `sail force-start` runs without its agent firewall.

## Next step

To build a policy step by step, follow [Creating a custom firewall configuration](600-config-firewalls-custom.md). Use [Configure network access](620-network.md) to choose where the agent can connect. Then use [Capture and restrict tools](630-tools.md) or [Configure guardrails](640-guardrails.md) to choose what to check on inspected routes. To add your own check, see [Use a local Python guardrail](640-guardrails.md#use-a-local-python-guardrail).
