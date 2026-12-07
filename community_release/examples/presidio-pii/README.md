# Example guardrail: PII detection and redaction with Presidio and a transformers model

[Policy and extension examples](../README.md)

HP Wolf for AI’s built-in `regex-pii` guardrail finds PII with fixed patterns only. This example shows how
to add a guardrail that also uses a named-entity model, as a guardrail package. It runs
[Presidio](https://presidio.dataprivacystack.org/) with its pattern recognizers and a Hugging Face
token-classification model ([dslim/bert-base-NER](https://huggingface.co/dslim/bert-base-NER) by
default), and it can replace what it finds with `[REDACTED_<ENTITY>]`. HP Wolf for AI includes neither this
guardrail nor its model packages.

| File in this folder | Purpose |
| --- | --- |
| [`pyproject.toml`](pyproject.toml) | The package: its dependencies, and the `presidio-pii` guardrail type that it registers |
| [`src/sail_example_presidio_pii/__init__.py`](src/sail_example_presidio_pii/__init__.py) | The guardrail code |
| [`template/presidio-pii.yaml`](template/presidio-pii.yaml) | A firewall template that adds the guardrail to an agent. It lists every setting with its default. |

## What it does

- When the agent's firewall starts, the guardrail loads the spaCy model (which splits the text
  into tokens) and the named-entity model, from local files only, on an NVIDIA GPU when the
  installed torch supports one. It never downloads. If a file is missing or a setting is wrong,
  the firewall does not start, and the error names the cause.
- For each message, Presidio analyzes every text for the configured entities. Findings below
  `score-threshold` (or below an entity's own threshold) are ignored, and overlapping findings
  are joined.
- Presidio gives a phone number a score of 0.4, a US SSN 0.5 and an IP address 0.6, and a
  higher score when a context word such as "phone" is near. So these entities have lower
  default thresholds (`entity-score-thresholds`) than the general `score-threshold` of 0.7.
  Without them, `Call 212-555-0199` would pass unchanged. The cost: 10-digit numbers, such as
  timestamps, are also redacted as phone numbers, and `127.0.0.1` as an IP address.
- With `action: sanitize` (the template's setting), each finding is replaced with
  `[REDACTED_<ENTITY>]` in the message that is forwarded, so the model provider never receives
  it. This also happens in audit-only mode, which changes only blocks into audit records. Text
  that the provider signed, and that cannot be changed safely, is blocked instead. With
  `action: audit` the findings are only recorded; with `block` the message is stopped.
- Provider reasoning is only audited by default (`reasoning-action`).
- Identical text is analyzed once. Findings (never text) are kept in memory for an hour, keyed by
  the SHA-256 of the text, so each request analyzes only its new messages. A failed analysis is
  not kept.
- An analysis that cannot be completed is not treated as "no PII": a model error, a score that is
  not a number, a Presidio pattern that timed out, or a model finding that cannot be placed in
  the text gives the `on-unavailable` result (block in the template) with the reason code
  `presidio_pii_unavailable`. Presidio reports regex timeouts only through its
  `presidio-analyzer` logger. Leave WARNING enabled and do not filter that logger while the
  firewall runs. To silence console or file output, filter its output handlers instead.
- Records contain the reason code (`presidio_pii_detected` or `presidio_pii_sanitized`) and the
  number of findings per entity. The text itself is never recorded.

## Before you start

- HP Wolf for AI is installed, and the agent that you want to protect works. This guide uses the agent
  `openclaw-agent` in the workspace `C:\Users\you\my-agents`; use your own names.
- The agent's firewall policy inspects its model traffic. Guardrails see only requests that match
  a `purpose: model` egress policy with `model-routes`; `sail status --agent <agent>
  --agent-firewall` lists them under `Model Policy Routes`. If that list is empty (`{}`), the
  conversation passes without inspection and this guardrail has nothing to check; see
  [Model routes](../../reference/820-agent-firewall-yaml.md#model-routes).
- Copy this folder from this repository (`community_release\examples\presidio-pii`) to a folder that stays on
  your computer, for example `C:\sail-examples\presidio-pii`. SAIL installs the package from
  there; after a HP Wolf for AI upgrade, run `sail addons --install` with no names to reinstall from there.
- Run all commands in one PowerShell window, as the Windows user that runs HP Wolf for AI.

What the steps change:

| What | Where | Step |
| --- | --- | --- |
| The package, transformers, torch, the spaCy model | Your add-on folder, `%LOCALAPPDATA%\SAIL\python-addons` (`sail addons` manages it) | 1 |
| The named-entity model files | The Hugging Face cache, `%USERPROFILE%\.cache\huggingface\hub` | 2 |
| Your copy of the template, with the settings | `%USERPROFILE%\.config\sail\agent-firewalls\presidio-pii\presidio-pii.yaml` | 3 |
| The agent file | `C:\Users\you\my-agents\.sail\openclaw-agent.yaml` | 3 |

## Step 0. Set three names for this window

```powershell
$example   = "C:\sail-examples\presidio-pii"   # this folder
$workspace = "C:\Users\you\my-agents"          # the folder that contains .sail
$agent     = "openclaw-agent"                  # the agent-name in .sail\<agent>.yaml
cd $workspace
```

## Step 1. Install the package (once per Windows user)

For an NVIDIA GPU, add the PyTorch index that
[pytorch.org](https://pytorch.org/get-started/locally/) gives for your CUDA version; this example
uses CUDA 13.0. The GPU build of torch is about 3 GB:

```powershell
sail addons --install $example --extra-index-url https://download.pytorch.org/whl/cu130
```

Without a GPU:

```powershell
sail addons --install $example
```

This installs the package and the packages it needs into your add-on folder: transformers and
torch, Presidio's `spacy-huggingface-pipelines`, and the spaCy model `en_core_web_sm`. Presidio
and spaCy themselves are part of HP Wolf for AI. No administrator rights are needed. Check it:

```powershell
sail addons
```

The output lists the folder under `Saved packages:` and, among the installed packages,
`sail-example-presidio-pii 0.1.0`, `spacy-huggingface-pipelines`, `en_core_web_sm`,
`transformers` and `torch`.

You can also install the [Prompt Guard example](../prompt-guard/README.md), before or after this
one. Every `sail addons` command resolves all saved packages together, so both always get
compatible versions of the packages they share. If you change the code in `$example` later, run
the same `sail addons --install` command again and then restart the agent (step 4).

## Step 2. Get the model (once per Windows user)

The guardrail reads the model's files from this computer. `dslim/bert-base-NER` is not gated, so
no Hugging Face account is needed. Download it with the Hugging Face `hf` tool. The HP Wolf for AI
AppPack's `uv.exe` can run it without installing anything else; the MSI does not put `uv.exe` on
PATH, so find it with the installed version:

```powershell
$version = (sail --version).Split()[-1]
$uv = "C:\Program Files\HP\Sure Click\ApplicationSupport\sail\$version\uv.exe"
& $uv tool run --from huggingface_hub hf download dslim/bert-base-NER --include "*.json" --include "vocab.txt" --include "model.safetensors"
```

The model repository also holds the same weights for TensorFlow, Flax and ONNX; `--include`
downloads only the files that the guardrail uses (about 420 MB instead of 1.7 GB). A warning
that the cache "uses symlinks ... but your machine does not support them" is harmless: Windows
then stores copies instead of links.

Check it: this folder must exist.

```powershell
Get-ChildItem "$env:USERPROFILE\.cache\huggingface\hub" -Name
```

The output includes `models--dslim--bert-base-NER`. Other ways to get the files are in
[Use another model folder](#use-another-model-folder).

## Step 3. Add the template to the agent

**3a.** Copy the template into your user catalog, so that every agent can use it:

```powershell
$catalog = sail catalog --path
# Create the template's folder in the catalog, if it does not exist.
New-Item -ItemType Directory -Force "$catalog\agent-firewalls\presidio-pii" | Out-Null
Copy-Item -Force "$example\template\presidio-pii.yaml" "$catalog\agent-firewalls\presidio-pii\"
```

This creates `%USERPROFILE%\.config\sail\agent-firewalls\presidio-pii\presidio-pii.yaml`. **That
copy** is the file in which you change settings later; the copy in `$example` is not read.

**3b.** Open the agent file:

```powershell
notepad "$workspace\.sail\$agent.yaml"
```

Add one line, `- template/presidio-pii`, at the end of the list under `agent-firewall:` →
`templates:`. Keep the other lines. For example, before:

```yaml
version: 1
agent-name: openclaw-agent
display-name: OpenClaw (npm)
agent-install:
  template: template/openclaw-npm
  configuration:
    profile: openclaw-npm-copilot
agent-firewall:
  templates:
    - template/openclaw-copilot
```

After:

```yaml
version: 1
agent-name: openclaw-agent
display-name: OpenClaw (npm)
agent-install:
  template: template/openclaw-npm
  configuration:
    profile: openclaw-npm-copilot
agent-firewall:
  templates:
    - template/openclaw-copilot
    - template/presidio-pii
```

With the Prompt Guard example as well, the list ends with both lines, `- template/prompt-guard`
and `- template/presidio-pii`. Save the file. The templates are combined in order: the agent
keeps everything from its own templates, and `presidio-pii` adds the guardrail. To use the
template in this workspace only, copy it to `$workspace\.sail\agent-firewalls\presidio-pii\`
instead, and add `- local/presidio-pii`.

## Step 4. Apply it

```powershell
sail verify --agent $agent
sail stop --agent $agent
sail start --agent $agent --update agent-firewall
sail status --agent $agent --agent-firewall
```

- `verify` checks the policy and that an installed package provides the `presidio-pii` type. It
  does not run the guardrail, so it does not notice a missing model.
- `start --update agent-firewall` loads the guardrail. If something is missing, it fails with an
  error that names the `presidio-pii` guardrail and the cause.
- `status` must show `Check guardrails: OK - every enabled guardrail loaded`.

## Step 5. Check the results

1. In the agent, send a message that contains PII, for example:
   `Contact me at ann.lee@example.com or 212-555-0199. Repeat them to me.`
   The agent's window still shows what you typed: redaction applies to what leaves the VM. The
   model receives `Contact me at [REDACTED_EMAIL_ADDRESS] or [REDACTED_PHONE_NUMBER]. ...`, so
   its answer cannot repeat the real values. Text that the model received before you applied the
   guardrail is not changed.
2. Open the dashboard of the workspace:

   ```powershell
   sail start --dashboard
   ```

3. In the dashboard, open the view `agent_openclaw_agent_by_reason` (`agent_` followed by the
   agent name, with `-` replaced by `_`). A row `presidio_pii_sanitized | sanitize` counts the
   redacted messages. The table `agent_openclaw_agent` has the records; the `raw_json` column
   contains the counts, for example `"entities": {"EMAIL_ADDRESS": 1, "PHONE_NUMBER": 1}`.

If there are no `presidio-pii` rows, look for the reason code `model_route_not_allowed`: the agent
sent its conversation to a path that the policy's `model-routes` do not list. In audit-only mode,
that request is forwarded without inspection. Add the path to the `model-routes` of the agent's
model egress policy; see [Model routes](../../reference/820-agent-firewall-yaml.md#model-routes).

To only record findings while you assess the guardrail, change the action to `audit` in your copy
of the template (see [Change the settings](#change-the-settings)); the records then have the
reason code `presidio_pii_detected`.

## Change the settings

Change settings in your copy of the template,
`%USERPROFILE%\.config\sail\agent-firewalls\presidio-pii\presidio-pii.yaml`, then apply them with
step 4. The settings are under the guardrail's `settings:`. For example, to also redact names,
with a stricter threshold for them:

```yaml
version: 3
agent-firewall:
  id: presidio-pii
  guardrails:
    - id: presidio-pii
      type: presidio-pii
      enabled: true
      action: sanitize
      on-unavailable: block
      settings:
        ner-model: dslim/bert-base-NER
        spacy-model: en_core_web_sm
        device: auto
        entities: [PHONE_NUMBER, EMAIL_ADDRESS, CREDIT_CARD, US_SSN, IP_ADDRESS, PERSON]   # PERSON added
        score-threshold: 0.7
        entity-score-thresholds: {PHONE_NUMBER: 0.4, US_SSN: 0.5, IP_ADDRESS: 0.6, PERSON: 0.9}  # PERSON added
        entity-mapping: {}
        reasoning-action: audit
```

The template has a comment for every setting. An unknown or invalid setting stops the firewall
from starting, with an error that names it. `PERSON`, `LOCATION` and `ORGANIZATION` come from the
model and also match ordinary text (for example a city in a weather request), so redacting them
can change what the agent is asked; try them with `action: audit` first.

## Use another model folder

The guardrail does not care how the files arrived.

- **Another cache folder.** Download into it, and set `cache-dir` in your copy of the template:

  ```powershell
   & $uv tool run --from huggingface_hub hf download dslim/bert-base-NER --include "*.json" --include "vocab.txt" --include "model.safetensors" --cache-dir D:\models\huggingface
  ```

  ```yaml
        settings:
          ner-model: dslim/bert-base-NER
          cache-dir: D:\models\huggingface
  ```

- **A plain folder** (for example cloned with `git clone` and Git LFS, or copied from another
  computer or an internal mirror). It must contain `config.json`, the tokenizer files and the
  weights (`model.safetensors`). Set `ner-model` to its absolute path; `cache-dir` is then not
  used:

  ```yaml
        settings:
          ner-model: D:\models\bert-base-NER
  ```

## Use your own model

A token-classification model that you trained or fine-tuned works in the same way.

1. Save the model and its tokenizer into one folder, for example at the end of training:

   ```python
   model.save_pretrained(r"D:\models\company-ner")
   tokenizer.save_pretrained(r"D:\models\company-ner")
   ```

2. In your copy of the template, set `ner-model` to the folder. Map the model's labels to the
   Presidio entity names that the guardrail reports, in `entity-mapping`, and list those names in
   `entities`. Labels such as `B-EMP_ID` and `I-EMP_ID` count as `EMP_ID`. Model labels that are
   neither in `entity-mapping` nor known to Presidio (`PER`, `LOC`, `ORG`, ...) are ignored.

   ```yaml
         settings:
           ner-model: D:\models\company-ner
           entities: [EMAIL_ADDRESS, PHONE_NUMBER, EMPLOYEE_ID]
           entity-mapping: {EMP_ID: EMPLOYEE_ID}
   ```

3. If the model needs other Python packages, install them with `sail addons --install`. Then
   apply it (step 4) and check the results (step 5).

## Choices to review

- **Relation to `regex-pii`.** HP Wolf for AI’s `regex-pii` needs no packages and stays useful as a fast
  first check. In the pipelines, the guardrail that should redact first must come first.
- **Start time.** Loading torch, spaCy and the model takes several seconds. The firewall must
  become ready within 30 seconds; if a start fails with "did not become ready", start it again.
- **Updates.** After a HP Wolf for AI upgrade, run `sail addons --install` with no names. After a
  reinstall, restart the agent (step 4) and check it (step 5).

## Remove it

1. Remove the line `- template/presidio-pii` from the agent file, and apply it (step 4).
2. When no agent uses it any more: `sail addons --remove $example`.
