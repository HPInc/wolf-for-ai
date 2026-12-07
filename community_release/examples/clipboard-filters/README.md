# Example clipboard filters

These are the clipboard filters that HP Wolf for AI Community Edition includes, as plain Python
files. Read them to see how a clipboard filter works, and copy one as the basis of your own. The
files are licensed under the MIT license.

| File | What it does |
| --- | --- |
| [`deny_all.py`](deny_all.py) | Blocks text transfers in both directions. |
| [`host_to_guest_only.py`](host_to_guest_only.py) | Allows text from Windows to the micro-VM. It blocks text from the micro-VM to Windows. |
| [`guest_to_host_only.py`](guest_to_host_only.py) | Allows text from the micro-VM to Windows. It blocks text from Windows to the micro-VM. |
| [`redact_passwords_demo.py`](redact_passwords_demo.py) | Replaces the phrase `Secret_Password` with asterisks when text goes to the micro-VM, and restores it when text comes back. It shows literal substitution and is not a general password detector. |

You do not need to copy these files to use the built-in filters. Select a built-in filter by its
module name, for example `clipboard-filter: sail.clipboard.filters.deny_all`. The built-in modules
contain the same code as these files. For the full guide to clipboard settings, see
[Configuring clipboard policies](../../agents/330-clipboard.md).

## How a filter works

A filter file has two functions. SAIL calls one of them for each text that moves between Windows
and the micro-VM:

| Function | When SAIL calls it |
| --- | --- |
| `host_to_guest_text(clipboard_contents)` | You copy text in Windows. SAIL is about to send it to the micro-VM. |
| `guest_to_host_text(clipboard_contents)` | You copy text in the micro-VM. SAIL is about to send it to Windows. |

Each function receives the text and returns the same text to allow the transfer, a different text
to change it, or `None` to block it. A filter must define both functions. If one is missing, the
filter cannot be loaded. `sail verify` checks only that the file exists and has valid Python
syntax, so it does not find a missing function. Start the micro-VM to test a filter.

## Use a copy as your own filter

1. Copy the file that is closest to what you need to `.sail\scripts\clipboard.py` in your
   workspace. Create the `scripts` folder if it does not exist.
2. Change the two functions.
3. In the agent's YAML file, set the filter:

   ```yaml
   clipboard-filter: ./scripts/clipboard.py
   ```

4. Run `sail verify`. If the micro-VM is running, run `sail stop --agent <agent>`. Then run
   `sail start --agent <agent>` to load the filter.

A filter runs on Windows, so use only code that you trust.
