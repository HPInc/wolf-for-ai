# Example model adapter package

[Policy and extension examples](../README.md)

This package implements a small example API, not a real provider. It demonstrates how an
external author can implement HP Wolf for AI’spublic adapter interface without changing HP Wolf for AI’ssource.

The request is `{"text": "hello", "stream": false}`. The reply is `{"answer": "hello"}`.
A streamed reply contains one JSON SSE event followed by `[DONE]`.

Build the wheel with `uv build` from this directory. Install the resulting wheel into the host
HP Wolf for AI venv with `uv pip install --python <SAIL-python> <wheel>`, then restart the firewall.
HP Wolf for AI calls the package's zero-argument `create_adapter()` factory, then registers and retains
the returned `example_api` adapter. The factory does not receive or change the registry.
Its policy route is:

```yaml
model_routes:
  - method: POST
    path: /v1/example
    adapter: example_api
```

The example implements the eight-method `ModelProtocolAdapter` interface shipped with this
HP Wolf for AI version. [Extension packages](../../reference/820-agent-firewall-yaml.md#extension-packages)
describes how HP Wolf for AI discovers installed adapters and how a policy route selects one. Copy this
package as a starting point and replace its inspection field checks, envelope extraction, stream
handling, and block format for the real API.
