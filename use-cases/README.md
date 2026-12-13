# HP Wolf for AI use cases

[Examples and CLI skills](../community_release/README.md#examples-and-cli-skills)

Choose an example to see how to set up an agent, configure its firewall, and check what happened. The examples are starting points, not turnkey production policies.

## Available use cases

| Use case | What it shows | Configuration files |
| --- | --- | --- |
| [Agent capability validation](./agent-capability-validation/README.md) | Review a capability’s behavior in a test micro-VM. | [`agent-firewall.yaml`](./agent-capability-validation/agent-firewall.yaml), [`capability-validation.yaml`](./agent-capability-validation/capability-validation.yaml) |
| [Contained sub-agents](./contained-sub-agents/README.md) | Run a focused task in its own worker micro-VM. | [`agent-firewall.yaml`](./contained-sub-agents/agent-firewall.yaml), [`sub-agent-worker.yaml`](./contained-sub-agents/sub-agent-worker.yaml) |
| [Separating client information](./client-information-separation/README.md) | Keep client files and email access separate. | [`agent-firewall.yaml`](./client-information-separation/agent-firewall.yaml), [`client-acme.yaml`](./client-information-separation/client-acme.yaml) |
| [Security researcher evaluation](./security-researcher-evaluation/README.md) | Compare two harnesses under the same firewall policy. | [`agent-firewall.yaml`](./security-researcher-evaluation/agent-firewall.yaml), [`research-opencode.yaml`](./security-researcher-evaluation/research-opencode.yaml), [`research-hermes.yaml`](./security-researcher-evaluation/research-hermes.yaml) |
| [Automatic (full-permissions) mode](./automatic-full-permissions-mode/README.md) | Review the containment and results of an automatic run. | [`agent-firewall.yaml`](./automatic-full-permissions-mode/agent-firewall.yaml), [`auto-mode-agent.yaml`](./automatic-full-permissions-mode/auto-mode-agent.yaml) |
| [Agents for beginners and educators](./agents-for-beginners-and-educators/README.md) | Send a first prompt and read the firewall decision. | [`agent-firewall.yaml`](./agents-for-beginners-and-educators/agent-firewall.yaml), [`beginner-agent.yaml`](./agents-for-beginners-and-educators/beginner-agent.yaml) |
| [Testing guardrails](./testing-guardrails/README.md) | Compare guardrail decisions on synthetic inputs. | [`agent-firewall.yaml`](./testing-guardrails/agent-firewall.yaml), [`guardrail-lab.yaml`](./testing-guardrails/guardrail-lab.yaml), [`guardrails/keyword-check/`](./testing-guardrails/guardrails/keyword-check/) |
| [Processing untrusted external files](./untrusted-external-files/README.md) | Extract information from sample documents in a separate micro-VM. | [`agent-firewall.yaml`](./untrusted-external-files/agent-firewall.yaml), [`external-file-review.yaml`](./untrusted-external-files/external-file-review.yaml) |
| [Local guardrails for personal data, prompt attacks and shell commands](./patronus-local-guardrails/README.md) | Mask personal data and block prompt attacks, harmful content and dangerous shell commands with local ML guardrails. | [`agent-firewall.yaml`](./patronus-local-guardrails/agent-firewall.yaml), [`patronus-agent.yaml`](./patronus-local-guardrails/patronus-agent.yaml) |

## How to use these examples

1. [Install HP Wolf for AI](../community_release/getting-started/100-install.md) on Windows and
   [set up a workspace](../community_release/getting-started/110-workspace.md).
2. Open an example and follow **Set up the example** for the file locations and provider
   requirements. The beginner exercise also offers Simple setup.
3. Replace the example's placeholder hosts, such as `api.openai.com` and `mcp.internal.example`,
   and its tool names with the ones your provider, harness, and MCP servers use. If the harness
   calls an API path that the policy doesn't list, the firewall blocks the request with
   `model_route_not_allowed`, and the block message suggests the route to add. Before using real
   data, review the example's provider, network destinations, allowed tools, and logging. For
   policy settings, see [Configure an agent firewall](../community_release/agent-firewall/README.md)
   and the [firewall YAML reference](../community_release/reference/820-agent-firewall-yaml.md).

### Verify and start the agent

1. In PowerShell, change to the workspace and run the following command. Correct any reported
   errors before starting the agent.

   ```powershell
   sail verify --all --verbose
   ```

2. [Start the agent](../community_release/agents/300-start.md) and
   [check firewall readiness](../community_release/operations/400-status.md#check-firewall-readiness).
   Sign in to your model provider inside the micro-VM.
3. Follow the example's steps and use the [SQLite dashboard](../community_release/operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard)
   to review firewall decisions. [Stop the agent](../community_release/agents/310-stop.md) when you finish.

## Contributing a new use case

1. Create a folder under `use-cases/` and use the [use-case template](./_template/README.md)
   for its README.
2. Add the agent definition, the firewall policy, and any companion files. Link to them from
   the README and tell readers where to save them in the workspace.
3. Add the example to the table above and open a pull request.
