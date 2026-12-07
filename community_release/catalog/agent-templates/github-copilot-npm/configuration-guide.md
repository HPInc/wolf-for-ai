# GitHub Copilot CLI user configuration

[Harness configuration guides](../../../README.md#configure-your-agent-harness)

The [template](github-copilot-npm.yaml) installs the current release of GitHub Copilot CLI from npm (the `latest` tag) when HP Wolf for AI creates a micro-VM, and GitHub Copilot CLI can update itself after that. To keep one version, set `install.package` to `@github/copilot@VERSION` and add `COPILOT_AUTO_UPDATE: "false"` under `install.env` in a [workspace copy](../../../advanced/700-create-a-harness-template.md#create-a-workspace-copy) of the template.

## Sign in

Sign in to GitHub from GitHub Copilot CLI inside the micro-VM. The template starts with an unencrypted
keyring. To encrypt it, set a password in **Passwords and Keys** inside the micro-VM.

## Change the configuration

- Edit `~/.copilot/settings.json` in the micro-VM for preferences such as the model.
- Edit `~/.copilot/mcp-config.json` for MCP servers. Keep credentials in the micro-VM.
- Use the [shared instructions example](configuration/copilot-instructions.example.md) as a starting
  point for persistent instructions.

To have HP Wolf for AI apply settings to an existing micro-VM, [add the complete settings file to a
configuration manifest](configuration/README.md#applying-a-change). See the [GitHub Copilot CLI settings
reference](configuration/README.md#what-you-can-control) for other options.
