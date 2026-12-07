# Glossary

[Documentation reference](../README.md#reference)

| Term | Definition |
| --- | --- |
| Agent / AI agent | Software that uses a model to interpret a user's instructions and tools to carry out tasks. Wolf for AI runs each agent in a Linux micro-VM. |
| Agent firewall | A policy enforcement layer for micro-VM traffic. It controls allowed destinations and can apply content and tool rules to traffic it is configured to inspect. See [Agent firewall policies](../agent-firewall/610-policy.md). |
| Agent harness | The application that connects an agent to a model and runs its workflow. It supplies the interface, provides access to tools, and manages the workflow and session. OpenCode, OpenClaw and Hermes are examples. |
| Agent session | A conversation or run in the harness. One micro-VM can hold multiple sessions. The harness determines how they are saved. |
| Audit-only mode | A firewall setting that lets through traffic the policy would otherwise block and records it with the outcome `audit`. It applies to network connections in the address scopes that you turn on and, while any scope is on, to every content check. Status shows `NOT ENFORCING` while it is on. See [Enforcing and audit-only mode](../agent-firewall/610-policy.md#enforcing-and-audit-only-mode). |
| Golden image | The reusable base disk image from which Wolf for AI creates a new micro-VM's virtual hard disk. |
| Guardrail | A check or action in a firewall policy, for example a check for personally identifiable information or prompt injection in inspected traffic. See [Configure guardrails](../agent-firewall/640-guardrails.md). |
| Guest OS | The Linux operating system inside a Wolf for AI micro-VM. |
| Host OS | The Windows operating system where Wolf for AI runs and manages micro-VMs. |
| Hypervisor | The part of a virtualization platform that creates and runs virtual machines. |
| Large language model (LLM) | An AI model trained to interpret and generate language. Some models can also process code, images, video, or audio. |
| Micro-VM | A small Linux virtual machine that hosts an agent and its harness. Its operating system and virtual disk are separate from the Windows host. |
| Micro-VM agent | An agent deployed in a Wolf for AI micro-VM. |
| Model | The AI system the harness uses to interpret a request and generate a response. The harness can call it through a service or connect to a model running locally. |
| Model Context Protocol (MCP) | A protocol that a harness can use to connect to tools and other capabilities. The firewall can apply tool rules to supported MCP traffic it inspects. |
| Personally identifiable information (PII) | Information that can be used to identify a person, directly or in combination with other information. |
| sail | Secure AI Launchpad. The `sail` command-line tool and the Windows components that create and manage HP Wolf for AI micro-VMs and their agent firewalls. |
| Tool | A capability a harness makes available to an agent, such as reading a file or requesting information from an MCP server. See [Discover agent tools](../agent-firewall/630-tools.md). |
| Virtual hard disk (VHD) | The local disk file that holds a micro-VM’s installed environment and guest files. See [what stays on disk after a micro-VM stops](../concepts/220-micro-vms.md#what-happens-to-the-files-when-you-stop-an-agent). |
| Workspace | The project folder from which you manage one or more agents. Wolf for AI stores workspace configuration in its `.sail` directory. |
| You Only Live Once (YOLO) mode | A harness setting that can let an agent proceed without prompting for each action. The harness controls the setting. The micro-VM and its firewall policy continue to define the agent's access. |
