---
name: javascript-nodejs
description: JavaScript and Node.js backend/tooling - npm, modules, async code, Express/NestJS APIs, testing with Jest/Vitest.
keywords: [javascript, node, nodejs, npm, yarn, pnpm, express, nestjs, jest, vitest, package.json, async, promise]
allowed_tools: []
---

# JavaScript / Node.js

- Read `package.json` first: scripts, `type` (module/commonjs), engines, dependencies; note the lockfile (npm/yarn/pnpm) and use the matching tool.
- Run the project's own scripts (`npm test`, `npm run lint`, `npm run build`) rather than guessing commands.
- Check async correctness: missing `await`, unhandled promise rejections, callbacks mixed with promises, error middleware order in Express.
- Never print `.env` values; read config through `process.env` usage sites and document variable names only.
- Prefer small fixes; do not upgrade dependencies or change the lockfile unless asked.
