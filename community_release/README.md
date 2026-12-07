# HP Wolf for AI Community Edition documentation

[Repository README](../README.md)

This page contains links to the user and reference documentation for HP Wolf for AI and its `sail` command-line interface. Start with installation and first-agent setup if you’re new to HP Wolf for AI. If you already have an agent, choose the task you want to do next.

## Get started

1. [Install HP Wolf for AI on Windows](./getting-started/100-install.md).
2. [Set up a workspace](./getting-started/110-workspace.md).
3. [Create your first agent](./getting-started/120-create-an-agent.md) and [try a prompt to check the model connection](./getting-started/120-create-an-agent.md#try-your-first-prompt).
4. [Your first task with a file and bring the result back to Windows](./getting-started/130-first-task-with-a-file.md).

## Concepts

- [Introduction](./concepts/200-introduction.md) explains why HP Wolf for AI isolates agents.
- [Concepts and user experience](./concepts/210-concepts-and-user-experience.md) explains workspaces, the catalog, harnesses and firewall templates, with two user journeys.
- [Micro-VMs](./concepts/220-micro-vms.md) explains isolation, storage and what persists between runs.
- [Using the command line](./concepts/230-command-line-interface.md) shows how to get help and check exit codes.

## Work with agents and workspaces

- [Start an agent](./agents/300-start.md), [stop an agent](./agents/310-stop.md) or [check agent status](./operations/400-status.md).
- [Transfer files between Windows and a micro-VM](./agents/320-transfer-files.md) or [configure clipboard sharing](./agents/330-clipboard.md).
- [Duplicate an agent](./agents/340-duplicate.md), [delete an agent](./agents/350-delete.md) or [move a workspace](./agents/360-move-workspace.md).

## Monitor and troubleshoot

- [Check agent, firewall and log-store status](./operations/400-status.md).
- [Inspect firewall decisions in the SQLite dashboard](./operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard).
- [Troubleshoot setup, workspace and startup problems](./operations/420-troubleshooting.md) or [collect diagnostic logs](./operations/430-logs.md).

## Configure agents

- [Find and share reusable configurations](./agents/500-catalog.md).
- [Validate a configuration](./agents/510-validate.md) and [apply changes to an existing agent](./agents/520-update.md).

### Configure your agent harness

- [CrewAI](./catalog/agent-templates/crewai/configuration-guide.md)
- [GitHub Copilot CLI](./catalog/agent-templates/github-copilot-npm/configuration-guide.md)
- [Hermes](./catalog/agent-templates/hermes/configuration-guide.md)
- [OpenClaw](./catalog/agent-templates/openclaw-npm/configuration-guide.md)
- [OpenCode](./catalog/agent-templates/opencode-npm/configuration-guide.md)

## Configure an agent firewall

- [Select a policy before first launch](./agent-firewall/README.md#select-a-policy-before-first-launch) or [verify and apply a policy to an existing micro-VM](./agent-firewall/README.md#verify-apply-and-check-a-policy).
- [Create a custom firewall configuration](./agent-firewall/600-config-firewalls-custom.md).
- [Learn how firewall policies are assembled and enforced](./agent-firewall/610-policy.md).
- [Configure network access and model routes](./agent-firewall/620-network.md), [capture and restrict tool calls](./agent-firewall/630-tools.md) or [configure guardrails](./agent-firewall/640-guardrails.md).
- [Look up firewall YAML fields and defaults](./reference/820-agent-firewall-yaml.md).

## Examples and CLI skills

- [Browse the worked use cases](../use-cases/README.md#available-use-cases).
- [Browse the policy and extension examples](./examples/README.md).
- [Use SAIL CLI Skills from a Windows agent harness](../sail-cli-skills/README.md).

## Advanced configuration

- [Create a harness template](./advanced/700-create-a-harness-template.md).
- [Develop and install a guardrail or model adapter](./advanced/710-develop-and-install-firewall-extensions.md).

## Reference

- [CLI commands, version and exit codes](./reference/800-cli.md).
- [Agent, harness template and configuration manifest YAML](./reference/810-agent-and-template-yaml.md).
- [Agent firewall YAML](./reference/820-agent-firewall-yaml.md).
- [Glossary](./reference/830-glossary.md) and [known limitations](./reference/840-known-limitations.md).
