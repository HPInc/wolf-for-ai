# Agents for beginners and educators

[Use cases](../README.md#available-use-cases)

Send a first prompt and see what the firewall records. Simple setup creates the configuration files for you.
Use a test account and non-sensitive prompts for this exercise.

## Problem

New users can find it hard to tell what happens between sending a prompt and receiving a reply.

## Reasons for using HP Wolf for AI

- Start with a preconfigured agent and policy through Simple setup.
- Use a separate micro-VM for the exercise and its test account.
- See the outcome of the model request in the SQLite dashboard.

## Set up the example

| File | Save as in your workspace |
| --- | --- |
| [`agent-firewall.yaml`](./agent-firewall.yaml) | `.sail/agent-firewalls/classroom-audit-starter/classroom-audit-starter.yaml` |
| [`beginner-agent.yaml`](./beginner-agent.yaml) | `.sail/beginner-agent.yaml` |

Simple setup doesn't need these files. [Set up a fresh workspace](../../community_release/getting-started/110-workspace.md),
open PowerShell there, and run `sail start --init simple`. Choose a preconfigured agent for a model
provider you can use. Review the firewall summary before creating the micro-VM, then
[check firewall readiness](../../community_release/operations/400-status.md#check-firewall-readiness).

To try the classroom policy template instead, save the files in a fresh workspace. In
`.sail/beginner-agent.yaml`, replace `template/audit-only` with `local/classroom-audit-starter`.
The classroom policy lets public internet connections through and records the ones it would
otherwise block. It also turns off forensic logging. [Verify and start the agent](../README.md#verify-and-start-the-agent).

## Run the example

1. Connect to the provider inside the micro-VM.
2. Send a simple prompt such as `Reply with READY.` and note the time.

## Check the result

In the [SQLite dashboard](../../community_release/operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard),
select **Content** in your agent's table and find the model request by time and destination. An
`audit` outcome means the firewall recorded a public internet connection it would otherwise have
blocked and allowed it through. The `audit-only` template and the classroom policy still block
connections to your internal network and the Windows host. Neither has a model route, so this
exercise shows connection decisions, not content checks.

For a later inspection exercise with the classroom policy, [add a model route](../../community_release/agent-firewall/620-network.md#allow-access-to-a-model-api)
and [verify and apply the policy](../../community_release/agent-firewall/README.md#verify-apply-and-check-a-policy)
before testing with synthetic data. To finish with an enforcing policy, add egress rules for the
provider hosts that the agent needs, then set `internet: false` under `audit-only` and
`opaque-body-action: block` under `routing` in the classroom policy. Apply the policy and check
that the firewall status no longer shows `NOT ENFORCING`. See [Creating a custom firewall configuration](../../community_release/agent-firewall/600-config-firewalls-custom.md).
[Stop the agent](../../community_release/agents/310-stop.md) when you finish.
