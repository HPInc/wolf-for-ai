# Agent and template YAML reference

[Documentation reference](../README.md#reference)

Use this page to find the YAML file that controls a setting. For network access, model routes, tools and guardrails, see the [agent firewall YAML reference](820-agent-firewall-yaml.md).

## Find the right file

| File | What it controls |
| --- | --- |
| `.sail/NAME.yaml` | An agent’s name, micro-VM settings, harness, configuration profile and firewall selection. Commands use the declared `agent-name`. See the [catalog agent definitions](../catalog/agents/). |
| `agent-defaults.yaml` in the built-in and user catalogs | Shared agent settings such as memory and the guest transfer directory. See the [built-in defaults](../catalog/agent-defaults.yaml). |
| `agent-templates/ID/ID.yaml` in a catalog or `.sail/agent-templates/ID/ID.yaml` in a workspace | The harness installer, prerequisites, launcher and install hooks. See [Create a harness template](../advanced/700-create-a-harness-template.md). |
| `common/template-configuration.yaml` inside a harness template | Template defaults, the default profile and the path to each profile’s manifest. |
| `manifest.yaml` in a configuration layer | Files and scripts to deploy into the guest. The manifest also records each file’s destination, permission mode and conflict policy. |

## Agent definition

Use `agent-install.template: template/ID` to use a catalog harness template, or `local/ID` to use a workspace copy. Wolf for AI checks the user catalog before the built-in catalog. To find the active user catalog, run `sail catalog --path`.

`agent-install.configuration.profile` selects a declared template profile. Use `agent-install.configuration.manifest` to name an optional agent-specific override layer. `agent-firewall.templates` selects the firewall templates. For policy inheritance, see [How Wolf for AI builds the policy](../agent-firewall/610-policy.md#how-hp-wolf-for-ai-builds-the-policy).

## Harness template

A harness template descriptor has a `version`, `template-id`, `display-name` and `install` mapping. The ID matches the template directory. The `install.method` selects `npm`, `pip`, `bash` or `deferred`. For the keys that each method needs, see the [included harness templates](../catalog/agent-templates/): OpenCode, OpenClaw and GitHub Copilot CLI use `npm`, CrewAI uses `pip`, and Hermes uses `bash`.

If the template uses profiles, put their manifest paths and the optional `default-profile` in `common/template-configuration.yaml`. Manifest paths resolve relative to that file and must stay inside the template directory.

## Configuration manifest

Wolf for AI applies the built-in common configuration first, then the user common configuration. Next it applies the explicitly selected or default template profile, if present, then any agent override layer. Agent `post-install` scripts run after the configuration layer scripts.

- `files[].source` resolves relative to the manifest. `files[].destination` is relative to the guest user’s home directory. Quote the octal `mode`, such as `"0600"`, and choose `create-if-missing` or `replace` for `policy`.
- `scripts[].source` resolves relative to the manifest. The `interpreter` is `python3`, `sh` or `bash`. Scripts run in the guest as the desktop user by default, or with guest root privileges if `run-as: root` is set.
- Every manifest also needs `version: 1` and a `name`, such as `my-agent-settings`. Save an agent's override manifest as `manifest.yaml` in its own folder in `.sail`, with the files it deploys, for example `.sail/configuration/my-agent/manifest.yaml`. Then set `agent-install.configuration.manifest: ./configuration/my-agent/manifest.yaml` in the agent definition.

Use dashed Wolf for AI keys such as `memory-mb` and `run-as`. Environment variable names and keys in third-party configuration files follow the tool’s own spelling.

## Validate changes

Run `sail verify --agent NAME` from the workspace to validate the agent and its references. To check workspace harness templates and their configuration profiles, run `sail verify --template`. Follow [Updating an agent](../agents/520-update.md) to apply changes to an existing micro-VM. To apply a changed harness installer or package version, create a fresh micro-VM.
