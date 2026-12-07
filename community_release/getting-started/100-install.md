# Installing HP Wolf for AI

[Getting-started checklist](../README.md#get-started)

Use the HP Wolf for AI Community Edition Windows Installer package (`.msi`) to install the `sail` command-line interface on Windows.

## Before you begin

- Download the MSI for your release from the [HP Wolf for AI Community Edition page](https://www.hpwolf.com/wolf-for-ai-community-edition) and save it in a local folder.
- Use an x64-based computer running Windows 11.
- Make sure you can run the installer with administrator rights. Use a local administrator account or an endpoint privilege management tool that elevates the installer, or ask an administrator to approve the installation.

## Install HP Wolf for AI

1. Run the MSI file. If User Account Control asks whether to allow the installer to make changes, verify the installer details before you approve it.
1. Follow the HP Wolf for AI Setup wizard. If it displays a license agreement, review it. When the wizard is ready to install, select **Continue**.
1. Wait for the installation to finish, then select **Close**. If installation fails, see [Troubleshooting](#troubleshooting).

When installation finishes, the HP Wolf for AI Community Edition Welcome Session window opens in PowerShell and shows how to create your first agent. If you close it, you can follow the same steps from any new PowerShell window.

## Install from the command line

Open an elevated Command Prompt and replace the example path with the full path to the MSI file you downloaded. Both commands write a verbose log to `%TEMP%\sail-install.log`.

To install with the setup wizard, run the following command.

```cmd
msiexec.exe /i "C:\path\to\HP Wolf for AI.msi" /L*v "%TEMP%\sail-install.log"
```

For an unattended installation with the default settings, run the following command.

```cmd
msiexec.exe /i "C:\path\to\HP Wolf for AI.msi" /qn /norestart /L*v "%TEMP%\sail-install.log"
```

`/qn` hides the setup wizard. `/norestart` prevents an automatic restart, so handle any required restart through your deployment process. After an unattended installation, [initialize the user catalog](#initialize-the-user-catalog) and [accept the license agreement](#review-the-license-agreement) as the Windows user who will run HP Wolf for AI.

## Verify the installation

Open a new PowerShell or Command Prompt window and enter:

```powershell
sail --version
```

HP Wolf for AI displays the installed version. To list commands and find more help, see [Using the command line](../concepts/230-command-line-interface.md#get-command-help).

### Initialize the user catalog

Your user catalog is a folder of agent definitions and templates that all your workspaces can use. The welcome window initializes it for the Windows account that ran the installer, but an unattended installation does not open the welcome window. To make sure the catalog is ready, sign in with the account that will run HP Wolf for AI, open PowerShell, and enter:

```powershell
sail catalog --init
```

On success, HP Wolf for AI prints `User catalog:` with its path and a `Copied:` line for each added item. If all built-in items are already present, it reports that there is nothing to copy. The command preserves existing items, so you can repeat it if you are unsure whether initialization completed.

### Review the license agreement

The first time you run a `sail` command as a Windows user who hasn't accepted the HP Wolf Security Software End User License Agreement, HP Wolf for AI shows the location of the agreement and asks you to accept it. You can check the version and initialize the catalog before accepting. For unattended use, review the agreement first, then run `sail --accept-eula` as the Windows user who will run HP Wolf for AI.

## Next step

Continue to [Setting up a workspace](110-workspace.md).

## Troubleshooting

- **The installer will not start.** Copy the MSI to a local folder and try again. Confirm that the file is complete and came from an approved source.
- **Administrator approval is required.** Sign in with an administrator account or ask an administrator to approve the installation.
- **The installation fails.** Record any error the wizard shows. Check the [known limitations](../reference/840-known-limitations.md) and release notes for installation or compatibility issues. If you enabled Windows Installer logging, review the log. To capture a log when retrying, follow [Install from the command line](#install-from-the-command-line). Review the log before sharing it.
- **`sail` is not recognized after installation.** Open a new PowerShell or Command Prompt window. If the problem continues, restart Windows and run `sail --version` again.
- **`sail catalog --init` fails.** Check `$LASTEXITCODE` immediately in PowerShell and run `sail --debug catalog --init` for more detail. If the problem continues, [collect diagnostic logs](../operations/430-logs.md#collect-log-files).
- **A command fails after installation.** Put `--debug` before the subcommand. For example, run `sail --debug status` for more detail about a status failure. See [Collect diagnostic logs](../operations/430-logs.md#collect-log-files) to create a ZIP, or [Troubleshooting](../operations/420-troubleshooting.md) for other checks.

## Prepare for an upgrade or uninstall

1. While each micro-VM is running, [copy any files you need back to Windows](../agents/320-transfer-files.md#transfer-a-file-from-the-micro-vm-to-the-host).
1. Back up the workspace folders, including their `.sail` directories. If you have customized catalog items, use `sail catalog --path` to find the catalog and back it up too.
1. From each workspace, stop its running agents. Replace `NAME` with the name of the agent to stop:

    ```powershell
    sail stop --agent NAME
    ```

1. Stop the dashboard viewer if you opened one. Closing the browser tab leaves it running, and `sail` has no command to stop it, so sign out of Windows or restart the computer.

To upgrade, open the approved MSI for the new release. Check your backups before confirming any prompt to reset a workspace or micro-VM.

To uninstall, open **Settings > Apps > Installed apps**, select **More options** (**...**) next to **HP Wolf for AI Community Edition**, and then select **Uninstall**.
