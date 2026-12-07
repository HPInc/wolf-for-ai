# OpenCode settings

[OpenCode configuration](../configuration-guide.md)

The OpenCode 2 template creates missing configuration files under `~/.config/opencode/`.

## What you can control

- Edit `opencode.json` for models, agents, and permissions.
- Edit `cli.json` for the terminal theme and key bindings.
- Use `opencode.json` and `.opencode/` in a project for settings specific to that project.

Keep provider credentials inside the micro-VM.

## Editing the deployed defaults

1. [Create a workspace copy](../../../../advanced/700-create-a-harness-template.md#create-a-workspace-copy) of the harness template.
2. Edit [opencode.default.json](opencode.default.json) or
   [opencode.cli.default.json](opencode.cli.default.json) for new micro-VMs using that copy.

## Applying a change

Use these steps to have HP Wolf for AI manage the settings file in an existing micro-VM.

1. Point `agent-install.configuration.manifest` at a [configuration manifest](../../../../reference/810-agent-and-template-yaml.md#configuration-manifest).
   Add an entry for the complete file with `policy: replace` and set the destination relative to the guest home, such as `.config/opencode/opencode.json`. Start from [opencode.default.json](opencode.default.json) so that the file keeps the template's privacy and safety settings: `share` is `disabled`, `update` is `disable`, and an `external_directory` rule asks before OpenCode works outside the project. Keep credentials out of the file.
2. From the Windows workspace, verify the change. Replace `NAME` with the agent's name.

   ```powershell
   sail verify --agent NAME
   ```

3. If verification succeeds, apply the change.

   ```powershell
   sail start --agent NAME --update agent-install
   ```

4. In the micro-VM, run `opencode debug config` to check the active settings.

See the [OpenCode configuration reference](https://opencode.ai/v2/docs/config) or
[terminal settings reference](https://opencode.ai/v2/docs/cli/config).
