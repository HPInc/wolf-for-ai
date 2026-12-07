# Collecting log files

[Monitor and troubleshoot](../README.md#monitor-and-troubleshoot)

Create a ZIP file of HP Wolf for AI logs and workspace configuration to investigate an error or share information about an agent's operation. Each run creates a new bundle and keeps the source logs, unless you [clear them](#clear-old-logs). Use the [dashboard](dashboards/410-dashboards.md) to review firewall decisions, including would-be blocks that the firewall logged in audit-only mode.

## Collect log files

1. Open PowerShell and navigate to the affected workspace folder so the bundle includes its `.sail` configuration.
1. To collect the workspace configuration and logs in a ZIP file, enter the following command.

    ```powershell
    sail collect-logs
    ```

    By default, HP Wolf for AI saves the bundle in the current directory. Use `--path` to specify another Windows folder.

    ```powershell
    sail collect-logs --path "C:\sail-diagnostics"
    ```

1. Open the ZIP file at the path displayed by HP Wolf for AI, and review the workspace configuration and audit data before sharing it.

    If a HP Wolf for AI log database exists, the ZIP includes a snapshot of the full database for your Windows account, which can include records from other workspaces. The supplied defaults enable forensic logging, so these records can contain prompts, tool data, or credentials. Turning forensic logging off leaves earlier records in the database. Share only the files or excerpts needed for the investigation. See [Forensic records](../reference/820-agent-firewall-yaml.md#forensic-records).

Each bundle is named `sail_logs_YYYYMMDDTHHMMSSZ.zip` in UTC. If that name exists, HP Wolf for AI adds a numeric suffix. To collect host logs for a problem before workspace setup, run the same command from a Windows folder where you can save the bundle.

## Clear old logs

> [!IMPORTANT]
> In this release, clearing the logs also deletes the firewall records of your existing micro-VMs. Afterwards they can't start, stop or be deleted normally. As such, don't use `--clear` while you have micro-VMs you want to keep, whether they're running or stopped. See [Clearing logs](../reference/840-known-limitations.md#clearing-logs) in the known limitations.

To start with fresh logs, for example before you reproduce a problem, add `--clear`. HP Wolf for AI first saves the existing logs in a new bundle, then deletes them.

1. [Stop every running micro-VM](../agents/310-stop.md). The log service stops itself a few seconds after the last micro-VM stops. To stop it immediately, [stop the log service](#stop-the-log-service).
1. Enter the following command.

    ```powershell
    sail collect-logs --clear
    ```

`--clear` deletes the SAIL logs, micro-VM session logs and log database for your Windows account, including records from other workspaces. It keeps the new bundle, the `.sail` configuration, the Windows service logs, micro-VM disks and the log service settings. The bundle still contains the deleted records, so protect it, and delete it when you no longer need it.

If a micro-VM is running, HP Wolf for AI returns exit code `2` without creating a bundle or deleting anything. This check doesn't detect a micro-VM that is still being created or updated, or one started with `sail force-start`. If a file can't be deleted, for example because the log service is still running, HP Wolf for AI writes an error to the console and returns exit code `12`.

## Get more detail for a failing command

To show full tracebacks and verbose diagnostic output, put `--debug` before the command. For a read-only example, enter the following command.

```powershell
sail --debug status
```

See [Collect information about an error](420-troubleshooting.md#collect-information-about-an-error) for the other details to capture alongside a log bundle.

## Follow firewall debug output

When you set `AGENT_FIREWALL_DEBUG` in a PowerShell window, HP Wolf for AI saves the firewall's console output each time you start an agent from that window. HP Wolf for AI writes the log to the firewall instance's `protected` folder under `%LOCALAPPDATA%\SAIL\agent-firewall\instances\`. The log can include full request URLs and is readable only by your Windows account. When the firewall starts and the log is larger than 50 MiB, HP Wolf for AI renames it to `mitmproxy-debug.log.1`, replacing any earlier copy. The log has no size limit while the firewall runs.

1. Stop the agent. In PowerShell, go to the workspace folder, then set `AGENT_FIREWALL_DEBUG` and start the agent. Replace `example-agent` with the registered name.

    ```powershell
    $env:AGENT_FIREWALL_DEBUG = "1"
    sail start --agent example-agent
    ```

1. Open a second PowerShell window and enter the following command to follow the log. You can also find the file path under **Debug Log** in the agent's [firewall readiness report](400-status.md#check-firewall-readiness).

    ```powershell
    sail status --agent example-agent --firewall-log
    ```

1. Press **Ctrl+C** to stop following the file. Review the log before sharing it.
1. To turn off debug logging, enter the following command in the window where you set the variable, then restart the agent.

    ```powershell
    Remove-Item Env:AGENT_FIREWALL_DEBUG
    ```

## Configure the log service

The log service starts automatically when you launch a micro-VM and stops itself a few seconds after the last running micro-VM stops. Use `sail status --logs` to see its current state and endpoint.

### Change the log service port

To save a different loopback port without starting a micro-VM, enter the following command. Replace `18799` with a port from `1` to `65535`. The default is `18798`.

```powershell
sail start --logs-port 18799
```

A running service moves to the new port. A stopped service remains stopped. If the port change fails, HP Wolf for AI restores the previous endpoint and settings. The dashboard uses a separate port.

### Start the log service

To start the log service without starting a micro-VM, enter the following command.

```powershell
sail start --run-db
```

You can add `--logs-port` to save a port at the same time.

### Stop the log service

When no micro-VMs are running, enter `sail stop --stop-db` to stop the log service. Stopping the service or stopping or deleting a micro-VM retains the audit data.

For a full list of options, see the [command reference](../reference/800-cli.md) or enter `sail start --help`.
