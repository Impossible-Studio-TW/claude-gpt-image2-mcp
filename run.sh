#!/usr/bin/env bash
# Self-bootstrapping launcher for gpt-image2-mcp.
# On first run, creates a Python venv and installs deps.

set -e

DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$DIR/.venv"

# Find a suitable Python (3.10+)
PYTHON=""
for cand in python3.13 python3.12 python3.11 python3.10 python3; do
    if command -v "$cand" >/dev/null 2>&1; then
        VER=$("$cand" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")' 2>/dev/null || echo "0.0")
        MAJOR=${VER%.*}
        MINOR=${VER#*.}
        if [ "$MAJOR" -ge 3 ] && [ "$MINOR" -ge 10 ] 2>/dev/null; then
            PYTHON="$cand"
            break
        fi
    fi
done

if [ -z "$PYTHON" ]; then
    echo "[gpt-image2-mcp] Error: Python 3.10+ required but not found in PATH." >&2
    echo "[gpt-image2-mcp] Install: brew install python@3.12" >&2
    exit 1
fi

# Verify .env exists with OPENAI_API_KEY
if [ ! -f "$DIR/.env" ]; then
    echo "[gpt-image2-mcp] Error: .env file not found." >&2
    echo "[gpt-image2-mcp] Copy .env.example to .env and add your OpenAI API key:" >&2
    echo "[gpt-image2-mcp]   cp '$DIR/.env.example' '$DIR/.env'" >&2
    echo "[gpt-image2-mcp]   echo 'OPENAI_API_KEY=sk-proj-YOUR_KEY' > '$DIR/.env'" >&2
    echo "[gpt-image2-mcp] Get a key at: https://platform.openai.com/api-keys" >&2
    exit 1
fi

# Create venv on first run
if [ ! -d "$VENV" ]; then
    echo "[gpt-image2-mcp] First-time setup: creating venv with $PYTHON..." >&2
    "$PYTHON" -m venv "$VENV"
    "$VENV/bin/pip" install -q --upgrade pip >&2
    "$VENV/bin/pip" install -q -r "$DIR/requirements.txt" >&2
    echo "[gpt-image2-mcp] Setup complete." >&2
fi

exec "$VENV/bin/python" "$DIR/server.py"
