# =========================================================================
# JDogo 2.0 Web Playground & CLI - Production Container Image
# Multi-stage lightweight Alpine-based container
# =========================================================================

FROM eclipse-temurin:17-jre-alpine

LABEL org.opencontainers.image.title="JDogo Playground & Context Studio" \
      org.opencontainers.image.description="Efficient Structured Data Serialization & Versioned AI Context Studio" \
      org.opencontainers.image.version="2.0.0" \
      org.opencontainers.image.authors="JDogo Team" \
      org.opencontainers.image.licenses="Apache-2.0"

# Install curl for container health checks
RUN apk add --no-cache curl

# Create non-root system user and group
RUN addgroup -g 1001 jdogo && \
    adduser -u 1001 -G jdogo -s /bin/sh -D jdogo

WORKDIR /app

# Copy executable uber-jars
COPY jdogo-playground/target/jdogo-playground-2.0.0-SNAPSHOT.jar /app/jdogo-playground.jar
COPY jdogo-cli/target/jdogo-cli-2.0.0-SNAPSHOT.jar /app/jdogo-cli.jar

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
