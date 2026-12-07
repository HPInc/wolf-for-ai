# OpenCode user configuration

[Harness configuration guides](../../../README.md#configure-your-agent-harness)

The [template](opencode-npm.yaml) installs OpenCode `2.4.3`.

## Connect a model

Connect your provider inside the micro-VM and choose a model in OpenCode. If sign-in in the
OpenCode window reports an incorrect code, run `opencode auth login` in a micro-VM terminal
instead. Keep provider credentials in the micro-VM.

## Change the configuration

- Edit `~/.config/opencode/opencode.json` for model and agent settings.
- Edit `~/.config/opencode/cli.json` for terminal settings such as theme and key bindings.

To have HP Wolf for AI apply settings to an existing micro-VM, [add the complete settings file to a
configuration manifest](configuration/README.md#applying-a-change). See [OpenCode
settings](configuration/README.md#what-you-can-control) for the available controls.
