# Stopping an agent

[Agent and workspace guides](../README.md#work-with-agents-and-workspaces)

You can stop a running agent and its micro-VM. After it stops, HP Wolf for AI keeps its disk and files. The agent uses the same disk when it starts again.

## Stop an agent

1. At the command line, navigate to the workspace folder.
2. Enter the following command and replace `<agent name>` with the name of the agent.

    ```powershell
    sail stop --agent <agent name>
    ```

    When there is only one agent definition in the workspace, you can enter `sail stop`.

3. Check the command output or [agent status](../operations/400-status.md) to confirm the micro-VM has stopped.

When you're ready to continue, [start the agent](300-start.md).

Altnernatively, closing the micro-VM window also stops the agent.

If you are finished with the micro-VM and want to remove its disk, see [Deleting an agent](350-delete.md). For stop options, see the [command reference](../reference/800-cli.md#sail-stop).
