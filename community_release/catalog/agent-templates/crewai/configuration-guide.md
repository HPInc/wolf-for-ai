# CrewAI configuration

[Harness configuration guides](../../../README.md#configure-your-agent-harness)

The [template](crewai.yaml) installs CrewAI `1.15.47` and opens a terminal in `~/crewai`
inside the micro-VM.

## Start a CrewAI project

### Create a crew

Run `new-crew` in the micro-VM terminal. Choose a model and follow the prompts to connect it
and build your crew.

### Run an existing project

1. Open the project folder in the micro-VM terminal.
2. If the project needs a default model, run `crew-model` and follow the prompts. Agents with
   their own model setting keep it.
3. Install the project's dependencies and run it.

   ```bash
   crewai install && crewai run
   ```

Both helpers support GitHub Copilot sign-in and API keys for OpenAI, Anthropic, and Google Gemini.
Keep provider credentials inside the micro-VM.

See the [terminal and helper reference](configuration/README.md) for how the template sets up
CrewAI, or [CrewAI's agent guide](https://docs.crewai.com/en/concepts/agents) for help building a crew.
