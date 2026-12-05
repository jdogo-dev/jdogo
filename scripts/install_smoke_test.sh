#!/usr/bin/env bash
# Install test for the release artifacts.
#
#   scripts/install_smoke_test.sh build  <dir>   build the wheel, npm tarball and CLI jar into <dir>
#                                                (run from the repository after `mvn install`)
#   scripts/install_smoke_test.sh python <dir>   install only the wheel from <dir> and use it
#   scripts/install_smoke_test.sh node   <dir>   install only the npm tarball from <dir> and use it
#   scripts/install_smoke_test.sh java   <dir>   run only the CLI jar from <dir>
#
# The install steps need nothing from the repository, so CI runs them in clean
# python, node and temurin containers on the files the build job uploaded.
set -euo pipefail

TARGET="${1:?usage: install_smoke_test.sh build|python|node|java <dir>}"
DIR="$(mkdir -p "${2:?artifact directory required}" && cd "$2" && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

one() {  # exactly one file matching the pattern, or fail with a clear message
  local matches=( $1 )
  [[ ${#matches[@]} -eq 1 && -f "${matches[0]}" ]] || { echo "expected one file matching $1, found: ${matches[*]}" >&2; exit 1; }
  echo "${matches[0]}"
}

case "$TARGET" in
  build)
    echo "=== Building release artifacts into $DIR"
    python3 -c "import build" 2>/dev/null || python3 -m pip install --quiet build
    python3 -m build --wheel sdk/python --outdir "$DIR"
    npm ci --prefix sdk/typescript
    npm run build --prefix sdk/typescript
    (cd sdk/typescript && npm pack --pack-destination "$DIR")
    cp "$(one "sdk/java/jdogo-cli/target/jdogo-cli-[0-9]*[0-9T].jar")" "$DIR/"
    ls -l "$DIR"
    ;;

  python)
    echo "=== Python: installing $(basename "$(one "$DIR/jdogo-*.whl")") only"
    python -m venv "$WORK/venv"
    "$WORK/venv/bin/pip" install --quiet --no-index "$(one "$DIR/jdogo-*.whl")"
    cd "$WORK"
    "$WORK/venv/bin/python" - <<'EOF'
import jdogo

data = [{"id": 1, "name": "Item A", "active": True},
        {"id": 2, "name": "Item B", "active": False}]
text = jdogo.encode(data)
assert jdogo.decode(text) == data, text

import jdogo.compute
res = jdogo.compute.run_compute("count where active = true", data)
assert res["ok"] and res["value"] == 1, res

ask = jdogo.ask("How many are active?", data, llm=lambda p: "COMPUTE: count where active = true")
assert ask.answer == 1 and ask.check == "passed", ask

opt = jdogo.optimize(data * 20)
assert jdogo.decode(opt.text) == data * 20, opt.receipt   # JSON is valid JDogo too
print("Python wheel: encode, decode, compute, ask and optimize work")
EOF
    ;;

  node)
    echo "=== Node: installing $(basename "$(one "$DIR/jdogo-*.tgz")") only"
    cd "$WORK"
    npm init -y >/dev/null
    npm install --no-audit --no-fund --offline "$(one "$DIR/jdogo-*.tgz")"
    node - <<'EOF'
const jdogo = require("jdogo");
const assert = require("assert");
const data = [{ id: 1, name: "Item A", active: true }, { id: 2, name: "Item B", active: false }];
const { runCompute } = require("jdogo/compute");
const text = jdogo.encode(data);
assert.deepStrictEqual(jdogo.decode(text), data);
const res = runCompute("count where active = true", data);
assert.ok(res.ok && res.value === 1, JSON.stringify(res));
const opt = jdogo.optimize(Array(20).fill(data).flat());
assert.ok(["jdogo", "json"].includes(opt.receipt.chosen), JSON.stringify(opt.receipt));
console.log("npm package: encode, decode, compute and optimize work");
EOF
    ;;

  java)
    JAR="$(one "$DIR/jdogo-cli-*.jar")"
    echo "=== Java: running $(basename "$JAR") only"
    printf '[{"id":101,"name":"Widget","active":true},{"id":102,"name":"Gadget","active":false}]' > "$WORK/in.json"
    java -jar "$JAR" compact "$WORK/in.json" > "$WORK/out.jdogo"
    java -jar "$JAR" decode "$WORK/out.jdogo" > "$WORK/back.json"
    grep -q "Gadget" "$WORK/back.json" || { echo "round trip lost data:"; cat "$WORK/out.jdogo" "$WORK/back.json"; exit 1; }
    echo "CLI jar: compact and decode round trip works"
    ;;

  *)
    echo "unknown target: $TARGET (use build, python, node or java)" >&2
    exit 1
    ;;
esac
