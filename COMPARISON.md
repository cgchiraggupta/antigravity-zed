# Comparison: bridge vs direct

Two approaches for connecting Zed editor to the Antigravity Claude Proxy.
This document covers what each one does, how they differ technically, and when you would choose one over the other.

---

## Architecture

### bridge

```
Zed  -->  bridge (localhost:3001)  -->  Antigravity proxy (localhost:8080)  -->  Google Cloud Code
      OpenAI format            Anthropic format                          Google format
```

Zed registers the bridge as an OpenAI-compatible provider. The bridge is a small Express server that receives OpenAI-format requests from Zed, translates them into Anthropic-format requests, forwards them to the proxy, reads the Anthropic SSE stream back, and re-emits it as OpenAI SSE chunks.

### direct

```
Zed  -->  Antigravity proxy (localhost:8080)  -->  Google Cloud Code
      Anthropic format                        Google format
```

Zed's built-in Anthropic provider supports a configurable `api_url`. Setting it to `http://localhost:8080` points Zed directly at the proxy. The proxy already speaks Anthropic format, so Zed and the proxy communicate natively with no translation layer.

---

## What each approach requires

| Requirement              | bridge                          | direct                     |
|--------------------------|---------------------------------|----------------------------|
| Extra server process     | Yes — Node.js Express on :3001  | No                         |
| Process manager          | Yes — pm2 recommended           | No                         |
| npm install              | Yes                             | No                         |
| Manual restart after reboot | Yes — pm2 resurrect or acc start | Only the proxy itself   |
| Python                   | No                              | Yes — for setup.py only    |
| Zed version requirement  | Any version with OpenAI-compatible provider | Any current version |

---

## Setup complexity

### bridge setup steps

1. Start the Antigravity proxy
2. Add a Google account to the proxy
3. Clone the bridge repository
4. Run `npm install`
5. Install pm2 globally
6. Start the bridge with pm2
7. Save pm2 process list
8. Add OpenAI-compatible provider config to Zed settings.json
9. After every Mac restart: run `acc start` then `pm2 resurrect`

### direct setup steps

1. Start the Antigravity proxy
2. Add a Google account to the proxy
3. Run `python3 setup.py` (or manually edit settings.json)
4. Reload Zed config
5. After every Mac restart: run `acc start`

---

## Format translation

The bridge approach introduces a translation layer. The bridge converts:

- OpenAI `messages` array (with `role: system` handled separately) into Anthropic `messages` + `system`
- OpenAI streaming chunks (`chat.completion.chunk`) into Anthropic SSE events (`content_block_delta`)
- Anthropic SSE events back into OpenAI SSE chunks on the return path

This translation works for basic chat. However it has limitations:

- Tool calls (function calling) are not translated. The bridge only handles `text_delta` events and strips thinking blocks.
- If Zed sends structured tool call payloads in OpenAI format, the bridge does not forward them. This means agentic features — file editing, terminal access, codebase search — do not work through the bridge.

The direct approach has no translation layer. Zed sends Anthropic-format requests including full tool call payloads, and the proxy receives them as-is. Agentic tool calling works the same as it does with a paid Anthropic API key.

---

## Agentic capabilities in Zed

Zed's agent system (reading files, editing files, running terminal commands, searching the codebase) works by sending tool call requests to the model and processing the structured tool responses. This requires the full Anthropic messages API format including tool definitions and tool use blocks.

| Capability               | bridge          | direct          |
|--------------------------|-----------------|-----------------|
| Basic chat               | Yes             | Yes             |
| Inline assistant         | Yes             | Yes             |
| File editing (agentic)   | No              | Yes             |
| Terminal access (agentic)| No              | Yes             |
| Codebase search (agentic)| No              | Yes             |
| Tool calling             | No              | Yes             |

The bridge was built before it was known that Zed's Anthropic provider accepts a custom `api_url`. At the time, the OpenAI-compatible provider path was the only available option for custom endpoints in Zed.

---

## Latency

Both approaches route through the same backend — Google Cloud Code via the Antigravity proxy — so the upstream latency is the same. First-token latency is typically 10 to 20 seconds depending on Google Cloud Code server load and context length.

The bridge adds a negligible amount of local processing time (JSON parsing and re-serialization of SSE events). This is not a meaningful difference in practice.

---

## Process management overhead

The bridge requires a persistent server process. Without pm2 or an equivalent process manager, the bridge stops when the terminal session ends. pm2 keeps it running but adds its own overhead and requires manual resurrection after a system restart.

The direct approach has no persistent process. Zed connects to the Antigravity proxy directly. The only process that needs to stay running is the proxy itself, which is already managed by its own background daemon (`acc start`).

---

## When to use bridge

- You are running an older version of Zed that does not support custom `api_url` for the Anthropic provider.
- You are integrating a different client that only speaks OpenAI format and cannot be configured to use Anthropic format.
- You want a translation layer as a reference for understanding how Anthropic and OpenAI streaming formats differ.

---

## When to use direct

- You are on any current version of Zed.
- You want agentic capabilities (file editing, terminal, codebase search).
- You want a simpler setup with fewer moving parts.
- You do not want to manage a separate server process.

---

## Summary

The bridge approach was a reasonable workaround when the direct path was not known or available. It solves a real problem — Zed defaulting to OpenAI format for custom providers — by adding a translation layer.

The direct approach works because Zed's built-in Anthropic provider has a configurable `api_url` that most people do not know about. Pointing it at the proxy removes the translation layer entirely, enables full agentic tool calling, and eliminates the need for a separate server process.

Both are documented here because the bridge approach is useful as a pattern and may apply to other clients or setups where only OpenAI format is supported.
