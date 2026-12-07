# SAIL CLI Skills

[Examples and CLI skills](../community_release/README.md#examples-and-cli-skills)

Use these skills with a Master Agent running on a Windows host. The skills show the Master Agent how to use the `sail` command-line interface (CLI) in HP Wolf for AI Community Edition to set up workspaces, manage micro-VMs, configure agent firewalls, transfer files, and investigate errors.

## Use the bundle

1. Copy the eight folders from `skills/` into the skill directory for the agent harness running on Windows. If that harness can load skills from a local folder, you can select the bundle's `skills/` folder.
1. Ask the Master Agent on Windows to use `sail-cli` to prepare a workspace, or give it the name of a skill for a specific task.

The Master Agent uses the permissions available to its agent harness and Windows account.

## Guide the Master Agent

Tell the Master Agent what the agent inside the micro-VM should do, which harness and LLM provider to use, which files to transfer, and which network destinations and tools the agent needs. If you find a match in the [worked use cases](../use-cases/README.md#available-use-cases), use its setup instructions and firewall YAML.

Start with these skills and references:

- Set up a micro-VM using a harness template. [sail-cli-workspace](skills/sail-cli-workspace/SKILL.md)
- Match the agent firewall policy to the task. [sail-cli-firewall](skills/sail-cli-firewall/SKILL.md)
- Check the agent definition and policy with `sail verify` before deployment. [Command map](skills/sail-cli/references/command-map.md)

## Work with the SAIL CLI

Start with `sail-cli` when you need to prepare a workspace, apply a firewall policy, and check that the micro-VM is ready. Choose a specialist skill when you need help with one of those tasks.

| Skill | Use it to… |
|---|---|
| [sail-cli](skills/sail-cli/SKILL.md) | Check which version of Wolf for AI is installed and find the commands for the task. |
| [sail-cli-workspace](skills/sail-cli-workspace/SKILL.md) | Prepare a workspace, manage templates and add-ons, and verify agent definitions. |
| [sail-cli-lifecycle](skills/sail-cli-lifecycle/SKILL.md) | Start, update, stop, duplicate, or delete a micro-VM, or recover a stalled one. |
| [sail-cli-transfer](skills/sail-cli-transfer/SKILL.md) | Copy files between Windows and a micro-VM, and resolve conflicts or partial transfers. |
| [sail-cli-firewall](skills/sail-cli-firewall/SKILL.md) | Configure firewall policies, large language model (LLM) endpoints, guardrails, certificates, and proxies, and capture tool details. |
| [sail-cli-diagnostics](skills/sail-cli-diagnostics/SKILL.md) | Investigate errors using exit codes, logs, the dashboard, and a diagnostics archive. |

## Example skill applications

To review a candidate agent skill, check its source and permissions, or test it inside a disposable micro-VM behind a default-deny agent firewall and review the host-side firewall logs.

Choose the agent harness for each sub-agent independently of the harness running on Windows. Use worker micro-VMs for high-risk tasks or for the entire workflow. To delegate tasks to a worker micro-VM that runs without a window, the Windows Master Agent needs to reach an endpoint provided by the worker's agent harness.

| Skill | Use it to… |
|---|---|
| [sail-cli-skill-vetting](skills/sail-cli-skill-vetting/SKILL.md) | Review a candidate skill's source, permissions, and host-side agent firewall evidence before deciding whether to adopt it. |
| [sail-cli-subagents](skills/sail-cli-subagents/SKILL.md) | Prepare separate worker micro-VMs, assign tasks, schedule runs, and check the results. |

## Reference

- For the 12 public commands and their options, see [Command map](skills/sail-cli/references/command-map.md).
- For the built-in catalog, defaults, environment variables, and file locations, see [Build facts](skills/sail-cli/references/build-facts.md).
- To check the guest operating system, LLM provider sign-in, or clipboard settings, see [Guest environment](skills/sail-cli/references/guest-environment.md).
