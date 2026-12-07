# Duplicating an agent

[Agent and workspace guides](../README.md#work-with-agents-and-workspaces)

Duplicate an agent to create a new agent with a copy of its micro-VM disk and configuration. The copied disk can contain the source agent's sessions, files and provider sign-in data. The copy also uses the same password for the micro-VM's user account. Use this for scenarios where you require a series of throwaway environments.

You do not need to duplicate an agent to reuse its configuration. To get a clean micro-VM without the source agent's files or sign-in data, create a `.sail` folder in the new workspace and copy the agent's YAML file into it. Copy any files and workspace templates that the definition refers to into the same relative locations. Set a unique `agent-name` in the copied definition, then [validate it from the new workspace](510-validate.md#check-selected-items). Run `sail start --agent NAME` from that workspace, replacing `NAME` with the new agent name.

## Duplicate an agent

1. At the command line, navigate to the workspace where you want to keep the copy.
2. Enter the following command. Replace `<source agent name>` with the existing agent's name and `<new agent name>` with an unused name.

    ```powershell
    sail duplicate --agent <source agent name> --name <new agent name>
    ```

    For example:

    ```powershell
    sail duplicate --agent copilot --name copilot-copy
    ```

    HP Wolf for AI validates the source and its assigned firewall policy before stopping the source if it is running. The copy has its own registration and stays stopped.
3. [Start the copy](300-start.md) when you are ready to use it. Start the source separately if you still need it.

## Duplicate an agent into another workspace

Use `--dest <project path>` to place the duplicated agent definition and its relative dependencies in a different project folder.

1. Enter the duplicate command with `--dest`. For example:

    ```powershell
    sail duplicate --agent copilot --name copilot-copy --dest "C:\path\to\project"
    ```

    HP Wolf for AI reuses identical files already in the destination `.sail` folder. A file with different content stops the duplication before HP Wolf for AI replaces destination files.
2. To replace differing files, back up any custom files in the destination `.sail` folder before you run the command with `--overwrite`. For example:

    ```powershell
    sail duplicate --agent copilot --name copilot-copy --dest "C:\path\to\project" --overwrite
    ```

    > **NOTE:** `--overwrite` replaces differing files in the destination `.sail` folder without keeping permanent backups after duplication succeeds.

If duplication fails, check the reported micro-VM and destination state before retrying. HP Wolf for AI normally restores the destination files. If it cannot clean up a partial duplicate or restore files, it reports the remaining state for recovery.

See the [duplicate command reference](../reference/800-cli.md#sail-duplicate) for syntax.
