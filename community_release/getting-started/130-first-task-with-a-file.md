# Your first task with a file

[Getting-started checklist](../README.md#get-started)

Copy a file from Windows into the micro-VM, ask your agent in your micro-VM to summarize it, then bring the summary back.

## Before you begin

Start with a [running agent that has answered a test prompt](120-create-an-agent.md#try-your-first-prompt). Use a harness that accepts interactive prompts and can read and write files in the micro-VM.

## Copy the sample into the micro-VM

Open PowerShell from your chosen Wolf for AI workspace. Run `sail status --list` to find your running agent's name, then replace `NAME` below.

```powershell
$agent = 'NAME'
New-Item -ItemType File -Path .\sail-first-task-notes.txt -Value 'The team agreed to water the community garden on Friday.' -ErrorAction Stop
sail copy-to-vm --agent $agent --source .\sail-first-task-notes.txt --dest /home/bromine
```

Wait for the transfer to finish. If a file with this name already exists, see [how to handle file conflicts](../agents/320-transfer-files.md#handle-files-with-the-same-name).

## Ask the agent to write a summary

In the agent inside the micro-VM, send this prompt:

> Read `/home/bromine/sail-first-task-notes.txt`. Write a one-sentence summary in `/home/bromine/sail-first-task-summary.txt`.

If the harness asks to read the input or write the output, check that the paths match the prompt before approving. Wait for the agent to finish writing the summary.

## Copy the summary back to Windows

In the same PowerShell window, run:

```powershell
sail copy-from-vm --agent $agent --source /home/bromine/sail-first-task-summary.txt
```

After a successful transfer, read the result in your Windows workspace:

```powershell
Get-Content -LiteralPath .\sail-first-task-summary.txt
```

Check that the summary mentions watering the garden on Friday. You can then [stop the agent](../agents/310-stop.md) if you're finished.

## Next steps

[Browse worked use cases](../../use-cases/README.md#available-use-cases) for a task you can adapt, or see the [agent and workspace guides](../README.md#work-with-agents-and-workspaces) for tasks such as moving a workspace or transferring files.
