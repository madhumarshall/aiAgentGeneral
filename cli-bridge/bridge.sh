#!/usr/bin/env bash
# Purpose : Install/launch ForgeAI or CloudForge inside Copilot CLI, Claude Code, Gemini CLI or Codex (no API key).
# Run     : ./bridge.sh doctor | install|launch|uninstall --agent general|cloud --cli copilot|claude|gemini|codex --workspace DIR
# Alias   : alias forge-bridge="$HOME/Agents/cli-bridge/bridge.sh"
set -e
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$HERE/../.venv/bin/python"
[ -x "$PY" ] || PY="$HERE/../.venv/Scripts/python.exe"
[ -x "$PY" ] || PY="python3"
[ $# -eq 0 ] && exec "$PY" "$HERE/forge.py"
exec "$PY" "$HERE/bridge/bridge.py" "$@"
