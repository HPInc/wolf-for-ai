# Security researcher evaluation

[Use cases](../README.md#available-use-cases)

Compare OpenCode and Hermes on a synthetic task. Use dedicated test model credentials and
synthetic data only. This example keeps forensic logging on, so the log store keeps complete
prompts, tool data and any credentials they contain. Set `logging.forensic.enabled: false` in the
policy before you use it with real data.

## Problem

Different environments and policies make it hard to compare harness behavior.

## Reasons for using HP Wolf for AI

- Run each harness in its own Linux micro-VM on Windows.
- Use one firewall policy for a side-by-side comparison.
- Compare network and tool decisions in the dashboard.
- Recreate the test environment from the workspace definitions.

## Set up the example

| File | Save as in your workspace |
| --- | --- |
| [`agent-firewall.yaml`](./agent-firewall.yaml) | `.sail/agent-firewalls/harness-evaluation/harness-evaluation.yaml` |
| [`research-opencode.yaml`](./research-opencode.yaml) | `.sail/research-opencode.yaml` |
| [`research-hermes.yaml`](./research-hermes.yaml) | `.sail/research-hermes.yaml` |

Both agents use the `local/harness-evaluation` policy. [Verify and start each agent](../README.md#verify-and-start-the-agent).

## Run the example

1. Give both agents the same harmless task using a synthetic document or fixture.
2. Record which harness and model you used so you can repeat the comparison.

## Check the result

Compare the outputs and the recorded firewall decisions in the [SQLite dashboard](../../community_release/operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard). Note unexpected
network requests or tool activity. [Stop the agents](../../community_release/agents/310-stop.md) when you finish.
