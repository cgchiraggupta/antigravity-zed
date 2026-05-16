# antigravity-zed

Two approaches for connecting Zed editor to the Antigravity Claude Proxy, so you can use Claude and Gemini models for free inside Zed.

Both approaches share the same prerequisite: the [Antigravity Claude Proxy](https://github.com/badrisnarayanan/antigravity-claude-proxy) must be installed, running on `localhost:8080`, and authorized with a Google account.

## Approaches

### bridge/

Runs a local Node.js server that translates between OpenAI format (which Zed uses for custom OpenAI-compatible providers) and Anthropic format (which the proxy speaks).

```
Zed (OpenAI format) -> bridge (localhost:3001) -> Antigravity (localhost:8080) -> Google Cloud Code
```

Use this if you need to connect Zed's OpenAI-compatible provider path to the proxy, or if you are on an older version of Zed that does not support custom Anthropic API URLs.

### direct/

Points Zed's built-in Anthropic provider directly at the proxy by setting a custom `api_url` in `settings.json`. No extra server, no extra process.

```
Zed (Anthropic format) -> Antigravity (localhost:8080) -> Google Cloud Code
```

Use this on any current version of Zed. It is the simpler setup.

## Which one to use

Read `COMPARISON.md` for a detailed breakdown of the trade-offs.

The short answer: use `direct/` unless you have a specific reason not to.

## Warning

Using the Antigravity proxy may violate Google's Terms of Service. Some users have reported account bans or restrictions. Do not use your primary Google account. Use a secondary or burner account.

## Credits

- [antigravity-claude-proxy](https://github.com/badrisnarayanan/antigravity-claude-proxy) by Badri Narayanan
