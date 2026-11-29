#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-python}"

case "$TARGET" in
  python)
    echo "=== Running Python Clean Install Smoke Test ==="
    TMPDIR=$(mktemp -d)
    trap "rm -rf '$TMPDIR'" EXIT

    # Install build tools if missing
    pip install --upgrade pip build >/dev/null 2>&1 || true

    # Build wheel
    python -m build --wheel sdk/python --outdir "$TMPDIR/dist" >/dev/null 2>&1

    # Install in clean temporary environment
    pip install "$TMPDIR/dist"/*.whl

    # Run clean smoke test outside repo
    cd "$TMPDIR"
    python - <<'EOF'
import jdogo

data = [
    {"id": 1, "name": "Item A", "active": True},
    {"id": 2, "name": "Item B", "active": False}
]

encoded = jdogo.encode(data)
assert "@id,name,active" in encoded, f"Unexpected encoded: {encoded}"

decoded = jdogo.decode(encoded)
assert decoded[0]["id"] == 1
assert decoded[1]["name"] == "Item B"

res = jdogo.run_compute("count where active = true", data)
assert res.value == 1, f"Expected 1, got {res.value}"

ask_res = jdogo.ask("count where active = true", data, lambda p: "COMPUTE: count where active = true")
assert ask_res.answer == 1
assert ask_res.check == "passed"

opt = jdogo.optimize(data)
assert opt.receipt["chosen"] in ("jdogo", "json", "toon")

print("✓ Clean Python install smoke test passed")
EOF
    ;;

  node)
    echo "=== Running Node.js / TypeScript Clean Install Smoke Test ==="
    TMPDIR=$(mktemp -d)
    trap "rm -rf '$TMPDIR'" EXIT

    # Build and pack
    npm run build --prefix sdk/typescript >/dev/null 2>&1
    (cd sdk/typescript && npm pack --pack-destination "$TMPDIR") >/dev/null 2>&1

    # Install packed tgz into temp directory
    cd "$TMPDIR"
    npm init -y >/dev/null 2>&1
    npm install ./*.tgz >/dev/null 2>&1

    node - <<'EOF'
(async () => {
  const jdogo = require('jdogo');

  const data = [
    { id: 1, name: "Item A", active: true },
    { id: 2, name: "Item B", active: false }
  ];

  const encoded = jdogo.encode(data);
  if (!encoded.includes('@id,name,active')) {
    console.error('Failed encoding:', encoded);
    process.exit(1);
  }

  const decoded = jdogo.decode(encoded);
  if (decoded[0].id !== 1 || decoded[1].name !== 'Item B') {
    console.error('Failed decoding:', decoded);
    process.exit(1);
  }

  const computeRes = jdogo.runCompute("count where active = true", data);
  if (computeRes.value !== 1 || !computeRes.ok) {
    console.error('Failed runCompute:', computeRes);
    process.exit(1);
  }

  const opt = jdogo.optimize(data);
  if (!['jdogo', 'json', 'toon'].includes(opt.receipt.chosen)) {
    console.error('Failed optimize:', opt);
    process.exit(1);
  }

  console.log('✓ Clean TypeScript / Node.js install smoke test passed');
})();
EOF
    ;;

  java)
    echo "=== Running Java Artifact Smoke Test ==="
    JAR=$(find jdogo-cli/target jdogo-playground/target -name "*.jar" 2>/dev/null | grep -v -e original- -e sources -e javadoc | head -n 1 || true)
    if [[ -z "$JAR" ]]; then
      echo "No pre-built shaded jar found, testing via Maven..."
      mvn -B -o test-compile -pl jdogo-cli >/dev/null 2>&1
      mvn -B -o -pl jdogo-cli package -DskipTests >/dev/null 2>&1
      JAR=$(find jdogo-cli/target -name "*shaded*.jar" | head -n 1)
    fi

    TMPDIR=$(mktemp -d)
    trap "rm -rf '$TMPDIR'" EXIT

    echo '{"id":101,"name":"Widget","active":true}' > "$TMPDIR/input.json"
    java -cp "$JAR" com.jdogo.cli.JDogoCli compact "$TMPDIR/input.json" > "$TMPDIR/output.jdogo"
    java -cp "$JAR" com.jdogo.cli.JDogoCli decode "$TMPDIR/output.jdogo" > "$TMPDIR/decoded.json"

    grep -q "Widget" "$TMPDIR/decoded.json" || {
      echo "Java CLI roundtrip failed"
      exit 1
    }

    echo "✓ Clean Java artifact smoke test passed"
    ;;

  *)
    echo "Unknown target: $TARGET"
    exit 1
    ;;
esac
