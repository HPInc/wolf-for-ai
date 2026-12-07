# Separating client information

[Use cases](../README.md#available-use-cases)

Use a test client to check how information stays separate between projects.

## Problem

One agent session can mix different clients’ files, conversation history, and recipients.

## Reasons for using HP Wolf for AI

- Give each client a separate micro-VM and session history.
- Copy in only the files needed for that client’s task.
- Use clipboard filtering to reduce accidental transfers between windows.
- Restrict the recipient domain on email tool calls the firewall can inspect.

## Set up the example

| File | Save as in your workspace |
| --- | --- |
| [`agent-firewall.yaml`](./agent-firewall.yaml) | `.sail/agent-firewalls/client-acme/client-acme.yaml` |
| [`client-acme.yaml`](./client-acme.yaml) | `.sail/client-acme.yaml` |

Choose a client-approved model provider for real work. For the exercise, configure a test
email MCP server that does not deliver mail. Replace `email-mcp.internal.example` and the
`@acme\.example` recipient pattern with the test values. Review the
[tool rules](../../community_release/agent-firewall/630-tools.md#configure-access-to-a-tool) if your test service uses different recipient fields.
[Verify and start the agent](../README.md#verify-and-start-the-agent).

## Run the example

1. [Copy the files for one sample client](../../community_release/agents/320-transfer-files.md#transfer-files-from-the-host-to-the-micro-vm) into `/home/bromine/client-acme`.
2. Ask the agent to use the test email service to send one message to an address in the allowed
   domain and another to an address outside it. With a real test domain, the example's `pii`
   guardrail replaces both addresses with `[REDACTED_EMAIL]` in model traffic, so the in-domain
   message would also fail the recipient rule. For this exercise, set the `pii` guardrail's action
   to `audit`.

## Check the result

Use the [SQLite dashboard](../../community_release/operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard) to check that the out-of-domain recipient was blocked. Review any
files the agent created inside the micro-VM before copying them back. [Stop the agent](../../community_release/agents/310-stop.md)
before switching clients. Give each client a separate agent name, folder, and recipient rule.
