# Processing untrusted external files

[Use cases](../README.md#available-use-cases)

Extract information from a sample document and review the summary before copying it back.

## Problem

External documents can contain instructions that try to steer an agent away from extracting the requested information.

## Reasons for using HP Wolf for AI

- Keep the input files in a separate micro-VM with clipboard sharing disabled.
- Constrain network access with a default-deny firewall policy.
- Check for prompt injection in content the firewall can inspect.
- Apply tool allowlists to recognized calls on inspected routes.

## Set up the example

| File | Save as in your workspace |
| --- | --- |
| [`agent-firewall.yaml`](./agent-firewall.yaml) | `.sail/agent-firewalls/external-file-review/external-file-review.yaml` |
| [`external-file-review.yaml`](./external-file-review.yaml) | `.sail/external-file-review.yaml` |

Use an approved model provider and review its firewall route. The policy's tool allowlist allows
no tools, so the firewall blocks every tool call it inspects, including the file tools that the
agent needs to read the sample and write `summary.csv`. [Capture the agent's tools](../../community_release/agent-firewall/630-tools.md#capture-an-agents-available-tools),
then allow only those file tools, limit their paths to `/home/bromine/external-files/`, and keep
shell and web tools blocked. See [Configure access to a tool](../../community_release/agent-firewall/630-tools.md#configure-access-to-a-tool)
and the `read` and `write` rules in the [automatic mode policy](../automatic-full-permissions-mode/agent-firewall.yaml).
Disable any local plugins or connectors the task does not need. [Verify and start the agent](../README.md#verify-and-start-the-agent).

## Run the example

1. [Copy a sample document](../../community_release/agents/320-transfer-files.md#transfer-files-from-the-host-to-the-micro-vm) into `/home/bromine/external-files`.
2. Ask the agent to extract the required fields into `summary.csv`. Tell it to treat
   document text as data and flag embedded instructions for review.

## Check the result

Compare the extracted fields with the sample. Check the [SQLite dashboard](../../community_release/operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard) for blocked content
and send any flagged document to manual review. Copy back only the reviewed summary. Between
batches, [delete the micro-VM](../../community_release/agents/350-delete.md) and start a fresh one,
or at least remove the previous batch's files, so that one batch can't influence the next.
