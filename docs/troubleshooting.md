# Troubleshooting

Start with `forgeai doctor`.

| Symptom | Fix |
|---|---|
| "No provider configured" | run `forgeai setup` |
| auth error | check `OPENAI_API_KEY` (env var overrides `.env`); rerun setup |
| model not found | `forgeai models list --discover`, then `forgeai models set <model>` |
| "Denied by policy" path error | the path is outside the workspace; use `-w` |
| command rejected | no shell: run a single program with plain args; see command policy in README |
| project hook not running | `forgeai hooks validate`, then `forgeai hooks trust` |
| run stops early | limit reached (iterations/timeout/budget) or approval denied; see final report stop reason |
| Windows `dir`/`type` fail | they are shell built-ins; use list_files/read_file tools |
| Logs | `~/.forgeai/logs/` (redacted); add `-v` for verbose |
