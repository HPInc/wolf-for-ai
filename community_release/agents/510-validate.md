# Validating a configuration

[Configure agents](../README.md#configure-agents)

After you create an agent definition or edit an agent's configuration or firewall, validate the changes before you start or update its micro-VM. The `sail verify` command checks configuration syntax and referenced files.

## Validate all files

1. At the command line, navigate to the workspace folder.
1. To validate all files, enter:

    ```powershell
    sail verify
    ```

    Supplying no category options, or `--all`, validates every category: agents, agent templates, agent firewalls, and guardrails. Add `--verbose` for notes and a result for each file.

1. If a check fails, correct the reported file or field and run the command again.

## Check selected items

### Validate an agent

Enter the following command, replacing `example-agent` with the agent name:

```powershell
sail verify --agent example-agent
```

This checks the agent definition and the items it references, including its effective firewall policy. To check every local agent definition, enter `sail verify --agent` without a name.

### Validate all agent templates, default configuration layers, and profiles

Enter `sail verify --template`.

### Validate all firewalls

Enter `sail verify --agent-firewall`. HP Wolf for AI also checks guardrail source and provider metadata.

### Validate all guardrails

Enter `sail verify --guardrail` to check standalone guardrail metadata and Python syntax.

You can combine options. For example, to validate one agent and all workspace agent templates, enter:

```powershell
sail verify --agent openclaw --template
```

Category options also check items that no agent references.

Verification checks configuration syntax and supported settings, resolves references to files and templates, and reads scripts as text. For a guardrail type from an installed package, it checks only that the package registers the type. It does not load the package or check its settings or model files.

A passing result confirms the configuration meets HP Wolf for AI’svalidation rules. Use functional testing and a security review to check how it behaves. After starting the micro-VM, [check firewall readiness](../operations/400-status.md#check-firewall-readiness). To see whether the agent can reach its model provider and whether the firewall handles the request as you intended, send a non-sensitive test request and [look up the firewall decision](../operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard).

For command syntax and exit codes, see the [verify reference](../reference/800-cli.md#sail-verify) and [exit codes](../reference/800-cli.md#exit-codes). For policy-specific steps, see [Choosing and applying a firewall policy](../agent-firewall/README.md).
