# Updating an agent

[Configure agents](../README.md#configure-agents)

After you create an agent, you can change its behavior in its configuration files. To apply the modified configuration, you must update the agent.

An update uses the existing micro-VM disk and installed harness. HP Wolf for AI reapplies files and runs scripts in the areas you select. A manifest entry with `policy: replace` overwrites the corresponding guest configuration file. The files and scripts you reapply can affect the harness's sign-in or session state. Create a new micro-VM to use a different harness installer.

## Update an agent

1. At the command line, navigate to the agent's workspace.
2. Edit the agent's YAML file under `.sail`. Setup normally names it `.sail\<agent name>.yaml`.

   If you are changing a firewall template, use the location that matches its entry in `agent-firewall.templates`.

   - For `template/<id>`, run `sail catalog --path` to find the user catalog, and edit `agent-firewalls\<id>\<id>.yaml` there. This copy takes precedence over the built-in template, so the change applies to every agent that uses `template/<id>`, in all your workspaces. To change one agent only, [create a workspace policy](../agent-firewall/README.md#create-and-select-a-workspace-policy) instead. If your catalog is missing a built-in template, [populate it first](500-catalog.md#find-the-user-catalog-folder).
   - For `local/<id>`, edit `.sail\agent-firewalls\<id>\<id>.yaml` in the workspace.

   See the [firewall workflow](../agent-firewall/README.md#create-and-select-a-workspace-policy) to copy a built-in template or create a workspace policy.
3. [Validate the agent definition](510-validate.md#check-selected-items). For example, run `sail verify --agent <agent name>`. If you plan to update from a terminal that cannot accept input, [stop the micro-VM](310-stop.md) first.
4. Reapply all configuration areas using the following command. Replace `<agent name>` with the agent to update.

    ```powershell
    sail start --update --agent <agent name>
    ```

5. If the agent's micro-VM is running, HP Wolf for AI asks if you want to stop it. Enter **y** to proceed or **n** to cancel the update.
6. After a successful update, HP Wolf for AI starts the micro-VM, even if it was stopped before the update. [Check its status](../operations/400-status.md).

An update requires an existing micro-VM disk. For a definition created with `--no-launch`, [start the agent](300-start.md) to create its disk.

## Update selected areas

Pass an area after `--update` to reapply only that part of the configuration. For example, `sail start --agent openclaw --update agent-firewall` reapplies the effective firewall policy, certificate trust and guardrails.

| Area | What HP Wolf for AI reapplies |
| --- | --- |
| `pre-install` | Pre-install packages and scripts. |
| `agent-install` | Common configuration, the harness template's default configuration or selected profile, and the agent's configuration override. |
| `post-install` | Post-install scripts, the display name and memory. |
| `agent-firewall` | The firewall policy, certificate trust and referenced guardrails. |
| `guardrails` | Referenced guardrail definitions and required model assets. |

Repeat `--update` for several areas. To reapply every area, use `--update all` by itself or omit the area. HP Wolf for AI runs the selected actions again even if their configuration is unchanged. A selected profile replaces the template's default configuration layer.

If an update fails, check the micro-VM's status before retrying. Some changes may already have been applied. See [Troubleshooting](../operations/420-troubleshooting.md) and the [start command reference](../reference/800-cli.md#sail-start).
