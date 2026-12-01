---
name: refactoring
description: Safe refactoring - restructure code without changing behaviour; extract, rename, simplify, remove duplication, modernise.
keywords: [refactor, refactoring, cleanup, restructure, rename, extract, simplify, duplicate, modernize, legacy, technical, debt, smell]
allowed_tools: []
---

# Refactoring

- Establish a safety net first: run existing tests; if coverage is missing, add characterization tests before changing code.
- Small, reversible steps (rename, extract method/class, inline, move); run tests after each step.
- Preserve public behaviour and APIs unless asked; flag any intentional behaviour change.
- Remove dead code and duplication only when confirmed unused (search references first).
- Report what changed, why, and the test results; do not mix refactoring with feature changes.
