# ForgeAI

A general-purpose, extensible AI CLI agent. You state a goal in natural language; the model decides what to do next
based on tool results and errors, and every action passes through a central policy layer.

```
User goal -> Model decision -> Policy check -> Tool execution (if approved) -> Observation -> Model decision -> ... -> Final answer
```

There is no fixed workflow: tools, skills, hooks and providers are capabilities discovered at runtime.

## Architecture

```
src/forgeai/
  cli.py, cli_ui.py      Typer commands + Rich UI / prompts
  setup_wizard.py        first-run + `forgeai setup` (UI-agnostic, testable)
  runtime.py             wires settings, provider, tools, skills, hooks, policy
  diagnostics.py         `forgeai doctor`
  config/                Settings (preferences) and credentials (kept separate)
  providers/             ModelProvider ABC + OpenAI Responses adapter + registry
  agent/                 AgentRunner loop, usage tracking, prompts, UI protocol
  tools/                 Tool/ToolRegistry, workspace guard, command policy, fs/git/terminal tools
  policies/              PolicyEngine (single enforcement point)
  skills/                SKILL.md discovery, selection, validation, creation
  builtin_skills/        8 bundled skills
  hooks/                 12 lifecycle events, built-in/user/project hooks, trust
  sessions/              redacted JSON sessions
  logging/               redacting log setup
tests/                   mocked-provider test suite (no network/API use)
skills/_template/        template for custom skills
docs/                    skills.md, hooks.md, troubleshooting.md
```

## Getting started (do these in order)

**Step 0 - get the code and make sure Python 3.11+ is installed.** ForgeAI does not ship Python.
```bash
git clone <your-private-repo-url> forgeai && cd forgeai
```

**Step 1 - install (once per machine).** This finds your system Python, creates a virtual environment in the repo
folder, installs ForgeAI into it, runs the free mocked tests and `forgeai doctor`. Pick ONE for your OS:

| OS / shell | Command (from the repo folder) |
|---|---|
| Ubuntu / Debian / WSL / macOS | `bash install.sh` (offers to `apt install` Python if missing; adds a `forgeai` command to `~/.local/bin`) |
| Windows (double-click) | `install.cmd` |
| Windows Git Bash | `bash scripts/setup.sh` |
| Windows PowerShell | `.\scripts\setup.ps1` (if blocked: `powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1`) |

Options: `--no-tests`, `--no-wizard` (setup.ps1: `-NoTests -NoWizard`).

**Step 2 - configure your provider/API key (once).** The installer offers this at the end; to rerun it any time:
```bash
forgeai setup            # Ubuntu/WSL/macOS after install.sh
bash scripts/forgeai.sh setup     # Git Bash on Windows
scripts\forgeai.cmd setup         # cmd / PowerShell on Windows
```
The key is entered masked and stored outside the repo (`~/.forgeai`) or taken from an environment variable.

**Step 3 - use it from any project folder** (that folder becomes the workspace):
```bash
cd ~/my-project
forgeai chat                      # interactive session
forgeai run "Analyze this repository for bugs"
```
On Windows use `bash <repo>/scripts/forgeai.sh chat` or `<repo>\scripts\forgeai.cmd chat`. For a short `forgeai`
command in Git Bash add `alias forgeai='bash <repo>/scripts/forgeai.sh'` to `~/.bashrc`.

`scripts/forgeai.sh` / `forgeai.cmd` are only launchers: if `.venv` is missing they offer to run the installer.
Not committed (recreated by the installer): `.venv/`, `.venv-linux/`, `runtime/`, `user_data/`, `.env`. Your API key
and preferences live in `~/.forgeai`, so nothing secret is pushed.
### Interactive mode (like Copilot CLI)

Start it once, then type prompts. Plain `forgeai` (or `forgeai chat`) opens the REPL:

```bash
cd /c/code/my-project
bash <repo>/scripts/forgeai.sh          # then type:  forgeai> analyze this repo
```
Type `/help` for slash commands. They are local and cost no tokens:

