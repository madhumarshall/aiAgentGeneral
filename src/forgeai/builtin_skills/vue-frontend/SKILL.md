---
name: vue-frontend
description: Vue 3 applications - components, composition API, Pinia, Vue Router, Vite, Vitest.
keywords: [vue, vuejs, pinia, vuex, nuxt, composition, vue-router, sfc]
allowed_tools: []
---

# Vue

- Check `package.json` for Vue 2 vs 3 and Vite/Nuxt; use the project's npm scripts for build and tests.
- Prefer the Composition API with `<script setup>`; keep reactivity intact (`ref`/`reactive`, avoid destructuring reactive objects).
- State in Pinia stores; props down, events up; use `computed` rather than watchers for derived values.
- Test with Vitest and Vue Test Utils; assert rendered output and emitted events.
