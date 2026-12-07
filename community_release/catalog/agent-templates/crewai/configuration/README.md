# CrewAI terminal

[CrewAI configuration](../configuration-guide.md)

The template opens the terminal in `~/crewai`. It turns off telemetry and disables
CrewAI AMP cloud commands.

## In the micro-VM

Run `crew-help` to show the terminal help. To build a new crew or use an existing project,
see [Start a CrewAI project](../configuration-guide.md#start-a-crewai-project).

## Change the terminal setup

1. [Create a workspace copy](../../../../advanced/700-create-a-harness-template.md#create-a-workspace-copy) of the harness template.
2. Edit [the shell script](crewai-shell.sh) to change the welcome or shell settings.
   Edit [the workspace setup script](setup-workspace.sh) to change how the starting folder is set up.
3. [Test the template in a new micro-VM](../../../../advanced/700-create-a-harness-template.md#try-the-template-in-a-new-micro-vm).

Keep provider credentials in the micro-VM.
