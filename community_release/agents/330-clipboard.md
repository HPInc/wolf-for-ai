# Configuring clipboard policies

[Agent and workspace guides](../README.md#work-with-agents-and-workspaces)

You can choose how clipboard text is shared between the micro-VM and the host operating system. Configure the setting during Advanced setup or in the agent's YAML file. Clipboard sharing is separate from the [firewall policy](../agent-firewall/610-policy.md).

## Configure clipboard sharing during setup

Agents created with Simple setup share clipboard text in both directions unless their catalog definition sets a filter. To choose a different setting, use Advanced setup.

1. Follow the instructions in [Creating an agent](../getting-started/120-create-an-agent.md) and choose Advanced setup.
1. When prompted, enter the number or name of a clipboard option:

    | Setting | Result |
    | --- | --- |
    | Press **Enter** or enter `none` | Allow clipboard sharing in both directions. |
    | `deny_all` | Block text transfers in both directions. |
    | `host_to_guest_only` | Allow text from Windows to the micro-VM. |
    | `guest_to_host_only` | Allow text from the micro-VM to Windows. |
    | `redact_passwords_demo` | Demonstrate literal text substitution. |

The demonstration replaces the hard-coded phrase `Secret_Password` with an asterisk marker when you copy it to the guest. When you copy out of the guest, it restores the phrase wherever it finds that marker. Other text passes through unchanged. This option is for illustrative purposes only. To disable clipboard transfer, choose `deny_all`.

## Change the clipboard setting for an existing agent

1. In Windows Explorer, go to the workspace's `.sail` folder and open the agent's YAML file in an editor.
1. Add or edit the `clipboard-filter` setting. The following example blocks text transfers in both directions:

    ```yaml
    clipboard-filter: sail.clipboard.filters.deny_all
    ```

    For another built-in filter, substitute the corresponding name from the table. To clear an inherited filter and allow both directions, set `clipboard-filter: null`.
1. [Validate the agent definition](510-validate.md#check-selected-items).
1. If the micro-VM is running, [stop the agent](310-stop.md). [Start the agent](300-start.md) to load the new setting.

A custom filter can be a trusted Python module on the Windows host or a Python file inside the workspace's `.sail` folder. For example, `clipboard-filter: ./scripts/clipboard.py` refers to `.sail\scripts\clipboard.py`. The filter runs on Windows, so use code you trust. HP Wolf for AI checks the file without running it.

## Examine the built-in filters

Each built-in filter is a short Python file. You can read the files and use them as the basis of your own filter. The files are licensed under the MIT license. Copyright (c) 2026 HP Development Company, L.P. The same files are in the [clipboard filter examples](../examples/clipboard-filters/README.md), where you can open and copy each one.

A filter file has two functions. SAIL calls one function for each text that moves between Windows and the micro-VM:

| Function | When SAIL calls it |
| --- | --- |
| `host_to_guest_text(clipboard_contents)` | You copy text in Windows. SAIL is about to send it to the micro-VM. |
| `guest_to_host_text(clipboard_contents)` | You copy text in the micro-VM. SAIL is about to send it to Windows. |

Each function receives the text and returns one of these values:

- The same text, to allow the transfer.
- A different text, to change what is transferred.
- `None`, to block the transfer.

A filter must define both functions. If one is missing, SAIL cannot load the filter. SAIL checks only that the file exists and has valid Python syntax, so a missing function is not found until you start the micro-VM.

### `deny_all`

Blocks text transfers in both directions. The code is in [`deny_all.py`](../examples/clipboard-filters/deny_all.py).

```python
def host_to_guest_text(clipboard_contents: str) -> str | None:
    return None


def guest_to_host_text(clipboard_contents: str) -> str | None:
    return None
```

### `host_to_guest_only`

Allows text from Windows to the micro-VM. It blocks text from the micro-VM to Windows. The code is in [`host_to_guest_only.py`](../examples/clipboard-filters/host_to_guest_only.py).

```python
def host_to_guest_text(clipboard_contents: str) -> str | None:
    return clipboard_contents


def guest_to_host_text(clipboard_contents: str) -> str | None:
    return None
```

### `guest_to_host_only`

Allows text from the micro-VM to Windows. It blocks text from Windows to the micro-VM. The code is in [`guest_to_host_only.py`](../examples/clipboard-filters/guest_to_host_only.py).

```python
def host_to_guest_text(clipboard_contents: str) -> str | None:
    return None


def guest_to_host_text(clipboard_contents: str) -> str | None:
    return clipboard_contents
```

### `redact_passwords_demo`

Replaces the phrase `Secret_Password` with asterisks when text goes to the micro-VM, and restores it when text comes back. It is a demonstration of literal substitution and is not a general password detector. The code is in [`redact_passwords_demo.py`](../examples/clipboard-filters/redact_passwords_demo.py).

```python
_DEMO_PASSWORD = "Secret_Password"
_REDACTED_PASSWORD = "*" * len(_DEMO_PASSWORD)


def host_to_guest_text(clipboard_contents: str) -> str | None:
    return clipboard_contents.replace(_DEMO_PASSWORD, _REDACTED_PASSWORD)


def guest_to_host_text(clipboard_contents: str) -> str | None:
    return clipboard_contents.replace(_REDACTED_PASSWORD, _DEMO_PASSWORD)
```

## Create a custom filter

This example allows all text into the micro-VM. It blocks text that contains the word `CONFIDENTIAL` from leaving the micro-VM.

1. In Windows Explorer, go to the workspace's `.sail` folder. Create a `scripts` folder if it does not exist.
1. In the `scripts` folder, create a file named `clipboard.py` with this content:

    ```python
    def host_to_guest_text(clipboard_contents: str) -> str | None:
        return clipboard_contents


    def guest_to_host_text(clipboard_contents: str) -> str | None:
        if "CONFIDENTIAL" in clipboard_contents:
            return None
        return clipboard_contents
    ```

1. Open the agent's YAML file and set the filter:

    ```yaml
    clipboard-filter: ./scripts/clipboard.py
    ```

1. [Validate the agent definition](510-validate.md#check-selected-items).
1. If the micro-VM is running, [stop the agent](310-stop.md). [Start the agent](300-start.md) to load the filter.

The filter runs on Windows, so only use code that you trust.
