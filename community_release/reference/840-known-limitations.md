# Known limitations

[Documentation reference](../README.md#reference)

This topic describes the known limitations of the current release of HP Wolf for AI Community Edition. Use [the version command](800-cli.md#version) to identify your installed build.

## Hardware and software requirements

HP Wolf for AI Community Edition runs on x64-based computers with Windows 11. The installer includes the Linux guest image.

## Starting a micro-VM

HP Wolf for AI has known compatibility issues with HP Sure Click. On PCs with HP Sure Click installed, Windows may ask for administrator approval the first time you start a micro-VM. If you can’t approve the prompt, the micro-VM won’t start. Restart Windows to try again.

If you remove one of several versions of HP Wolf for AI installed side by side, Windows may ask for administrator approval the next time you start a micro-VM with a remaining version. This can happen with or without HP Sure Click installed.

## Updates

HP Wolf for AI does not check for updates or install them automatically. To upgrade, get the MSI for the later release and follow the [upgrade preparation steps](../getting-started/100-install.md#prepare-for-an-upgrade-or-uninstall).

## Upgrading and uninstalling

The installer leaves running micro-VMs and dashboards open. Stop your agents and close any open dashboard before upgrading or uninstalling. See [Prepare for an upgrade or uninstall](../getting-started/100-install.md#prepare-for-an-upgrade-or-uninstall).

An upgrade doesn't replace the harness and firewall templates already in your user catalog, and `template/ID` selects your user catalog before the built-in catalog. New micro-VMs therefore keep the harness versions of the earlier release. To use the new built-in version of a template you haven't changed, move its folder from your user catalog to a backup location, then run `sail catalog --init`.

## Updating existing micro-VMs

For an existing GitHub Copilot CLI or Hermes micro-VM, `sail start --update all` can report success without applying changes to existing configuration files. Edit those files inside the micro-VM to apply your changes.

Two-finger touchpad scrolling inside a micro-VM may respond slowly or jump several lines at once.

When you maximize or restore a micro-VM window, the Linux desktop panel may overlap the agent interface while the window redraws.

## Clearing logs

In this release, don't use `sail collect-logs --clear`. To collect logs, run `sail collect-logs` without `--clear`.

`--clear` deletes the log database, which also holds the firewall record of each micro-VM. After the logs are cleared, micro-VMs created before then can't start with their firewall. `sail start` fails with `Unknown agent-firewall instance` and exit code `10`, and `sail stop` and `sail delete` report the same message with exit code `9`. Retrying, restarting Windows and `sail start --update` don't fix this. Micro-VMs that you create after clearing the logs aren't affected.

`--clear` is refused while a micro-VM is running with its firewall, but this check doesn't detect a micro-VM that is still being created or updated, or one started with `sail force-start`. If you clear the logs while `sail start` is creating a micro-VM, that micro-VM can fail with the same message.

The micro-VM disks and the files in them are kept. To recover files, see [A micro-VM reports Unknown agent-firewall instance](../operations/420-troubleshooting.md#a-micro-vm-reports-unknown-agent-firewall-instance).

## Downloading files in a micro-VM

A file downloaded inside a micro-VM can be incomplete if the server closes the connection when it finishes sending the file. Roughly the last 100–160 KB of the file is lost, and the download tool may not report an error. Tools that ask the server to close the connection after each request, such as Python's `urllib`, are affected. Downloads made by `npm`, `apt` and `uv`, which keep the connection open, completed in testing. The same downloads are complete on Windows.

Check the size or checksum of files that you download inside a micro-VM, for example with `sha256sum`. If a file is incomplete, see [A file downloaded in a micro-VM is incomplete](../operations/420-troubleshooting.md#a-file-downloaded-in-a-micro-vm-is-incomplete), which covers installing packages with their package manager or downloading on Windows and copying the file in.

## CrewAI agents

The CrewAI template opens a terminal in the micro-VM. Follow [Start a CrewAI project](../catalog/agent-templates/crewai/configuration-guide.md#start-a-crewai-project) to create a project or run one you already have.

## Hermes agents

Signing in to Nous Portal from Hermes may fill the terminal with browser errors. If you don't need Nous-hosted models, you can skip this sign-in.


## Micro-VM windows

Micro-VMs don't inherit Windows display scaling. Text and controls may appear smaller than expected on high-DPI displays.
