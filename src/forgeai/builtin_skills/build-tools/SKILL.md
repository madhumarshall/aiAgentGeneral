---
name: build-tools
description: Java build tooling - Maven and Gradle builds, dependencies, profiles, multi-module projects, build failures.
keywords: [maven, gradle, pom, pom.xml, build.gradle, mvn, dependency, dependencies, multimodule, profile, jar, war]
allowed_tools: []
---

# Maven / Gradle

- Use the wrapper (`./mvnw`, `./gradlew`) when present. Read `pom.xml`/`build.gradle` for modules, parent, profiles and plugin versions.
- Build failures: read the first `ERROR`; `mvn -q -DskipTests compile` isolates compile from test problems; `mvn dependency:tree` for conflicts.
- Don't change dependency versions or add repositories without being asked; mention vulnerable or duplicate versions you notice.
