# ---- Stage 1: build ----
FROM eclipse-temurin:25-jdk AS build
WORKDIR /workspace
COPY .mvn/ .mvn/
COPY mvnw pom.xml ./
RUN chmod +x mvnw && ./mvnw -B -q dependency:go-offline
COPY src/ src/
RUN ./mvnw -B -q package -DskipTests

# ---- Stage 2: runtime ----
FROM eclipse-temurin:25-jre-alpine AS runtime
WORKDIR /app
RUN apk upgrade --no-cache \
    && addgroup -S appuser && adduser -S -u 1001 -G appuser appuser \
    && mkdir -p /app/data && chown appuser:appuser /app/data
USER appuser
EXPOSE 8080
VOLUME /app/data
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s \
    CMD wget -q -O /dev/null http://127.0.0.1:8080/version || exit 1
ENTRYPOINT ["java", "-jar", "app.jar"]

# CI packages the same JAR that passed the tests and dependency check.
FROM runtime AS ci
COPY target/demo-*.jar app.jar

# A regular docker build still works from a fresh checkout without Maven.
FROM runtime AS standalone
COPY --from=build /workspace/target/*.jar app.jar
