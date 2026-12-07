# Introduction

[All concept topics](../README.md#concepts)

AI agents can save time by summarizing files, writing code, and using APIs to work with email or other business systems. To do this work, they need access to files and services. An agent that runs directly on Windows uses the permissions of the account that runs it. If it misunderstands your instructions or follows instructions hidden in retrieved data, it can cause damage at machine speed. For example, an agent preparing a summary could attach the full set of customer records to a request. The files, accounts and services it can affect make up its blast radius.

HP Wolf for AI Community Edition uses HP Wolf hardware-backed isolation to run each agent harness in a Linux micro-virtual machine (micro-VM) on Windows. The micro-VM has its own Linux file system and tools. The micro-VM ensures that the agent harness cannot access files, registry entries and credentials on the Windows Host OS; you choose which files to transfer in and out of the micro-VM for the task the agent is performing. HP also uses hardware-backed isolation in [HP Sure Click Enterprise](https://www.hp.com/us-en/security/products.html#SureClickEnterprise) and [HP Sure Access Enterprise](https://www.hp.com/us-en/security/products.html#SureAccessEnterprise).

The agent firewall can limit which destinations a micro-VM reaches and apply checks to supported traffic, including requests to a large language model (LLM) and recognized tool calls. Audit-only settings let selected traffic through and record decisions that would otherwise be blocked. Agents with the same access needs can use the same policy across different harnesses. See [Agent firewall policy](../agent-firewall/610-policy.md) for what the firewall can inspect and enforce.

Wolf for AI Community edition makes it easy to get secure agents running using the [included harness templates](../catalog/agent-templates/) that cover CrewAI, GitHub Copilot CLI, Hermes, OpenClaw and OpenCode. Use them as examples when [creating your own harness template](../advanced/700-create-a-harness-template.md). To reuse your template across workspaces, [add it to your user catalog](../agents/500-catalog.md#publish-workspace-items-for-reuse).

[Concepts and user experience](210-concepts-and-user-experience.md) explains what you set up and walks through isolating a repository task and bringing your own harness and guardrails.

## HP Wolf for AI architectural overview

![Diagram of the Windows host running a Linux micro-VM and agent firewall](../images/HPW4AI-architecture.png)

*HP Wolf for AI architecture, showing the host OS and one micro-VM*

In the diagram, the agent harness, such as OpenClaw, OpenCode or CrewAI, runs in a Debian micro-VM that also provides a desktop environment, file system and root access. The harness reaches the LLM on the internet through the agent firewall and the Windows network stack. The HP Wolf for AI executable, command-line interface and Python libraries connect to the micro-VM, the agent firewall and the HP Wolf for AI console (SQLite). Both the agent firewall and the executable connect to the HP Wolf for AI configuration files. At the bottom, the hypervisor connects to both the micro-VM and the Windows host OS.

For more detail, see [Micro-VMs](220-micro-vms.md) or look up terms in the [glossary](../reference/830-glossary.md). To try HP Wolf for AI, start with [installation](../getting-started/100-install.md).
