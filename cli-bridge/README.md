# cli-bridge

Use **ForgeAI** (general) or **CloudForge** (cloud) *inside* an AI CLI you already have (Copilot CLI, Claude Code,
Gemini CLI, Codex). The CLI brings the model and login; the bridge adds the agent's persona, skills and tools. No API key.

```
CLI (model + login) --MCP stdio--> bridge/mcp_server.py --> agent's tool registry + PolicyEngine
```

Lives inside the general-agent repo (`general-agent/cli-bridge`). CloudForge is expected at `../cloud_agent` next to
`general-agent`; otherwise set `CLOUDFORGE_DIR`. Each agent needs its own venv first
(`python -m venv .venv && pip install -e .` in `general-agent` / `cloud_agent`).

## Quick start (Git Bash / Ubuntu)

```bash
cd ~/Agents/general-agent/cli-bridge
./bridge.sh        # no arguments = interactive menu: agent -> CLI (copilot/claude/gemini/codex/standalone) -> folder
```
Pick the agent, then the CLI, then the folder; the agent's instructions, skills and MCP tools are loaded and the CLI starts.
"Standalone" runs the agent's own loop (Groq, OpenAI, Anthropic, Ollama... need a key; entered masked in its setup).

Non-interactive commands:
```bash
./bridge.sh doctor                                   # which CLIs/agents are available
./bridge.sh launch --agent cloud --cli copilot --workspace ~/myproject
```
`launch` = `install` + start the CLI in that folder. To only install: use `install`; to remove: `uninstall`.
Alias: `alias forge-bridge="$HOME/Agents/cli-bridge/bridge.sh"`.

Each agent needs its own venv first (`python -m venv .venv && pip install -e .` in `general-agent` / `cloud_agent`).

## What it writes in the workspace (your existing content is kept; `*.bak` backups)

| CLI | Instructions | Skills | MCP config |
|---|---|---|---|
| copilot | `AGENTS.md` block | `.github/skills/` | `.mcp.json` |
| claude | `CLAUDE.md` block | `.claude/skills/` | `.mcp.json` |
| gemini | `GEMINI.md` block | (none; use `skills_search` tool) | `.gemini/settings.json` |
| codex | `AGENTS.md` block | (none; use `skills_search` tool) | prints a `~/.codex/config.toml` snippet |

Copilot reads workspace `.mcp.json` only after you trust the folder. Skills are also reachable from every CLI through the
`skills_search` / `skill_load` MCP tools.

## Token cost (optimized)

- **Tools:** default `--profile lean` exposes ~15 core tools plus `skills_search`/`skill_load`, with short descriptions and
  compacted schemas (tested: under 12 KB of JSON, well under 70% of `full`). `--profile read` = read-only only, `--profile full` = all.
  Tools outside the profile cannot be called.
- **Skills:** default is on-demand (`skills_search` then `skill_load` loads only the matching skill; 0 startup cost).
  `--skills all` copies them as native `SKILL.md` files for Copilot/Claude (only name + description are loaded at startup).

## Safety model

- Every call goes through the agent's PolicyEngine: workspace boundary, denied tools, PLAN/ASK/AUTO mode (`--mode`).
- Read-only calls run. Write/execute calls need approval: the host CLI shows its own approval prompt (`--host-approves`).
- Actions the agent marks "always ask" (cloud changes, deletes, secrets) are **refused** here. Run them in the standalone
  agent CLI, or set `FORGE_BRIDGE_ALLOW_FORCED=1` to let the host CLI's prompt approve them.
- `meta` tools (create tools, enable MCP servers) are not exposed. Output is redacted. No keys are written anywhere.
- Groq etc. have no agent CLI; use them as providers inside ForgeAI itself.

## Tests

`python -m pytest -q tests` (uses the agents' venvs; real stdio JSON-RPC against both). Tested: handshake, tools/list,
read, boundary deny, forced refusal, install/merge/uninstall. **Not tested** against live Copilot/Claude/Gemini/Codex
sessions; the Claude, Gemini and Codex file formats are written from memory - run `doctor`, try, and adjust if a CLI rejects them.
