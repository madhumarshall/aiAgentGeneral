---
name: typescript
description: TypeScript projects - tsconfig, strict typing, type errors, generics, build and lint setup.
keywords: [typescript, ts, tsc, tsconfig, types, generics, interface, eslint, tsx]
allowed_tools: []
---

# TypeScript

- Inspect `tsconfig.json` (strict, target, module, paths) before judging type errors.
- Fix root causes of type errors; avoid `any`, `as` casts and `@ts-ignore` unless justified in a comment.
- Run `npx tsc --noEmit` and the project's lint script to verify changes.
- Model data with interfaces/types and narrow unions with type guards instead of casting.
