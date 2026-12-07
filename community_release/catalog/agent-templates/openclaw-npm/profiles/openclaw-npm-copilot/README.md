# OpenClaw with a GitHub Copilot preset

[OpenClaw configuration](../../configuration-guide.md)

This profile sets the model to `github-copilot/claude-sonnet-5.5` and the thinking level to
`medium`.

## Select the profile

Before the first launch, select the profile and its GitHub Copilot firewall in the agent
definition.

```yaml
agent-install:
  template: template/openclaw-npm
  configuration:
    profile: openclaw-npm-copilot
agent-firewall:
  templates:
    - template/openclaw-copilot
```

For an existing micro-VM with a configuration file, follow [Applying a
change](../../configuration/README.md#applying-a-change).

## Signing in

1. In the OpenClaw window inside the micro-VM, enter `/auth`.
2. Follow GitHub's device sign-in prompts.

If you reopen OpenClaw from the terminal, run `openclaw tui --local`.

## Thinking level

Keep thinking enabled for the preset model. Use `/think default` to restore the profile's
`medium` setting.
