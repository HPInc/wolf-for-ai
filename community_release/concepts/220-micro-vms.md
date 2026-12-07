# Micro-VMs

[All concept topics](../README.md#concepts)

A micro-virtual machine (micro-VM) is a lightweight virtual machine with its own Linux file system and tools. Its virtual hard disk (VHD) stores the Linux system, installed software and guest files. HP Wolf for AI runs each agent inside a micro-VM and uses hardware-backed isolation to separate its local operations from Windows and other micro-VMs.

Prompt injection can still succeed inside a micro-VM. Isolation limits the impact on Windows and other micro-VMs. Use separate micro-VMs for tasks that need different files or services. Give each micro-VM just the files it needs and use its [agent firewall policy](../agent-firewall/610-policy.md) to control network access.

## What happens to the files when you stop an agent

Stopping a micro-VM keeps its disk, so your files, installed programs and preferences are available the next time it starts.

HP Wolf for AI stores the disk in your local Windows app data. If you sync the workspace to another PC, the agent definition and other workspace files can move with it. The virtual disk stays on the original PC.

While the micro-VM is running, review the agent's results before you [copy them back to Windows](../agents/320-transfer-files.md#transfer-a-file-from-the-micro-vm-to-the-host). For example, an agent drafting an email might mix confidential customer records with information intended for the recipient.

If you need a fresh environment after an experiment, [delete the micro-VM](../agents/350-delete.md) and recreate it from the workspace definition. Copy out any files you want to keep before deleting it. See [Automatic (full-permissions) mode](../../use-cases/automatic-full-permissions-mode/README.md) for an example of running a multi-step task and recovering with a fresh micro-VM.
