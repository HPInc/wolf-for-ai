# Troubleshooting

[Monitor and troubleshoot](../README.md#monitor-and-troubleshoot)

Choose the check for [installation](#check-the-installation), [workspace configuration](#check-the-workspace-and-agent-configuration), [micro-VM or firewall startup](#check-a-micro-vm-or-firewall-startup-failure), or [model connection](#check-why-the-agent-does-not-reply). If you need to share the problem, [collect the error details and logs](#collect-information-about-an-error).

## Check the installation

1. Open a new PowerShell or Command Prompt window and enter the following command.

    ```powershell
    sail --version
    ```

1. If the command line cannot find `sail`, check **Settings > Apps > Installed apps** for **HP Wolf for AI Community Edition**. If the installer requested a restart, restart Windows.
1. If you see a different version than expected, enter `Get-Command sail -All` in PowerShell to see which executable Windows finds first.

For the full steps, see [Install HP Wolf for AI](../getting-started/100-install.md#install-hp-wolf-for-ai) or [Verify the installation](../getting-started/100-install.md#verify-the-installation).

If `sail` works but the welcome session did not initialize the user catalog, run `sail catalog --init` as the Windows user who will run HP Wolf for AI. See [Initialize the user catalog](../getting-started/100-install.md#initialize-the-user-catalog) for the expected output. If this command fails, save its error and use the diagnostic steps below.

## Check the workspace and agent configuration

If `sail start` shows an existing agent instead of offering setup, enter `Get-Location` to check your current folder. HP Wolf for AI looks for `.sail` in that folder and its parent folders. To start a separate workspace in the current project folder or add another agent to an existing workspace, run `sail start --init`.

1. At the command line, navigate to the workspace folder that contains `.sail`.
1. If an error names an agent definition or template, enter the following command. Replace `example-agent` with your agent's name.

    ```powershell
    sail verify --agent example-agent --verbose
    ```

1. Correct the file or field reported by HP Wolf for AI, then run the command again. For other configuration checks, see [Validating a workspace](../agents/510-validate.md).

## Check a micro-VM or firewall startup failure

Use the checks that apply to the failure.

1. If you entered **n** at **Create it now?** or used `--no-launch`, setup saved the agent definition. From the workspace, run `sail start --agent NAME` and replace `NAME` with the prepared agent's name.
1. Enter `sail status --list --all-machine` to list all micro-VMs registered to your Windows account. If you have reached the limit for running micro-VMs (three by default), [stop one you no longer need](../agents/310-stop.md) before trying again.
1. For a firewall startup error, enter `sail status --agent example-agent --agent-firewall` with your agent's name to see which readiness check failed. If the firewall is ready and blocking a request, [inspect the firewall decision](dashboards/410-dashboards.md#open-the-sqlite-dashboard).
1. In PowerShell, check `$LASTEXITCODE` immediately after a failed command. See [Exit codes](../reference/800-cli.md#exit-codes) for the meaning of each code.

For more detail on the available status reports, see [Viewing status of agents, firewalls, and logs](400-status.md).

### Show setup windows while debugging

Set `SAIL_DEBUG` to show the windows that HP Wolf for AI usually hides during setup and maintenance boots. In this mode, HP Wolf for AI waits for guest installation status without a timeout.

1. Open a new PowerShell window, then go to the affected workspace.
1. Enter `$env:SAIL_DEBUG = '1'`.
1. Run the setup or startup command again with the micro-VM window visible. Leave `--headless` off.
1. Close the PowerShell window when you finish debugging.

## Check why the agent does not reply

If the harness reports a sign-in or model configuration error, check its provider settings. See the [included harness configuration guides](../README.md#configure-your-agent-harness) for setup help.

If a request still fails after setup, [check firewall readiness](400-status.md#check-firewall-readiness) and [look for the request in the dashboard](dashboards/410-dashboards.md#open-the-sqlite-dashboard). If the policy blocked the model endpoint, see [Allow access to a model API](../agent-firewall/620-network.md#allow-access-to-a-model-api).

## Collect information about an error

Record the HP Wolf for AI version from `sail --version`, the command that failed, the error message, and the exit code. If the message lacks detail, see [Get more detail for a failing command](430-logs.md#get-more-detail-for-a-failing-command). [Collect the logs](430-logs.md#collect-log-files) in the affected workspace and review the ZIP file before sharing it.

## Linux micro-VM uses a US keyboard layout

Each Linux micro-VM starts with the US English (`us`) keyboard layout, regardless of the keyboard layout in Windows. You can configure a different layout inside the micro-VM.

### Change the keyboard layout persistently

1. In the micro-VM window's top bar, select **Applications > Settings > Keyboard** or enter `xfce4-keyboard-settings` in its terminal.
1. Open the **Layout** tab.
1. Turn off **Use system defaults**.
1. Under **Keyboard layout**, select **Add**, choose your layout (for example, **English (UK)**), and select **OK**.
1. Move your preferred layout to the top of the list with the up arrow, or select **English (US)** and select **Remove**.
1. Select **Close**.

The change takes effect immediately, requires no `sudo`, and persists when you stop and start the same micro-VM. Set the layout separately in each micro-VM that needs it.

### Change the keyboard layout for the current session only

In a terminal inside the micro-VM, enter `setxkbmap gb`. Replace `gb` with the layout code you want, such as `de` for German. The change takes effect immediately. The micro-VM restores its configured default the next time it starts.

## Windows reports a workspace folder is in use when moving it after `sail stop`

1. Wait a few seconds for the shared log service to exit after the last micro-VM stops.
1. If the service is still running and no micro-VMs are running, [stop the log service](430-logs.md#stop-the-log-service).
1. [Move the workspace and relink its registered micro-VMs](../agents/360-move-workspace.md).

## New agents install an older harness version after an upgrade

An upgrade keeps existing files in your user catalog, and user-catalog templates take precedence over newly bundled built-in templates. To pick up an updated harness template (for example, github-copilot-npm), refresh it from the built-in catalog:

1. At the command line, run the following command and open the user catalog folder it prints:

    ```text
    sail catalog --path
    ```

1. Move the outdated template folder (for example, agent-templates\github-copilot-npm) to a backup location outside the user catalog.
1. Run the following command to copy in the newer bundled template. This command fills missing catalog entries and leaves existing entries in place:

    ```text
    sail catalog --init
    ```

1. Create a fresh micro-VM to pick up the updated template (see [Creating an agent](../getting-started/120-create-an-agent.md)). Existing micro-VMs keep their installed harness across updates (see [Updating an agent](../agents/520-update.md)). For more detail on catalog precedence, see [Using the configuration catalog](../agents/500-catalog.md).

## A micro-VM reports `Unknown agent-firewall instance`

`sail start` fails with `Could not start the agent firewall: Unknown agent-firewall instance` and exit code `10`, and `sail stop` or `sail delete` report the same message with exit code `9`. This happens to micro-VMs that were created before `sail collect-logs --clear` deleted the log database. Retrying, restarting Windows and `sail start --update` don't fix it. See [Clearing logs](../reference/840-known-limitations.md#clearing-logs) in the known limitations.

The micro-VM disk is kept. To recover files from it:

1. In PowerShell, go to the workspace folder. To start the micro-VM without its firewall, enter the following command. Replace `example-agent` with the agent's name.

    ```powershell
    sail force-start --agent example-agent
    ```

    The firewall doesn't check or record the micro-VM's network traffic. Don't give the agent tasks while it runs this way.

1. [Copy the files you need to Windows](../agents/320-transfer-files.md#transfer-a-file-from-the-micro-vm-to-the-host).
1. Stop the micro-VM. HP Wolf for AI reports the same message with exit code `9`, but the micro-VM stops.

    ```powershell
    sail stop --agent example-agent
    ```

1. To continue working, [create an agent](../getting-started/120-create-an-agent.md) with a different name. In this release, `sail delete` can't remove the affected micro-VM, so its name stays in use.

## A file downloaded in a micro-VM is incomplete

A download inside a micro-VM can lose roughly its last 100–160 KB if the server closes the connection when it finishes sending the file. The download tool may not report an error, so the first sign can be a size or checksum mismatch, or an archive that won't open. See [Downloading files in a micro-VM](../reference/840-known-limitations.md#downloading-files-in-a-micro-vm) in the known limitations.

1. In a terminal inside the micro-VM, compare the file's size and checksum with the values the publisher gives. Replace `file.zip` with your file.

    ```bash
    ls -l file.zip
    sha256sum file.zip
    ```

1. If the file is a package from a registry such as npm, Debian or PyPI, install it with its package manager (`npm`, `apt` or `uv`) instead. These keep the connection open, and their downloads completed in testing.
1. For any other file, download it on Windows and [copy it into the micro-VM](../agents/320-transfer-files.md#transfer-files-from-the-host-to-the-micro-vm).
