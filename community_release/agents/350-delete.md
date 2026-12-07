# Deleting an agent

[Agent and workspace guides](../README.md#work-with-agents-and-workspaces)

Delete an agent when you no longer need its micro-VM or its disk. Copy out any files you want to keep while the micro-VM is still running, as described in [Transferring files](320-transfer-files.md).

Deleting an agent removes its micro-VM and disk, but HP Wolf for AI keeps the agent's audit data and its YAML definition in `.sail`. To create a fresh micro-VM later, [start the agent](300-start.md) from the same definition.

## Delete an agent

1. Choose the scope that matches what you want to remove.

    | Scope | Enter |
    | --- | --- |
    | One registered micro-VM | `sail delete --agent <agent name>` |
    | All micro-VMs owned by the current workspace | `sail delete --all` |
    | All micro-VMs registered for your Windows account, across workspaces | `sail delete --all-machine` |

2. Review the displayed targets. When asked for confirmation that you want to delete the agent or agents, enter **y**.

    HP Wolf for AI stops the selected micro-VMs if necessary and removes their disks and registrations.

If HP Wolf for AI cannot stop a micro-VM, it keeps its files. If deleting a micro-VM fails, HP Wolf for AI reports the failure and retains its remaining files and recovery information. Check each reported result before retrying.

For syntax and the option to skip the prompt, see the [delete command reference](../reference/800-cli.md#sail-delete). To keep the disk and files for the next start, [stop the agent](310-stop.md).
