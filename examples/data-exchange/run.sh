#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$DIR/../.." && pwd)"
PORT=8089

echo "Building and launching Spring Boot / JDogo Data Exchange server..."
mvn -B -o -pl jdogo-examples test-compile >/dev/null 2>&1
mvn -B -o -pl jdogo-examples dependency:build-classpath -Dmdep.outputFile=/tmp/jdogo_examples_cp.txt >/dev/null 2>&1
CP="$(cat /tmp/jdogo_examples_cp.txt):$REPO_ROOT/jdogo-examples/target/classes"

java -cp "$CP" com.jdogo.example.DataExchangeServer "$PORT" &
SERVER_PID=$!
trap "kill -9 $SERVER_PID 2>/dev/null || true" EXIT

for i in $(seq 30); do
  if curl -sf "http://localhost:$PORT/health" >/dev/null 2>&1; then
    break
  fi
  sleep 0.3
done

PYTHONPATH="$REPO_ROOT/sdk/python" python3 "$DIR/client.py" "http://localhost:$PORT"
