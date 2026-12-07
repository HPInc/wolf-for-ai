# Setting up a workspace

[Getting-started checklist](../README.md#get-started)

A workspace is the Windows folder where you run HP Wolf for AI commands for a project. Use the folder that contains the files you want to copy to your micro-VM. When you set up an agent, HP Wolf for AI saves its definition in a `.sail` directory next to those files.

If a project already contains a `.sail` folder that you didn't create, for example in a cloned repository, review it before you run `sail` commands in that folder or its subfolders. Its definitions choose the agent's firewall policy, and Python files that it references, such as guardrails and clipboard filters, run on Windows when the agent starts.

## Before you begin

- [Install HP Wolf for AI](100-install.md).
- Have access to a large language model (LLM) supported by your chosen agent harness. The harness usually prompts you to sign in or configure a provider after the micro-VM opens.

## Create a workspace directory

Open PowerShell. If the welcome window from the installer is still open, you can use it.

- **Use an existing project folder.** Replace `C:\Projects\my-project` with your project path:

    ```powershell
    Set-Location -LiteralPath "C:\Projects\my-project"
    ```

- **Create a new folder.** Start in the directory where you want the workspace. For example, to create a workspace under your Windows user directory, run:

    ```powershell
    Set-Location -LiteralPath $HOME
    New-Item -ItemType Directory -Name "sail_workspace"
    Set-Location -LiteralPath "sail_workspace"
    ```

    To use another parent folder, replace the first line with `Set-Location -LiteralPath "<parent folder>"`, using the relative or absolute path of an existing directory. For example, to create the workspace on your Windows desktop, use:

    ```powershell
    Set-Location -LiteralPath ([Environment]::GetFolderPath('Desktop'))
    ```

    To use another directory name, replace `sail_workspace` in both lines.

If you are new to PowerShell, enter `Get-Location` to check that you are in the intended project folder. HP Wolf for AI looks for a `.sail` folder in the current folder and then in its parent folders. If a parent folder already has one, see [check the workspace](../operations/420-troubleshooting.md#check-the-workspace-and-agent-configuration).

## Next step

Stay in this folder and follow [Creating an agent](120-create-an-agent.md) to choose a template and launch your first micro-VM. When you want to find or reuse templates across workspaces, see [Using the configuration catalog](../agents/500-catalog.md).
