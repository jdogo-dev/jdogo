#!/usr/bin/env bash
# Checks the long-session allowlist in .gitleaks.toml: in a benchmark session file, simulated service names are
# ignored, but a credential-shaped value in the same file is still reported, and the same names elsewhere are reported.
# Runs the pinned gitleaks image on a throwaway git repository. Usage: scripts/ci/test-gitleaks-allowlist.sh
set -euo pipefail
IMAGE="${GITLEAKS_IMAGE:-ghcr.io/gitleaks/gitleaks:v8.30.1@sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f}"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

cp "$ROOT/.gitleaks.toml" "$TMP/.gitleaks.toml"
cd "$TMP"
git init -q
git config user.email ci@example.invalid
git config user.name ci
SESSIONS=scripts/bench/long_session/results/l2/test/sessions.jsonl
mkdir -p "$(dirname "$SESSIONS")" other
# a simulated name list, as in the real records (these matched generic-api-key before the allowlist)
# (built at run time, so this script itself holds no such list)
NAMES="$(python3 -c 'import json; print(json.dumps({"answer": [f"{d}-{r}-{n:05d}" for d, r, n in [("auth", "worker", 122), ("billing", "cron", 118), ("ledger", "api", 20), ("ledger", "cron", 143), ("notify", "api", 76), ("notify", "cron", 153)]]}))')"
# a credential-shaped dummy value, made at run time so this script itself holds no key-like literal. It is the same
# on every run (seeded): a fresh random value was missed about 1 time in 60 (all letters, or an English word inside,
# both of which generic-api-key skips), which failed this check at random. This value is reported by the pinned image.
SECRET="$(python3 -c 'import random,string; r=random.Random(20270101); a=string.ascii_letters+string.digits; print("".join(r.choice(a) for _ in range(31)))')"
DUMMY="{\"note\": \"notify_api_key = $SECRET\"}"
printf '%s\n%s\n' "$NAMES" "$DUMMY" > "$SESSIONS"
printf '%s\n' "$NAMES" > other/sessions.jsonl
git add -A
git commit -q -m fixture

scan() { # prints "file secret" for each finding
  docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$TMP":/repo:ro "$IMAGE" \
    git /repo --config="/repo/$1" --no-banner --no-color --report-format json --report-path /dev/stdout --exit-code 0 2>/dev/null |
    python3 -c 'import json,sys; [print(f["File"], f["Secret"]) for f in json.load(sys.stdin)]'
}

with="$(scan .gitleaks.toml)"
echo "findings with the allowlist:"; echo "$with" | sed 's/^/  /'

fail=0
# the dummy credential in the session file is still found
echo "$with" | grep -q "^$SESSIONS $SECRET$" || { echo "FAIL: dummy credential in the session file not reported"; fail=1; }
# no simulated name in the session file is reported
if echo "$with" | grep -E "^$SESSIONS [a-z]+(-[a-z]+){1,2}-[0-9]{5}$" >/dev/null; then echo "FAIL: a simulated name in the session file was reported"; fail=1; fi
# the same names outside the benchmark path are still reported (the allowlist needs both conditions)
echo "$with" | grep -q "^other/sessions.jsonl " || { echo "FAIL: names outside the benchmark path were not reported"; fail=1; }

# without the long-session allowlist the names in the session file are reported (the fixture really triggers the rule)
python3 - "$TMP/.gitleaks.toml" "$TMP/base.toml" <<'PY'
import sys
s = open(sys.argv[1]).read()
open(sys.argv[2], "w").write(s[:s.index('\n[[allowlists]]\ndescription = "Long-session')] + "\n")
PY
git add base.toml >/dev/null 2>&1 || true
without="$(scan base.toml)"
echo "$without" | grep -E "^$SESSIONS [a-z]+(-[a-z]+){1,2}-[0-9]{5}$" >/dev/null || { echo "FAIL: the fixture does not trigger generic-api-key without the allowlist"; fail=1; }

[ "$fail" = 0 ] && echo "OK: allowlist ignores simulated names only, and only in benchmark session files"
exit "$fail"
