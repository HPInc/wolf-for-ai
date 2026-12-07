# Concepts and user experience

[All concept topics](../README.md#concepts)

Use this guide to understand the parts of HP Wolf for AI Community Edition and how they fit together when you set up and run an agent.

## Workspace

A **workspace** is the Windows project directory from which you run `sail` commands for a particular project. It normally contains:

- the files for one project or task;
- a `.sail` directory containing the project's agent definitions and any workspace-local templates and firewall configurations.

Keep one workspace for one clear project or security boundary. This makes the agent definition, permitted data, firewall policy, and audit evidence easier to understand.

See [Setting up a workspace](../getting-started/110-workspace.md) for the steps. The [getting-started checklist](../README.md#get-started) covers the full setup sequence.

### Agent definition

An **agent definition** is the project-specific YAML configuration in the workspace. It brings the other concepts together by specifying, among other settings:

- the agent and micro-VM name;
- the agent harness template to install;
- optional harness configuration or a profile;
- the agent firewall template or templates to apply;
- memory, file-transfer, clipboard, and display settings.

Use Simple or Advanced setup to create an agent definition. To review and validate it before the first launch, save the definition without creating a micro-VM. See [Creating an agent](../getting-started/120-create-an-agent.md) and [Validation](../agents/510-validate.md).

### Agent template

An **agent template** is a reusable recipe for installing and launching an agent harness in a micro-VM. A template can identify the package or installer, pin a version, specify its entry point, provide non-secret launch settings, and supply default configuration layers or profiles.

Examples of harnesses supplied with the community release include OpenCode, OpenClaw, GitHub Copilot CLI, CrewAI, and Hermes.

Use the supplied examples to [create your own harness template](../advanced/700-create-a-harness-template.md).

### Agent firewall template

An **agent firewall template** is a reusable policy layer for the host-side agent firewall. It can define:

- allowed destination hostnames or IPv4 addresses and ports;
- routes to an LLM or direct HTTP/S MCP service;
- audit-only or enforcing behavior;
- guardrails for model and tool traffic;
- tool allowlists and argument restrictions;
- logging, DNS, and proxy behavior.

A firewall template answers: **What may this agent communicate with or ask tools to do?**

The built-in agent definitions used by Simple setup select the `audit-only` firewall template. It lets through public internet connections that the firewall would otherwise block, and records them. Connections to your home or office network and to programs on your Windows PC have separate settings, which stay enforced. When you need the firewall to enforce a policy, start from `default-deny` or a reviewed workspace-local policy, then add only the access required by the task.

You can [develop and install a guardrail or model adapter](../advanced/710-develop-and-install-firewall-extensions.md) to extend the firewall’s supported checks or model routes.

The agent definition can reference several YAML firewall templates. HP Wolf for AI combines shared defaults, any harness firewall defaults, the selected firewall templates in order and then agent-specific settings. Some lists merge across layers. See [How HP Wolf for AI builds the policy](../agent-firewall/610-policy.md#how-hp-wolf-for-ai-builds-the-policy).

See [Agent firewall](../agent-firewall/610-policy.md), [Creating a custom firewall configuration](../agent-firewall/600-config-firewalls-custom.md), and the [Agent firewall configuration reference](../reference/820-agent-firewall-yaml.md).

### Configuration catalog

The **configuration catalog** stores reusable items:

1. **Agent definitions** — complete, ready-to-select combinations used by Simple setup.
2. **Agent harness templates** — installation and launch recipes used by agent definitions and available in the advanced setup options.
3. **Agent firewall templates** — reusable firewall policy layers used by agent definitions.

HP Wolf for AI has built-in catalog content and an editable per-user catalog. A workspace can also contain project-specific items:

- `template/<name>` resolves from the user catalog first and then the built-in catalog;
- `local/<name>` selects an item stored in the current workspace.

Use the catalog for configurations that should be reused across projects. Keep a policy local when it is specific to one repository, client, experiment, or task. Before publishing workspace content to the user catalog, review it for credentials, secrets, project-specific paths, and unintended permissions.

See [Using the configuration catalog](../agents/500-catalog.md).

## User journey 1: Maintain a public Git repository in isolation

### User story

> As a repository maintainer, I want an agentic harness to maintain a public Git repository, but I do not want agent mistakes, malicious repository content, or prompt injection to expose my Windows host, other credentials or unrelated services.

### Desired outcome

The agent runs inside a dedicated micro-VM with only the project inputs you give it. Its network access is limited to the required services, its Git credentials are scoped to the repository, and the firewall restricts the tool calls it can inspect. The maintainer can inspect firewall evidence when an operation is blocked or behaves unexpectedly.

### Brief walkthrough

1. **Create or choose the project workspace.** Keep the repository's project files and the `.sail` configuration together under one Windows project directory. Follow [Installing HP Wolf for AI](../getting-started/100-install.md) and [Setting up a workspace](../getting-started/110-workspace.md#create-a-workspace-directory).

2. **Choose a standard harness.** Inspect the available catalog items and use Advanced setup to select a built-in harness template. Use `sail start --init advanced --no-launch` to review and edit the definition before a micro-VM is created. See [Using the configuration catalog](../agents/500-catalog.md) and [Creating an agent](../getting-started/120-create-an-agent.md).

3. **Create a project-specific firewall policy.** Copy the closest firewall template into the workspace, give it a new ID, reference it as `local/<policy-name>`, and edit it for this repository task. Start with an enforcing policy and use `default-deny` as a starting template. See [Creating a custom firewall configuration](../agent-firewall/600-config-firewalls-custom.md).

4. **Allow only the required services.** Add exact host and port rules for the chosen LLM service, the Git service, and any sign-in endpoints the harness genuinely needs. A host rule allows the entire Git host, not just the target repository, so use a fine-grained Git credential scoped to that repository. Keep the credential inside the micro-VM, out of HP Wolf for AI YAML and template assets. See [Configuring network access](../agent-firewall/620-network.md).

5. **Validate and start.** Run `sail verify --agent NAME --agent-firewall`, then create and start the micro-VM. Sign in to the LLM and Git service inside the micro-VM. Confirm that `sail status --agent NAME --agent-firewall` reports readiness and the expected enforcing policy before giving the agent untrusted repository content. Replace `NAME` with the agent's name. See [Validation](../agents/510-validate.md) and [Starting an agent](../agents/300-start.md).

6. **Limit agent actions.** If you need to discover the harness's tools, [capture calls with a non-sensitive test prompt](../agent-firewall/630-tools.md#capture-an-agents-available-tools). Use `tool-allowlist` and `tool-argument-policy` on inspected routes to limit recognized tool calls and their arguments. Repository-scoped credentials limit which repositories the agent can push to. A `commit` runs locally. `clone`, `fetch` and `push` require network access, and authenticated operations also require appropriate credentials. [Configure access to tools](../agent-firewall/630-tools.md#configure-access-to-a-tool), then [verify and apply the updated policy](../agent-firewall/README.md#verify-apply-and-check-a-policy) before running the repository task. The micro-VM will restart automatically during the update process.

7. **Run and observe the task.** Copy only the intended files into the micro-VM, or perform the approved clone inside it. Ask the harness to perform the repository-maintenance task. Use `sail status --agent NAME --agent-firewall` for firewall readiness and [Viewing dashboards](../operations/dashboards/410-dashboards.md) to inspect allowed, audited, or blocked decisions and troubleshoot missing access.

8. **Review the result before release.** Inspect changes inside the micro-VM. Copy back only reviewed output or use the repository-scoped credential to push the approved commit. Stop or delete the micro-VM when the task is complete.

### The same journey with a Master Agent and HP Wolf for AI skills

A trusted agent running on the Windows host can guide the workflow by using the HP Wolf for AI CLI skills in this order:

1. [`sail-cli-workspace`](../../sail-cli-skills/skills/sail-cli-workspace/SKILL.md) to prepare the workspace and select the standard harness without accidentally launching it;
2. [`sail-cli-firewall`](../../sail-cli-skills/skills/sail-cli-firewall/SKILL.md) to propose and verify the least-privilege policy;
3. [`sail-cli-lifecycle`](../../sail-cli-skills/skills/sail-cli-lifecycle/SKILL.md) to create, start, stop, or delete the micro-VM;
4. [`sail-cli-transfer`](../../sail-cli-skills/skills/sail-cli-transfer/SKILL.md) to move only approved inputs and outputs;
5. [`sail-cli-diagnostics`](../../sail-cli-skills/skills/sail-cli-diagnostics/SKILL.md) to inspect status, dashboard records, and reason codes when something does not work.

Tell the Master Agent the task, harness and LLM provider, required Git host, target repository, files to transfer, and permitted operations. Review the proposed firewall and credential scope before the protected run.

## User journey 2: Package a custom harness and custom guardrails

### User story

> As an advanced user, I already have an agent harness and security checks. I want to package them for repeatable HP Wolf for AI workspaces while keeping installation, runtime policy, and audit evidence clearly separated.

### Desired outcome

The custom harness can be selected like other HP Wolf for AI templates, the firewall can load reviewed custom guardrails, and the whole configuration can be validated and reused without putting credentials into templates or assets.

### Brief walkthrough

1. **Create a local harness template.** Copy the closest built-in harness template into `.sail/agent-templates/<template-id>/`, rename it consistently, pin the harness package or installer, and specify its entry point and non-secret defaults. Reference it as `local/<template-id>`. See [Create a harness template](../advanced/700-create-a-harness-template.md) and [Harness templates and configuration manifests](../../sail-cli-skills/skills/sail-cli-workspace/references/templates-and-manifests.md).

2. **Add configuration layers if needed.** Use a manifest to place owned configuration files and run reviewed, repeatable guest scripts. Keep tokens, passwords, and other credentials out of the template, manifest, assets, and environment settings; authenticate inside the micro-VM.

3. **Create or install the guardrail.** For a small custom check, [add a reviewed local Python guardrail](../agent-firewall/640-guardrails.md#use-a-local-python-guardrail) and reference it from the firewall YAML. For a reusable package, follow [Develop and install firewall extensions](../advanced/710-develop-and-install-firewall-extensions.md#author-a-guardrail). Custom guardrail code runs in the host firewall process with the Windows user's rights. See [Routes, guardrails and network detail](../../sail-cli-skills/skills/sail-cli-firewall/references/routes-and-guardrails.md) and the [host guardrail add-on guidance](../../sail-cli-skills/skills/sail-cli-workspace/references/configuration.md#host-guardrail-add-ons).

4. **Attach the guardrail to the firewall.** Add the guardrail to the relevant model or tool pipelines, select an appropriate action such as `audit`, `block`, or `sanitize`, and define fail-closed behavior for unavailable checks. Use the [Agent firewall YAML reference](../reference/820-agent-firewall-yaml.md#guardrails-and-pipelines) for the full schema.

5. **Validate before deployment.** Verify the harness template, guardrail, firewall, and agent definition. Create a new micro-VM to test changes to the harness installer. An [agent update](../agents/520-update.md) can reapply firewall and guardrail changes to an existing micro-VM.

6. **Test with synthetic data and inspect evidence.** Confirm firewall readiness, exercise the custom guardrail with benign synthetic cases, and inspect its decisions in the dashboard. The [Testing guardrails](../../use-cases/testing-guardrails/README.md) example gives a fuller pattern for repeatable comparison.

7. **Publish only after review.** When the custom agent, harness template, or firewall template is stable and free of secrets, publish the relevant workspace categories to the user catalog for reuse. Carry over any standalone guardrails referenced by the policy and verify the published result. See [Using the configuration catalog](../agents/500-catalog.md#publish-workspace-items-for-reuse).

## More examples

For fuller, task-oriented configurations, see [HP Wolf for AI use cases](../../use-cases/README.md). The examples include:

- maintaining speed in automatic or full-permissions mode while constraining tools and destinations;
- validating third-party agent capabilities from Git repositories;
- separating data and actions for different clients;
- running contained sub-agents;
- evaluating new harnesses and LLMs;
- testing custom guardrails;
- processing untrusted external files.

The use cases are starting points, not turnkey production policies. Review their destinations, model routes, tools, credentials, logging, and inherited defaults for your own task, then run `sail verify` and confirm live firewall readiness before handling sensitive or untrusted content.
