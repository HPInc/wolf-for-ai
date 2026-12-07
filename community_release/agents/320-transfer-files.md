# Transferring files

[Agent and workspace guides](../README.md#work-with-agents-and-workspaces)

Run file transfer commands from the Windows host to share files with a running micro-VM in either direction. Make sure the micro-VM is running and open PowerShell in the agent's workspace. Specify `--agent` if the workspace contains more than one agent definition.

## Transfer files from the host to the micro-VM

1. At the command line, enter a `sail copy-to-vm` command like the following. Replace `openclaw` with the agent name and the paths with your source and destination (the folder in which files are transferred into):

    ```powershell
    sail copy-to-vm --agent openclaw --source "C:\Projects\sample\notes.txt" --dest /home/bromine/workspace
    ```

    If you omit `--source`, HP Wolf for AI copies the contents of the host workspace, excluding files and directories whose names begin with a period, such as `.sail`, `.git`, and `.venv`. An explicit source can include dot-prefixed entries and can be outside the workspace. If you omit `--dest`, HP Wolf for AI uses the agent's configured guest transfer folder.

1. Review the transfer output. If a file already exists at the destination, see [Handle files with the same name](#handle-files-with-the-same-name).

## Transfer a file from the micro-VM to the host

1. At the command line, enter a `sail copy-from-vm` command like the following. Replace `openclaw` with the agent name and the paths with your source and destination:

    ```powershell
    sail copy-from-vm --agent openclaw --source /home/bromine/workspace/report.txt --dest "C:\Projects\sample\results"
    ```

    If you omit `--source`, HP Wolf for AI copies the contents of the micro-VM's default file transfer directory, including items whose names begin with a period. Specify a file or a smaller folder if you only need those results. If you omit `--dest`, HP Wolf for AI copies the files into the Windows workspace.

1. Review the transfer output. If a file already exists at the destination, see [Handle files with the same name](#handle-files-with-the-same-name).

## Choose the guest transfer folder

When you omit `--dest` from `copy-to-vm` or `--source` from `copy-from-vm`, HP Wolf for AI uses the micro-VM folder set by the agent's `agent-folder-default` setting. `sail start --copy-files` also copies into this folder. Set `agent-folder-default` in the agent definition or in the user catalog's `agent-defaults.yaml`. The folder must be inside `/home/bromine`. If no value is set, HP Wolf for AI uses `/home/bromine/sail-transfers/<agent-name>`.

Relative Windows paths start in the current folder. Relative guest paths start at `/home/bromine`. An explicit guest path can be outside that home directory if the guest user has permission. Copying a folder copies its contents into the destination. Copying one file keeps its filename.

## Handle files with the same name

HP Wolf for AI keeps an existing destination file and reports a conflict, then continues copying other files. To handle conflicts differently, choose one option.

| Option | Result |
| --- | --- |
| `--timestamp` | Put this copy in a new timestamped folder under the destination. |
| `--backup` | Save each existing file beside itself with a timestamped backup name before replacing it. |
| `--overwrite` | Replace conflicting files without a backup. |

Destination-only files stay in place. HP Wolf for AI does not copy symbolic links or Windows junctions in either direction; it reports each one as a failed file. It treats other Windows reparse points, such as OneDrive placeholders, as regular files or directories. It rejects attempts to replace a file with a directory or a directory with a file. On Windows, it also rejects invalid filenames and names that collide when case is ignored. HP Wolf for AI reports the failed files, including existing files that it kept, and continues copying independent files. If any file fails, the command returns exit code `6`. Check the transfer output for other files that copied successfully before trying again.

HP Wolf for AI has no command that exports a micro-VM's configuration. To reuse configuration files from the guest, copy them back to Windows and add them to a [configuration manifest](../reference/810-agent-and-template-yaml.md#configuration-manifest). See the [copy-to-vm](../reference/800-cli.md#sail-copy-to-vm) and [copy-from-vm](../reference/800-cli.md#sail-copy-from-vm) references for syntax and [exit codes](../reference/800-cli.md#exit-codes) for failure results.
