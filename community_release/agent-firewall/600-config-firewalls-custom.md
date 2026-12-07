# Creating a custom firewall configuration

[Firewall guides](../README.md#configure-an-agent-firewall)

Configure the firewall of an agent so that it permits access to only the hosts that the agent needs, and
blocks all other hosts. You do this with firewall templates: YAML files with firewall settings. To
learn what the firewall does, see [How the agent firewall policy works](610-policy.md). For the commands to use before first
launch or with an existing micro-VM, see [Configure an agent firewall](README.md).

This page shows how to:

* [Use an included firewall template](#use-an-included-firewall-template)
* [Create your own firewall template](#create-your-own-firewall-template), and
  [apply it](#apply-and-check-the-firewall)
* [Add checks that use a machine-learning model](#add-checks-that-use-a-machine-learning-model)
* [Share the template with other workspaces](#share-the-template-with-other-workspaces)

## Use case: an agent that maintains a GitHub repository

You use an agent to maintain a public repository on GitHub. You want to isolate the agent, so that
an attack through the agent cannot reach other hosts, domains or files. The agent needs only GitHub and its large
language model (LLM) provider on the internet.

The steps are:

1. [Save the agent definition without launching](../getting-started/120-create-an-agent.md#save-the-agent-definition-without-launching)
   so you can apply the new policy on the first launch.
2. Create a firewall template that permits only `github.com` and the API of your LLM provider.
   See [Create your own firewall template](#create-your-own-firewall-template).
3. Select the template for the agent, and apply it. See
   [Apply and check the firewall](#apply-and-check-the-firewall).
4. Optional: Add a check that uses a machine-learning model, for example Prompt Guard against
   prompt injection. See
   [Add checks that use a machine-learning model](#add-checks-that-use-a-machine-learning-model).
5. Optional: Let the agent run only some commands, for example `git clone` and `git push`. See
   [Configuring access to tools](630-tools.md#configure-access-to-a-tool).
6. While the agent works, look at what the firewall permits and blocks. See
   [Open the SQLite dashboard](../operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard).

You can also ask an agent that runs on Windows to do these steps. Give it the
[SAIL CLI skills](../../sail-cli-skills/README.md). The skill `sail-cli-firewall` configures and
checks the firewall.

## Before you begin

* You need a workspace with at least one agent. See [Creating an agent](../getting-started/120-create-an-agent.md).
* Run the commands on this page in PowerShell, in your workspace folder. This is the folder that
  contains `.sail`.
* In the commands, replace `<AGENT_NAME>` with the name of your agent. Setup saves each agent as
  `.sail\<AGENT_NAME>.yaml`. `sail status --list` shows only agents that already have a micro-VM.
* To learn where firewall templates are stored and how the templates in an agent's list combine,
  see [How HP Wolf for AI builds the policy](610-policy.md#how-hp-wolf-for-ai-builds-the-policy).

## Use an included firewall template

For some agents, HP Wolf for AI includes a template that permits the hosts that the agent needs:

* `crewai-copilot`: CrewAI with GitHub Copilot.
* `openclaw-copilot`: OpenClaw with GitHub Copilot.
* `openclaw-openai`: OpenClaw with OpenAI, if listed by `sail catalog --agent-firewall`.

For the hosts that each template permits, and whether the firewall blocks or only records other
hosts, see [Firewall templates](610-policy.md#firewall-templates).

Before you turn off internet audit-only mode for OpenClaw, check that the policy permits the hosts it needs for sign-in and model access. If it needs other hosts, [copy the template into your workspace](README.md#create-and-select-a-workspace-policy) and [add egress rules for those hosts](620-network.md#allow-access-to-a-domain). Keep the existing egress rules the agent needs.

To use one of these templates, follow [Apply and check the firewall](#apply-and-check-the-firewall). Use the following settings in step 2.

```yaml
agent-firewall:
  templates:
    - template/<TEMPLATE_NAME>
  audit-only:
    internet: false
```

Replace `<TEMPLATE_NAME>` with the name of the template. For a workspace copy, use `local/<TEMPLATE_NAME>`. The setting `internet: false` turns off audit-only
mode for internet hosts. The firewall then blocks the internet hosts that the template does not
permit.

These templates check only the destination hosts. They define no model routes, so guardrails cannot
inspect LLM traffic with them. If no included template fits your agent, or if you want guardrails,
create your own template.

## Create your own firewall template

In these steps, you copy the template `default-deny` to a new template, `my-firewall`, in your
workspace. With the shipped shared settings it starts with no permitted destinations. Add the
hosts that your agent needs.

Always edit a copy. Do not edit a template in your user catalog directly, because every agent that
uses it, in all your workspaces, picks up the change.

1. Find the hosts that your agent needs. Run the agent with the `audit-only` template, which the
   Simple setup agents use, and use it for its task. The firewall lets public internet connections
   through and records the ones it would block. Internal and host-local rules still apply. To see
   the hosts, follow [Open the SQLite dashboard](../operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard) and look for the `audit` outcome.

2. Create a folder for the new template:

    ```powershell
    New-Item -ItemType Directory .sail\agent-firewalls\my-firewall
    ```

3. Copy `default-deny` into the folder, with the new name:

    ```powershell
    Copy-Item "$(sail catalog --path)\agent-firewalls\default-deny\default-deny.yaml" .sail\agent-firewalls\my-firewall\my-firewall.yaml
    ```

    If the command cannot find the file, run `sail catalog --init`. Then run the command again.

4. In a text editor, open `.sail\agent-firewalls\my-firewall\my-firewall.yaml`.

5. Under `agent-firewall`, change `id: default-deny` to `id: my-firewall`:

    ```yaml
    agent-firewall:
      id: my-firewall
      # The other settings stay the same.
    ```

    The `id`, the folder name, and the file name must be the same. `sail verify` does not check
    this. But if they are different, you cannot share the template: `sail catalog --publish` shows
    `agent-firewall.id: must match its directory name`.

6. At the top of the file, change `description` to say what the template does, for example
   `description: "Permits only GitHub and the LLM provider"`. If the file has no `description`
   line, add it after the `version` line. Advanced setup shows this text after you share the
   template.

7. Under `tls-interception`, change `enabled: false` to `enabled: true`. The firewall can then
   read the LLM traffic, so that guardrails can check it. If you do not, `sail verify` shows
   `must be true for model or MCP policies`.

8. Replace the line `egress-policies: []` with these lines:

    ```yaml
      egress-policies:
        - id: github
          purpose: generic
          hosts: [github.com]
          ports: [443]
        - id: llm-provider
          purpose: model
          hosts: [api.openai.com]
          ports: [443]
          model-routes:
            - method: POST
              path: /v1/chat/completions
              adapter: openai_chat
    ```

    * `github`: `purpose: generic` permits connections to `github.com` without inspecting their
      content. This is the host used for `git clone` and `git push` over HTTPS. Private access and
      pushes also require GitHub credentials.
    * Other hosts: the agent's other tools might need more hosts. For example, the GitHub
      sign-in page in a browser also uses `github.githubassets.com` and `collector.github.com`. Add
      the hosts that you found in step 1.
    * `llm-provider`: `purpose: model` permits the API of the LLM provider, and the firewall reads
      this traffic. Replace `api.openai.com` with the host of your provider.
    * `model-routes`: set `path` and `adapter` for the API that your agent uses. For the adapters
      and their paths, see [Model routes](../reference/820-agent-firewall-yaml.md#model-routes). If no
      adapter fits, use `purpose: generic` and remove `model-routes`. Then guardrails do not check
      this traffic.
    * `ports`: `443` permits HTTPS. If a host uses another port, add the port to the list.
    * Wildcards: a host can start with `*.`, for example `"*.example.org"`. Put this host in
      quotation marks. If you do not, `sail verify` shows `Invalid template descriptor`. A
      wildcard permits every host under that domain, including hosts that other people can
      create on shared cloud or user-content domains. Use exact hostnames where you can.

The example below omits the standard `logging` and `limits` settings already present in your
copy of `default-deny`.

```yaml
version: 3
description: "Permits only GitHub and the LLM provider"
agent-firewall:
  id: my-firewall
  tls-interception:
    enabled: true
  routing:
    opaque-body-action: block
  egress-policies:
    - id: github
      purpose: generic
      hosts: [github.com]
      ports: [443]
    - id: llm-provider
      purpose: model
      hosts: [api.openai.com]
      ports: [443]
      model-routes:
        - method: POST
          path: /v1/chat/completions
          adapter: openai_chat
  guardrails: []
  pipelines:
    model-outbound: []
    model-inbound: []
    tool-outbound: []
    tool-inbound: []
```

The copied template enables forensic logging (`logging.forensic.enabled: true`). With a model
route and TLS interception, the firewall stores inspected payloads locally. Those records can
include prompts, tool data and credentials. To stop collecting new forensic records, set
`enabled` to `false` under `logging.forensic` in your copy. See
[Forensic records](../reference/820-agent-firewall-yaml.md#forensic-records).

> [!IMPORTANT]
> An egress policy permits a whole host. So `github.com` permits all the repositories on GitHub,
> not only your repository. For example, the agent can clone code from another repository. It can
> also push your files to another repository, if it gets a token for that repository. The firewall
> cannot permit only one repository. To reduce this risk:
>
> * Give the agent a GitHub token that can access only your repository.
> * Let the shell tool run only `git` commands that name your repository. See
>   [Configuring access to tools](630-tools.md#configure-access-to-a-tool). This check sees only the text
>   of the command, so a script can still run other commands.
>
> The dashboard cannot show which repository the agent used. It shows only the host, `github.com`.

### Start from the annotated example instead

The [`openclaw-model-api`](../examples/openclaw-model-api/openclaw-model-api.yaml) example is a
complete firewall template. It reads the LLM traffic to OpenAI, checks it for personal data and
prompt injection, and checks tool calls. Its comments explain each setting, and they contain
optional settings. HP Wolf for AI does not install the example.

1. Save the example file as `.sail\agent-firewalls\openclaw-model-api\openclaw-model-api.yaml` in
   your workspace.

2. In a text editor, open the file, and read its comments.

3. Change the settings for your LLM provider. For example, replace `api.openai.com` and the model
   route in the `openai-api` egress policy.

4. Permit the tools that your agent uses. Replace `allowed-tools: []` with a list of the tool names.
   Then add a rule for each tool under `tool-arguments`. Until you do this, the example blocks every
   tool call that the firewall can inspect. To find the tool names, see
   [Capture an agent's available tools](630-tools.md#capture-an-agents-available-tools).

5. Optional: Turn on an optional setting. First prepare the files, packages, or hosts that it needs.
   Then remove the `# ` at the start of its lines.

6. Do the steps in [Apply and check the firewall](#apply-and-check-the-firewall). In step 2, use
   `local/openclaw-model-api` instead of `local/my-firewall`.

The template does not choose the LLM or its provider. You choose them in the agent.

## Apply and check the firewall

Select the template in the agent file, check the file, and apply the firewall:

1. In a text editor, open `.sail\<AGENT_NAME>.yaml`.

2. Set `agent-firewall.templates` as shown below. Keep other settings you still need in that
   section. If the file has no `agent-firewall` section, add it at the end of the file.

    ```yaml
    agent-firewall:
      templates:
        - local/my-firewall
    ```

    `local/` selects a template in your workspace. Do not keep `template/audit-only` in the list.
    If you keep it, audit-only mode stays on. Then the firewall lets through the internet
    connections that it would block, and only records them. Your guardrails and tool rules also
    only record what they would block, for every destination. For the reasons, see
    [What each layer changes](610-policy.md#what-each-layer-changes) and
    [Enforcing and audit-only mode](610-policy.md#enforcing-and-audit-only-mode).

3. Check the agent file:

    ```powershell
    sail verify --agent <AGENT_NAME> --agent-firewall
    ```

    The command shows `Workspace verification completed successfully.` If it shows an error,
    correct the file and run the command again.

4. Apply the firewall. For the [first launch](README.md#select-a-policy-before-first-launch), run:

    ```powershell
    sail start --agent <AGENT_NAME>
    ```

    For an [existing micro-VM](README.md#verify-apply-and-check-a-policy), run:

    ```powershell
    sail start --agent <AGENT_NAME> --update agent-firewall
    ```

    If the micro-VM is running, the command asks to stop it and start it again. Enter `y`. The
    micro-VM then starts with the new firewall. If the update shows `has no existing VHD`, use the
    first-launch command above.

5. Check the firewall's readiness and enforcement:

    ```powershell
    sail status --agent <AGENT_NAME> --agent-firewall
    ```

    Check that `Ready` shows `True` and `Enforcement` shows `enforcing`. If the output shows
    `NOT ENFORCING`, check the scopes listed there and review the agent's
    [audit-only settings](610-policy.md#enforcing-and-audit-only-mode).

6. Use the agent for its task.

7. Look at what the firewall permits and blocks. Follow the steps in
   [Open the SQLite dashboard](../operations/dashboards/410-dashboards.md#open-the-sqlite-dashboard).

If the agent cannot reach a host that it needs, look in the `_blocked` view of the dashboard. The
`upstream_host` column shows the blocked host. Add the host to `hosts` in step 8 of
[Create your own firewall template](#create-your-own-firewall-template). Then do steps 3 and 4 of
[Apply and check the firewall](#apply-and-check-the-firewall) again.

If the agent uses an API path that `model-routes` does not list, the firewall blocks the request.
The reason is `model_route_not_allowed`. The block message names the route to add to
`model-routes`.

> [!WARNING]
> Do not add `egress-policies` to the agent file. In the agent file, `egress-policies` replaces the
> egress policies of all the templates. `sail verify` does not warn you about this. Add hosts to
> the template. See [What each layer changes](610-policy.md#what-each-layer-changes).

## Add checks that use a machine-learning model

You can add checks to your firewall that use a machine-learning model. The model runs in the
firewall, on the Windows host. It is not the LLM of the agent. These examples show how:

| Example | What it checks | Model |
| --- | --- | --- |
| [`prompt-guard`](../examples/prompt-guard/README.md) | Prompt injection in the text that the agent sends and receives | Meta's Llama Prompt Guard 2 (86M) |
| [`presidio-pii`](../examples/presidio-pii/README.md) | Personal data. It can replace the data with markers. | Presidio and a Hugging Face named-entity model |

Each example has a guardrail package, and a firewall template that adds the guardrail. A guardrail
package runs as Python code on the Windows host, with the rights of your Windows account. Install
only packages that you have reviewed.

These checks see only the traffic that the firewall reads. For the LLM traffic, your firewall needs
an egress policy with `purpose: model`, such as `llm-provider` in `my-firewall`.

To add an example to your firewall:

1. Do steps 0 to 3a in the README of the example. These steps install the package, download the
   model, and copy the template to your user catalog. For Prompt Guard, you need a Hugging Face
   account that has accepted the model's license.

2. In `.sail\<AGENT_NAME>.yaml`, add the template at the end of the `templates` list. For example,
   to add both examples:

    ```yaml
    agent-firewall:
      templates:
        - local/my-firewall
        - template/prompt-guard
        - template/presidio-pii
    ```

    The templates add their guardrails to the guardrails of `my-firewall`. See
    [What each layer changes](610-policy.md#what-each-layer-changes).

3. Do steps 3 and 4 of [Apply and check the firewall](#apply-and-check-the-firewall).

4. To see what the checks find, do step 5 in the README of the example.

## Limit what the agent can do

You can limit the agent more:

| To | Change | See |
| --- | --- | --- |
| Check prompts and replies with a machine-learning model, for example for prompt injection | A guardrail package and its template | [Add checks that use a machine-learning model](#add-checks-that-use-a-machine-learning-model) |
| Let the agent run only some commands, for example `git clone` and `git push` | `guardrails`, and the `tool-outbound` pipeline | [Configuring access to tools](630-tools.md#configure-access-to-a-tool) |
| Permit more hosts and ports | `egress-policies` | [Configuring network access](620-network.md) |
| Check for personal data | `guardrails` and `pipelines` | [Configure a PII policy](640-guardrails.md#configure-a-pii-policy) |

> [!IMPORTANT]
> Guardrails check only traffic to an LLM or a Model Context Protocol (MCP) server that an egress
> policy lists with `purpose: model` or `purpose: mcp`. In the example on this page, this is
> `llm-provider`. The templates that HP Wolf for AI includes have no such egress policy, so with
> them a guardrail checks nothing. See
> [How the firewall checks an agent's work](610-policy.md#how-the-firewall-checks-an-agents-work)
> and [Model routes](../reference/820-agent-firewall-yaml.md#model-routes). For a complete example with
> guardrails, see
> [Start from the annotated example instead](#start-from-the-annotated-example-instead).

If you change the template later, do steps 3 and 4 of
[Apply and check the firewall](#apply-and-check-the-firewall) again for each agent that uses it.

## Share the template with other workspaces

Copy the template to your user catalog. Then other workspaces can use it as `template/my-firewall`.

1. In `.sail\agent-firewalls\my-firewall\my-firewall.yaml`, check that `description` says what the
   template does. Advanced setup shows this text next to the template name. See step 6 of
   [Create your own firewall template](#create-your-own-firewall-template).

2. Optional: Add `for-harness`, and set it to the harnesses for which Advanced setup offers the
   template. For example, `for-harness: [opencode-npm]`. To list the harnesses, run
   `sail catalog --agent-template`. Without this line, Advanced setup offers the template for all
   harnesses. Do not set it to `[]`.

3. Copy the template to your user catalog:

    ```powershell
    sail catalog --publish agent-firewalls
    ```

    The command copies each template in `.sail\agent-firewalls` to your user catalog. If a template
    is already there, the command shows `already exists in your user catalog`. To replace it, run
    the command again with `--overwrite`.

4. In the other workspace, add `template/my-firewall` to the `templates` list of the agent file.

## Use your own harness and guardrails

This is for advanced users. For example, you have your own agent harness, LLM API, or checks.

* **Your own harness:** create an agent harness template. For examples, see the
  [harness template guide](../advanced/700-create-a-harness-template.md). To use it in other
  workspaces, see
  [Publish workspace items for reuse](../agents/500-catalog.md#publish-workspace-items-for-reuse).
* **Your own LLM API:** write a model adapter. See the
  [firewall extensions guide](../advanced/710-develop-and-install-firewall-extensions.md). An
  administrator installs the model adapter in the Python environment of HP Wolf for AI.
* **Your own checks, or checks from a vendor:** write a guardrail in Python, or make a guardrail
  package. See [the firewall extensions guide](../advanced/710-develop-and-install-firewall-extensions.md). The packages in
  [Add checks that use a machine-learning model](#add-checks-that-use-a-machine-learning-model) are
  complete examples.

## Related pages

* [Use cases](../../use-cases/README.md): firewall templates and steps for real tasks, for example
  testing guardrails or processing untrusted files.
* [How the agent firewall policy works](610-policy.md)
* [Using the configuration catalog](../agents/500-catalog.md)
* [Agent firewall configuration reference](../reference/820-agent-firewall-yaml.md)
* [Command reference](../reference/800-cli.md)
* [Viewing dashboards](../operations/dashboards/410-dashboards.md)
