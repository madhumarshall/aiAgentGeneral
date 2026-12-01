---
name: spring-security
description: Spring Security - authentication, authorization, JWT/OAuth2, method security, CORS/CSRF, secure configuration.
keywords: [spring-security, security, authentication, authorization, jwt, oauth2, oauth, cors, csrf, securityfilterchain, preauthorize, keycloak, login]
allowed_tools: []
---

# Spring Security

- Find the `SecurityFilterChain` bean first: which routes are `permitAll`, which require roles; check ordering of matchers.
- JWT/OAuth2 resource server: validate signature, issuer, audience and expiry; never trust unvalidated claims.
- Use method security (`@PreAuthorize`) for domain rules; BCrypt/Argon2 for passwords (`DelegatingPasswordEncoder`).
- CSRF: keep on for browser sessions, may disable for stateless token APIs; CORS: explicit origins, no `*` with credentials.
- Report secret locations only; keep secrets in env/vault, never in `application.yml`.
