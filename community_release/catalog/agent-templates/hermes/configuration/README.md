# Hermes settings

[Hermes configuration](../configuration-guide.md)

The template creates `~/.hermes/config.yaml` when the file is missing.

## What you can control

- Edit `~/.hermes/config.yaml` for the model, toolsets, terminal, or memory settings.
- Run `hermes tools` in the micro-VM to choose toolsets.
- Use the [working style example](SOUL.example.md) as a starting point for `~/.hermes/SOUL.md`.

Set up model providers inside the micro-VM and keep credentials there.

## Editing the deployed default

1. [Create a workspace copy](../../../../advanced/700-create-a-harness-template.md#create-a-workspace-copy) of the harness template.
2. Edit [hermes.default.yaml](hermes.default.yaml) for new micro-VMs using that copy.
   To deploy a shared `SOUL.md`, add it to the manifest with the destination `.hermes/SOUL.md`.

## Applying a change

Use these steps to have HP Wolf for AI manage the settings file in an existing micro-VM.

1. Point `agent-install.configuration.manifest` at a [configuration manifest](../../../../reference/810-agent-and-template-yaml.md#configuration-manifest).
   Add an entry for the complete file with `policy: replace` and set the destination to `.hermes/config.yaml`.
2. From the Windows workspace, verify the change. Replace `NAME` with the agent's name.

   ```powershell
   sail verify --agent NAME
   ```

3. If verification succeeds, apply the change.

   ```powershell
   sail start --agent NAME --update agent-install
   ```

4. In the micro-VM, run `hermes doctor` to check the result.

See the [Hermes configuration reference](https://hermes-agent.nousresearch.com/docs/user-guide/configuration)
for individual settings.
