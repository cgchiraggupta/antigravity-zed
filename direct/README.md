# antigravity-zed-direct

Use Claude and Gemini models for free inside Zed editor via the Antigravity Claude Proxy — with no bridge server, no extra process, no pm2.

The older approach required running a separate Node.js bridge to translate between OpenAI format (which Zed uses for custom providers) and Anthropic format (which the proxy speaks). This approach skips that entirely by pointing Zed's built-in Anthropic provider directly at the proxy, since the proxy already speaks Anthropic format natively.

## How it works

```
Zed (Anthropic format) → Antigravity Proxy (localhost:8080) → Google Cloud Code
```

Zed has a built-in Anthropic provider that can be pointed at a custom `api_url`. The Antigravity proxy exposes a fully Anthropic-compatible API. They speak the same language, so nothing in between is needed.

## Requirements

- Node.js 18 or later
- Antigravity Claude Proxy installed and running
- A Google account added to the proxy (burner account recommended — see warning below)

## Warning

Using the Antigravity proxy may violate Google's Terms of Service. Some users have reported account bans. Do not use your primary Google account. Use a secondary or burner account instead.

## Step 1 — Install and start the proxy

```bash
npx antigravity-claude-proxy@latest start
```

Verify it is running:

```bash
curl http://localhost:8080/health
```

## Step 2 — Add a Google account

```bash
antigravity-claude-proxy accounts add
```

This opens a browser for OAuth. Once done, the proxy is authorized and ready.

To verify models are available:

```bash
curl http://localhost:8080/v1/models
```

You should see a list like this:

```json
{
  "data": [
    { "id": "claude-sonnet-4-6" },
    { "id": "claude-opus-4-6-thinking" },
    { "id": "gemini-3.1-pro-high" },
    { "id": "gemini-3.1-pro-low" },
    { "id": "gemini-2.5-pro" },
    { "id": "gemini-3-flash" },
    { "id": "gemini-3.1-flash-lite" },
    { "id": "gemini-2.5-flash" },
    { "id": "gemini-2.5-flash-thinking" },
    { "id": "gemini-2.5-flash-lite" },
    { "id": "gemini-3.1-flash-image" }
  ]
}
```

## Step 3 — Configure Zed

Open your Zed settings file:

- macOS: `~/.config/zed/settings.json`
- Linux: `~/.config/zed/settings.json`
- Windows: `%USERPROFILE%\.config\zed\settings.json`

Add or merge the following into your existing settings:

```json
{
  "language_models": {
    "anthropic": {
      "api_url": "http://localhost:8080",
      "available_models": [
        {
          "name": "claude-sonnet-4-6",
          "display_name": "Claude Sonnet 4.6 (Proxy)",
          "max_tokens": 200000
        },
        {
          "name": "claude-opus-4-6-thinking",
          "display_name": "Claude Opus 4.6 Thinking (Proxy)",
          "max_tokens": 200000
        },
        {
          "name": "gemini-3.1-pro-high",
          "display_name": "Gemini 3.1 Pro High (Proxy)",
          "max_tokens": 1000000
        },
        {
          "name": "gemini-3.1-pro-low",
          "display_name": "Gemini 3.1 Pro Low (Proxy)",
          "max_tokens": 1000000
        },
        {
          "name": "gemini-2.5-pro",
          "display_name": "Gemini 2.5 Pro (Proxy)",
          "max_tokens": 1000000
        },
        {
          "name": "gemini-3-flash",
          "display_name": "Gemini 3 Flash (Proxy)",
          "max_tokens": 1000000
        },
        {
          "name": "gemini-3.1-flash-lite",
          "display_name": "Gemini 3.1 Flash Lite (Proxy)",
          "max_tokens": 1000000
        },
        {
          "name": "gemini-2.5-flash",
          "display_name": "Gemini 2.5 Flash (Proxy)",
          "max_tokens": 1000000
        },
        {
          "name": "gemini-2.5-flash-thinking",
          "display_name": "Gemini 2.5 Flash Thinking (Proxy)",
          "max_tokens": 1000000
        },
        {
          "name": "gemini-2.5-flash-lite",
          "display_name": "Gemini 2.5 Flash Lite (Proxy)",
          "max_tokens": 1000000
        },
        {
          "name": "gemini-3.1-flash-image",
          "display_name": "Gemini 3.1 Flash Image (Proxy)",
          "max_tokens": 1000000
        }
      ]
    }
  },
  "agent": {
    "default_model": {
      "provider": "anthropic",
      "model": "claude-sonnet-4-6"
    }
  }
}
```

If you already have content in `settings.json`, merge only the `language_models` and `agent` keys — do not replace the whole file.

You can also run the included setup script instead of editing manually:

```bash
python3 setup.py
```

## Step 4 — Reload Zed

Press `Cmd+Shift+P` (macOS) or `Ctrl+Shift+P` (Linux/Windows), type `zed: reload configuration`, and press Enter.

Open the AI panel in Zed and click the model picker. You will see all proxy models listed under the Anthropic provider.

## Automated setup script

If you want to skip manual editing, `setup.py` patches your `settings.json` automatically without overwriting existing settings.

```bash
python3 setup.py
```

Then reload Zed as described in Step 4.

## After a Mac restart

The proxy runs as a background process. If it stops after a restart:

```bash
acc start
```

Or if you installed via npx:

```bash
npx antigravity-claude-proxy@latest start
```

## Proxy commands

```bash
acc start       # start the proxy in background
acc stop        # stop the proxy
acc restart     # restart the proxy
acc status      # check if the proxy is running
acc ui          # open the web dashboard
```

## Why this is better than the bridge approach

The older method (antigravity-zed-bridge) required:

1. A separate Node.js Express server running as a bridge
2. pm2 to keep it alive across terminal sessions
3. Manual pm2 resurrection after restarts
4. An extra format translation layer (OpenAI to Anthropic)

This approach requires none of that. Zed's built-in Anthropic provider already supports a custom `api_url`. The proxy already speaks Anthropic format. Pointing one at the other is the entire setup.

## Agentic capabilities

When using these models through Zed's Anthropic provider, they have the same agentic capabilities as any other model in Zed — reading files, editing files, running terminal commands, searching the codebase. This is because Zed controls the tool system, not the model provider. As long as the model responds to tool calls correctly, everything works.

Gemini models generally handle Zed's tool-calling format well. Claude via proxy also works. First-token latency is typically 10 to 20 seconds depending on Google Cloud Code server load.

## Credits

- [antigravity-claude-proxy](https://github.com/badrisnarayanan/antigravity-claude-proxy) by Badri Narayanan
