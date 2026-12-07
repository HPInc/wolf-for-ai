# Develop and install firewall extensions

[Advanced configuration](../README.md#advanced-configuration)

A guardrail checks traffic the firewall can inspect. A model adapter lets the firewall read
a model provider’s API format and pass the extracted content to its guardrails. Both run as
trusted Python code on the Windows host with the permissions of the HP Wolf for AI process.
An installed model adapter loads in every agent firewall that this HP Wolf for AI installation starts, for
every Windows user, even when no policy selects it. Install only extensions that you have reviewed.

## Author a guardrail

For a simple check, implement `evaluate(event)` in a Python file and follow
[Use a local Python guardrail](../agent-firewall/640-guardrails.md#use-a-local-python-guardrail).
Use a package when the check needs its own policy settings or must redact content.

1. Implement the `Guardrail` interface and expose a factory that accepts `GuardrailSpec` and
   returns your guardrail. Validate the settings and supported actions in the package.
2. Register the factory under `sail.agent_firewall.guardrails` in the package’s `pyproject.toml`.
   The entry-point name becomes the policy’s guardrail `type`.
3. Build a wheel and install it for the Windows user who runs HP Wolf for AI. These commands install a
   local wheel and list the available add-ons.

   ```powershell
   sail addons --install .\wheels\example_guardrail-0.1.0-py3-none-any.whl
   sail addons --list
   ```

4. In the firewall policy, set `agent-firewall.guardrails[].type` to the registered name,
   set the policy-local `id`, and add that ID to the appropriate pipeline. Use the package’s
   documented settings and actions. After a HP Wolf for AI upgrade, run `sail addons --install` to
   install the saved packages for the new version.

For a complete guardrail package, see the [Presidio example package](../examples/presidio-pii/README.md).

## Author a model adapter

1. Implement the `ModelProtocolAdapter` interface for the target SAIL version. Provide a
   zero-argument factory that returns your adapter with a unique adapter name.
2. Register the factory under `sail.agent_firewall.model_adapters` and build a wheel.
3. Have an administrator install the wheel and its dependencies in the host Python
   environment for the installed HP Wolf for AI version. HP Wolf for AI discovers model adapters only in that
   environment; `sail addons` manages guardrail packages. For example, to build and install the
   [example model adapter](../examples/model-adapter/README.md), run these commands from its
   folder in an elevated PowerShell window:

   ```powershell
   $version = (sail --version).Split()[-1]
   $uv = "$env:ProgramFiles\HP\Sure Click\ApplicationSupport\sail\$version\uv.exe"
   & $uv build
   & $uv pip install --python "$env:ProgramData\HP\SAIL\$version\venv\Scripts\python.exe" .\dist\sail_example_model_adapter-0.1.0-py3-none-any.whl
   ```

   Repeat the adapter installation for the new host environment after an MSI upgrade.
4. Set the destination host and port in an egress policy with `purpose: model`. Under
   `model-routes`, pair the supported method and path with the adapter’s registered name.
   See the [model routes reference](../reference/820-agent-firewall-yaml.md#model-routes).

The example model adapter includes the factory, entry-point metadata, and an example JSON and streaming API.

## Verify and apply the policy

Follow the [firewall workflow](../agent-firewall/README.md#verify-apply-and-check-a-policy) to
verify the policy, apply it and check readiness. Use non-sensitive test traffic to check
the result in the [dashboard](../operations/dashboards/410-dashboards.md). After you reinstall a
guardrail package or model adapter, or replace local model files, stop and start the agent so the
firewall loads them. After you edit a local Python guardrail file, run
`sail start --agent NAME --update guardrails` instead. A restart keeps the copy of the file that
HP Wolf for AI saved when it last applied the policy.
