# =========================================================================
# JDogo 2.1 website, docs and playground server, plus the jdogo CLI
# Single stage: copies the jars built by `mvn -q install -DskipTests` (the release workflow builds
# them first). The base image is pinned by digest; Dependabot proposes updates.
# =========================================================================

FROM eclipse-temurin:25-jre-alpine@sha256:69c2a26e9894016e274c880fa542956d005b3755f84db765145185e87405bd89

LABEL org.opencontainers.image.title="JDogo Playground & Context Studio" \
      org.opencontainers.image.description="Efficient Structured Data Serialization & Versioned AI Context Studio" \
      org.opencontainers.image.version="2.1.0" \
      org.opencontainers.image.authors="JDogo Team" \
      org.opencontainers.image.licenses="Apache-2.0"

# Install curl for container health checks
RUN apk add --no-cache curl

# Create non-root system user and group
RUN addgroup -g 1001 jdogo && \
    adduser -u 1001 -G jdogo -s /bin/sh -D jdogo

WORKDIR /app

# Copy executable uber-jars
COPY jdogo-playground/target/jdogo-playground-2.1.0.jar /app/jdogo-playground.jar
COPY sdk/java/jdogo-cli/target/jdogo-cli-2.1.0.jar /app/jdogo-cli.jar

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
