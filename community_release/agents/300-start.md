# Starting an agent

[Agent and workspace guides](../README.md#work-with-agents-and-workspaces)

Start an agent from the Windows workspace where you defined it. If you have yet to set up the workspace, see [Creating an agent](../getting-started/120-create-an-agent.md).

## Before you begin

By default, HP Wolf for AI limits you to three running micro-VMs. If you are at the limit, [stop an agent](310-stop.md) before starting another. To find the running micro-VMs, see [Checking agent status](../operations/400-status.md).

## Start an agent

1. At the command line, navigate to the workspace folder.
2. Enter the following command and replace `<agent name>` with the name of the agent.

    ```powershell
    sail start --agent <agent name>
    ```

    If there is one agent definition in the workspace, you can enter `sail start`. With several definitions, HP Wolf for AI lists the agent names and exits. Run the command again with `--agent` and the name you want. If there are no definitions, `sail start` opens setup.

If the definition has no micro-VM yet, SAIL checks the selected configuration, then creates and starts one.
    If HP Wolf for AI has a record of the micro-VM but its disk is missing, HP Wolf for AI creates a new micro-VM only after confirming that the old one has stopped.

HP Wolf for AI stores the virtual disk (VHD) in the current Windows user’s local app data, outside the workspace.

> **NOTE:** Linux micro-VMs default to a US English keyboard layout regardless of your Windows keyboard layout. To use a different layout, see [Linux micro-VM uses a US keyboard layout](../operations/420-troubleshooting.md#linux-micro-vm-uses-a-us-keyboard-layout).

To copy project files automatically after the micro-VM starts, add `--copy-files`. See [Transferring files](320-transfer-files.md) for the defaults and conflict options.

If you moved the project folder, [relink the workspace](360-move-workspace.md) from its new location. To reapply workspace configuration to an existing micro-VM, [update the agent](520-update.md).

## Next step

[Check the agent's status](../operations/400-status.md) after startup. To review network requests handled by the firewall, [open the workspace dashboard](../operations/dashboards/410-dashboards.md). See the [start command reference](../reference/800-cli.md#sail-start) or enter `sail start --help` for all options.
