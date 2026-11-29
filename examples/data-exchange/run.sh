#!/usr/bin/env bash
# A Spring Boot service with jdogo-spring-boot-starter and a Python client exchanging orders.
# Needs the Java modules installed first: mvn -q install -DskipTests
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$DIR/../.." && pwd)"
PORT="${PORT:-8089}"
WORK="$(mktemp -d)"
SERVER_PID=""
cleanup() { [[ -n "$SERVER_PID" ]] && kill "$SERVER_PID" 2>/dev/null; rm -rf "$WORK"; }
trap cleanup EXIT

cd "$REPO_ROOT"
echo "Building the Spring Boot service (jdogo-examples)..."
mvn -B -q -o -pl jdogo-examples compile dependency:build-classpath -Dmdep.outputFile="$WORK/cp.txt" > "$WORK/build.log" 2>&1 \
  || { cat "$WORK/build.log"; echo "build failed; run 'mvn -q install -DskipTests' first"; exit 1; }

java -cp "$(cat "$WORK/cp.txt"):jdogo-examples/target/classes" com.jdogo.example.DataExchangeServer "$PORT" > "$WORK/server.log" 2>&1 &
SERVER_PID=$!

for _ in $(seq 60); do
  curl -sf "http://localhost:$PORT/health" >/dev/null 2>&1 && break
  kill -0 "$SERVER_PID" 2>/dev/null || { cat "$WORK/server.log"; echo "the service exited"; exit 1; }
  sleep 0.5
done
curl -sf "http://localhost:$PORT/health" >/dev/null || { cat "$WORK/server.log"; echo "the service did not start"; exit 1; }

python3 "$DIR/client.py" "http://localhost:$PORT"
