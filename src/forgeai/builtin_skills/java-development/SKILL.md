---
name: java-development
description: Java development - building, structuring, and reviewing Java code with Maven or Gradle.
keywords: [java, maven, gradle, junit, jvm, pom, "java project"]
allowed_tools: []
---

# Java development

- Detect the build tool first (`project_info`): `pom.xml` = Maven, `build.gradle*` = Gradle. Prefer the wrapper (`mvnw`, `gradlew`) when present.
- Read the existing code style (packages, naming, Lombok use, null handling) and follow it.
- Prefer small, focused classes; constructor injection; immutable DTOs/records where the Java version allows.
- Check the configured Java version before using newer language features.
- Run the narrowest relevant tests (`mvn -q test -Dtest=ClassName`) and report real output. Do not claim tests passed unless you ran them.
