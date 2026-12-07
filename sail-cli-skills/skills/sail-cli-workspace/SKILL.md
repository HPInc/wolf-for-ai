---
name: sail-cli-workspace
description: >-
  Prepare or validate a Wolf for AI.sail workspace without accidentally booting a VM. Use for AppPack or PATH readiness, catalog agents versus harness templates, no-launch setup, agent YAML fields and precedence, profiles, custom harness templates and configuration manifests, publishing or relocating a catalog, static verification, and host guardrail add-ons.
---

# Prepare and validate a Wolf for AI workspace

[SAIL CLI Skills](../../README.md)

Use the intended Windows user's installed CLI and follow the [scope and version checks](../sail-cli/SKILL.md#establish-scope-and-version). For editing or diagnosing a project, read [configuration and catalog details](references/configuration.md); for a custom harness template or configuration layer, read [templates and manifests](references/templates-and-manifests.md). This skill does not install an MSI or start a VM as a setup test.

## Inspect, then prepare only what was requested

1. Identify the owning project root and inspect any existing `.sail`. CLI discovery walks up parent folders (stopping at your home folder), so a new project inside another workspace would modify the parent. Choose the working directory deliberately. Then inspect the effective catalog:

   ```powershell
   sail catalog --path
   sail catalog --agent
   sail catalog --agent-template
   sail catalog --agent-firewall
   ```

   `--agent` lists complete VM definitions, which are what `start --template` takes. `--agent-template` lists harness installers. If `--path` points to a folder that doesn't exist, everything comes from the built-ins; see [built-in catalog](../sail-cli/references/build-facts.md#built-in-catalog). **Every built-in VM definition selects `template/audit-only`**, so plan the firewall change before first use.
2. If authorized to **write setup only**, run this from the chosen project root, replacing `CATALOG_VM` with a discovered definition:

   ```powershell
   sail start --template CATALOG_VM --no-launch
   ```

   `sail start --init simple --agent CATALOG_VM --no-launch` is equivalent. For attended component selection use `sail start --init advanced --no-launch`, which prompts for harness template, firewall template (`default-deny` offered first), name, memory, guest folder, clipboard filter, and border color. Unattended setup takes exactly one explicit catalog VM; any other prompt exits `2`. `--no-launch` writes `.sail` but creates no VM, starts no log service, and copies no files. **It is not read-only.** Without it, setup launches one VM; if every slot is taken, setup still writes `.sail`, skips the launch, and exits `5`.
3. Review the created `.sail/<file>.yaml`. The VM's identity is its `agent-name` field. Check the harness template, firewall templates, memory, `agent-folder-default`, `clipboard-filter` and any referenced scripts. Keep secrets out of YAML, manifests and assets. Replace `template/audit-only` with a reviewed enforcing policy before protected use; see the [firewall skill](../sail-cli-firewall/SKILL.md).
4. Validate one VM and its references with `sail verify --agent NAME`. Use `sail verify` for every category, or add `--template`, `--agent-firewall` and `--guardrail` for workspace-local categories. `--agent` alone checks every local definition; `--verbose` adds notes and successes. Exit `3` means fix validation issues; exit `4` can mean no `.sail`. Certificate checks read this host's certificate stores, so a definition can verify here and fail elsewhere. A pass doesn't prove the VM or provider is ready.
5. Stop after verified setup when asked not to boot. Return the workspace, the agent file and name, and the safe next command, **not run**. Hand off an authorized start or update to [lifecycle](../sail-cli-lifecycle/SKILL.md).

## Catalog and add-ons are separate changes

- `catalog --init` fills missing entries and keeps existing user entries. To restore a packaged item, delete its user copy and rerun `catalog --init`. `catalog --publish FOLDER` copies one category or `all`. A failed item gives exit `3` while other items may have published. Reserve `catalog --move PATH` for changes to the Windows user's catalog location across workspaces.
- `sail addons --list` and `sail addons --path` inspect the per-user host packages. Read the [add-on reference](references/configuration.md#host-guardrail-add-ons) before an authorized change. These packages run in the **host** firewall with the Windows user's rights. Never install an unknown package to test it.
- Don't move or rename a project folder that has registered VMs: each registration records its workspace path, and absolute paths in YAML break. Stop or delete the VMs first, or keep the folder where it is.
