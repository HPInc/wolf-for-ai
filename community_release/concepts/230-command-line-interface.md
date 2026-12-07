# Using the command line

[All concept topics](../README.md#concepts)

Use the `sail` command from PowerShell or Command Prompt on Windows. The name stands for Secure AI Launchpad. Most operations use a subcommand and option flags. In `sail status --agent NAME`, the `status` subcommand requests a report and the `--agent` flag selects a micro-VM.

Run general commands such as `sail --help`, `sail --version` and `sail catalog --path` from any folder. Run commands for a project, such as `sail start` and `sail verify`, from the Windows workspace that contains or will contain its agent definitions.

## Get command help

To list the available commands, enter:

```powershell
sail --help
```

To see the flags for a subcommand, enter `sail <command> --help`, replacing `<command>` with its name. For example:

```powershell
sail start --help
```

See the [command reference](../reference/800-cli.md) for syntax, options and examples.

## Exit codes

HP Wolf for AI reports an exit code when a command ends. In PowerShell, check `$LASTEXITCODE` immediately after the command. See the list at the end of `sail --help` or look up a code in the [command reference](../reference/800-cli.md#exit-codes).
