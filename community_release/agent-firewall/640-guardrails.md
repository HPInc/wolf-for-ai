# Configuring guardrails

[Firewall guides](../README.md#configure-an-agent-firewall)

A guardrail checks content at one point in an inspected model or tool exchange. Its `type` selects the check and its `action` controls what happens when it finds a match. Its `id` is the name you use to add it to a [pipeline](610-policy.md#how-the-firewall-checks-an-agents-work).

Use `audit` to record matches, `block` to stop matching traffic, or `allow` to permit it. Some types support `sanitize`. That action replaces matching content before the next check sees it. A block stops the remaining ordinary checks in that pipeline, and the firewall still records the decision. While any [audit-only](610-policy.md#enforcing-and-audit-only-mode) switch is on, as in the `audit-only` template that Simple setup agents use, the firewall records a block as `audit` and lets the traffic and the later checks continue. Enabled guardrails must appear in a pipeline. See [guardrail fields and pipeline rules](../reference/820-agent-firewall-yaml.md#guardrails-and-pipelines).

## Configure a PII policy

onUse the built-in regex-pii guardrail to check traffic for supported formats of personally identifiable information (PII) and selected credential patterns. It uses deterministic Presidio recognizers and selected API-key patterns. It can find formats such as email addresses, phone numbers, US Social Security numbers and credit card numbers. It checks the format and some validity rules, so it does not detect every number that looks like one of these. For example, placeholder numbers such as 123-45-6789 are not detected. It can also miss personal information outside these patterns, or a value split across parts of a message that are inspected separately. Do not use placeholder numbers to test the guardrail, and do not use it as the only protection for personal data. Test with the kinds of values that your agent actually handles, and check the result in the dashboard.

1. In the firewall YAML file, add an entry for the PII guardrail under `agent-firewall.guardrails`. Use this example as a starting point.

   ```yaml
   - id: pii
     type: regex-pii
     enabled: true
     action: sanitize
     on-unavailable: block
     settings:
       phone-region: GB
   ```

   Set `phone-region` to the region whose national phone numbers you want to check. Use `sanitize` to replace matching text with a marker or `block` to stop matching traffic. See [PII settings and supported patterns](../reference/820-agent-firewall-yaml.md#pii-and-selected-credential-detection) for the other settings.
2. Add the `pii` ID under `agent-firewall.pipelines` for each pipeline where you want the check to run. For example, add it to `model-outbound` to check requests on inspected model routes before they reach the provider. Place it before any other checks that should see the sanitized text.

## Configure a prompt-injection check

Use `regex-injection` to check inspected text for known prompt-injection signatures. Add the guardrail ID to the model and tool pipelines that carry the text you want to check. Review the default action and the separate settings for system instructions and tool descriptions. These checks find supported signatures, so use benign samples when checking the policy's effect. For a separately installed classifier, see the [Prompt Guard example](../examples/prompt-guard/README.md). See [prompt injection signatures](../reference/820-agent-firewall-yaml.md#prompt-injection-signatures).

## Use a local Python guardrail

1. Save the [example Python guardrail](../../use-cases/testing-guardrails/guardrails/keyword-check/keyword-check.py) under the folder that holds your firewall YAML. For a workspace template, save it as `.sail/agent-firewalls/<template-id>/guardrails/keyword-check/keyword-check.py`. For settings in `.sail/NAME.yaml`, save it as `.sail/guardrails/keyword-check/keyword-check.py`. Its `evaluate(event)` function checks the extracted `texts` list for the example's synthetic marker. The script returns a `blocked` flag and an optional `reason`. Use trusted scripts because HP Wolf for AI runs them in the firewall process on the Windows host.
2. Add this entry to `agent-firewall.guardrails`. The example uses a path relative to the directory that contains the YAML file. See [local Python guardrail paths](../reference/820-agent-firewall-yaml.md#python-file-guardrails) for the accepted path forms and boundaries.

   ```yaml
   - id: keyword-check
     type: python-file
     enabled: true
     action: audit
     on-unavailable: block
     settings:
       path: guardrails/keyword-check/keyword-check.py
   ```

3. Add `keyword-check` to the pipeline you want to test. For example, add it to `model-outbound` to inspect requests to a configured model route. Keep existing guardrail IDs in that pipeline.
4. Follow the [firewall setup guide](README.md) to verify the policy and start the agent with it. Send a prompt that contains the example's marker, `TEST_GUARDRAIL_TRIGGER`, and check for an `audit` decision in the [dashboard](../operations/dashboards/410-dashboards.md). The [guardrail test use case](../../use-cases/testing-guardrails/README.md) includes a complete agent and policy.

## Install a packaged guardrail

Use a package that registers a HP Wolf for AI guardrail type and supports your HP Wolf for AI version. A package may implement a classifier or another check. The package and its dependencies run as Python code in the firewall process on Windows, with your account's rights, and can read the traffic that the firewall inspects. Install only packages that you have reviewed, from sources that you trust. Install the package as the Windows user who runs the agent. For example, for a wheel supplied by the package author, run:

```powershell
sail addons --install .\path\to\guardrail.whl
```

Use `sail addons --list` to check installed add-ons. Follow the package's instructions for dependencies and local assets such as model files. Set the guardrail's `type` to the registered name and use the package's documented `settings` and `action`. Add its ID to the appropriate pipeline. See [installed guardrail extensions](../reference/820-agent-firewall-yaml.md#installed-guardrail-extensions) for type discovery.

Follow the [firewall setup guide](README.md) to verify and load the policy. Verification checks that the provider for an enabled type is registered. Check readiness after launch to confirm that the firewall can load the guardrail and its assets.
