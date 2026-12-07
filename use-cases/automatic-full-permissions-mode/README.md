# Automatic (full-permissions) mode

[Use cases](../README.md#available-use-cases)

Use a disposable project to see how the micro-VM and firewall constrain a file-editing task
when the harness runs in automatic mode.

## Problem

With fewer approval prompts, the agent can act on a mistaken instruction and change files before you can review them.

## Reasons for using HP Wolf for AI

- Keep sample project changes inside a disposable micro-VM.
- Limit network access with a host-side firewall policy.
- Apply tool and argument rules to calls the firewall can inspect.
- Review the output before copying results back to Windows.

## Set up the example

| File | Save as in your workspace |
| --- | --- |
| [`agent-firewall.yaml`](./agent-firewall.yaml) | `.sail/agent-firewalls/auto-mode-scoped/auto-mode-scoped.yaml` |
| [`auto-mode-agent.yaml`](./auto-mode-agent.yaml) | `.sail/auto-mode-agent.yaml` |

The supplied definition uses OpenCode. Review the allowed destinations and tool arguments in
the firewall before starting. The policy allows OpenCode's `bash` tool and denies only a few
command patterns. A shell command can still read or change files outside `/home/bromine/workspace`,
and it can do what a denied pattern blocks in another way, so rely on the micro-VM and the network
rules to contain the run. Remove `bash` from `allowed-tools` if the task does not need it. If you
choose a different harness, check that the
[tool rules](../../community_release/agent-firewall/630-tools.md#configure-access-to-a-tool) match its tool names and arguments.
[Verify and start the agent](../README.md#verify-and-start-the-agent).

## Run the example

1. [Copy a sample project](../../community_release/agents/320-transfer-files.md#transfer-files-from-the-host-to-the-micro-vm) into `/home/bromine/workspace`.
2. In the micro-VM, use the harness's automatic mode for a bounded task, such as updating
   headings in the sample Markdown files.

## Check the result

Review the file changes in the micro-VM and the firewall decisions in the [SQLite dashboard](../../community_release/operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard).
Copy back only the reviewed output. To start the exercise over, follow
[Deleting an agent](../../community_release/agents/350-delete.md) and [Starting an agent](../../community_release/agents/300-start.md).
