# OpenClaw template defaults and controls

[OpenClaw configuration](../configuration-guide.md)

The template creates `~/.openclaw/openclaw.json` when the file is missing.

## Check the OpenClaw version

The [OpenClaw harness template](../openclaw-npm.yaml) pairs OpenClaw `2026.12.1` with
Node.js `24.22.2`. To check the version your catalog uses, run `sail catalog --path` on Windows.
Open `agent-templates/openclaw-npm/openclaw-npm.yaml` in that folder and check `install.package`
and `install.node-version`.

GitHub Copilot and OpenAI device-code sign-in work with the default `audit-only` firewall.
[configure-openclaw.py](configure-openclaw.py) patches OpenClaw `2026.12.1` so that these sign-ins
accept the firewall's synthetic DNS answers. The patch matches only that release.

If you change either pin in a [workspace copy](../../../../advanced/700-create-a-harness-template.md#create-a-workspace-copy),
verify the local OpenClaw window, model picker, provider sign-in with the `audit-only` firewall,
and a response in a new micro-VM.

## What you can control

- Set `agents.defaults` for the workspace and default model.
- Use `tools`, `skills`, and `mcp.servers` to control the tools OpenClaw can use.
- Run `openclaw config schema` in the micro-VM to check the supported settings.

Set up model providers and messaging credentials inside the micro-VM.

## Editing the deployed default

1. [Create a workspace copy](../../../../advanced/700-create-a-harness-template.md#create-a-workspace-copy) of the harness template.
2. Edit [openclaw.default.json](openclaw.default.json) for new micro-VMs using that copy.

## Applying a change

Use these steps to have HP Wolf for AI manage the settings file in an existing micro-VM.

1. Point `agent-install.configuration.manifest` at a [configuration manifest](../../../../reference/810-agent-and-template-yaml.md#configuration-manifest).
   Add an entry for the complete file with `policy: replace` and set the destination to `.openclaw/openclaw.json`.
2. From the Windows workspace, verify the change. Replace `NAME` with the agent's name.

   ```powershell
   sail verify --agent NAME
   ```

3. If verification succeeds, apply the change.

   ```powershell
   sail start --agent NAME --update agent-install
   ```

4. In the micro-VM, run `openclaw doctor` to check the active configuration.

See the [OpenClaw settings reference](https://docs.openclaw.ai/gateway/config-tools) for tool and
provider options.
