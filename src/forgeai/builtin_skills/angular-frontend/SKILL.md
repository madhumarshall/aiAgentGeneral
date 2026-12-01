---
name: angular-frontend
description: Angular applications - modules/standalone components, services, RxJS, routing, forms, Angular CLI, Karma/Jest tests.
keywords: [angular, rxjs, ngmodule, ng, observable, directive, ngrx, angular.json, standalone]
allowed_tools: []
---

# Angular

- Read `angular.json`, `package.json` and the Angular version; use `ng build`, `ng test`, `ng lint` through npm scripts.
- RxJS: unsubscribe or use `async` pipe / `takeUntilDestroyed`; avoid nested subscribes (use switchMap/mergeMap).
- Prefer standalone components and `OnPush` change detection in new code when the project already does.
- Typed reactive forms; keep business logic in services, not templates.
- Check HTTP interceptors, guards and environment files for API URLs; never print secrets.
