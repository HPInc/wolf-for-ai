# HP Wolf for AI Community Edition

<p align="center">
  <img src="./.github/assets/hp-wolf-logo-placeholder.png" alt="HP Wolf for AI logo" width="240">
</p>

HP Wolf for AI Community Edition runs AI agents in hardware-isolated Linux micro-VMs on Windows. A single mistake or malicious instruction can cause an AI agent to rapidly delete files, expose sensitive information, or compromise connected systems, with damage spreading at machine speed before anyone can intervene. HP Wolf for AI Community Edition makes it easy to configure an agent and limit the blast radius:

- **Harness templates.** Run `sail start` to deploy a harness such as OpenClaw or GitHub Copilot CLI from a built-in template, then connect it to your model.
- **Micro-VM isolation.** Each agent has its own file system. Local edits stay separate from Windows and other agents. You choose which project files to copy in and which results to copy back.
- **Agent firewall.** An enforcing policy on the Windows host limits which network destinations the agent can reach and can restrict supported tool calls on configured routes. Reuse YAML policies across agents with similar access needs.
- **Audit trail.** The agent firewall records policy decisions on the Windows host. Use the SQLite dashboard to see what the firewall allowed, blocked, or would have blocked in audit-only mode.

Limit the impact of a mistake or compromise by giving each agent only the files it needs and using the firewall to control network access, restrict supported tool calls, and log policy decisions.

## Start here

1. Download the MSI from the [Community Edition download page](https://www.hpwolf.com/wolf-for-ai-community-edition) and [install HP Wolf for AI](./community_release/getting-started/100-install.md). Open a new PowerShell window and run `sail --version` to check the installation.
2. [Set up a workspace](./community_release/getting-started/110-workspace.md) for your project. HP Wolf for AI stores agent definitions in the workspace’s `.sail` folder. Make sure you have access to an LLM that works with your chosen harness.
3. [Create and start your first agent](./community_release/getting-started/120-create-an-agent.md). Run `sail start` from the workspace. The preconfigured agents in **Simple setup** use an [audit-only policy](./community_release/agent-firewall/610-policy.md#enforcing-and-audit-only-mode), which logs public internet connections that it would otherwise block and lets internet traffic through. Choose **Advanced setup** to pick the harness and firewall yourself, including [setting an enforcing policy before first launch](./community_release/agent-firewall/README.md#select-a-policy-before-first-launch).
4. [Try your first prompt](./community_release/getting-started/120-create-an-agent.md#try-your-first-prompt). When the micro-VM opens, connect the harness to your LLM and send a test prompt.
5. [Your first task with a file](./community_release/getting-started/130-first-task-with-a-file.md). Copy a sample into the micro-VM and bring the result back to Windows.

Simple setup includes CrewAI, GitHub Copilot CLI, Hermes, OpenClaw, and OpenCode. To see which agents your installation offers, run `sail catalog --agent`. The supplied `audit-only` policy still applies its network rules to connections to your home or office network and to programs on your Windows PC.

## How it works

[Read the concepts guide](./community_release/concepts/210-concepts-and-user-experience.md) to see how workspaces, the catalog, harnesses and firewall templates fit together. [Browse all concept topics](./community_release/README.md#concepts).

### HP Wolf micro-VMs

Each agent runs in its own Linux micro-VM with a dedicated file system and tools. Local commands and file changes stay within that micro-VM, separate from Windows and other micro-VMs. You choose which project files to copy in from Windows and which results to copy back. Stopping and restarting an agent keeps its virtual disk, including its files, installed programs, and preferences. See [Micro-VMs](./community_release/concepts/220-micro-vms.md).

### Agent firewall

The agent firewall runs on the Windows host and applies a policy to each micro-VM’s network traffic. An enforcing policy can limit which hosts, IP addresses, and ports the agent can reach, including LLM service endpoints. On configured model routes, guardrails can inspect supported requests and replies for personal data or signs of prompt injection. You can also [write your own guardrails in Python](./community_release/agent-firewall/640-guardrails.md#use-a-local-python-guardrail) to add checks specific to your workflow. Tool rules can restrict recognized calls by name or argument, including calls to direct HTTP or HTTPS Model Context Protocol (MCP) servers.

The same policy format works across harnesses, so you can match each agent’s access to its task. See [How the agent firewall policy works](./community_release/agent-firewall/610-policy.md) for what it can inspect and [open the SQLite dashboard](./community_release/operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard) to see what it allowed or blocked.

## Choose what to do next

- **Manage an existing agent.** [Start an agent](./community_release/agents/300-start.md), [stop an agent](./community_release/agents/310-stop.md), [check agent status](./community_release/operations/400-status.md), or [transfer files](./community_release/agents/320-transfer-files.md). Browse the [agent and workspace guides](./community_release/README.md#work-with-agents-and-workspaces) for updates, workspace moves, and other tasks.
- **Configure what an agent can access.** [Verify and apply a firewall policy](./community_release/agent-firewall/README.md#verify-apply-and-check-a-policy) to an existing micro-VM. Use the [YAML reference](./community_release/reference/820-agent-firewall-yaml.md) to look up its settings.
- **Diagnose a problem.** Start with [Troubleshooting](./community_release/operations/420-troubleshooting.md) for installation, workspace, and startup checks. Use the [command reference](./community_release/reference/800-cli.md) for syntax and [exit codes](./community_release/reference/800-cli.md#exit-codes) to interpret a result.
- **Contribute** Go to https://developers.hp.com/wolf-for-ai-community-edition to contribute to the community discussion.

The [documentation index](./community_release/README.md) lists all the guides and references.

## Use cases

The [worked use cases](./use-cases/README.md#available-use-cases) show which files, services, and tools an agent needs for a particular task. Each example includes the agent and firewall configuration files. If you want an AI agent that runs directly on Windows, outside a micro-VM, to run `sail` commands for you, see [SAIL CLI Skills](./sail-cli-skills/README.md).

## License

This documentation repository is available under the [MIT License](./LICENSE). The HP Wolf for AI Community Edition software is licensed separately, under the HP Wolf Security Software End User License Agreement that you accept when you install it or first run `sail`.
