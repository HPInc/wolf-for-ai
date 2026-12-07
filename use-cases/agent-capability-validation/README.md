# Agent capability validation

[Use cases](../README.md#available-use-cases)

Review a sample agent capability in a separate micro-VM. Use a dedicated test model account
and a reviewed sample or synthetic fixture.

## Problem

Third-party skills and connectors can make calls that are hard to see from their descriptions.

## Reasons for using HP Wolf for AI

- Test the sample in a disposable micro-VM with its own files.
- Limit the destinations the sample can reach with the agent firewall.
- Review the tools observed on routes the firewall can inspect.
- Keep firewall records on Windows for review after the test.

## Set up the example

| File | Save as in your workspace |
| --- | --- |
| [`agent-firewall.yaml`](./agent-firewall.yaml) | `.sail/agent-firewalls/capability-validation/capability-validation.yaml` |
| [`capability-validation.yaml`](./capability-validation.yaml) | `.sail/capability-validation.yaml` |

Review the allowed destinations and tools in the policy. [Verify and start the agent](../README.md#verify-and-start-the-agent) in a fresh workspace.

## Run the example

1. Copy the sample into the micro-VM's `/home/bromine/capability-validation` folder.
   See [Transferring files](../../community_release/agents/320-transfer-files.md). On Windows,
   keep the sample in a staging folder outside the skill and plugin folders that your agents load.
   To keep it off Windows, uncomment `candidate-repo-host` in the policy and the `pre-install`
   lines in the agent definition before you verify, then clone the repository inside the micro-VM.
2. Give the agent a harmless task that matches the sample's purpose. Use synthetic data
   to exercise the behavior you want to review.

If you need tool schemas, see [Capture an agent's available tools](../../community_release/agent-firewall/630-tools.md#capture-an-agents-available-tools).

## Check the result

Review the recorded tool and firewall decisions in the [SQLite dashboard](../../community_release/operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard). Compare the observed
actions with the task you gave the agent. Treat unexpected destinations, attempts to reach your
network or the Windows host, and an incomplete run as reasons to reject the sample or review it
further. A clean run does not prove that the sample is safe. Don't pass the sample's files or the
agent's output to an agent on Windows. When you finish, [delete the micro-VM](../../community_release/agents/350-delete.md)
so the sample does not stay installed, and adopt only the exact version that you tested.
