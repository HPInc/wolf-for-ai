# Testing guardrails

[Use cases](../README.md#available-use-cases)

Compare guardrail decisions on synthetic inputs.

## Problem

A guardrail can block a request before other checks have a chance to evaluate it.

## Reasons for using HP Wolf for AI

- Test built-in, local Python, and packaged checks with the same policy format.
- Use audit mode to record several guardrail results on the same request.
- Compare the guardrail names, outcomes, and reason codes in the dashboard.
- Reapply the firewall policy after a change and repeat the test.

## Set up the example

| File | Save as in your workspace |
| --- | --- |
| [`agent-firewall.yaml`](./agent-firewall.yaml) | `.sail/agent-firewalls/guardrail-benchmark/guardrail-benchmark.yaml` |
| [`guardrail-lab.yaml`](./guardrail-lab.yaml) | `.sail/guardrail-lab.yaml` |
| [`keyword-check.yaml`](./guardrails/keyword-check/keyword-check.yaml) | `.sail/guardrails/keyword-check/keyword-check.yaml` |
| [`keyword-check.py`](./guardrails/keyword-check/keyword-check.py) | `.sail/guardrails/keyword-check/keyword-check.py` |

Python guardrails and add-ons run as trusted code in the host firewall process. Review the
code before using it. [Verify and start the agent](../README.md#verify-and-start-the-agent).

## Run the example

1. Send a benign test prompt, a synthetic email address, and the marker
   `TEST_GUARDRAIL_TRIGGER` in separate requests.
2. To compare audit with enforcement, change the relevant guardrail action and follow
   [Verify, apply and check a policy](../../community_release/agent-firewall/README.md#verify-apply-and-check-a-policy).
   After you edit the local Python script, apply it with
   `sail start --agent guardrail-lab --update guardrails`. A restart keeps the old script.

## Check the result

In the [SQLite dashboard](../../community_release/operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard), compare the guardrail name, outcome, and reason code for each input.
For packaged alternatives, see the [Prompt Guard](../../community_release/examples/prompt-guard/README.md)
and [Presidio PII](../../community_release/examples/presidio-pii/README.md) examples.
