"""One interactive launcher: pick agent -> pick CLI -> pick folder -> the agent's skills/tools are loaded and the CLI starts.

    python forge.py            (or ./bridge.sh with no arguments)
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "bridge"))
import bridge  # noqa: E402

CHOICES = [
    ("copilot", "GitHub Copilot CLI  (uses your Copilot login, no API key)"),
    ("claude", "Claude Code         (uses your Claude login, no API key)"),
    ("gemini", "Gemini CLI          (uses your Google login, no API key)"),
    ("codex", "OpenAI Codex CLI    (uses your ChatGPT login, no API key)"),
    ("standalone", "Standalone agent    (its own loop; needs an API key for Groq/OpenAI/Anthropic/Ollama...)"),
]


def pick(title: str, options: list[str], default: int = 1) -> int:
    print(f"\n{title}")
    for i, o in enumerate(options, 1):
        print(f"  {i}) {o}")
    while True:
        raw = input(f"Choose 1-{len(options)} [{default}]: ").strip() or str(default)
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return int(raw)
        print("  Not a valid choice.")


def main() -> int:
    agents = [("general", "ForgeAI    - general workspace/coding agent"), ("cloud", "CloudForge - AWS / Azure / GCP agent")]
    agent = agents[pick("Which agent?", [a[1] for a in agents]) - 1][0]
    labels = [f"{d}  [{'installed' if k == 'standalone' or shutil.which(k) else 'NOT on PATH'}]" for k, d in CHOICES]
    cli = CHOICES[pick("Run it inside which CLI?", labels) - 1][0]
    ws = Path(input(f"\nWorkspace folder [{Path.cwd()}]: ").strip() or Path.cwd()).expanduser().resolve()
    if not ws.is_dir():
        print(f"Not a folder: {ws}")
        return 2

    if cli == "standalone":
        py = bridge._py(bridge.AGENTS[agent]["dir"])
        pkg = bridge.AGENTS[agent]["pkg"]
        print(f"\nStarting {pkg} chat in {ws}. First run opens its setup (choose provider e.g. groq; key is entered masked).")
        return subprocess.call([str(py), "-c", f"from {pkg}.cli import main; main()", "chat", "--workspace", str(ws)])

    if not shutil.which(cli):
        print(f"\n'{cli}' is not installed / not on PATH. Install it first, then rerun.")
        return 2
    print(f"\nLoading {agent} instructions, skills and MCP tools into {ws} ...")
    bridge.cmd_install(type("A", (), {"agent": agent, "cli": cli, "workspace": str(ws)})())
    if cli == "codex":
        input("\nAdd the snippet above to ~/.codex/config.toml (once), then press Enter to start Codex...")
    print(f"\nStarting {cli}. Tip: ask for your goal normally; the agent will use its tools and skills.\n")
    return subprocess.call([shutil.which(cli)], cwd=ws)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")
        sys.exit(130)
