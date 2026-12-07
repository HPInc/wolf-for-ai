# Capturing and restricting tools

[Firewall guides](../README.md#configure-an-agent-firewall)

Capture the tool names and arguments that the harness sends to the model before you write a tool policy. The names are specific to the harness and can change when you add a tool, plug-in or Model Context Protocol (MCP) server.

## Before you begin

Make sure that TLS interception is enabled for the agent firewall (`tls-interception.enabled: true`).

> **NOTE:** Use a test message that contains no sensitive information. Other traffic, such as sign-in, follows the active policy and may reach external services.

## Capture an agent's available tools

1. From the agent's workspace, stop the agent if it is running. Replace `NAME` with the agent name.

   ```powershell
   sail stop --agent NAME
   ```

2. Start the agent with the `--capture-tools` option.

   ```powershell
   sail start --agent NAME --capture-tools
   ```

3. Send the test message from the harness. The firewall answers with a capture notice in the harness, which confirms that it recognized the model request.
4. Stop the agent.

   ```powershell
   sail stop --agent NAME
   ```

5. Use `--tools` to list the captured tools and `--tools-policy` to print example firewall rules for them.

   ```powershell
   sail status --agent NAME --tools
   sail status --agent NAME --tools-policy
   ```

   Review the output, then enable the tools and argument rules that you want the firewall to apply. See [Configure access to a tool](#configure-access-to-a-tool).

## Points to note

- `--capture-tools` applies to a single start. The next ordinary start uses normal firewall operation. You can use `--init` alongside `--capture-tools` to capture tools when you first create an agent. Launch the micro-VM when setup asks. To apply a firewall policy change first, stop the existing micro-VM and run `sail start --agent NAME --update agent-firewall --capture-tools`.
- The firewall answers recognized model requests locally, in the API's own format, before running the guardrails. This also applies in audit-only mode. These requests use no provider tokens. If the audit log includes reason codes, locally answered captures show `model_request_captured`.
- The capture stores up to 512 tool names. It saves the JSON Pointer, JSON type, and required status for each argument, including one level inside object arguments. Tool descriptions and argument values stay out of the capture. It also records the harness template ID and its pinned install package, when available.
- A new capture replaces the previous one for that micro-VM. Capture again after the harness version changes or you add tools, plug-ins or MCP servers. Save the output before running a new capture if you need both.
- `--tools` and `--tools-policy` read saved results while the micro-VM is stopped. The generated tool names and text-argument rules are commented out. Copy the definitions you need into your policy and uncomment the entries you want to apply.

## Configure access to a tool

A tool mentioned in a prompt may never produce a tool call, and a harness can request a tool without the prompt naming it. Tool guardrails act on the calls that the firewall can inspect: tool calls in model replies on a `purpose: model` route, and requests to a `purpose: mcp` server. The included firewall templates have no such routes, so [add a model route](620-network.md#allow-access-to-a-model-api) first. Tool guardrails block calls only when all three `audit-only` switches are off. They check the call itself, not what happens when the tool runs in the micro-VM, such as the programs that a shell command starts or the messages exchanged with a local stdio MCP server. Tools that the model provider runs, such as hosted web search, are outside tool rules. See [How the firewall checks an agent's work](610-policy.md#how-the-firewall-checks-an-agents-work).

1. [Capture the agent's available tools](#capture-an-agents-available-tools) to find the name and arguments of the tool you want to configure.
2. Under `agent-firewall.guardrails`, add a `tool-allowlist` guardrail. This example uses a captured tool named `search_docs`. Replace it with the name in your capture and keep any existing guardrails you need. With `default-action: block`, the guardrail allows only the inspected tools listed in `allowed-tools`.

   ```yaml
   - id: tools
     type: tool-allowlist
     enabled: true
     action: block
     on-unavailable: block
     settings:
       default-action: block
       allowed-tools:
         - id: search_docs
   ```

3. To limit what an allowed tool can do, add a `tool-argument-policy` guardrail. This example requires a non-blank `query` of at most 200 characters. Replace the tool name and the JSON Pointer `/query` with the values in your capture.

   ```yaml
   - id: tool-arguments
     type: tool-argument-policy
     enabled: true
     action: block
     on-unavailable: block
     settings:
       default-action: block
       rules:
         - tool-id: search_docs
           constraints:
             - pointer: /query
               required: true
               maximum-length: 200
               allowed-patterns: ['\S']
   ```

   Patterns search the value for a match. In this example `\S` looks for a non-whitespace character. To require a pattern across the whole value, anchor the expression. See [tool argument policies](../reference/820-agent-firewall-yaml.md#tool-argument-policies) for patterns, length limits and path prefixes.

   The tool allowlist checks only a tool's name. A shell tool receives its command as an argument, so if you allow calls to the shell tool, use `tool-argument-policy` to constrain the command argument. These rules check only the text of the command. A denied pattern does not stop the same action written another way, and a shell command can read or change files outside the path prefixes that you set for file tools. Prefer anchored `allowed-patterns` that match only the commands the task needs, and leave the shell tool out of `allowed-tools` if the task does not need it.
4. To make the guardrails active, add their IDs to `agent-firewall.pipelines.tool-outbound`. Keep any existing IDs you need.

   ```yaml
   pipelines:
     tool-outbound: [tools, tool-arguments]
   ```

   See [which requests each pipeline checks](610-policy.md#how-the-firewall-checks-an-agents-work).
5. [Verify, apply and check the modified policy](README.md#verify-apply-and-check-a-policy). Use a benign test request and check the firewall's decisions in the [dashboard](../operations/dashboards/410-dashboards.md).

## Block all inspected tool calls

1. Set `internet`, `internal` and `host-local` to `false` under [`audit-only`](../reference/820-agent-firewall-yaml.md#audit-only-mode) to enforce content blocks.
2. Configure an enabled `tool-allowlist` guardrail with `action: block` and `on-unavailable: block`. Under `settings`, set `default-action: block` and `allowed-tools: []`.
3. Add the guardrail ID to `pipelines.tool-outbound`, keeping the existing IDs. The firewall applies the check to calls it recognizes on your inspected routes.
4. [Verify and apply the policy](README.md#verify-apply-and-check-a-policy). Request a harmless tool call and check that the dashboard shows a block.
