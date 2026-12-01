---
name: rest-api-design
description: Designing and reviewing REST/HTTP APIs - resources, status codes, validation, pagination, versioning, OpenAPI.
keywords: [rest, api, endpoint, http, openapi, swagger, pagination, status, json, graphql, versioning, controller]
allowed_tools: []
---

# REST API design and review

- Resources are nouns; HTTP verbs carry meaning (GET safe, PUT/DELETE idempotent, POST creates).
- Correct status codes (201 + Location, 204, 400 validation, 401/403, 404, 409, 422, 5xx only for server faults) and one consistent error body.
- Validate input at the boundary; paginate lists (page/size or cursor) with stable ordering; version via path or header.
- Keep the OpenAPI/Swagger spec in sync with code; check authentication/authorization on every route.
- Never return internal exceptions, stack traces or secrets in responses.
