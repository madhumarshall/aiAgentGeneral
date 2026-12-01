---
name: messaging-integration-tests
description: Writing Java service integrations and integration tests - Kafka, RabbitMQ, JPA/databases, REST clients, Redis, AWS SDK; Testcontainers, @SpringBootTest, MockMvc, WireMock.
keywords: [kafkalistener, kafkatemplate, rabbitlistener, rabbittemplate, testcontainers, springboottest, mockmvc, wiremock, embeddedkafka, webclient, resttemplate, feign, integration-test, consumer, producer, listener]
allowed_tools: []
---

# Spring Boot integrations and integration tests

- First read `pom.xml`/`build.gradle`, the Spring Boot version, existing config (`application.yml`) and package layout; follow the project's style and add only the needed starters (`spring-kafka`, `spring-boot-starter-amqp`, `spring-boot-starter-data-jpa`, ...).
- Kafka: `KafkaTemplate` producer, `@KafkaListener` consumer, typed (de)serializers, explicit `group-id`, error handler with retry/backoff and a dead-letter topic, idempotent processing.
- RabbitMQ: declare `Queue`/`Exchange`/`Binding` beans, `RabbitTemplate` with a JSON message converter, `@RabbitListener`, retry plus dead-letter exchange, manual ack only when needed.
- Config via properties and environment placeholders (`${KAFKA_BOOTSTRAP_SERVERS}`); never hard-code hosts, passwords or keys.
- Integration tests: `@SpringBootTest` with Testcontainers (`@ServiceConnection` on Boot 3.1+) for Kafka/RabbitMQ/Postgres; `@EmbeddedKafka` when Docker is unavailable; MockMvc/WebTestClient for HTTP; WireMock for external APIs. Await async results with Awaitility, never `Thread.sleep`.
- Unit-test business logic separately with Mockito; keep integration tests few and focused on wiring and contracts.
- Verify: `./mvnw -q test` (or `verify` for `*IT` classes) and report the real result; if Docker is not running, say so instead of claiming success.
