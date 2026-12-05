# =========================================================================
# JDogo playground API server (API only; the website is jdogo-dev/jdogo-website), plus the jdogo CLI
# Single stage: copies the jars built by `mvn -q install -DskipTests` (the release workflow builds
# them first). The base image is pinned by digest; Dependabot proposes updates.
# =========================================================================

FROM eclipse-temurin:17-jre-alpine@sha256:2b4113ae80e31f103b284dd3bc3e008add670cf8555417b5b289fa1128f2f0a3

LABEL org.opencontainers.image.title="JDogo Playground API" \
      org.opencontainers.image.description="Efficient Structured Data Serialization & Versioned AI Context Studio" \
      org.opencontainers.image.version="3.0.0-SNAPSHOT" \
      org.opencontainers.image.authors="JDogo Team" \
      org.opencontainers.image.licenses="Apache-2.0"

# Apply Alpine security updates published after the base image was built (the Jenkins Trivy gate
# fails on fixed HIGH/CRITICAL OS findings), and install curl for container health checks
RUN apk upgrade --no-cache && apk add --no-cache curl

# Create non-root system user and group
RUN addgroup -g 1001 jdogo && \
    adduser -u 1001 -G jdogo -s /bin/sh -D jdogo

WORKDIR /app

# Copy executable uber-jars
COPY jdogo-playground/target/jdogo-playground-3.0.0-SNAPSHOT.jar /app/jdogo-playground.jar
COPY sdk/java/jdogo-cli/target/jdogo-cli-3.0.0-SNAPSHOT.jar /app/jdogo-cli.jar

# Setup permissions
RUN chown -R jdogo:jdogo /app

USER jdogo

# Playground HTTP Port
EXPOSE 8090

# Health check against built-in health endpoint
HEALTHCHECK --interval=15s --timeout=5s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:8090/api/health || exit 1

ENV PORT=8090
ENV JVM_OPTS="-Xms64m -Xmx512m -XX:+UseG1GC -XX:+ExitOnOutOfMemoryError"

ENTRYPOINT ["sh", "-c", "java $JVM_OPTS -jar /app/jdogo-playground.jar ${PORT}"]
