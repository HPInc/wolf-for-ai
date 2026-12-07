# OpenClaw user configuration

[Harness configuration guides](../../../README.md#configure-your-agent-harness)

[Check the OpenClaw version](configuration/README.md#check-the-openclaw-version) to find the
package pin your catalog uses.

## Choose a firewall template for your provider

GitHub Copilot and OpenAI sign-in work with the default `template/audit-only` firewall, which
Simple setup uses. A provider template is optional. It lists the provider's hosts and logs them as
allowed, so you can start from it when you turn off audit-only mode.

Run `sail catalog --agent-firewall` from the Windows workspace to list the templates. Set
`agent-firewall.templates` in the agent definition before signing in. If the agent already has a
micro-VM, for example from Simple setup, apply the change with
`sail start --agent NAME --update agent-firewall`. A restart alone keeps the previous policy. See
[Verify, apply and check a policy](../../../agent-firewall/README.md#verify-apply-and-check-a-policy).

- For GitHub Copilot, use `template/openclaw-copilot`. To preset the model and
  thinking level, follow [Select the Copilot profile](profiles/openclaw-npm-copilot/README.md#select-the-profile).
- For OpenAI, choose `template/openclaw-openai` if your installation lists it.

In [audit-only mode](../../../agent-firewall/610-policy.md#enforcing-and-audit-only-mode), both
templates let other public internet traffic through and record it.

## Connect a model

In the OpenClaw window inside the micro-VM, sign in to the provider that your firewall template
allows. Keep provider credentials inside the micro-VM.

- **GitHub Copilot:** If a GitHub Copilot model isn't selected, select one with `/models`, and then
  enter `/auth`. OpenClaw starts the sign-in for the provider of the selected model.
- **OpenAI:** Enter `/auth openai` and finish signing in. Enter `/exit`, run
  `openclaw tui --local` in a terminal in the micro-VM to load the saved sign-in, and then select
  an OpenAI model with `/model`.

## Change the configuration

Edit `~/.openclaw/openclaw.json` in the micro-VM. See [OpenClaw
settings](configuration/README.md#what-you-can-control) for the available controls.

To have HP Wolf for AI apply settings to an existing micro-VM, [add the complete settings file to a
configuration manifest](configuration/README.md#applying-a-change).
