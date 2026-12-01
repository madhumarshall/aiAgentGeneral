---
name: spring-boot
description: Spring Boot applications - configuration, controllers, services, repositories, JPA, testing.
keywords: [spring, "spring boot", springboot, jpa, hibernate, controller, repository, actuator, application.yml]
allowed_tools: []
---

# Spring Boot

- Trace requests as Controller -> Service -> Repository -> Database; confirm each layer in code before concluding.
- Locate config in `application.yml|properties` and profile variants; never print secret values (passwords, client secrets).
- For JPA, find `@Entity` classes, `@Table`/`@Column` mappings and repository query methods before reasoning about SQL.
- Common bug areas: transaction boundaries (`@Transactional`), lazy loading outside a session, missing validation, unchecked Optionals, bean wiring/profile mistakes, N+1 queries.
- Tests: `@SpringBootTest` sparingly; prefer slice tests (`@WebMvcTest`, `@DataJpaTest`) and plain unit tests with mocks.