| Command | What it does |
|---|---|
| `/status` | provider/model, **whether an API key was found and from where** (value never shown), mode, workspace, active skills |
| `/usage` | tokens used this session, a cost *estimate* (needs `~/.forgeai/pricing.json`), and where to see credits |
| `/skills` | list skills; `/skills clear` resets the active ones |
| `/skills disable\|enable <name>`, `/tools disable\|enable <name>`, `/plugins [list\|disable\|enable\|remove <name>]` | turn skills, tools and workspace plugins off/on (saved across restarts); MCP servers use `/mcp disable <id>` |
| `/context`, `/compact` | show history size vs. limit; shrink old tool outputs now (free, local). Over the limit, the oldest turns are dropped automatically. `/new` starts fresh |
| `/compact ai` | paid: the model summarizes older history into a short note (asks first) |
| `/undo [list]` | revert the last file change made by ForgeAI's file tools (not shell commands); also `forgeai undo` |
| `/memory [add\|add-global\|forget <id>\|clear]` | long-term notes injected into every prompt (redacted, local `~/.forgeai/memory.json`); the agent can also `remember` with your approval |
| `/knowledge [add <path>\|search <q>\|remove <src>]` | manage the private knowledge base (SQLite FTS5) from chat |
| `AGENTS.md` / `FORGEAI.md` | put project rules in the workspace root; they are added to the system prompt automatically (`project_instructions` setting) |
| Diff preview + streaming | approvals for write/edit/delete show a diff; model text streams live (`stream` setting; OpenAI and OpenAI-compatible only; untested against live APIs) |
| `$<model> your goal` | same as `@<model>` (ALL_CAPS tokens like `$HOME` are ignored) |
| `@<model> your goal` | use another model for that one goal only (e.g. `@gpt-4o-mini explain this`); `/model` alone shows a picker |
| `/cd <folder>` | switch the workspace without restarting; or just put a folder path in your goal and confirm (`analyze C:\code\myapp`) |
| `/<skill-name>` | activate a skill for your next goal only, e.g. `/spring-boot`; or `/spring-boot review the UserService` for one goal |
| `/mcp ...` | MCP servers (see below) |
| `/model [id]`, `/models`, `/mode [ask\|plan\|auto]` | change model / list models / change autonomy |
| `/tools`, `/sessions`, `/config`, `/new`, `/clear`, `/exit` | misc |

`forgeai run "goal"` still works for one-shot use.

**Is my API key picked up?** The banner shows `api-key=found (environment variable OPENAI_API_KEY)` and `/status` repeats it.
ForgeAI reads the key from your process environment, the Windows *user* environment variables, the OS keyring or a `.env`
file, so a key set in another terminal works if it was saved as a Windows user variable (setup option 1) and you open a *new*
terminal. A plain `export` in a different Git Bash window is **not** visible to this one. `setup` is only needed once.

