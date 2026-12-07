# GitHub Copilot CLI settings

[GitHub Copilot CLI configuration](../configuration-guide.md)

The template creates the missing configuration files under `~/.copilot`.

## What you can control

- Edit `settings.json` for CLI preferences such as the model.
- Edit `mcp-config.json` for MCP servers. Set credentials inside the micro-VM.
- Edit `config.json` to change which guest folders Copilot trusts.
- Use `~/.copilot/copilot-instructions.md` for shared instructions, or
  `.github/copilot-instructions.md` or `AGENTS.md` for project instructions.

The template starts with an unencrypted keyring. To encrypt it, set a password in
**Passwords and Keys** inside the micro-VM.

## Deploy shared instructions

1. Adapt the [shared instructions example](copilot-instructions.example.md).
2. Add it to the configuration manifest with the destination
   `.copilot/copilot-instructions.md`. Use `create-if-missing` to preserve an existing file.

## Applying a change

Use these steps to have HP Wolf for AI manage the settings file in an existing micro-VM.

1. Point `agent-install.configuration.manifest` at a [configuration manifest](../../../../reference/810-agent-and-template-yaml.md#configuration-manifest).
   Add an entry for the complete file with `policy: replace` and set the destination relative to the guest home, such as `.copilot/settings.json`.
2. From the Windows workspace, verify the change. Replace `NAME` with the agent's name.

   ```powershell
   sail verify --agent NAME
   ```

3. If verification succeeds, apply the change.

   ```powershell
   sail start --agent NAME --update agent-install
   ```

4. In the micro-VM, open GitHub Copilot CLI and confirm the settings you changed.

See [GitHub's Copilot customization guide](https://docs.github.com/en/copilot/concepts/customizations/comparing-customizations)
for project instructions, agents, and skills.
