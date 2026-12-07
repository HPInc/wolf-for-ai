# Configuring an agent firewall

[Firewall guides](../README.md#configure-an-agent-firewall)

Each agent's micro-VM has its own agent firewall, which runs on the Windows host and controls the agent's external communications. The firewall enforces a user-configured policy that controls outbound network traffic and audits external communications. It applies guardrails to the model API traffic and tool use that [the firewall inspects](610-policy.md#how-the-firewall-checks-an-agents-work), including local tool calls in model replies and Model Context Protocol (MCP) traffic. Policies should follow the principle of least privilege, allowing agents to perform their intended tasks while restricting unnecessary access and capabilities. The aim is to limit the blast radius if an agent is compromised, makes a mistake or behaves unexpectedly.

Plugins can extend the firewall with additional guardrails and policy checks.

By default, agents created through Simple setup use an **audit-only policy**, which permits public internet connections while recording activity and identifying connections that would otherwise be blocked. Use these guides to understand what a policy controls, configure it for an agent and verify that the firewall enforces it.

Run the commands from the agent's workspace on the Windows host. If the agent already has a micro-VM, follow [Verify, apply and check a policy](#verify-apply-and-check-a-policy). If you are setting up a new agent, or saved its definition without creating a micro-VM, follow [Select a policy before first launch](#select-a-policy-before-first-launch).

## Verify, apply and check a policy

1. Edit the agent's [selected policy](#create-and-select-a-workspace-policy). In the workspace, the agent's definition is usually `.sail/NAME.yaml`. Replace `NAME` in the commands below with the agent name.
2. Verify the definition and its effective policy.

   ```powershell
   sail verify --agent NAME
   ```

   Add `--agent-firewall` if you also want to check all firewall templates in the workspace.
3. Apply the change to the existing micro-VM.

   ```powershell
   sail start --agent NAME --update agent-firewall
   ```

   HP Wolf for AI asks before stopping a running micro-VM. It applies the firewall policy, certificates and guardrails, then starts the micro-VM with the same installed harness. Restarting the agent without `--update agent-firewall` keeps the previously applied policy, so run this command after every policy change.
4. Check the running firewall.

   ```powershell
   sail status --agent NAME --agent-firewall
   ```

   Check the readiness result, enforcement setting and policy hash. `NOT ENFORCING` means an audit-only setting is active. See [agent status](../operations/400-status.md) for the fields in the report and [open the SQLite dashboard](../operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard) to inspect policy decisions.

## Select a policy before first launch

1. If you already have an agent definition, open it in `.sail`. If you need a new definition, run this command to save it without starting a micro-VM.

   ```powershell
   sail start --init advanced --no-launch
   ```

   Choose a harness and a firewall template when prompted. To list the templates available on this machine, run `sail catalog --agent-firewall`.
2. Keep the selected policy or [create a workspace policy](#create-and-select-a-workspace-policy). Replace `NAME` with the agent name and verify the definition.

   ```powershell
   sail verify --agent NAME
   ```

   Correct any verification errors before continuing.
3. Create and start the micro-VM.

   ```powershell
   sail start --agent NAME
   ```

4. Check the running firewall's readiness and enforcement.

   ```powershell
   sail status --agent NAME --agent-firewall
   ```

## Create and select a workspace policy

For a worked example, follow [Creating a custom firewall configuration](600-config-firewalls-custom.md).

Use a workspace policy when you need settings for this project. In the agent definition, `agent-firewall.templates` points to a policy with `local/` for a workspace template or `template/` for a catalog template. Review [how settings are inherited](610-policy.md#how-hp-wolf-for-ai-builds-the-policy) before changing the template list or shared defaults.

1. Pick a starting policy. Run `sail catalog --path`, then find the template folder under the user catalog's `agent-firewalls` directory. If a built-in template is missing from that directory, `sail catalog --init` copies missing built-in items. You can also start from the [annotated example](../examples/openclaw-model-api/openclaw-model-api.yaml).
2. Copy the template into your workspace. For an ID such as `project-policy`, save the file as `.sail/agent-firewalls/project-policy/project-policy.yaml`. Use the same ID in `agent-firewall.id`, the folder name and the YAML filename.
3. Update `agent-firewall.templates` in the agent definition. The example below selects one local template. Keep any other templates the agent needs, in their existing order, and keep the definition's other settings.

   ```yaml
   agent-firewall:
     templates: [local/project-policy]
   ```

4. Edit the policy using one of the guides below. If the agent does not have a micro-VM yet, return to [first launch](#select-a-policy-before-first-launch). Otherwise, [apply the change](#verify-apply-and-check-a-policy) to the existing micro-VM.

## Choose what the policy controls

| I want to… | Start here |
| --- | --- |
| Create a policy for an agent that needs specific services | [Creating a custom firewall configuration](600-config-firewalls-custom.md) |
| Understand what the firewall sees, whether it enforces the policy and how settings are inherited | [How the policy works](610-policy.md) |
| Set a firewall default shared by several agents | [Set shared firewall defaults](610-policy.md#set-shared-firewall-defaults) |
| Allow a destination, a model API or a direct MCP server | [Configure network access](620-network.md) |
| Find the harness's tools and restrict which calls and arguments are allowed | [Capture and restrict tools](630-tools.md) |
| Add checks for personally identifiable information (PII), prompt injection or other content | [Configure guardrails](640-guardrails.md) |
| Look up a YAML field, default or supported value | [Agent firewall YAML reference](../reference/820-agent-firewall-yaml.md) |
| See how a policy and agent definition work together | [Use cases](../../use-cases/README.md) |
