# Contained sub-agents

[Use cases](../README.md#available-use-cases)

Use a separate worker to summarize a sample document.

## Problem

Delegated tasks can share the main agent’s files and settings, making it harder to see what a worker used.

## Reasons for using HP Wolf for AI

- Keep each worker’s files in a separate micro-VM.
- Apply a firewall policy specific to the worker’s task.
- Choose a worker harness independently of the main agent.
- Review the worker’s activity and stop it independently.

## Set up the example

| File | Save as in your workspace |
| --- | --- |
| [`agent-firewall.yaml`](./agent-firewall.yaml) | `.sail/agent-firewalls/sub-agent-worker/sub-agent-worker.yaml` |
| [`sub-agent-worker.yaml`](./sub-agent-worker.yaml) | `.sail/sub-agent-worker.yaml` |

For a file-only task, remove the sample `task-mcp` route and replace `fetch_task` and
`submit_summary` in `allowed-tools` with the worker's file tools from a
[tool capture](../../community_release/agent-firewall/630-tools.md#capture-an-agents-available-tools).
For a task that uses an approved HTTP MCP service, set the service hostname and allowed tools in the policy. [Verify and start the agent](../README.md#verify-and-start-the-agent)
interactively so you can sign in to the model provider.

## Run the example

1. [Copy a sample document](../../community_release/agents/320-transfer-files.md#transfer-files-from-the-host-to-the-micro-vm) into `/home/bromine/worker-task`.
2. Ask the worker to summarize that document into `summary.md`.

A [headless start](../../community_release/reference/800-cli.md#sail-start) hides the micro-VM window, so nobody can type a task into the harness. Use it only with guest-side automation that you supply; this example includes none.

## Check the result

Review the summary in the worker and copy it back. Use the [SQLite dashboard](../../community_release/operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard) to check the
worker's recorded network and tool decisions. [Stop the worker](../../community_release/agents/310-stop.md)
between tasks. This keeps its disk for the next run and frees a place for another running
micro-VM (up to three can run at once by default).
