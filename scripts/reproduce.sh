#!/usr/bin/env bash
# Reproduce the published JDogo benchmark figures from the public records, offline.
#
#   scripts/reproduce.sh              clone github.com/jdogo-dev/jdogo into a temporary folder and check it
#   scripts/reproduce.sh --from .     check a local checkout instead (it is cloned too; your files are not touched)
#   scripts/reproduce.sh --docker     the same inside a clean node:22-bookworm container
#   --playground URL                  where step 4 asks for the format comparison (default https://api.jdogo.dev;
#                                     your own: docker run -p 8080:8080 ghcr.io/jdogo-dev/jdogo-studio:<version>)
#   --offline                         skip step 4
#
# No API key and no model call; only step 4 uses the network after setup. Needs git, python3 (3.9+, with venv), node 18+ and npm, or only Docker.
# What it checks, each against the committed file:
#   1. Timestamps and nulls (benchmarks/results/3.0.1/time-nulls): tokens (o200k, cl100k), raw and gzipped bytes and
#      round trips of JDogo, JSON and TOON 4.4.0 on six seeded datasets, written again by today's Python and
#      TypeScript SDKs. Timings are not compared. Prompt lengths are shown when they changed (3.1 made one longer).
#   2. Model benchmark, December 2026 (benchmarks/2026-12): every prompt rebuilt on jdogo 2.4.0, the SDK of that run,
#      must have its recorded SHA-256; the website file models-2026-12.json rebuilt from the call logs must match
#      byte for byte, and so must its copy in benchmarks/evidence.
#   3. Agent and lens rounds (scripts/bench/jdogo_4_0_live/results/rounds): every REPORT.txt regenerated from raw_runs.
#   4. The headline token and size figures: the 200 built-in cases encoded in every format by a JDogo playground must
#      match benchmarks/results/3.0.1/evidence (the file the website renders); prints the 60-payload totals.
# Exit code 0 only if every check passes.
set -euo pipefail

SRC="https://github.com/jdogo-dev/jdogo.git"
REF="main"
DOCKER=0
PLAYGROUND="https://api.jdogo.dev"
while [ $# -gt 0 ]; do
  case "$1" in
    --from) SRC="$(cd "$2" && pwd)"; shift 2 ;;
    --ref) REF="$2"; shift 2 ;;
    --docker) DOCKER=1; shift ;;
    --playground) PLAYGROUND="$2"; shift 2 ;;
    --offline) PLAYGROUND=""; shift ;;
    -h|--help) sed -n '2,24p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

if [ "$DOCKER" = 1 ]; then
  MOUNT=(); ARGS=(--ref "$REF"); if [ -n "$PLAYGROUND" ]; then ARGS+=(--playground "$PLAYGROUND"); else ARGS+=(--offline); fi
  if [ -d "$SRC" ]; then MOUNT=(-v "$SRC:/src:ro"); ARGS+=(--from /src); fi
  exec docker run --rm "${MOUNT[@]}" -v "$(cd "$(dirname "$0")" && pwd)/reproduce.sh:/reproduce.sh:ro" node:22-bookworm \
    bash -c "apt-get update -qq >/dev/null && apt-get install -y -qq python3 python3-venv git >/dev/null && git config --global --add safe.directory '*' && bash /reproduce.sh ${ARGS[*]}"
fi

WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
FAILED=0
pass() { echo "  PASS  $*"; }
fail() { echo "  FAIL  $*"; FAILED=1; }

echo "== Setup (in $WORK)"
git clone -q --depth 1 --branch "$REF" "$SRC" "$WORK/jdogo" 2>/dev/null || git clone -q "$SRC" "$WORK/jdogo"
cd "$WORK/jdogo"
[ "$REF" = main ] || git checkout -q "$REF"
git submodule update --init -q --depth 1 sdk/python sdk/typescript spec 2>/dev/null || git submodule update --init -q sdk/python sdk/typescript spec
echo "  hub $(git rev-parse --short HEAD), python SDK $(git -C sdk/python describe --tags --always), typescript SDK $(git -C sdk/typescript describe --tags --always)"
python3 -m venv "$WORK/venv" && . "$WORK/venv/bin/activate"
pip install -q tiktoken==0.12.0 2>/dev/null || pip install -q tiktoken
pip install -q --target "$WORK/py240" jdogo==2.4.0
(cd "$WORK" && npm init -y >/dev/null && npm install -q --no-audit --no-fund @toon-format/toon@4.4.0 >/dev/null 2>&1)
export TOON_MODULE="$WORK/node_modules/@toon-format/toon/dist/index.mjs" TOON_VERSION=4.4.0
(cd sdk/typescript && npm ci -q --no-audit --no-fund >/dev/null 2>&1 && npm run -s build >/dev/null)

