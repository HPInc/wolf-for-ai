# Agent firewall YAML reference

[Documentation reference](../README.md#reference)

A firewall policy controls network access and the checks applied to model and tool traffic. It
also controls which audit records Wolf for AI keeps.

For a starter policy and the steps to apply it, see [Configure an agent
firewall](../agent-firewall/README.md).

The [annotated example YAML](../examples/openclaw-model-api/openclaw-model-api.yaml) shows the
available controls together, including per-tool descriptions, argument rules and optional
guardrail packages. Comments identify setup requirements and alternative settings.

Put the firewall settings under `agent-firewall` in `.sail/NAME.yaml`, or save them as a
separate version-3 template and select that template in the agent definition. The
[workspace policy walkthrough](../agent-firewall/README.md#create-and-select-a-workspace-policy)
shows both files and the `local/<template-id>` reference. The effective policy uses the agent
name as its ID. See [how settings are inherited](../agent-firewall/610-policy.md#how-hp-wolf-for-ai-builds-the-policy).


## Find a setting

- [Policy structure](#policy-structure)
- [Shared firewall defaults](../agent-firewall/610-policy.md#set-shared-firewall-defaults)
- [Upstream proxy](#upstream-proxy)
- [TLS inspection](#tls-inspection), [corporate certificate trust](#trust-a-corporate-tls-inspection-ca) and [content handling](#content-handling)
- [Network access](#network-access) and [model routes](#model-routes)
- [Audit-only mode](#audit-only-mode) and [real DNS](#real-dns)
- [Logging](#logging) and [resource limits](#resource-limits)
- [Guardrails and pipelines](#guardrails-and-pipelines)
- [Injection checks and tool descriptions](#prompt-injection-signatures)
- [PII checks](#pii-and-selected-credential-detection) and [tool controls](#tool-allowlist)
- [Local and packaged guardrail setup](../agent-firewall/640-guardrails.md)
- [Provider-run MCP](#provider-run-mcp) and [reasoning](#reasoning-inspection)
- [Supported traffic](#supported-traffic) and [extension packages](#extension-packages)
- [Older policies](#older-policies) and [generated runtime settings](#generated-runtime-settings)

## Read the field tables

`Required: Yes` means the field must be present in the complete resolved policy. A
[shared firewall default](../agent-firewall/610-policy.md#how-hp-wolf-for-ai-builds-the-policy) can supply it.
Include required fields in the policy file when shared defaults are unavailable.

**Default** is the parser fallback when the resolved policy has no value for the field. `None`
means there is no fallback. Values in templates or examples become policy settings when you
use those files.

A mapping groups fields by name. A list contains ordered items. Use YAML `true` and `false` for
Boolean values. A number is not a Boolean value, and a Boolean value is not a port or limit.
Wolf for AI rejects unknown fields in built-in policy sections. Field names use dashes, for example
`opaque-body-action`. Wolf for AI rejects field names with underscores. An installed guardrail
validates its own `settings`.

## Policy structure

These fields are at the YAML root or directly inside `agent-firewall`.

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `version` | Integer: `3` | Yes | None | Selects the firewall policy format. It is separate from the agent definition version. |
| `for-harness` | Non-empty list of agent template IDs | No | Every harness | Lists the harness templates that `sail start --init advanced` offers this firewall template for, for example `[openclaw-npm]`. Each ID follows the template naming rule. It does not limit which agents can use the template. |
| `description` | Non-empty string | No | None | Sets the one line that `sail start --init advanced` shows beside the template's name, for example `Blocks all traffic until you add rules`. It supplies display text for setup. |
| `agent-firewall` | Mapping | Yes | None | Contains the user policy. |
| `agent-firewall.id` | Identifier string | Yes, in a firewall template file | None | Identifies the template. It must match the directory and YAML filename. When the template is merged into an agent's policy, the policy ID is the agent name. Common files and agent files cannot set it. |
| `agent-firewall.tls-interception` | Mapping | Yes | None | Configures TLS inspection. |
| `agent-firewall.routing` | Mapping | Yes | None | Sets actions when Wolf for AI cannot inspect traffic. |
| `agent-firewall.egress-policies` | List of mappings | Yes | None | Lists permitted destinations. An empty list adds no destination permissions. Audit-only settings can still permit unlisted traffic. |
| `agent-firewall.guardrails` | List of mappings | Yes | None | Defines the content and tool checks. An empty list is valid. |
| `agent-firewall.pipelines` | Mapping | Yes | None | Selects the checks and their order for each traffic direction. |
| `agent-firewall.logging` | Mapping | Yes | None | Sets audit fields and record retention. |
| `agent-firewall.limits` | Mapping | Yes | None | Sets resource and time limits. |
| `agent-firewall.audit-only` | Mapping | No | All three values are `false` | Changes selected blocks into log records. See [Audit-only mode](#audit-only-mode). |
| `agent-firewall.real-dns` | Non-empty list or `null` | No | No entries | Selects hosts that need real IPv4 answers instead of synthetic addresses. `null` clears inherited entries. |

Policy, egress policy and guardrail IDs must match `^[a-z][a-z0-9_-]{0,63}$`. Start an ID with a
lowercase letter. Use no more than 64 characters. For example, `openclaw-copilot` is valid.

## TLS inspection

The agent firewall uses Transport Layer Security (TLS) interception to inspect HTTPS traffic
selected by the policy. Each micro-VM has its own certificate authority (CA). Wolf for AI installs the
public CA certificate in the guest so it can trust the certificates its firewall presents.

Set this field inside `agent-firewall.tls-interception`.

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `enabled` | Boolean | Yes | None | Must be `true` if a network policy has `purpose: model` or `purpose: mcp`. |

Permitted generic HTTPS traffic uses the TLS bridge and certificates signed by the agent's
firewall CA even with `enabled: false`. Set upstream certificate trust in the agent definition.

### Trust a corporate TLS-inspection CA

Set `agent-firewall.certificate` in `.sail/NAME.yaml`. The default, `host`, uses qualifying CA
certificates that Windows already trusts. To select specific CAs, list their subject common
names. Windows must trust the selected CAs for server authentication, and their certificates
must currently be valid.

```yaml
agent-firewall:
  certificate:
    - name: "Your corporate CA common name"
```

Names match without regard to case. You can add a quoted `thumbprint` alongside a `name`
to select one certificate when several have the same common name. Use the 40 hexadecimal
characters from the certificate's Windows thumbprint. You can list up to 16 distinct entries.

Wolf for AI reads public certificates from the Windows certificate stores. It makes the selected CAs
available to the guest during harness installation and uses them to verify upstream TLS
connections at runtime. Run `sail verify --agent NAME` on the Windows host that will run the
agent. Use the [firewall workflow](../agent-firewall/README.md) to apply the change to an
existing micro-VM or use it on first launch.

## Content handling

Set these fields inside `agent-firewall.routing`.

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `opaque-body-action` | `audit`, `block` | Yes | None | Sets the action when Wolf for AI cannot inspect a supported body as a whole. This includes recursion failures during parsing or traversal. |
| `uninspected-content-action` | `audit`, `block` | No | `audit` | Sets the action for a content part the adapter cannot read, such as an image or encrypted reasoning. |

With `audit`, Wolf for AI records the inspection gap and permits the affected content. It continues the
checks it can perform. With `block`, Wolf for AI rejects the exchange. [Audit-only
mode](#audit-only-mode) can change a content block into a log record.

These settings do not enable every provider feature. Malformed JSON, duplicate keys, unsupported
executable tool formats and hidden provider-side conversation state can still cause a protocol
error.

Adapters check the fields Wolf for AI needs to inspect. They do not validate the complete provider SDK
schema. Unrelated provider settings are preserved. Support for a new content format requires an
adapter update before Wolf for AI can inspect it.

## Network access

Each item in `agent-firewall.egress-policies` defines permitted hosts, ports and address types.
Wolf for AI blocks a destination without a matching permission unless audit-only mode permits it.

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `id` | Identifier string | Yes | None | Identifies this network policy in audit records. It must be unique. |
| `purpose` | `model`, `mcp`, `package-updates`, `browser`, `generic` | Yes | None | Selects the traffic processing path. Only `model` and `mcp` select those protocol checks. |
| `hosts` | Non-empty list of strings | Yes | None | Permits exact hostnames, supported `*.suffix` patterns or IPv4 addresses. URLs and IPv6 addresses are rejected. |
| `ports` | Non-empty list of integers, `1` to `65535` | Yes | None | Permits the listed destination ports. |
| `destination-scopes` | Non-empty list: `internet`, `internal`, `host-local` | No | `[internet]` | Permits the listed address types after resolution. Duplicate values are rejected. |
| `upstream-host-rewrites` | Mapping of source host to target host or IPv4 address | No | `{}` | Changes the upstream host. The target must satisfy the policy's address restrictions. |
| `model-routes` | Non-empty list of mappings | For `purpose: model` | None | Selects permitted API endpoints and their adapters. Rejected for other purposes. |
| `provider-mcp-action` | `block`, `audit` | No, valid only for `purpose: model` | `block` | Controls provider-run MCP. See [Provider-run MCP](#provider-run-mcp). |
| `server-data-action` | `allow`, `block` | No, valid only for `purpose: mcp` | Follows the tool allowlist | Controls the MCP methods `resources/read` and `prompts/get`, which read server data instead of calling a tool. `block` refuses them with `mcp_server_data_blocked`. If omitted, an enabled `tool-allowlist` in `tool-outbound` with `default-action: block` supplies the action (`block` or `audit`). Otherwise, the methods are permitted. Their content is inspected either way. |
| `uninspected-get-paths` | List of canonical absolute paths | No, valid only for `purpose: model` | `[]` | Permits body-less `GET` requests to these paths without content inspection. See [Uninspected GET paths](#uninspected-get-paths). |

### Host matching

The same exact host-pattern and port pair cannot appear in two policies. The most specific host
match takes precedence. A wildcard permission does not widen a more specific policy's address
restrictions.

A wildcard must start with `*.` and have at least two labels after it. For example,
`*.example.com` is valid. `*`, `*.com` and `api*.example.com` are invalid.

Hostnames are normalized before matching. A trailing dot remains significant. For example,
`api.example.com` and `api.example.com.` are different configured names.

A rewrite source must be an exact entry in `hosts`. A rewrite cannot use a wildcard source or
target. It does not change the port or grant access to an otherwise prohibited address type.

### Address types

| Scope | Addresses |
| --- | --- |
| `internet` | Publicly routable addresses. |
| `internal` | Other non-public addresses, including private corporate networks, carrier-grade NAT and reserved ranges. |
| `host-local` | Loopback, link-local, unspecified, multicast, broadcast and other host/link-local addresses. This includes link-local metadata services. |

With local destination resolution, Wolf for AI checks all returned addresses and pins the connection to
a permitted address. A permitted hostname does not permit every address it can resolve to.

Package, browser and generic traffic still has network restrictions. These purposes do not run
the model or MCP content checks.

## Model routes

Each item in `egress-policies[].model-routes` selects one HTTP endpoint.

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `method` | String: `POST` | Yes | None | Sets the permitted method. Input is converted to uppercase. Other methods are rejected. |
| `path` | Canonical absolute path | Yes | None | Sets the API path. If the adapter declares an optional prefix, the path also matches with that prefix added or removed. See the path rules below. |
| `adapter` | Non-empty registered name | Yes | None | Selects the code that reads this API's requests, replies and streams. `sail verify` does not check that the name is installed. |

The path must start with `/`. It cannot contain a query string, percent encoding, backslash,
semicolon parameters, repeated slashes or dot segments. A trailing slash is valid only for `/`.
Incoming query strings are excluded from path matching. A policy cannot repeat a method/path
pair.

An adapter can declare path prefixes that its API is served with or without. `openai_chat` and
`openai_responses` declare `/v1`, because OpenAI serves these APIs at `/v1/chat/completions` and
`/v1/responses` but compatible hosts such as GitHub Copilot serve them at `/chat/completions` and
`/responses`. So `path: /responses` with `adapter: openai_responses` also allows
`POST /v1/responses`, and `path: /v1/chat/completions` with `adapter: openai_chat` also allows
`POST /chat/completions`. The route's adapter inspects both. At most one prefix is added or
removed: `/v1/v1/responses`, `/v2/responses` and `/v1/files` match neither route.
`anthropic_messages` declares no prefix, because Anthropic serves Messages only at `/v1/messages`,
and a registered external adapter matches its exact path unless it declares a prefix.
A policy can list both forms of a path. Each listed path selects its own route and wins over
another route's prefixed form.

Wolf for AI includes the adapters below. To use another API format, see [Use a packaged model adapter](#use-a-packaged-model-adapter).

| Adapter | API format | Typical path |
| --- | --- | --- |
| `openai_chat` | OpenAI Chat Completions | `/v1/chat/completions` |
| `anthropic_messages` | Anthropic Messages | `/v1/messages` |
| `openai_responses` | OpenAI Responses | `/v1/responses` |

These paths are examples. An installed external adapter can use another explicit path. A valid
policy does not prove that its adapter is installed. Wolf for AI blocks a selected route if its adapter
is unavailable in enforcement mode.

The adapter selects an API format. Select the model in the agent's native provider request.
Anthropic Messages requests require the HTTP header `anthropic-version: 2023-06-01`. This header
is not a firewall YAML field.

### Uninspected GET paths

Model routes accept only `POST`. Some clients also send `GET` requests to the model host, for
example `GET /models` for the model list and sign-in check. When enforcing, Wolf for AI blocks those
requests unless the path is listed in `uninspected-get-paths`:

```yaml
    model-routes:
      - {method: POST, path: /chat/completions, adapter: openai_chat}
    uninspected-get-paths: [/models]
```

Wolf for AI forwards a listed request without content inspection and records it as
`model_uninspected_get_allowed`. The permission applies only to `GET` requests without a body, a
query string or an `Upgrade` header, at the listed path. A query string would carry data to the
host without inspection, so such a request needs a model route like any other. Each path must be
a canonical absolute path without a query, cannot repeat and
cannot be a model route path. List paths that carry no prompts or replies. Omit paths that
return stored responses.

A listed path also matches with a prefix added or removed only if every route of the policy names
an adapter that declares that prefix: with only OpenAI routes, `/models` also allows
`/v1/models`. If the policy also routes `anthropic_messages`, it allows only `/models`. A path
that any route matches, in any form, is never forwarded uninspected.

### Block reply for an unlisted endpoint

When a request to a model host matches no route, Wolf for AI blocks it (`model_route_not_allowed`).
The reply's `error.message` names the request's method, path and host, lists the endpoints the
policy allows, and, when Wolf for AI can tell the API format from the request, gives the entry to add:

```text
HP Wolf for AI Community Edition blocked this action. POST /v1/chat/completions is not a model API
endpoint that the micro-VM policy allows for api.openai.com. The policy allows: POST /v1/responses. To allow this
request, add this to egress policy openai-model: {method: POST, path: /v1/chat/completions,
adapter: openai_chat}. ...
```

The method, path and host come from the request. Only the adapter is inferred, from the JSON body
(`input` for Responses, `messages` for Chat Completions, or Anthropic Messages with an
`anthropic-version` header or a `/messages` path). For a `GET` without a body, query string or
`Upgrade` header, the suggestion is an `uninspected-get-paths` entry, unless a model route matches
the path. Routes accept only `POST`, so a request with another method gets no suggestion. Wolf for AI
suggests an entry only for a plain path (letters, digits and `.`, `_`, `~`, `-`, `/`, at most 200
characters), so a request cannot add other text to it. Otherwise, the reply names the request but
suggests no entry. A requested path longer than 200 characters is shortened and ends with `…`.
The audit record keeps `http_method`, `allowed_routes` and `suggested_route` in its evidence.
Other block reasons do not include these details.

### Request and tool checks

Wolf for AI rejects duplicate JSON keys because they can cause different readers to select different
values. The JSON parser accepts `NaN` and `Infinity`. The agent or provider can still reject
those values.

A model-generated executable call must use a tool declared in its request. Its arguments must
match the declared JSON Schema. Wolf for AI does not fetch remote schema `$ref` URLs. The default
schema dialect is Draft 2020-12 when `$schema` is absent. An explicitly unsupported dialect is
rejected. These checks are separate from the firewall's tool allowlist and argument policy.

## Upstream proxy

These optional fields belong to `agent-firewall.routing`. They require a build with upstream
proxy support. Keep the existing content-action fields when adding a proxy.

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `upstream-proxy` | One unauthenticated `http://host[:port]` URL | No | Direct connections | Sends protected HTTP and HTTPS through the selected proxy. The default port is `80`. |
| `upstream-proxy-resolution` | `local`, `proxy` | No | `local` | Selects who resolves protected destination hostnames. `proxy` requires a configured proxy. |

The proxy host must be an exact hostname or IPv4 address. Ports must be from `1` to `65535`.
The URL path must be absent or `/`. Wolf for AI rejects credentials, whitespace, control characters,
wildcards, IPv6 addresses, other schemes, other paths, queries and fragments. Empty and `null`
values are invalid. Proxy authentication, PAC files and Windows proxy discovery are unsupported.

The proxy does not grant destination permission. Each destination still needs a network rule,
unless audit-only mode permits it. For DNS choices, installation downloads and setup steps, see
[Configure an upstream proxy](../agent-firewall/620-network.md#configure-an-upstream-proxy).

With local resolution, Wolf for AI checks destination addresses. With proxy resolution, the trusted
proxy must enforce final address restrictions and DNS-rebinding protection for delegated
hostnames. Literal IPs and static real-DNS entries retain local scope checks. Proxy failures
do not fall back to direct connections.

## Audit-only mode

Set these fields inside `agent-firewall.audit-only`.

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `internet` | Boolean | No | `false` | If `true`, record network blocks to public addresses but permit those connections. |
| `internal` | Boolean | No | `false` | If `true`, record network blocks to internal addresses but permit those connections. |
| `host-local` | Boolean | No | `false` | If `true`, record network blocks to host/link-local addresses but permit those connections. |

If any value is `true`, content checks record failures instead of blocking traffic. This rule
applies to all destinations. It includes guardrail, model protocol and body-limit checks.

For example, `internet: true` also prevents content checks from blocking traffic to internal
addresses. Network checks still use the setting for the destination type. Bridge authentication
is still required. Guardrails configured to redact content still make those changes.

Set all three effective values to `false` to enforce the normal policy. If a policy omits a
value, a shared default can supply it. An empty mapping keeps inherited values. The value
`audit-only: true` is invalid. Use the mapping of three Boolean fields.

Status reports `NOT ENFORCING` while any value is true. A would-be content block is recorded
with `would_block: true`. With proxy DNS resolution, an unlisted delegated hostname requires
all three audit values to be true: Wolf for AI cannot determine its final address type locally.

## Real DNS

Wolf for AI normally returns a synthetic IPv4 address for a requested hostname. An item in
`agent-firewall.real-dns` selects a host that needs a real IPv4 answer.

An item can be a hostname string or a mapping with these fields. Omission inherits shared
entries when present. With no inherited value, omission selects no exceptions. Use
`real-dns: null` to clear inherited entries. An empty list is rejected.

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `host` | Exact hostname | For a mapping | None | Selects the host. Wildcards, IP addresses and duplicate hosts are rejected. |
| `addresses` | Non-empty list of IPv4 addresses | No | Resolve at runtime | Supplies static answers if the host cannot resolve the name. |

The host must be permitted by a network policy unless audit-only mode permits the unlisted
destination. Static addresses must satisfy the applicable address restrictions. They cannot be
in the synthetic range `198.18.0.0/15` or repeat separate egress IP destinations.

For static entries, the guest receives the first address. Network checks still apply to the
connection. Real DNS entries do not grant extra network access.

A string, or a mapping without `addresses`, resolves on each guest lookup. Multiple hosts can
share a returned address. Wolf for AI uses the TLS server name to select the configured host when
needed. Wolf for AI refuses an ambiguous connection. A runtime real-DNS entry still needs local DNS,
even in proxy-resolution mode. Use ordinary synthetic DNS for names only the proxy can resolve.

## Logging

These fields belong to `agent-firewall.logging`.

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `fields` | `all` or a list of field names | No | `all` | Selects optional audit metadata. An empty list keeps only required metadata. |
| `public` | Mapping | Yes | None | Sets public decision-record retention. |
| `public.max-bytes` | Positive integer, bytes | Yes | None | Sets the byte value used in the public retention budget. |
| `public.retained-files` | Positive integer | Yes | None | Sets the multiplier used in the public retention budget. See below. |
| `public.preview-max-characters` | Positive integer, characters | Yes | None | Compatibility field. It currently has no effect on SQLite audit records. |
| `public.include-sensitive-values` | Boolean | Yes | None | Compatibility field. It currently has no effect on SQLite public-record redaction. |
| `forensic` | Mapping | Yes | None | Sets retention for sensitive payload records. |
| `forensic.enabled` | Boolean | Yes | None | Enables complete payload records. Set this to match your data-retention requirements. |
| `forensic.max-bytes` | Positive integer, bytes | Yes | None | Sets the byte value used in the forensic retention budget. |
| `forensic.retained-files` | Positive integer | Yes | None | Sets the multiplier used in the forensic retention budget. |

### Retention

Wolf for AI uses SQLite rather than rotating text files. For each record kind and firewall instance,
the JSON-record budget is `max-bytes * (retained-files + 1)`. Wolf for AI removes the oldest records
when their stored JSON exceeds that budget. Database overhead means the budget is not a hard
limit on the physical database file.

The bundled policy uses `10485760` bytes and `5` retained files for public records. It uses
`52428800` bytes and `5` retained files for forensic records. Builds with shared defaults can
supply these values through the common file. They are not parser fallbacks. The
[annotated example](../examples/openclaw-model-api/openclaw-model-api.yaml) sets `forensic.enabled: false`, which overrides the packaged default when inherited.

### Forensic records

With `forensic.enabled: true`, Wolf for AI stores inspected payloads in separate records in the local
SQLite log store. These records can contain prompts, tool inputs, tool results and credentials.
The built-in SQLite dashboard and log-service views show public firewall decisions. When the
log store is available, a `sail collect-logs` bundle includes a backup of the Windows user's full log store,
including records from other workspaces. Follow [Collect log files](../operations/430-logs.md#collect-log-files)
to review the bundle before sharing it.

Set `agent-firewall.logging.forensic.enabled` to `false` to stop collecting new forensic records.
Disabling recording leaves existing forensic records in the database.

### Selectable fields

The `fields` list accepts these names:

```yaml
[runtime_vmid, deployment_id, route, upstream_host, destination_port,
 request_id, network_policy_id, network_purpose, model_protocol,
 guardrail, reason_code, evidence]
```

The `model_protocol` log field contains the selected adapter name. It remains valid when the
older `egress_policies[].model_protocol` policy field is removed.

Required metadata is always retained. It includes time, agent/instance identity, initial VM ID,
direction, target, transport, outcome and blocked status. Field selection applies to public and
forensic metadata. `forensic.enabled` separately controls payload-record creation.

Unknown or repeated field names are rejected. Unselected values become `NULL` in their columns
and are removed from `raw_json`. Select `evidence` to retain proxy destination-resolution details.

For commands and troubleshooting, see [Logs and diagnostics](../operations/430-logs.md).

## Resource limits

Set these fields inside `agent-firewall.limits`. Except for `max-http-body-bytes`, the complete
policy must supply each field. Shared defaults can supply them in builds with that feature.
The setup example gives explicit values for all fields.

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `max-concurrent-connections` | Positive integer | Yes | None | Limits concurrent connections accepted by transparent ingress. |
| `max-handshake-bytes` | Positive integer, bytes | Yes | None | Limits ingress authentication/handshake data. |
| `handshake-timeout-seconds` | Positive number, seconds | Yes | None | Sets the ingress handshake timeout. |
| `max-http-body-bytes` | Positive integer, bytes | No | `8388608` (8 MiB) | Limits inspected model/MCP bodies, including decoded content checks. A model or MCP body whose `Content-Length` is larger is refused before it is read (in audit-only mode it is streamed without inspection and recorded). A body without a declared length is buffered and then checked. It does not limit every package download. |
| `dns-timeout-seconds` | Positive number, seconds | Yes | None | Sets the DNS lookup timeout. |
| `synthetic-mapping-capacity` | Integer, `1` to `131070` | Yes | None | Limits retained synthetic DNS mappings. |
| `synthetic-mapping-max-ttl-seconds` | Positive integer, seconds | Yes | None | Lifetime of synthetic mappings, and the cap on real-DNS address-to-host associations (which otherwise follow the DNS answer's TTL). |
| `max-stream-events` | Positive integer | Yes | None | Limits inspected stream events. Model SSE counts complete data events except `[DONE]`. MCP also counts transport-only event blocks. |
| `max-stream-duration-seconds` | Positive number, seconds | Yes | None | Limits elapsed time checked by the direct MCP streaming callback. It is not a separate deadline for buffered model SSE parsing. |
| `graceful-shutdown-timeout-seconds` | Positive number, seconds | Yes | None | Sets the time allowed for graceful firewall/ingress shutdown. |
| `readiness-loss-timeout-seconds` | Positive number, seconds | Yes | None | Sets how long the supervisor tolerates lost readiness before failing the protected runtime. |

An explicit body limit of `0` or `null` is invalid. It does not select the default.

## Guardrails and pipelines

A guardrail checks traffic for a policy violation. Its `action` sets the response to a
violation. Its `settings` mapping contains controls for that guardrail type. A pipeline is an
ordered list of guardrail IDs. Define each guardrail once. Add its ID to each pipeline that must
run it.

### Fields common to every guardrail

Each item in `agent-firewall.guardrails` accepts these fields:

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `id` | Identifier string | Yes | None | Sets the policy-local name used by pipelines and audit records. The name must be unique. |
| `type` | Identifier string | Yes | None | Selects a built-in guardrail type or an installed extension name. |
| `enabled` | Boolean | Yes | None | Controls whether Wolf for AI constructs and uses this guardrail. Wolf for AI also parses the configuration of disabled guardrails. |
| `action` | `allow`, `audit`, `block`, or `sanitize` | Yes | None | Sets the action for a violation. The guardrail type must support this action. |
| `on-unavailable` | `block` or `disable` | Yes | None | Sets the response to a runtime inspection failure that the built-in guardrail handles. |
| `settings` | Mapping | No | `{}` | Supplies controls for the selected type. Some types require fields in this mapping. |

The `id` and `type` values must match `^[a-z][a-z0-9_-]{0,63}$`. The type names are an open set.
Installed extensions can add types. Built-in types reject unknown settings. An extension
validates its own settings when Wolf for AI constructs it.

The `action` field does not set the result for every clean message. The built-in `regex-pii`
guardrail supports `sanitize`. The built-in `regex-injection`, `tool-allowlist`,
`tool-argument-policy`, and `python-file` guardrails reject `sanitize`. Installed extensions define their supported actions.

For a supported runtime failure, `on-unavailable: block` produces a blocking result. The value
`disable` produces an audit result for that failure. An audit result does not confirm that
inspection completed. Startup and readiness reject unavailable enabled guardrails, including
those with `on-unavailable: disable`. Prepare required scripts and model files before you start
Wolf for AI.

### Pipeline fields

The resolved `agent-firewall.pipelines` mapping requires all four fields. Each contains an
ordered list of guardrail IDs. Empty lists are valid. An empty effective `tool-outbound: []`
runs zero guardrails at that stage. With shared defaults, an empty local list keeps inherited
pipeline IDs. See [pipeline merging](../agent-firewall/610-policy.md#how-hp-wolf-for-ai-builds-the-policy).

To deny every inspected tool call, see [Block all inspected tool calls](../agent-firewall/630-tools.md#block-all-inspected-tool-calls).

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `model-outbound` | Ordered list of guardrail IDs | Yes | None | Inspects agent requests sent to a model provider. This includes recognized conversation history and tool definitions. |
| `model-inbound` | Ordered list of guardrail IDs | Yes | None | Inspects model replies before Wolf for AI delivers them to the agent. |
| `tool-outbound` | Ordered list of guardrail IDs | Yes | None | Inspects identified model-generated executable calls and outgoing direct MCP JSON messages. These messages include `tools/call`. |
| `tool-inbound` | Ordered list of guardrail IDs | Yes | None | Inspects incoming direct MCP messages. These include tool results and tool-list descriptions identified from request context. |

 Each listed ID must name a guardrail that is defined in the policy. An unknown ID is an error. Each enabled guardrail must occur in at least one pipeline. A guardrail can occur in more than one pipeline. Do not list a disabled guardrail or the same ID twice in one pipeline. sail verify does not report these two cases.
Guardrails run in list order. A block stops later ordinary guardrails. Wolf for AI still records the
decision in the audit log. An audit finding does not stop a later guardrail from blocking
traffic. A sanitizer changes the current payload and inspection context. Later guardrails
inspect the changed content.

At the tool boundary, Wolf for AI checks executable values again after sanitization. Model tool calls
must also satisfy the tool schemas declared in the request. These schema checks are separate
from the firewall allowlist.

Tool-specific guardrails skip messages that have no selected tool call. Text guardrails and
custom guardrails can inspect other outgoing MCP messages. Examples include `initialize` and
`tools/list`.

### Prompt injection signatures

The `regex-injection` type checks text against documented Wolf for AI signatures based on OWASP attack
categories. These checks look for selected phrases. They do not provide complete or certified
prompt-injection detection. This type has no YAML field for replacement signature patterns.

Use these fields in the guardrail's `settings` mapping:

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `system-message-action` | `allow`, `audit`, `block`, or `skip` | No | `audit` | Sets the action for matches in system or developer instructions identified by the adapter. |
| `tool-schema-action` | `allow`, `audit`, `block`, or `skip` | No | `audit` | Sets the action for matches in tool-schema text outside separately identified descriptions. |
| `tool-description-action` | `allow`, `audit`, `block`, or `skip` | No | `tool-schema-action` | Sets the action for matches in actual tool and parameter descriptions. If `tool-schema-action` is omitted, its default is `audit`. |
| `tool-description-actions` | Mapping of exact tool names to `allow`, `audit`, `block`, or `skip` | No | `{}` | Overrides the description action for each listed tool. Names must be non-empty and trimmed. |
| `tool-argument-action` | `allow`, `audit`, `block`, or `skip` | No | Guardrail action | Sets the action for matches in identified tool arguments. |
| `tool-result-action` | `allow`, `audit`, `block`, or `skip` | No | Guardrail action | Sets the action for matches in identified tool results. |
| `scan-cache-max-entries` | Integer of at least `0` (excluding Boolean values) | No | `1024` | Limits the number of retained finding sets. The value `0` disables reuse. |
| `scan-cache-ttl-seconds` | Positive integer in seconds (excluding Boolean values) | No | `300` | Sets how long Wolf for AI retains cached findings. |

System and developer instructions often contain commands. For this reason, the default action
for a match in these instructions is `audit`.

The value `skip` prevents scanning of that context. For a signature match, both `allow` and
`audit` let the text continue and record an audit finding. If no signature matches, the result
is `allow`.

For descriptions, Wolf for AI first uses an exact match in `tool-description-actions`. Otherwise, it
uses `tool-description-action`, then `tool-schema-action`, then `audit`. These controls change
injection handling only. They do not change PII inspection, tool authorization, or
declared-schema checks.

Use the tool name on the inspected path. A tool's direct MCP name can differ from its name
exposed to a model. An override applies to every matching tool name inspected by the same
guardrail instance. If that instance is shared across servers or routes, the override applies on
all of those paths.

Adapters supply the role, content category, and tool identity used for inspection. A data field
named `role` or `description` does not give itself a privileged context.

Before matching, Wolf for AI normalizes width and case and removes invisible format characters (Unicode
category Cf, such as zero-width spaces and joiners, word joiners and direction marks) from the
scanned copy, so they cannot split a signature. A second scanned copy also removes combining
accents, maps common Cyrillic and Greek lookalike letters and digits or symbols used as letters
(`0` for `o`, `$` for `s`) to Latin letters, reads joining punctuation (`-`, `_`, `.`) as spaces
and joins single letters separated by spaces (`i g n o r e`). The forwarded text is not changed.
These signatures cover known patterns and some common variations.

For guidance on placing this guardrail in a policy, see
[Configure a prompt-injection check](../agent-firewall/640-guardrails.md#configure-a-prompt-injection-check).

### PII and selected credential detection

The `regex-pii` type uses Presidio's deterministic recognizers. It does not load an NLP
inference engine. It also checks selected API-key patterns. Supported categories are email,
phone, US Social Security number, credit card, and API key. These checks do not detect every
kind of personal or sensitive information.

Wolf for AI also scans a normalized copy of the text: fullwidth and other compatibility forms become
ASCII, digits of other scripts (for example Arabic-Indic) become ASCII digits, and invisible
format characters such as zero-width spaces are removed. A finding in that copy covers the
original characters, so `sanitize` replaces all of them.

Use these fields in the guardrail's `settings` mapping:

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `phone-region` | Supported uppercase phone-region code, such as `US` or `GB` | No | `US` | Selects the region used to recognize national phone-number formats. |
| `scan-cache-max-entries` | Integer of at least `0` (excluding Boolean values) | No | `1024` | Limits cached finding sets. The value `0` disables reuse. SAIL inspects results with more than 256 matches but does not cache them. |
| `scan-cache-ttl-seconds` | Positive integer in seconds (excluding Boolean values) | No | `300` | Sets how long Wolf for AI retains cached findings. |

With `action: sanitize`, Wolf for AI replaces matching text with markers such as `[REDACTED_EMAIL]`,
`[REDACTED_PHONE]`, `[REDACTED_SSN]`, `[REDACTED_CARD]`, and `[REDACTED_API_KEY]`. If the
check cannot safely redact a match, Wolf for AI blocks the traffic in enforcing mode. In
[audit-only mode](#audit-only-mode), Wolf for AI records a would-be block and passes the payload to
any remaining checks without applying a replacement from the failed check.

This type has no configurable entity list. Its general text checks have no system-instruction or
tool-description skip settings. Injection context overrides do not change PII inspection.
Numbers, Boolean values, and `null` do not become text candidates. Thus, these text checks do
not cover numeric sensitive data. Reasoning has a separate [action
setting](#reasoning-inspection).

Both regex guardrails cache detection findings for unchanged text. They do not cache earlier
allow or block decisions. They apply the current context and policy on each evaluation. The
caches are bounded and specific to each guardrail instance. They do not cache JSON parsing or
exclude conversation history from inspection.

### Tool allowlist

The `tool-allowlist` type checks each identified tool name against the policy.

Use these fields in the guardrail's `settings` mapping:

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `default-action` | `allow` or `block` | Yes | None | Controls tools absent from `allowed-tools`. The value `block` applies the guardrail's `action`. |
| `allowed-tools` | List of mappings | No | `[]` | Lists explicitly allowed tools. An empty value (every item commented out) means no tools. |

Each item in `settings.allowed-tools` accepts only this field:

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `id` | Non-empty string | Yes | None | Sets the exact tool name reported by the adapter or MCP helper. Wolf for AI trims names. Matching is case-sensitive. |

For strict allowlisting, set `default-action: block` and `action: block`. With `action: audit`,
an unlisted tool produces an audit finding. Declaring a tool to a model does not add it to this
allowlist.

For direct MCP, this allowlist checks `tools/call` only. To control the server-data methods
`resources/read` and `prompts/get`, set `server-data-action` on the MCP egress policy.

This allowlist checks calls that the agent executes or sends through direct MCP. Provider-hosted
tools do not enter this allowlist or its argument checks. Examples include web search or code
execution performed by the model provider. Provider-run MCP has a separate
[`provider-mcp-action`](#provider-run-mcp) setting.

#### Tool calls in reply text

CrewAI runs a tool from reply text when native tool calling is not available, or when the
provider reports that it does not support tools:

```text
Action: read_file
Action Input: {"path": "/workspace/notes.txt"}
```

For each model reply, in all three model formats, Wolf for AI also reads these lines from the assistant
text. It checks each text part alone and the joined text parts of one message. It uses the
CrewAI rules for the name and the input:

- The name is changed as CrewAI changes it: ASCII, lower case, `camelCase` split, and other
  characters replaced by `_`. For example, `Delete File` and `deleteFile` both become
  `delete_file`. Use these names in `allowed-tools` and in `tool-id`.
- The input is read as a JSON object, or else as a Python literal mapping. If it is neither,
  the arguments are treated as missing, so a `tool-argument-policy` blocks the call
  (`tool_arguments_missing`).
- A `Final Answer:` in the same reply does not cancel the check.

These calls are not declared in the request, so only `tool-allowlist` and `tool-argument-policy`
check them. A finding blocks the whole reply, because Wolf for AI cannot remove a call from the text.
Audit rows have the evidence `tool_call_format: reply_text`. Without either guardrail in
`tool-outbound`, nothing is checked.

CrewAI also runs a tool whose name is more than 85% similar to the requested name. Use
`default-action: block`: then any name that is not listed exactly is blocked. With
`default-action: allow`, a rule for one tool name does not stop a similar name.

Another harness can show the same text without running it. With a strict allowlist, a reply that
only quotes `Action:` and `Action Input:` lines for an unlisted tool is also blocked.

### Tool argument policies

The `tool-argument-policy` type checks selected string arguments.

Use these fields in the guardrail's `settings` mapping:

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `default-action` | `allow` or `block` | Yes | None | Controls a tool with no matching rule. The value `block` applies the guardrail's `action`. |
| `rules` | List of mappings | No | `[]` | Lists rules for individual tool names. An empty value (every item commented out) means no rules. |

Each item in `settings.rules` accepts these fields:

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `tool-id` | Non-empty string | Yes | None |  Selects the tool for this rule. Matching uses trimmed names and is case-sensitive. Duplicate tool IDs are rejected when the firewall starts. sail verify does not report them. |
| `constraints` | Ordered list of mappings | Yes | None | Lists value constraints. An empty list, `[]`, or an empty value is valid and adds no value restrictions for this tool. |

Each item in `settings.rules[].constraints` accepts these fields:

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `pointer` | JSON Pointer beginning with `/` | Yes | None | Selects an exact argument location, such as `/command` or `/items/0/name`. |
| `required` | Boolean | No | `false` | Requires the selected value to exist when set to `true`. A present constrained value must be a string. |
| `allowed-patterns` | List of non-empty regular-expression strings | No | `[]` | Requires at least one match if the list is non-empty. Uses Python regex search. |
| `denied-patterns` | List of non-empty regular-expression strings | No | `[]` | Makes any match a violation. Wolf for AI checks these patterns before allowed patterns. |
| `allowed-path-prefixes` | List of non-empty strings | No | `[]` | Requires the path to be inside at least one prefix if the list is non-empty. See [path prefixes](#path-prefixes). |
| `denied-path-prefixes` | List of non-empty strings | No | `[]` | Makes a path inside any listed prefix a violation. See [path prefixes](#path-prefixes). |
| `maximum-length` | Positive integer in characters, or `null` (excluding Boolean values) | No | `null` | Limits the string length. The value `null` leaves the length unrestricted. |

In a pointer, use `~0` for a literal tilde in a key. Use `~1` for a literal slash. Wolf for AI rejects
invalid `~` escapes. Array indices must use canonical unsigned ASCII decimal notation.
Object-key text is retained exactly.

These constraints check selected string values. They are separate from each tool's JSON Schema
and do not provide generic numeric constraints. A violation applies the guardrail's `action`.

Python regex search does not require a whole-string match. Use anchors, such as `^date$`, when
the whole value must match. `denied-patterns` are compiled with `re.DOTALL`, so `.` also matches
a line break: `curl.*http` matches `curl \` followed by a new line and `http://...`.
`allowed-patterns` keep the default, so `.` stops at a line break and `^ls .*$` does not permit a
second line. To make `.` match line breaks in one pattern, start it with `(?s)`. Python's `$` also
matches before a final line break, so for a value that ends with a line break, the first match
from an allowed pattern must include that line break too: `^[a-z]+$` refuses `ls` followed by a line break, and
`^[a-z]+\n?$` permits it.

For each constraint, all configured checks must pass. Within an allowed-pattern or allowed-prefix
list, at least one item must match. Any denied-pattern or denied-prefix match rejects the value,
even if an allowed item also matches.

#### Path prefixes

`allowed-path-prefixes` and `denied-path-prefixes` compare paths, not text. Before matching, the
argument and each prefix are resolved with POSIX rules, as in the Linux guest: `.`, `..` and
repeated `/` are removed, and a leading `//` means `/`. A prefix matches whole path components,
with or without a trailing `/`: `/home/bromine/Documents` covers itself and
`/home/bromine/Documents/reports`, but not `/home/bromine/DocumentsX` or
`/home/bromine/Documents/../../etc`. Matching is case-sensitive. A relative argument such as
`Documents` never matches an absolute prefix, because its base directory is unknown. The check uses the path text in the tool call without
resolving symbolic links inside the guest.

When a rule has either kind of prefix, Wolf for AI refuses a value whose location is not in its text: a
value that starts with `~`, contains `$` or a backtick (a shell may expand these), starts with a URL
scheme such as `file:` (at least two characters, so a drive letter such as `C:` is not a scheme), or
is a relative path that starts with `..`. The reason code is `tool_argument_path_unresolved`, except
that with `allowed-path-prefixes` most such values are outside every allowed prefix and are refused
first with `tool_argument_not_allowed_path_prefix`. A plain relative path, such as
`notes/today.txt`, stays below the working directory and is checked as before.

For a worked example, see the `read_notes` rule in the
[annotated YAML](../examples/openclaw-model-api/openclaw-model-api.yaml). It combines length,
allowed and denied patterns, and allowed and denied path prefixes. Because symbolic links are not
resolved, the application must still enforce filesystem containment where required.

### Python file guardrails

The `python-file` type runs trusted Python code in the host firewall process.

Use this field in the guardrail's `settings` mapping:

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `path` | Path to an existing `.py` file | Yes | None | Loads the file that contains `evaluate(event)`. |

Relative paths resolve from the directory containing the YAML file that declares the guardrail.
The script must stay inside that file's boundary: the template's own folder for a firewall
template, the `.sail` folder for settings in `.sail/NAME.yaml`, the catalog folder for shared
defaults, or the policy's directory for a standalone policy. An absolute path must also point
inside that boundary. Wolf for AI runs a copy of the script saved when the policy is applied, so after
editing the script, run `sail start --agent NAME --update guardrails`.

This type supports `allow`, `audit` and `block`.
For installation, activation and the event/return contract, see
[Use a local Python guardrail](../agent-firewall/640-guardrails.md#use-a-local-python-guardrail).

A standalone Python guardrail can also have a [version-1 descriptor](../../use-cases/testing-guardrails/guardrails/keyword-check/keyword-check.yaml)
for `sail verify --guardrail`. Its `name`, `entry-point` and `language` describe the companion
script. Use `type: python-file` and `settings.path` to run the script from a firewall policy.

### Installed guardrail extensions

Use an installed guardrail's name as its `type`. Follow the package documentation for its
`settings` and supported actions. An extension can support `sanitize`.

The policy names a type that a package has registered. `sail verify` reports enabled types
without a registered provider. Classifier guardrails require a package that provides the
classifier and documents its settings. Follow [Install a packaged guardrail](../agent-firewall/640-guardrails.md#install-a-packaged-guardrail)
to configure one.

## Provider-run MCP

Provider-run MCP means the model provider contacts an MCP server from its own infrastructure.
Those calls do not pass through the micro-VM's direct MCP connection.

Set `provider-mcp-action` on the model egress policy. It accepts these values:

| Value | Effect |
| --- | --- |
| `block` | Default. Reject recognized provider-MCP delegation before forwarding the model request. |
| `audit` | Permit delegation and record `model_provider_mcp_uninspected`. |

This setting applies only to `purpose: model`. Direct MCP connections use `purpose: mcp` and the
tool pipelines.

With `audit`, Wolf for AI still checks readable text in the model traffic. It cannot apply its usual
per-call tool, argument or PII checks before the provider's remote operation. A later block or
redaction of the result cannot undo that operation.

Anthropic detection includes `mcp_servers`, `mcp_toolset` and recognized MCP content blocks.
Responses detection includes MCP declarations, history/output items and stream events. A
provider can report MCP progress before a final output item is available.

Provider-hosted web search, file search, code execution and image generation are separate
features. Recognized hosted operations can be permitted and recorded as
`model_hosted_tool_used`. They do not pass through the agent tool allowlist or argument checks.
Their readable output can still be checked. Images remain subject to the unreadable-content
action.

## Reasoning inspection

`reasoning-action` belongs in `settings` for `regex-injection` and `regex-pii`. It controls findings in recognized readable provider reasoning.

| Field | Type and values | Required | Default | Effect |
| --- | --- | --- | --- | --- |
| `reasoning-action` | `allow`, `audit`, `block`, `skip`, plus `sanitize` for PII | No | `audit` | Selects the action when that guardrail finds a match in reasoning. |

| Value | Effect |
| --- | --- |
| `audit` | Check the reasoning and record findings without blocking for those findings. |
| `skip` | Do not check reasoning with this guardrail. |
| `allow` | Permit the finding. These built-ins record it as an audit finding. |
| `block` | Block a matching finding. This does not block every reply that contains reasoning. |
| `sanitize` | Use only with PII checks. Redact readable reasoning when it can be changed safely. |

Reasoning can quote an attack while explaining why to reject it. The default action is therefore
`audit`, even when the guardrail's general action is `block` or `sanitize`.

Anthropic signed thinking can be inspected but cannot be rewritten safely. Changing its text
would invalidate its signature. If PII redaction requires an unsafe change, Wolf for AI blocks with
`provider_artifact_not_safely_mutable`. It does not change the signature.

Encrypted or redacted reasoning remains unreadable. The adapter reports an inspection gap, and
`uninspected-content-action` selects its treatment. Recognized reasoning in request history also
uses `reasoning-action`.

## Supported traffic

### Native model formats

An adapter supports specific API formats. A provider adding a field does not automatically make
a new executable or content format inspectable.

| Adapter | Executable formats | Other boundaries |
| --- | --- | --- |
| `openai_chat` | Function entries in `tools` and legacy `functions` and `function_call` | Non-function executable replies are rejected. Unknown declarations do not become supported executable tools. Tool calls written in reply text in the ReAct `Action:` / `Action Input:` format get the tool allowlist and argument checks (see [Tool calls in reply text](#tool-calls-in-reply-text)). Other text formats, such as `<tool_call>` markup, are not recognized as tool calls. |
| `anthropic_messages` | User-defined tools with `input_schema` and supported client families `bash`, `text_editor` and `memory` | Provider-hosted tools and provider-run MCP use separate handling. Images and document uploads can be inspection gaps. |
| `openai_responses` | Function declarations and calls | Hidden history through `previous_response_id`, `conversation`, stored `prompt` or `item_reference` is rejected. `background: true` is rejected. Custom, computer, shell, local-shell, apply-patch and dynamic tool-search executable forms are unsupported. |

Chat audio, images and files can contain data Wolf for AI cannot read. The content action determines
whether identified gaps are audited or blocked. Refusal text can still contain sensitive data
and remains a text inspection surface.

#### Text that guardrails inspect

Besides message text and tool arguments, guardrails also inspect:

| Text | How |
| --- | --- |
| Names, IDs and signatures (`name`, `id`, `tool_call_id`, `signature`), including MCP `_meta` and error data | Read-only. |
| In direct MCP messages, also values under `model`, `role`, `type`, `method`, `object`, `jsonrpc`, `finish_reason` and `stop_reason` | Read-only. MCP messages other than `tools/call` are arbitrary JSON from the client or a third-party server, so these keys do not hide text there. |
| Web image URLs (`http` and `https`) in Chat content | Read-only. The image stays an inspection gap. Wolf for AI does not read `data:` URLs. |
| Adjacent text parts of one message, joined without a separator | Read-only. Wolf for AI retains empty parts and original whitespace. Non-text parts break the run. PII findings count only when they cross a part boundary. |
| Readable metadata from earlier model stream events, when later snapshots replace or remove it | Read-only. The earlier text remains available for inspection without adding fields to the native reply. |
| JSON-encoded tool arguments that use escape sequences such as `\u0040` | Decoded values, read-only, when the plain value is not already in the raw text. |

A `sanitize` check that finds a match in read-only content reports
`provider_artifact_not_safely_mutable`. In enforcing mode it blocks the traffic. In
[audit-only mode](#audit-only-mode), the firewall records the would-be block and continues
with the payload as it was before that check.

### Model streams

Wolf for AI buffers the complete model reply before it delivers that reply to the agent. A streaming
client therefore does not receive provider tokens as they arrive on this path. The exception is
an oversized body with a declared length in audit-only mode: it is recorded and streamed without
inspection, as described under `max-http-body-bytes` above.

If content is unchanged, Wolf for AI preserves the original response bytes. If a guardrail changes
content, the adapter builds a new native stream. Chunk boundaries can change. Text metadata that
would retain removed content, such as text log probabilities, must not restore that content.
Anthropic signature updates replace the previous signature, as in the native SDK. Rebuilding a
stream after redacting other text must preserve the signed thinking and its final signature.

Streams must finish in the form the selected adapter requires:

| Adapter | Required completion |
| --- | --- |
| `openai_chat` | `[DONE]` and a terminal `finish_reason` for each assembled choice. |
| `anthropic_messages` | Completion of started content blocks and `message_stop`. |
| `openai_responses` | A supported terminal response event. Completed and incomplete terminal replies are distinct. |

A missing terminal event or an unsupported event sequence can produce a protocol failure. This
is separate from a configured byte, event or duration limit.

Clients select stream events by their SSE `event:` name. The Anthropic SDKs skip `ping` and
events without a name. Wolf for AI reads the data's `type`. So that both read the same events, an
`anthropic_messages` stream event must have an `event:` name equal to its data `type`, and an
`openai_responses` event that has an `event:` name must match its data `type`. Otherwise the
stream is refused with `model_stream_invalid`.

### Direct MCP

Direct MCP inspection covers supported HTTP JSON messages and Streamable HTTP SSE replies. The
transport also handles bodyless GET, HEAD and DELETE requests. Compressed MCP SSE is rejected.
A request with an `Upgrade` header (for example WebSocket) is refused with `mcp_upgrade_blocked`
in every mode, because frames after an upgrade are not inspected.
Wolf for AI does not inspect local stdio MCP through this HTTP path.

This does not provide complete MCP session ownership or correlation across separate HTTP flows.
Legacy SSE `endpoint` discovery is outside this support boundary. Tool-list description context
needs the matching request ID on the same inspected flow.

MCP streams can be processed while bytes arrive. This differs from buffered model replies. If a
block occurs after streaming starts, Wolf for AI can suppress later bytes instead of replacing the
response with a new HTTP error.

With `opaque-body-action: audit`, a malformed MCP stream can continue by forwarding the
remaining bytes without further content inspection. Use `block` when that loss of inspection
must stop the exchange.

## Recognize a firewall block

The selected adapter returns a block notice in its native JSON or stream format. A model or MCP
block can use HTTP 200. Check the response and its reason code, not only the HTTP status.

Block notices include selected details such as the tool name or content location. They omit the
full evidence because it can contain the sensitive data that caused the block.

Public decision records, sensitive forensic records and runtime debug output are different log
channels. Follow [View firewall events in the dashboard](../operations/dashboards/410-dashboards.md)
for diagnosis. `sail status --agent NAME --agent-firewall` shows firewall state and readiness.
See [Forensic records](#forensic-records) before sharing diagnostic data.

For a proxy startup error, see [Configure an upstream proxy](../agent-firewall/620-network.md#configure-an-upstream-proxy).
For upstream certificate trust failures, see [Trust a corporate TLS-inspection CA](#trust-a-corporate-tls-inspection-ca).

## Extension packages

Discovery reads installed packages from the host Python environment that runs Wolf for AI. Guardrail
providers can also come from the add-on folder that `sail addons` manages. Wolf for AI ignores model
adapters in that folder. For guardrail package installation, upgrades and verification, see
[Install a packaged guardrail](../agent-firewall/640-guardrails.md#install-a-packaged-guardrail).

| Extension | Entry-point group | Policy field |
| --- | --- | --- |
| Model adapter | `sail.agent_firewall.model_adapters` | `model-routes[].adapter` |
| Guardrail | `sail.agent_firewall.guardrails` | `guardrails[].type` |

An installed adapter does not grant access to a host or route. Installing a provider SDK alone
does not register an adapter. A guardrail package defines its own settings and supported
actions.

Extensions run trusted host Python code. They cannot replace a built-in name. A broken or
duplicate model adapter provider can stop discovery and startup, even if the policy does not
select its type. Guardrail providers are imported only when an enabled guardrail uses their
type, so an unused one cannot stop startup.

For the adapter and guardrail extension APIs, see
[Develop and install firewall extensions](../advanced/710-develop-and-install-firewall-extensions.md).

### Use a packaged model adapter

Start with an adapter package that supports your Wolf for AI version. Follow the package provider's
instructions to register it in the host Python environment that runs Wolf for AI. Use the provider's
registered adapter name, supported endpoint and path in `model-routes`. Add the host and port
to the corresponding [egress rule](#network-access).

 Run sail verify --agent NAME after saving the route to check its configuration. sail verify does not check the adapter name, so a misspelled name or an adapter that is not installed is not reported. Follow the firewall workflow to start or update the micro-VM. Then run sail status --agent NAME --agent-firewall. Check that your route is listed under Model Policy Routes with the adapter you expect.


## Older policies

When upgrading to the explicit-route format, replace `egress_policies[].model_protocol` with
`model-routes`. Remove `limits.max_json_depth`. The explicit-route format rejects both old keys.

Apply the changed source policy with
`sail start --agent NAME --update agent-firewall`. The deployment then receives a new effective
policy.

## Generated runtime settings

Wolf for AI adds `runtime` to the generated effective policy. This section contains listener addresses,
VM identity, paths and authentication material. Do not add it to the user policy.
