# Moving a workspace

[Agent and workspace guides](../README.md#work-with-agents-and-workspaces)

When HP Wolf for AI creates an agent's micro-VM, it records the path of the workspace folder. If you move that folder, commands such as `sail start`, `sail stop`, `sail copy-to-vm`, `sail copy-from-vm`, and `sail duplicate` fail for that agent until you update the recorded path.

You can relink a moved workspace to its micro-VM from the command line without recreating the agent. Relinking updates only the recorded workspace path.

## Before you begin

- [Stop the running agents](310-stop.md) in the workspace. If Windows reports that the folder is still in use, see [Troubleshooting](../operations/420-troubleshooting.md).
- Keep the original drive accessible during relinking. HP Wolf for AI checks that the old workspace is gone before changing the recorded path.
- Only registered micro-VMs need relinking. If the workspace contains a definition whose micro-VM has never been created, [start the agent](300-start.md) normally from the new location.

> **IMPORTANT:** Use `--set-workspace` only after moving a workspace. If you copied the workspace folder, choose a different agent name in the copied workspace.

## Move a workspace

1. Move the workspace folder, including its `.sail` folder, so that the original `.sail` folder is gone from its previous location.
2. At the command line, navigate to the new workspace folder.
3. Enter the following command if the workspace has one agent definition.

    ```powershell
    sail start --set-workspace
    ```

    If the workspace has several agent definitions, specify the registered agent to relink.

    ```powershell
    sail start --set-workspace --agent <agent name>
    ```

4. Check the old and new paths in the output. If the micro-VM already points to the current workspace, HP Wolf for AI reports that there is nothing to change.
5. Repeat the command with `--agent` for each other agent that has a micro-VM.

For the syntax and other options, see the [start command reference](../reference/800-cli.md#sail-start).
