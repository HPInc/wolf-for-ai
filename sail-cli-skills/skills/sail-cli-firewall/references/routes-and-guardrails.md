# Routes, guardrails and network detail

[Configure and verify the Wolf for AI agent firewall](../SKILL.md)

Write rules against your installed build's schema and verify with `sail verify --agent NAME`. This summarizes the parts most often needed.

## Contents

- [Egress rules and host matching](#egress-rules-and-host-matching)
- [Model routes](#model-routes)
- [Guardrails and pipelines](#guardrails-and-pipelines)
- [What isn't inspected](#what-isnt-inspected)
- [Limits](#limits)

## Egress rules and host matching

Each `egress-policies[]` entry needs `id`, `purpose` (`model`, `mcp`, `package-updates`, `browser`, `generic`), `hosts` and `ports`; `destination-scopes` defaults to `[internet]`. Only `model` and `mcp` get protocol inspection; the rest are network rules.

- Hosts are exact names, `*.suffix` wildcards with at least two labels after `*.` (not `*`, `*.com` or `api*.example.com`), or IPv4 addresses; no URLs or IPv6. The most specific match wins. A trailing dot is significant (`foo.com.` ≠ `foo.com`). Names are normalized, so look-alike spellings of a listed host match it rather than slipping past.
- Scopes: `internet` (public), `internal` (private, carrier-grade NAT, reserved), `host-local` (loopback, link-local including `169.254.169.254`, multicast). A permitted name doesn't permit every address it resolves to; connections are pinned to a checked address.
- The same host and port can't appear in two rules. `upstream-host-rewrites` must name an exact listed host and grants no extra scope.
- `real-dns` returns a real address for listed hosts (some runtimes reject Wolf for AI’s synthetic answers); it grants no access.
- Harness and OS background traffic appears in the logs: model-catalog fetches, reverse-DNS lookups (`*.in-addr.arpa` and `*.ip6.arpa`), and lazy tool downloads. Disable optional harness background fetches where supported (such as automatic model-catalog refreshes), report remaining background traffic separately from the workload, keep it blocked unless needed, and pre-install what the harness would otherwise download.

## Model routes

Each `model` rule needs `model-routes`: `{method: POST, path, adapter}`. Paths are canonical (start with `/`, no query, encoding, `..` or repeated slashes). Adapters:

| Adapter | API | Typical path | Notes |
|---|---|---|---|
| `openai_chat` | Chat Completions | `/v1/chat/completions` | Also matches without `/v1`. |
| `openai_responses` | Responses | `/v1/responses` | Also matches without `/v1`. |
| `anthropic_messages` | Messages | `/v1/messages` | Exact path; requests need `anthropic-version: 2023-06-01`. |

`uninspected-get-paths` lets body-less GETs without a query through, uninspected, such as `/models` for sign-in checks; never list a path that returns prompts or stored replies. An unmatched request is blocked with `model_route_not_allowed`, and the reply names the entry to add. With no model routes, guardrails inspect nothing. Provider-hosted tools (web search, code execution) bypass the tool allowlist; `provider-mcp-action` defaults to `block`. A valid policy doesn't prove the adapter is installed: check `Model Policy Routes` and adapters in readiness output. A wrong route can break the provider's sign-in or token exchange, so test on a disposable VM.

## Guardrails and pipelines

Each `guardrails[]` entry needs `id`, `type`, `enabled`, `action` (`allow`, `audit`, `block`, or `sanitize` where supported) and `on-unavailable` (`block` or `disable`); `settings` are type-specific. The four pipelines `model-outbound`, `model-inbound`, `tool-outbound` and `tool-inbound` are all required (empty lists are fine). Every enabled guardrail must appear in at least one; they run in order and a block stops later ones.

| Type | Use |
|---|---|
| `regex-injection` | Prompt-injection signatures in model and tool text. No `sanitize`. |
| `regex-pii` | Email, phone, SSN, card and API-key patterns; supports `sanitize`. Misses email addresses inside URLs. |
| `tool-allowlist` | Exact, case-sensitive tool names (native calls, MCP `tools/call`, `Action:` text). Start from `status --tools-policy`. |
| `tool-argument-policy` | Per-tool argument rules; regexes search, so anchor them; path-prefix rules. |
| `python-file` | Your `evaluate(event)` function, run in the host firewall with your Windows rights; a broken file blocks readiness. |
| Installed extension | Types from reviewed packages added with `sail addons`. |

Startup refuses unavailable enabled guardrails even with `on-unavailable: disable`. Machine-learning guardrails can take seconds to load; readiness must succeed within about 30 seconds.

## What isn't inspected

Only HTTP/SSE direct MCP is inspected; stdio MCP isn't, and WebSocket upgrades to MCP hosts are refused. Raw TCP to `generic` destinations (for example SSH) is allowed by destination only. Guardrails read text; a program in the guest can still encode data deliberately. After a block, the blocked text stays in the harness history: start a new conversation.

## Limits

`limits` covers connections, handshakes, DNS and streams. Request bodies over `max-http-body-bytes` (8 MiB) are refused when enforcing. Model replies are buffered and inspected before delivery, so tokens don't stream incrementally. Public logging keeps about `max-bytes × (retained-files + 1)` per record kind and instance; `fields` selects optional metadata.
