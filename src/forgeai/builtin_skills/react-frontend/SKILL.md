---
name: react-frontend
description: React frontends - components, hooks, state management, routing, Vite/Next build, Testing Library.
keywords: [react, hooks, jsx, tsx, component, redux, vite, nextjs, next, frontend, useeffect, usestate]
allowed_tools: []
---

# React

- Identify the toolchain (Vite, Next.js, CRA) from `package.json` and config files; use its scripts to build/test.
- Hook rules: dependency arrays in `useEffect`/`useMemo`/`useCallback`, no hooks in conditions, cleanup of subscriptions/timers.
- Look for stale closures, unnecessary re-renders, missing `key` props, state derived from props, uncontrolled/controlled input mixing.
- Keep components small; lift state only as far as needed; avoid prop drilling by context/store when it truly spans the tree.
- Tests: React Testing Library, query by role/text, assert user-visible behaviour rather than implementation details.
- Accessibility: semantic elements, labels, keyboard focus.