**Credits / balance.** The OpenAI API does not let an API key read the remaining balance (check
https://platform.openai.com/settings/organization/billing/overview). ForgeAI reports the tokens the API returns; add
prices to `~/.forgeai/pricing.json` (`{"gpt-5": {"input": 1.25, "output": 10, "cached_input": 0.125}}`, USD per 1M tokens;
use *your* current prices) to get estimates. Skills are listed in `skills/` (project) and `~/.forgeai/skills` (user);
create your own with `forgeai skills create <name>`.

### Manual installation (what the script does)

```bash
python -m venv .venv
source .venv/Scripts/activate       # Git Bash on Windows (Linux/macOS: .venv/bin/activate)
# PowerShell: .\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"             # add ",keyring" for OS keyring support
forgeai --help
```

Dependencies: typer, rich, pydantic, openai. `keyring` is optional.

### Setting the API key without the wizard

Git Bash (current session only):
```bash
read -rs -p "OpenAI key: " OPENAI_API_KEY; export OPENAI_API_KEY; echo
```
PowerShell (permanent, user-level; open a new terminal afterwards):
```powershell
[Environment]::SetEnvironmentVariable("OPENAI_API_KEY", (Read-Host "Key"), "User")
```
Never paste the key into chat or into project files.

## Skills reference

Skills are instruction bundles (not code). ForgeAI reads only their metadata at task start and loads at most 3 whose
keywords match your goal, so a goal such as "debug the failing Spring Boot tests" pulls in `debugging` + `spring-boot`.
They never grant permissions. Inspect with `forgeai skills inspect <name>`.

| Skill | What it does | Triggered by words like |
|---|---|---|
| `project-analysis` | Understand an unfamiliar repo: structure, entry points, dependencies, build/test setup | analyze, overview, architecture, codebase |
| `debugging` | Reproduce, isolate, find root cause, fix, verify | bug, error, exception, failing, crash |
| `code-review` | Review changes/modules for correctness, security, maintainability | review, audit, pull request, diff |
| `java-development` | Java with Maven/Gradle, JUnit, project layout | java, maven, gradle, junit |
| `spring-boot` | Controllers, services, JPA repositories, config, actuator, testing | spring, jpa, hibernate, application.yml |
| `python-development` | Packaging, typing, pytest, virtual environments | python, pytest, pip, venv |
| `git-workflow` | Inspect history/diffs/branches, prepare commits safely | git, commit, branch, history |
| `javascript-nodejs`, `typescript`, `react-frontend`, `angular-frontend`, `vue-frontend`, `web-basics` | JS/TS, Node.js and frontend work | node, npm, ts, react, angular, vue, css |
| `rest-api-design`, `sql-databases`, `build-tools` | APIs, SQL/NoSQL, Maven/Gradle | rest, openapi, sql, maven, gradle |
| `docker`, `kubernetes`, `ci-cd`, `cloud-iac` | Containers, cluster deployment, pipelines, Terraform | docker, k8s, helm, jenkins, terraform |
| `testing`, `security-review` | Tests and security review | junit, pytest, jest, owasp, secrets |
| `aws-cloud`, `azure-cloud` | AWS and Azure incl. cloud security | aws, azure, iam, keyvault |
| `observability-logs`, `messaging-queues` | Datadog/OpenSearch/Grafana logs; Kafka/RabbitMQ | logs, datadog, kafka, rabbitmq |
| `spring-security`, `file-operations` | Spring Security; create/edit/compare any file type | jwt, oauth2, diff, xlsx, docx |

Extra MCP catalog entries (package names unverified, check with `/mcp catalog`): docker, kubernetes, git, context7, atlassian, sequential-thinking, aws, azure, datadog, opensearch, elasticsearch, grafana, kafka, rabbitmq, semgrep.

## Dynamic capability ladder (when ForgeAI lacks something)

1. `knowledge_search` - your own docs (local RAG).
2. `find_capabilities` / `enable_capability` - catalog MCP server (asks you for hosts/passwords as env vars).
3. `search_mcp_registry` - public MCP registry.
4. `create_python_tool` - the agent writes a Python plugin into `.forgeai/plugins/` (separate process, minimal env, approval every run).
5. `draft_skill` - save reusable guidance.

**Knowledge base (RAG).** `forgeai knowledge add <file-or-folder>`, `knowledge search|list|remove|reindex`. Stored in `~/.forgeai/knowledge.db` (SQLite FTS5/BM25 keyword search, offline, free). Files that look like secrets are skipped. This is retrieval, not model training.

**Vector search (opt-in, may cost money).** `forgeai config set embedding_model text-embedding-3-small` (OpenAI) or `nomic-embed-text` (Ollama, `ollama pull` first), then `forgeai knowledge reindex`. Or just ask the agent - it calls `enable_vector_search` after your approval. Search then fuses keyword and vector ranks; if the embedding call fails it falls back to keywords and says so. Vectors are tagged by model, so changing the model needs a reindex. External vector DBs (Chroma, Qdrant) are available as MCP catalog entries.

**Organisation knowledge.** With the `atlassian`/`aws`/`azure` MCP servers enabled, ask e.g. "learn our deployment runbook from Confluence page X": the agent fetches it and stores a summary with `knowledge_add`; later tasks use `knowledge_search`. Additional skills: `org-knowledge`, `pull-request-analysis`, `refactoring`, `jira-workflow`, `release-deployment`, `performance-tuning`, `architecture-design`.

**Files:** `read_document` (xlsx/docx/csv/json, pdf with `pypdf`) and `compare_files` (files or folders) join the edit/move/copy/delete tools.

**`APIConnectionError`?** The machine cannot reach the provider (VPN, proxy, TLS inspection). Test: `curl -I https://api.openai.com/v1/models`; fix the VPN/proxy (`HTTPS_PROXY`, `SSL_CERT_FILE`) or use Ollama.
| `documentation` | READMEs, API docs, architecture notes, docstrings | docs, readme, javadoc, changelog |

Manage: `forgeai skills list | inspect <name> | create <name> | enable <name> | disable <name> | validate`.
Add your own: `forgeai skills create my-skill` (user scope) or put a `SKILL.md` in `<project>\.forgeai\skills\<name>\`.
Precedence: project > user (`~/.forgeai/skills`) > built-in. Template: `skills/_template/SKILL.md`; details: `docs/skills.md`.

## Images and error screenshots

Attach a screenshot of an error and ForgeAI reads it, finds the cause in your workspace and (per your autonomy mode) fixes and re-runs to verify (the `error-diagnosis` skill).

```
forgeai> /paste                    # screenshot on the Windows clipboard (Win+Shift+S), saved to .forgeai/pastes/
forgeai> /image C:\shots\err.png why does this fail?
forgeai> fix this "C:\shots\err.png"   # image paths typed/dragged into a goal are auto-attached
forgeai run "fix this" --image err.png
```

- Needs a **vision-capable model** (gpt-4o/4.1/5-class, Claude, Gemini, Ollama llava/qwen-vl...). Detection is a name heuristic. If the model has no vision, ForgeAI uses local OCR when the `tesseract` program is installed, otherwise it tells you to switch models (`/model <id>`) and does not run.
- Formats png/jpg/gif/webp, max 5 MB. Only the latest image is re-sent on later steps; images cost more tokens than text.
- Screenshots may contain secrets: they are sent to your model provider. Crop them first.
- Self-healing uses the normal loop with its approval prompts, iteration and token limits; use `/mode auto` for fewer prompts. Not tested against a live vision model.

## Tools reference (what the agent can do)

| Tool | Permission | Purpose |
|---|---|---|
| `list_files`, `read_file`, `search_files`, `file_info` | read | browse, read, grep, stat (inside the workspace only) |
| `write_file`, `edit_file`, `make_dir`, `copy_path`, `move_path` | write | change files (approval in ASK mode) |
| `delete_path` | destructive | always requires explicit approval |
| `git_status`, `git_diff`, `git_log` | read | read-only git |
| `project_info` | read | detect languages/build tools |
| `run_command` | execute | run one program (no shell) with timeout/output cap; strongest approval |
| `report_missing_capability`, `draft_skill` | meta | explain a gap / draft a skill (saved only after you approve) |

`forgeai tools list` and `forgeai tools inspect <name>` show schemas and risk.

## MCP (Model Context Protocol) servers

MCP servers give the agent extra tools (databases, Excel, GitHub, browsers...). ForgeAI has its own small MCP client
(stdio and streamable HTTP, no extra Python dependency). Server tools appear as `mcp_<server>__<tool>` and pass through
the same policy/approval layer as every other tool.

**How it works (interactive mode).** Just ask: `check the database` or `analyze sales.xlsx`.
1. A free local keyword check notices the need. If the server isn't set up, ForgeAI asks *which one* (MySQL, Postgres,
   MongoDB, ... or skip). No model tokens are spent.
2. **You** are asked for host/URL/username/password. The values go into **environment variables** (optionally saved as
   Windows *user* environment variables); `mcp.json` stores only the variable *names*. The model never sees them,
   and they are redacted from logs and sessions.
3. The server starts, its tools are registered, and the agent can use them immediately (even mid-run).
4. If the catalog has no match, the model can call `search_mcp_registry` (official public registry) and propose a server;
   you approve before anything is installed or started.

| Command | Purpose |
|---|---|
| `/mcp` or `forgeai mcp list` | configured servers and status |
| `forgeai mcp catalog` | curated servers: mongodb, mysql, postgres, sqlite, sqlserver, redis, excel, github, fetch, playwright, memory |
| `forgeai mcp search <text>` | search the official MCP registry |
| `forgeai mcp add <id>` | add a catalog server, prompt for its env vars, connect |
| `forgeai mcp configure <id>` | re-enter connection details |
| `forgeai mcp connect <id>` | start it and list tools (connectivity test) |
| `forgeai mcp enable\|disable\|remove <id>` | manage |

Safety: tools with the server's `readOnlyHint` skip approval **only** for catalog servers (`trust_read_hints`); everything
else asks (and always asks in AUTO mode, denied in PLAN). Registry/custom servers are untrusted third-party code; review
them first. MongoDB is started read-only.

Requirements and honesty notes:
- Most servers run via **Node.js (`npx`)**, which is *not* bundled. Install Node LTS (https://nodejs.org). SQLite/SQL Server/fetch
  use `uvx` (`pip install uv`). A missing runner gives a clear message.
- Catalog package names and env vars were written from memory and are **not verified live**; if one is wrong, fix it in
  `~/.forgeai/mcp.json` or use `forgeai mcp search`. The MCP client is tested against a fake server only.
- Windows user env vars apply to *new* terminals; ForgeAI also sets them for the current process.

## Use inside Copilot / Claude Code / Gemini / Codex (no API key)

`cli-bridge/` exposes ForgeAI (and CloudForge, if it sits at `../cloud_agent`) as an MCP server plus instructions, so an
AI CLI you already log into can use the agent's tools and skills. Run `cli-bridge/bridge.sh` for an interactive menu
(agent, CLI, folder). Lean tool profile and on-demand skills keep token cost low. See `cli-bridge/README.md`.

## Token saving

- Slash commands (`/tools`, `/mcp`, `/models`...) and the capability menu are local: **zero tokens**.
- MCP servers start only when the goal mentions them; unused servers add nothing to the prompt.
- The system prompt lists tool names only (schemas go once via the API tools field); MCP tool descriptions are truncated.
- Use `--mode plan` or a small model for exploration; set `max_total_tokens` to cap a run. Local Ollama models cost nothing.

## Hooks reference

Hooks run at lifecycle events (`before_tool_call`, `after_file_write`, `on_agent_stop`, ... 12 total) for validation,
formatting, logging, redaction, test runs and notifications. Built-in: `audit-log` (+3 others). Add your own in
`~/.forgeai/hooks.json` (user) or `<project>\.forgeai\hooks.json` (project; needs `forgeai hooks trust` first).
Example: auto-run lint after every file write:
```json
[{"name": "lint", "event": "after_file_write", "command": ["ruff", "check", "."]}]
```
Commands: `forgeai hooks list | inspect <name> | enable | disable | validate | trust`. Details: `docs/hooks.md`.

## First-run setup

`forgeai setup` (also launched automatically by `forgeai run` when no provider is configured) walks through:
**provider -> masked API-key prompt -> live model list fetched from that provider -> pick a model** -> workspace and
mode -> summary. The model list is a free metadata request (no tokens used); if it fails, a curated fallback list is
shown and labelled as such. You can skip credentials (offline/config mode); `run` then explains that a provider is required.

## Provider and model configuration

- Preferences live in `~/.forgeai/config.json` (override the directory with `FORGEAI_HOME`). No secrets in it.
- `forgeai models list [--discover]` - provider discovery when available, otherwise a curated list (labelled as such).
- `forgeai models set <model>`, `forgeai models show`, `forgeai run -m <model> "..."` for per-run override.

| Provider | Adapter | Key env var | Notes |
|---|---|---|---|
| `openai` | OpenAI SDK, Responses API | `OPENAI_API_KEY` | |
| `anthropic` | Claude Messages API (stdlib HTTP) | `ANTHROPIC_API_KEY` | no streaming/extended thinking |
| `kimi` | OpenAI-compatible (Moonshot) | `MOONSHOT_API_KEY` | `api.moonshot.ai/v1` |
| `deepseek` | OpenAI-compatible | `DEEPSEEK_API_KEY` | |
| `gemini` | OpenAI-compatible endpoint | `GEMINI_API_KEY` | |
| `openrouter` | OpenAI-compatible | `OPENROUTER_API_KEY` | many vendors, one key |
| `ollama` | OpenAI-compatible, local | none | server must be running on `localhost:11434` |
| `openai-compatible` | any URL you give | `OPENAI_COMPATIBLE_API_KEY` | wizard asks for the base URL |

**Local Ollama:** run the server yourself in a separate terminal, then use ForgeAI in another. Setup prints this cheat sheet when you choose Ollama:

| Do this | Command (another terminal) |
|---|---|
| Start server | `ollama serve` (leave open; "address already in use" = already running) |
| Is it running? | `curl http://localhost:11434` -> "Ollama is running" |
| Installed models | `ollama list` |
| Loaded in memory | `ollama ps` |
| Download a model | `ollama pull llama3.1` |
| Unload a model | `ollama stop <model>` |
| Stop whole server | Git Bash: `taskkill //F //IM ollama.exe //IM "ollama app.exe"`; PowerShell: `taskkill /F /IM ollama.exe /IM "ollama app.exe"` |

Optional helpers: `forgeai ollama status|start|stop` (stop only stops a server ForgeAI started). The wizard never starts
Ollama on its own. Use a tool-calling model.

All adapters are covered by mocked unit tests only; none has been exercised against a live service yet, so expect
to report small provider-specific quirks (e.g. models without tool-calling support will not work as agents).
- Parameters (temperature, reasoning effort, ...) are only sent when the model is believed to support them; unsupported
  ones are dropped with a warning. No silent model switching: `fallback_model` is used only if configured, and is disclosed.

## API-key safety

Lookup order: environment variable `OPENAI_API_KEY` -> OS keyring (if installed) -> `~/.forgeai/.env` -> `./.env`.
Preferred: environment variable or keyring. A `.env` file is **plaintext**: anyone with file access (or backups,
sync tools) can read it. `.env` is gitignored. Keys are never printed, logged, stored in sessions, or sent in prompts;
all logs/sessions/hook payloads/tool observations pass through redaction. Never paste keys into chat.

Environment variables: `OPENAI_API_KEY`, `FORGEAI_HOME` (data dir).
(An `.env.example` could not be created in this build environment due to an organization content policy; the above
is the full list.)

## Usage

```powershell
forgeai run "Analyze this Spring Boot repository for bugs"
forgeai run --mode plan "How would you add pagination to the users API?"
forgeai run --mode auto -w C:\code\app "Fix the failing unit tests"
forgeai run --continue "Now add a regression test"
forgeai chat
```

## Command reference

| Command | Purpose |
|---|---|
| `forgeai version` / `--help` | version / help |
| `forgeai doctor` | diagnose Python, packages, config, provider, workspace (no secrets shown) |
| `forgeai setup` | rerun setup wizard |
| `forgeai config [set\|path]` | inspect (redacted) / change settings |
| `forgeai models list\|set\|show` | model discovery and default |
| `forgeai run "goal"` | run the agent (`-m -w --mode -s -c --max-iterations -v`) |
| `forgeai` / `forgeai chat` | interactive REPL (slash commands, on-demand MCP setup) |
| `forgeai mcp list\|catalog\|search\|add\|configure\|connect\|enable\|disable\|remove` | MCP servers |
| `forgeai sessions list\|show <id>\|new` | session management |
| `forgeai skills list\|inspect\|create\|enable\|disable\|validate` | skills |
| `forgeai tools list\|inspect <name>` | tools |
| `forgeai hooks list\|inspect\|enable\|disable\|validate\|trust` | hooks |

## Autonomy / approval modes

- **ASK** (default): approval for writes, commands, network, installs, destructive actions. Prompts show action, target, reason, risk.
- **PLAN**: read-only; the agent presents a plan, nothing that changes state is executed.
- **AUTO**: only inside configured boundaries (`auto_allowed_permissions`, command allowlist). Destructive and network
  actions always ask; sensitive-file reads (.env, *.pem) always ask.

The model, skills and tools cannot self-approve. Ctrl+C cancels a run. Limits: `max_iterations`, `run_timeout_seconds`,
per-tool timeout, output limit, `max_total_tokens` budget, repeated-failure stop.

## Workspace and security model

- Every path argument is resolved against the workspace root; traversal/symlink escapes are hard-denied (not approvable).
- `run_command` runs without a shell, with scrubbed secret-like env vars, timeout and output cap. Shell operators are
  rejected; destructive patterns (`rm -rf`, `sudo`, force-push, `reset --hard`...) are denied; network/install commands
  need approval; configurable allow/denylists.
- Project-level hooks never run until you `forgeai hooks trust` them (hash-pinned; any edit revokes trust). Hooks cannot
  bypass policy.
- Skills are instructions only and cannot expand permissions (`allowed_tools` is advisory).

## Extending

- **Tool**: create a `Tool` (name, description, pydantic input model, permission level, category, function) and register it
  in a `ToolRegistry` (`tools/__init__.py: default_registry`). The loop needs no changes.
- **Skill**: see `docs/skills.md` and `skills/_template/SKILL.md`.
- **Hook**: see `docs/hooks.md`.
- **Provider**: subclass `ModelProvider` (`providers/base.py`) and call `register_provider`.

## Tests

```powershell
python -m pytest -q
ruff check src tests
```

All provider calls are mocked; no API key or network is needed.

## Troubleshooting

See `docs/troubleshooting.md`. Start with `forgeai doctor`.

## Known limitations / roadmap

- All providers above are tested against mocks only (no live API test performed); Anthropic has no streaming/extended thinking.
- No streaming; stateless (`store=False`) so reasoning items are not carried between calls.
- Skill selection is keyword/metadata scoring, not model-driven.
- Cost estimates only if you provide `~/.forgeai/pricing.json`.
- Keyring support is optional and untested.
- Commands run without a shell: Windows built-ins (`dir`, ...) are unavailable; use real executables.
- No MCP integration yet.
- Roadmap: more providers, streaming, MCP, model-driven skill selection, richer git tools.

## Sample session

```
$ forgeai run "Find why tests fail"
Provider: openai   Model: gpt-5   Mode: ASK   Workspace: C:\code\app
Skills: debugging, python-development
Tools: list_files, read_file, search_files, ... (13)
> list_files .            ok  12 entries
> run_command pytest -q   ? Approve (risk: medium)  [y/N] y
                          ok  exit 1, 2 failures
> read_file src\calc.py   ok
> edit_file src\calc.py   ? Approve (risk: medium)  [y/N] y
> run_command pytest -q   ok  exit 0
Final: fixed off-by-one in calc.py. Files changed: src\calc.py. Tests: pytest -q passed.
Usage: 4 model calls, 9,812 tokens
```
