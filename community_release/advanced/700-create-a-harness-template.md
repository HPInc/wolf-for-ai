# Create a harness template

[Advanced configuration](../README.md#advanced-configuration)

A harness template describes how HP Wolf for AI installs and starts a harness in the Linux micro-VM.
Use a template when you need a different installer, launch command or set of reusable guest
configuration profiles. For settings specific to one agent, edit its definition or use a profile
from an existing template.

## Create a workspace copy

1. From your project folder, run `sail start --init advanced --no-launch`. Choose the harness
   closest to the one you want to use and name the test agent. This writes its definition under
   `.sail` so you can change it before the first launch.
2. Run `sail catalog --path` to find the catalog. Copy the chosen harness folder from its
   `agent-templates` directory to `.sail/agent-templates/my-harness/`. Copy the whole folder so
   its scripts and profiles stay together. If the catalog is missing the template, run
   `sail catalog --init` first.
3. Rename the template YAML to `my-harness.yaml`, set `template-id: my-harness`, and give
   `display-name` a recognizable value. Edit `install` to choose the installer and Linux entry
   point. Use `prerequisites` for Debian packages the installer needs inside the guest.
4. If the harness needs reusable guest files or scripts, declare a profile in
   `common/template-configuration.yaml` and put the files and deployment steps in its
   configuration manifest. Keep profile paths within the template folder and keep credentials
   out of the template. See the [agent and template YAML reference](../reference/810-agent-and-template-yaml.md)
   for the descriptor and manifest fields.

See the bundled [OpenCode template](../catalog/agent-templates/opencode-npm/opencode-npm.yaml) for an
npm example and the [Hermes template](../catalog/agent-templates/hermes/hermes.yaml) for a bundled
guest install script.

## Try the template in a new micro-VM

In the test agent definition, set `agent-install.template` to `local/my-harness`. If the agent
selects a configuration profile, make sure the new template declares it. Review the selected
firewall as part of [preparing for first launch](../agent-firewall/README.md#select-a-policy-before-first-launch).

From the workspace, run these commands with the name you gave the test agent in place of `NAME`.

```powershell
sail verify --agent NAME --template
sail start --agent NAME
```

Confirm that the harness opens and that its configuration works before sharing the template.
When you change the installer, prerequisites or one-time install hooks, test in a fresh
micro-VM. An agent update preserves the installed harness.

## Share the template

Use `sail catalog --publish agent-templates` to publish the workspace’s harness templates to
your user catalog. In another workspace, select the published template with `template/my-harness`.
See [Publish workspace items for reuse](../agents/500-catalog.md#publish-workspace-items-for-reuse)
for how conflicts are handled.
