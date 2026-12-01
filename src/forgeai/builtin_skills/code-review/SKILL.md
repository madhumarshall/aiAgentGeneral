---
name: code-review
description: Code review - find correctness, security, and maintainability problems in changes or modules.
keywords: [review, "code review", audit, "pull request", pr, diff, quality]
allowed_tools: []
---

# Code review

- Start from `git_diff` / `git_status` when reviewing changes; otherwise read the target files.
- Report only issues you can support with evidence from the code: bugs, security flaws, data-loss risks, concurrency, error handling, missing tests.
- Give file path + line, why it matters, and a concrete fix. Skip pure style nitpicks unless asked.
- Separate confirmed problems from suspicions. Do not modify files during a review unless asked.