echo "== 1. Timestamps and nulls"
python3 scripts/bench_time_nulls.py --no-java --out "$WORK/time-nulls" >/dev/null
python3 - "$WORK/time-nulls/results.json" benchmarks/results/3.0.1/time-nulls/results.json <<'EOF' || FAILED=1
import json, sys
new, old = (json.load(open(p)) for p in sys.argv[1:3])
bad = 0
for name, d in old["datasets"].items():
    n = new["datasets"].get(name)
    if n is None:
        print(f"  FAIL  {name}: missing"); bad = 1; continue
    for fmt, f in d["formats"].items():
        g = {k: v for k, v in n["formats"].get(fmt, {}).items() if not k.endswith("Ms")}
        f = {k: v for k, v in f.items() if not k.endswith("Ms")}
        if g != f:
            bad = 1; print(f"  FAIL  {name} {fmt}: " + ", ".join(f"{k} {f.get(k)} -> {g.get(k)}" for k in sorted(set(f) | set(g)) if f.get(k) != g.get(k)))
    if d.get("prompt") != n.get("prompt"):
        print(f"  note  {name} prompt: " + ", ".join(f"{k} {d['prompt'].get(k)} -> {n['prompt'].get(k)}" for k in d["prompt"] if d["prompt"].get(k) != n["prompt"].get(k)))
if not bad:
    print(f"  PASS  tokens, bytes and round trips of {len(old['datasets'])} datasets match")
sys.exit(bad)
EOF

echo "== 2. Model benchmark, December 2026"
(
  cd benchmarks/2026-12
  export JDOGO_PY="$WORK/py240"
  cp cases/prompts.jsonl "$WORK/prompts.recorded.jsonl"
  python3 scripts/unpack.py >/dev/null
  mkdir -p prompts && python3 scripts/build_cases.py >/dev/null
  if cmp -s cases/prompts.jsonl "$WORK/prompts.recorded.jsonl"; then pass "$(wc -l < cases/prompts.jsonl) prompts rebuilt with their recorded SHA-256"; else echo "  FAIL  prompts differ from cases/prompts.jsonl"; exit 1; fi
  cp results/site/models-2026-12.json "$WORK/models.recorded.json"
  python3 scripts/export_site.py >/dev/null
  if cmp -s results/site/models-2026-12.json "$WORK/models.recorded.json"; then pass "models-2026-12.json rebuilt byte for byte from the call logs"; else echo "  FAIL  models-2026-12.json differs"; exit 1; fi
  if cmp -s results/site/models-2026-12.json ../evidence/models-2026-12.json; then pass "benchmarks/evidence copy matches"; else echo "  FAIL  benchmarks/evidence/models-2026-12.json differs"; exit 1; fi
) || FAILED=1

echo "== 3. Agent and lens rounds"
B=scripts/bench/jdogo_4_0_live
n=0
for d in "$B"/results/rounds/*/; do
  r="$(basename "$d")"; [ -f "$d/REPORT.txt" ] || continue
  case "$r" in *logs*) ts=logs ;; *) ts=heldout ;; esac
  if TASKSET=$ts python3 "$B/lens_check.py" report --round "$r" 2>/dev/null | cmp -s - "$d/REPORT.txt"; then n=$((n + 1)); else fail "$r: REPORT.txt differs from its raw_runs"; fi
done
pass "$n round reports regenerated from raw_runs"

echo "== 4. Headline token and size figures"
if [ -n "$PLAYGROUND" ]; then python3 scripts/reproduce_transfer.py --playground "$PLAYGROUND" || FAILED=1; else echo "  skipped (--offline)"; fi

echo
if [ "$FAILED" = 0 ]; then echo "All checks passed."; else echo "Some checks failed (see FAIL above)."; fi
exit "$FAILED"
