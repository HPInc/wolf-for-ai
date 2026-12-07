# Hermes user configuration

[Harness configuration guides](../../../README.md#configure-your-agent-harness)

The [template installer](install.sh) uses Hermes Agent `v0.23.6` from Nous Research.

## Connect a model

Set up the model provider in Hermes inside the micro-VM. Keep provider credentials there.

## Change the configuration

Edit `~/.hermes/config.yaml` in the micro-VM or use `hermes config set` and
`hermes config unset`. See [Hermes settings](configuration/README.md#what-you-can-control) for
model, tool, and terminal options.

Use the [working style example](configuration/SOUL.example.md) as a starting point for
`~/.hermes/SOUL.md`.

To have HP Wolf for AI apply settings to an existing micro-VM, [add the complete settings file to a
configuration manifest](configuration/README.md#applying-a-change).
