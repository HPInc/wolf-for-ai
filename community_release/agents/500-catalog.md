# Using the configuration catalog

[Configure agents](../README.md#configure-agents)

Use the HP Wolf for AI configuration catalog to find reusable agent definitions, agent harness templates, and firewall templates for your projects. Use a workspace to keep the definitions and settings specific to one project.

## Find catalog items

At the command line, perform one of the following:

- To list all three catalog categories, enter `sail catalog`.
- To list a single category, enter `sail catalog --agent` for agent definitions, `sail catalog --agent-template` for harness templates, or `sail catalog --agent-firewall` for firewall templates.
- To find the editable user catalog folder or copy missing built-in items, see [Find the user catalog folder](#find-the-user-catalog-folder).

When you run `sail start --template <agent name>`, replace `<agent name>` with a name from the `--agent` list.

In an agent's YAML file, `template/<name>` selects the item from your user catalog first, and then from the built-in catalog. Use `local/<name>` to select a template stored in the current workspace. Edit the workspace file when a change applies to only one project. See [Choosing and applying a firewall policy](../agent-firewall/README.md).

## Browse the built-in catalog sources

The [built-in catalog source files](../catalog/) show how an agent definition selects a harness and firewall, and which files support each template. They can be newer than the files installed with HP Wolf for AI. To see the files your agents use, run `sail catalog --path` and open the folder it prints.

- [Agent definitions](../catalog/agents/) and [harness templates](../catalog/agent-templates/).
- [Firewall templates](../catalog/agent-firewalls/) and an [example guardrail bundle](../catalog/guardrails/example-guardrail/).
- [Shared agent defaults](../catalog/agent-defaults.yaml), [shared firewall defaults](../catalog/agent-firewall.yaml) and the [common configuration layer](../catalog/configuration/common/).

## Find the user catalog folder

To change defaults across workspaces, run `sail catalog --path` in PowerShell and open the folder it prints. On Windows, the user catalog defaults to `%USERPROFILE%\.config\sail`.

The built-in defaults live in the installation’s `common` folder. HP Wolf for AI loads them first, then applies settings from these files in your user catalog.

| Shared configuration | What it controls |
| --- | --- |
| `agent-defaults.yaml` | Agent settings such as memory, the guest transfer folder, and the default harness and firewall templates. |
| `agent-firewall.yaml` | The starting settings for [each agent’s firewall policy](../agent-firewall/610-policy.md#set-shared-firewall-defaults). |
| `configuration/common/manifest.yaml` | Files and scripts that HP Wolf for AI deploys into the guest as shared configuration. |

To copy missing built-in items into your user catalog, enter `sail catalog --init`. HP Wolf for AI keeps existing files and folders, including `configuration/common` if it already exists.

## Publish workspace items for reuse

You can publish workspace definitions to your user catalog so that you can reuse them in other workspaces.

1. At the command line, navigate to the workspace folder.
1. Review the definitions and any files they reference for credentials or other secrets.
1. [Validate the workspace](510-validate.md) and correct any reported issues.
1. If the agent uses a workspace-only template, publish that template first and change the agent's reference to `template/<name>`. Verify the updated agent definition.
1. To publish the workspace's agent definitions to your user catalog, enter:

    ```powershell
    sail catalog --publish agents
    ```

    To publish another category, replace `agents` with `agent-templates` for harness templates, `agent-firewalls` for firewall templates, or `all` for all three. HP Wolf for AI copies each item together with the files it refers to by relative path. Publishing agents does not copy the templates or standalone guardrails they refer to, or any micro-VM disks or state. If a firewall policy refers to a standalone guardrail, copy the guardrail files yourself to a location where the published policy can find them.

1. Review the output for conflicts or unresolved references. HP Wolf for AI keeps conflicting items and continues publishing the rest. To replace conflicting items in your user catalog, add `--overwrite`.
1. Enter `sail catalog --agent` or the appropriate listing command to confirm that the published items appear in the catalog.

To move the user catalog, run `sail catalog --move <path>` with a new or empty directory. SAIL remembers the new catalog location. An active `SAIL_CONFIG_HOME` override prevents this move.

For a full list of options, see the [catalog command reference](../reference/800-cli.md#sail-catalog) or enter `sail catalog --help` at the command line.
