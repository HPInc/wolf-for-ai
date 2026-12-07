# Use-case template

[Contributing a new use case](../README.md#contributing-a-new-use-case)

Copy this layout into `use-cases/<example-name>/README.md`. Link the files alongside the
README and replace the sample filenames and paths with those for your example.

````markdown
# [Use-case title]

[Use cases](../README.md#available-use-cases)

[Describe the task and what the example demonstrates.]

## Problem

[Explain the problem this example addresses.]

## Reasons for using HP Wolf for AI

- [Explain how the example separates the task or its files.]
- [Name a control the example uses and what it limits.]
- [Explain what a reader can check in the result or firewall logs.]

## Set up the example

[Name any provider or sample inputs needed for the exercise.]

| File | Save as in your workspace |
| --- | --- |
| [Agent firewall policy](./agent-firewall.yaml) | `.sail/agent-firewalls/<policy-id>/<policy-id>.yaml` |
| [Agent definition](./example-agent.yaml) | `.sail/<agent-name>.yaml` |

[Explain which settings to review or edit.]

[Verify and start the agent](../README.md#verify-and-start-the-agent).

## Run the example

1. [Give the first task-specific action.]
2. [Give the next action and name any input or output files.]

## Check the result

[Describe the expected output or firewall decision and where to find it. Include how to
finish the exercise if it differs from the shared setup.]
````
