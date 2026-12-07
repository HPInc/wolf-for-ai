# Examples

[Examples and CLI skills](../README.md#examples-and-cli-skills)

Examples for extending HP Wolf for AI Community Edition. HP Wolf for AI does not install them; copy
the one you need.

| Example | What it shows |
| --- | --- |
| [`openclaw-model-api`](openclaw-model-api/openclaw-model-api.yaml) | An annotated firewall template: an OpenAI Chat Completions model route, PII and prompt-injection checks, and strict tool checks, with optional settings as comments. |
| [`prompt-guard`](prompt-guard/README.md) | A guardrail package for prompt-injection classification with Meta's Prompt Guard 2: token windows, GPU batching, per-context thresholds, a hash-only verdict cache, and work limits. It includes a firewall template that adds the guardrail to an agent. |
| [`presidio-pii`](presidio-pii/README.md) | A guardrail package for PII detection with Presidio and a Hugging Face named-entity model, and redaction with `action: sanitize`. It includes a firewall template that adds the guardrail to an agent. |
| [`model-adapter`](model-adapter/README.md) | A model adapter package for a small example API. It shows how to implement the adapter interface for an LLM API without changing HP Wolf for AI. |
| [`clipboard-filters`](clipboard-filters/README.md) | The clipboard filters that HP Wolf for AI includes, as plain Python files. It shows the two-function filter contract and how to copy a filter as the basis of your own. |

Guardrail and adapter packages run as trusted Python code in the host firewall process, with the
Windows user's rights. Install only packages that you have reviewed. Install a guardrail package
with `sail addons --install <folder>`; each package's README gives the full steps.
