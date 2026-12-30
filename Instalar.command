#!/bin/sh
cd "$(dirname "$0")" || exit 1
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
if command -v uv >/dev/null 2>&1; then
    uv run --no-project --script install.py
elif command -v python3 >/dev/null 2>&1; then
    python3 -B install.py
else
    echo "Instale uv em https://docs.astral.sh/uv/ e tente novamente."
    exit 1
fi
