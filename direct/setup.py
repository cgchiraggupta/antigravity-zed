#!/usr/bin/env python3
"""
setup.py — patches ~/.config/zed/settings.json to use the Antigravity
Claude Proxy directly as Zed's Anthropic provider.

No bridge server required. Run once, then reload Zed config.

Usage:
    python3 setup.py
"""

import json
import os
import re
import shutil
from datetime import datetime

SETTINGS_PATH = os.path.expanduser("~/.config/zed/settings.json")

PROXY_URL = "http://localhost:8080"

MODELS = [
    {"name": "claude-sonnet-4-6",         "display_name": "Claude Sonnet 4.6 (Proxy)",          "max_tokens": 200000},
    {"name": "claude-opus-4-6-thinking",  "display_name": "Claude Opus 4.6 Thinking (Proxy)",   "max_tokens": 200000},
    {"name": "gemini-3.1-pro-high",       "display_name": "Gemini 3.1 Pro High (Proxy)",         "max_tokens": 1000000},
    {"name": "gemini-3.1-pro-low",        "display_name": "Gemini 3.1 Pro Low (Proxy)",          "max_tokens": 1000000},
    {"name": "gemini-2.5-pro",            "display_name": "Gemini 2.5 Pro (Proxy)",              "max_tokens": 1000000},
    {"name": "gemini-3-flash",            "display_name": "Gemini 3 Flash (Proxy)",              "max_tokens": 1000000},
    {"name": "gemini-3.1-flash-lite",     "display_name": "Gemini 3.1 Flash Lite (Proxy)",       "max_tokens": 1000000},
    {"name": "gemini-2.5-flash",          "display_name": "Gemini 2.5 Flash (Proxy)",            "max_tokens": 1000000},
    {"name": "gemini-2.5-flash-thinking", "display_name": "Gemini 2.5 Flash Thinking (Proxy)",   "max_tokens": 1000000},
    {"name": "gemini-2.5-flash-lite",     "display_name": "Gemini 2.5 Flash Lite (Proxy)",       "max_tokens": 1000000},
    {"name": "gemini-3.1-flash-image",    "display_name": "Gemini 3.1 Flash Image (Proxy)",      "max_tokens": 1000000},
]


def strip_comments(text):
    # Remove // line comments (Zed settings uses JSONC)
    text = re.sub(r"//[^\n]*", "", text)
    # Remove trailing commas before closing braces/brackets
    text = re.sub(r",(\s*[}\]])", r"\1", text)
    return text


def load_settings():
    if not os.path.exists(SETTINGS_PATH):
        print(f"Settings file not found at {SETTINGS_PATH}")
        print("Creating a new one.")
        return {}

    with open(SETTINGS_PATH, "r") as f:
        content = f.read()

    clean = strip_comments(content)

    try:
        return json.loads(clean)
    except json.JSONDecodeError as e:
        print(f"Failed to parse settings.json: {e}")
        print("Aborting to avoid corrupting your settings.")
        raise SystemExit(1)


def backup_settings():
    if not os.path.exists(SETTINGS_PATH):
        return
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = SETTINGS_PATH + f".backup_{ts}"
    shutil.copy2(SETTINGS_PATH, backup_path)
    print(f"Backup created at {backup_path}")


def patch(settings):
    settings.setdefault("language_models", {})

    settings["language_models"]["anthropic"] = {
        "api_url": PROXY_URL,
        "available_models": MODELS,
    }

    settings.setdefault("agent", {})
    settings["agent"]["default_model"] = {
        "provider": "anthropic",
        "model": "claude-sonnet-4-6",
    }

    return settings


def save_settings(settings):
    os.makedirs(os.path.dirname(SETTINGS_PATH), exist_ok=True)
    with open(SETTINGS_PATH, "w") as f:
        json.dump(settings, f, indent=2)


def verify_proxy():
    try:
        import urllib.request
        urllib.request.urlopen(f"{PROXY_URL}/health", timeout=3)
        return True
    except Exception:
        return False


def main():
    print("antigravity-zed-direct setup")
    print("=" * 40)

    print(f"\nChecking proxy at {PROXY_URL}...")
    if verify_proxy():
        print("Proxy is running.")
    else:
        print(f"Warning: Could not reach proxy at {PROXY_URL}")
        print("Make sure the proxy is running before using Zed:")
        print("  npx antigravity-claude-proxy@latest start")
        print("Continuing with settings patch anyway.\n")

    backup_settings()

    settings = load_settings()
    settings = patch(settings)
    save_settings(settings)

    print(f"\nSettings patched at {SETTINGS_PATH}")
    print(f"Proxy URL:     {PROXY_URL}")
    print(f"Models added:  {len(MODELS)}")
    print(f"Default model: claude-sonnet-4-6")
    print("\nNext step: reload Zed config")
    print("  Cmd+Shift+P (macOS) or Ctrl+Shift+P (Linux/Windows)")
    print("  Type: zed: reload configuration")
    print("\nDone.")


if __name__ == "__main__":
    main()
