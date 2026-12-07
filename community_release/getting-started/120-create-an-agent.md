# Creating an agent

[Getting-started checklist](../README.md#get-started)

Create an agent from PowerShell in your [workspace](110-workspace.md). Use a provided harness and firewall template to get started quickly. After the agent’s Linux micro-VM opens, connect its harness to a model and try a simple task.

## Create an agent

1. From your workspace, run the command for your situation.

    - To create the first agent in this workspace, enter:

        ```powershell
        sail start
        ```

    - If you already have an agent definition in the workspace, enter:

        ```powershell
        sail start --init
        ```

1. When HP Wolf for AI asks how to set up the workspace, choose one of the following:

    - Press **1** for [Simple setup](#simple-setup). The preconfigured agents use an audit-only policy for public internet access. HP Wolf for AI logs connections the policy would otherwise block and lets them through.
    - Press **2** for [Advanced setup](#advanced-setup). Choose the harness, firewall template, and micro-VM settings for one agent. Use this path if you need to [set an enforcing policy before first launch](../agent-firewall/README.md#select-a-policy-before-first-launch).

If you know which setup mode you need, use `sail start --init simple` or `sail start --init advanced` to go straight to its prompts. If setup does not open, [check which workspace HP Wolf for AI is using](../operations/420-troubleshooting.md#check-the-workspace-and-agent-configuration).

In the shipped configuration, the audit only policy does not include PII, prompt-injection or tool call guardrails. Public internet connections that the policy would otherwise block are generally allowed and logged. Review your effective policy before using sensitive data

## Simple setup

1. From the list of preconfigured agents, enter the number or name of each agent you want to add. You can enter several choices separated by commas, or enter `all`. Press **Enter** after making your selection. If an agent’s default name is already taken, choose an available name at the prompt.
1. If you selected several agents, choose which one to launch first. Setup saves all the selected agent definitions in `.sail`, so you can start the others later.
1. Review the firewall summary for the agent you are about to launch. It describes the policy that will apply, including any changes in your user catalog. At **Create it now?**, press **Enter** to create the micro-VM, or enter **n** to keep the definitions in `.sail` and create it later.

    Creating the micro-VM usually takes a few minutes. PowerShell shows the progress, and the micro-VM opens when creation is complete. HP Wolf for AI also shows the guest user name (`bromine`) and a generated password, which you need for administrator commands, such as `sudo`, in the micro-VM. Keep the password private. To see it again, run `sail status --agent NAME`.

You can select a catalog agent directly with `sail start --template NAME`. Run `sail catalog --agent` for the available names. Unless you have reached the limit of running micro-VMs, this shortcut shows the firewall summary and then creates the micro-VM without the **Create it now?** prompt.

After the micro-VM opens, [try your first prompt](#try-your-first-prompt).

## Advanced setup

1. From the list of agent harness templates, enter the number or name of the harness that you want to use.
1. From the list of agent firewall templates, enter the number or name of a firewall template, or press **Enter** to keep the displayed default.

    The shipped default, `default-deny`, blocks all network access, so the agent cannot reach an online LLM until you add rules for it. Setup shows a note when you keep a template like this. See how to [choose and verify a policy before first launch](../agent-firewall/README.md#select-a-policy-before-first-launch).

1. Press **Enter** to accept the default agent name, or enter a different name.
1. Press **Enter** to accept the default amount of memory, or enter a different value in MB.
1. Press **Enter** to accept the default guest path for file transfers, or enter a different path.
1. Enter a clipboard policy option, or press **Enter** to keep the default with no clipboard filter. See [Configuring clipboard policies](../agents/330-clipboard.md) for the available controls.
1. Select a window border color to distinguish the micro-VM, or press **Enter** to use no border. The window title also shows the agent name, so you can tell micro-VMs apart without relying on color.
1. Wait for the micro-VM to open. Creating the micro-VM usually takes a few minutes. PowerShell shows the progress. If the micro-VM does not open, see [micro-VM and firewall startup](../operations/420-troubleshooting.md#check-a-micro-vm-or-firewall-startup-failure).

After the micro-VM opens, [try your first prompt](#try-your-first-prompt).

## Configure an agent before its first launch

### Save the agent definition without launching

1. From your workspace, enter:

    ```powershell
    sail start --init advanced --no-launch
    ```

1. Follow the Advanced setup prompts. HP Wolf for AI saves the agent definition as `.sail\NAME.yaml` but does not create the micro-VM yet.

### Edit, verify and launch the agent

To use a different harness version, [create a workspace copy of its template](../advanced/700-create-a-harness-template.md#create-a-workspace-copy).
Change the package or installer pin in the copy, then set `agent-install.template` to
`local/<template-id>` before the first launch.

1. Edit the agent definition or [create a custom firewall configuration](../agent-firewall/600-config-firewalls-custom.md). Replace `NAME` in the commands below with your agent’s name.
1. Optionally check the agent definition and its references before launch.

    ```powershell
    sail verify --agent NAME
    ```

    Correct any reported issues before continuing. See [Validating a workspace](../agents/510-validate.md).
1. Start the agent.

    ```powershell
    sail start --agent NAME
    ```

    HP Wolf for AI checks the selected agent’s configuration before creating the micro-VM and reports any errors.

To make changes after the first launch, see [Updating an agent](../agents/520-update.md).

## Try your first prompt

1. When the micro-VM opens, follow the harness prompts to sign in or configure its model provider. Authentication depends on the harness. In CrewAI, [start a CrewAI project](../catalog/agent-templates/crewai/configuration-guide.md#start-a-crewai-project) from its terminal to connect a model. In OpenClaw, GitHub Copilot and OpenAI sign-in work with the default firewall, so [a firewall template for your provider](../catalog/agent-templates/openclaw-npm/configuration-guide.md#choose-a-firewall-template-for-your-provider) is optional. See the [harness configuration guides](../README.md#configure-your-agent-harness) for help with other harnesses.
1. In PowerShell on Windows, run the following commands from the workspace. Use the first command to find the running agent’s name, then substitute it for `NAME` in the second:

    ```powershell
    sail status --list
    sail status --agent NAME --agent-firewall
    ```

    Check that the agent is running and that the firewall report shows `Ready: True`. `Ready` means that the firewall passed its readiness checks, not that it enforces the policy. Agents from Simple setup report `NOT ENFORCING`: their firewall lets public internet connections through and only records the ones it would block. Before you give an agent sensitive files or untrusted content, [apply an enforcing policy](../agent-firewall/600-config-firewalls-custom.md) that adheres to your network and guardrail requirements and check that the report no longer shows `NOT ENFORCING`. If a check fails, see [micro-VM and firewall startup](../operations/420-troubleshooting.md#check-a-micro-vm-or-firewall-startup-failure).
1. From a harness that accepts prompts, try a request that needs no project files or tools, such as **Reply with a short greeting.** In CrewAI, run a simple task in the project. A reply confirms that the harness can reach its configured model. If you get an error or no reply, [check the model connection](../operations/420-troubleshooting.md#check-why-the-agent-does-not-reply).

## Next step

Try [Your first task with a file](130-first-task-with-a-file.md) to send a sample into the micro-VM and retrieve the result.
