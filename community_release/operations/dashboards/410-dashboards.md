# Viewing dashboards

[Monitor and troubleshoot](../../README.md#monitor-and-troubleshoot)

Open the local SQLite dashboard to see a read-only snapshot of firewall decisions for your workspace. You can also connect Grafana to the live log store on your Windows host.

## Open the SQLite dashboard

1. Run a task in the micro-VM that makes a network request. For example, send a non-sensitive test prompt to the agent's configured model. This gives you a firewall decision to inspect.
1. In PowerShell on Windows, navigate to the workspace folder and enter the following command.

    ```powershell
    sail start --dashboard
    ```

1. In your browser, open the table for your agent and select **Content**. For an agent called `example-agent`, the table is `agent_example_agent`. Use `timestamp` and `flow_target` to find the request. The `outcome` column shows the firewall's decision.

    ![SQLite Web Content tab showing sample allow and block decisions for example-agent](./images/sqlite-dashboard.png)

1. To see blocked events, open the agent's `_blocked` view and select **Content**. The `reason_code` column shows the reason when the policy records it.

If your browser does not open automatically, copy the **Log viewer** address shown in the command output into your browser. Use `sail status --dashboard` from the workspace to see the address later. Run `sail start --dashboard` again to include decisions recorded since you opened the dashboard.

The viewer listens on `127.0.0.1`. HP Wolf for AI stores the workspace snapshot and viewer state under `%LOCALAPPDATA%\SAIL\state\dashboards\`.

### Choose a viewer port

By default, the viewer reuses its existing port or lets Windows choose a free port. To choose a specific port from `1` to `65535`, pass `--dashboard-port`.

```powershell
sail start --dashboard --dashboard-port 8080
```

The dashboard port is separate from the [log service port](../430-logs.md#configure-the-log-service).

## View firewall activity in Grafana

This optional, experimental example shows how to view live firewall decisions in Grafana. It isn't tested as part of HP Wolf for AI releases. Install [Grafana OSS for Windows](https://grafana.com/docs/grafana/latest/setup-grafana/installation/windows/) on the Windows device that runs HP Wolf for AI. Run Grafana under the same Windows account as HP Wolf for AI, and generate a firewall decision before continuing.

1. In the Grafana installation folder (c:\Program Files\GrafanaLabs\grafana\), set `http_addr = 127.0.0.1` in the `[server]` section of `conf/custom.ini`. If needed, copy `conf/sample.ini` to `conf/custom.ini` first.
1. In PowerShell, [start Grafana](https://grafana.com/docs/grafana/latest/setup-grafana/start-restart-grafana/#windows) from its installation folder (c:\Program Files\GrafanaLabs\grafana\).

    ```powershell
    .\bin\grafana.exe server
    ```

1. Open [http://127.0.0.1:3000](http://127.0.0.1:3000) and sign in as a Grafana administrator (by default username:admin password:admin). In **Administration > Plugins and data > Plugins**, install the [SQLite plugin by frser](https://grafana.com/grafana/plugins/frser-sqlite-datasource/) and restart Grafana.
1. Under **Connections > Data sources**, add a SQLite data source and name it **Wolf for AI agent activity**. Use the following settings, then select **Save & test**.

    | Setting | Value |
    | --- | --- |
    | UID (edit the data source title) | `wolf-for-ai-sqlite` |
    | Path | Absolute database path shown by `sail status --logs`, with forward slashes |
    | Path Prefix | `file:` |
    | Path Options | `mode=ro&_pragma=query_only(1)&_pragma=busy_timeout(1000)` |
    | Attach limit | `0` |

    Keep the SQLite database and its companion `-wal` and `-shm` files in the same folder.

1. Save [wolf-for-ai-agent-activity.json](./wolf-for-ai-agent-activity.json). In **Dashboards > New > Import**, upload the file. Grafana uses the configured data source automatically by its UID (`wolf-for-ai-sqlite`).
1. Select an **Agent** and **micro-VM instance**. The selectors list the agents and instances with activity in the selected time range. Open **Recent public decisions** to review outcomes, or use **Destination filter** to find a hostname.

    ![Grafana dashboard from the skills demo showing 8 allowed and 17 blocked firewall decisions](./images/grafana-dashboard.png)

The SQLite data source can read the full log store. Limit Grafana access to trusted local users.
