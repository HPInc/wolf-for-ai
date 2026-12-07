# Viewing status of agents, firewalls, and logs

[Agent and workspace guides](../README.md#work-with-agents-and-workspaces)

Use the read-only `sail status` command to view the state of a micro-VM, its firewall, the local dashboard, or the log store.

## View the status of all agents

From the workspace folder, enter the following command.

```powershell
sail status
```

The output shows the running state of each registered agent in the workspace, a firewall summary for each agent, and the per-user log-store status. Outside a workspace, the command still shows the log-store status.

## View the running state of all agents

For the micro-VM table alone, enter the following command.

```powershell
sail status --list
```

The table shows the state, whether the virtual disk is present, the debug and file-transfer port, and the display name. A micro-VM can be `running`, `stopped`, `installing`, or `failed`.

To find a micro-VM outside the current workspace, add `--all-machine` to list all micro-VMs registered to your Windows account and see which workspace owns each one.

```powershell
sail status --list --all-machine
```

## View the status of an agent

Enter the following command. Replace `example-agent` with the registered agent name. The agent can belong to another workspace.

```powershell
sail status --agent example-agent
```

The report includes the owning workspace, running state, virtual disk (VHD) file path, window title, connection port, default guest file-transfer path, timestamps, and firewall state. It also shows the guest user name and password, which you need for administrator commands such as `sudo` in the micro-VM. Review the output before sharing it, or share the firewall readiness report below, which omits them.

The report describes the micro-VM as it is currently set up, not the workspace definition. After editing the definition, [verify the changes](../agents/510-validate.md) and [apply them](../agents/520-update.md) before checking the report.

## View the status of all agent firewalls

From the workspace folder, enter the following command for a firewall summary across the current workspace.

```powershell
sail status --agent-firewall
```

## Check firewall readiness

Enter the following command to run readiness checks for one agent. Replace `example-agent` with the registered agent name.

```powershell
sail status --agent example-agent --agent-firewall
```

The report includes the deployed policy, enforcement mode, supervisor state, ports, and audit counts. It also checks infrastructure such as the trusted certificates, firewall health, access to the audit database, and the status of configured guardrails and model adapters.

The diagnostic report omits guest credentials. A failed readiness check returns exit code `10`. A ready firewall can still be in audit-only mode. Check the reported enforcement mode and see [how to inspect decisions](dashboards/410-dashboards.md#open-the-sqlite-dashboard).

## View the log-store status

Enter `sail status --logs` to see the log service state, local endpoint, database path and size, and record counts.

You can combine options. For example, `sail status --list --logs` shows the workspace's micro-VM table and the per-user log-store status.

To follow a firewall debug log, see [Follow firewall debug output](430-logs.md#follow-firewall-debug-output).

## View the dashboard status

From the workspace folder, enter `sail status --dashboard` to see the local viewer's state, URL, snapshot path, and last refresh time. See [Viewing dashboards](dashboards/410-dashboards.md) to open or refresh the dashboard.

## Inspect captured tools

First [capture the agent's tools](../agent-firewall/630-tools.md#capture-an-agents-available-tools). For a named agent, use `--tools` to list the captured tool names and argument fields, or `--tools-policy` to print example firewall rules. The capture guide shows both commands.

For all options, see the [command reference](../reference/800-cli.md#sail-status).
