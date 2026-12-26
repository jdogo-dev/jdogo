#!/usr/bin/env bash
# Builds everything code_graph_check.py needs under ~/.cache/jdogo-code-graph-bench (override: CODE_GRAPH_BENCH).
#   repos/<r>   clean snapshots the agent works in (git archive at the pinned commits, no .git)
#   cg/<r>      a second copy that codegraph indexes (it writes .codegraph/ into its root)
#   graphs/<r>  Graphify code-only graph.json (tree-sitter AST, no LLM, no API key) and COMMIT
#   graphify/   Python 3.12 venv with graphifyy[mcp]==0.9.133
#   codegraph/  @lzehrung/codegraph@3.11.0 installed with Node 22, --ignore-scripts
# Needs: uv, Node 22 (~/.nvm/versions/node/v22.24.0), Node 20 for the JDogo proxy (vendor build in ../jdogo_4_0_live).
set -euo pipefail
GH="$(cd "$(dirname "$0")/../../../.." && pwd)"   # jdogo-github/
B="${CODE_GRAPH_BENCH:-$HOME/.cache/jdogo-code-graph-bench}"
N22="$HOME/.nvm/versions/node/v22.24.0/bin"
declare -A SRC=([proxy]="$GH/jdogo-mcp-proxy" [java]="$GH/jdogo-java")
declare -A REV=([proxy]=a278e5f [java]=a933bc0)
# Phase C: outside repos, shallow clones of one pinned commit under $B/src (parsed only, never built or run)
declare -A EXT=([gson]=google/gson [javalin]=javalin/javalin [express]=expressjs/express [zod]=colinhacks/zod [flask]=pallets/flask)
REV+=([gson]=e44a74aa3147 [javalin]=871827515017 [express]=43fca52d28a4 [zod]=43ef1883df72 [flask]=49943b5a9441)
for r in "${!EXT[@]}"; do
  SRC[$r]="$B/src/$r"
  if ! git -C "$B/src/$r" cat-file -e "${REV[$r]}^{commit}" 2>/dev/null; then
    mkdir -p "$B/src/$r" && git -C "$B/src/$r" init -q && git -C "$B/src/$r" remote add origin "https://github.com/${EXT[$r]}.git" 2>/dev/null || true
    git -C "$B/src/$r" -c core.hooksPath=/dev/null fetch -q --depth 1 origin "$(git ls-remote "https://github.com/${EXT[$r]}.git" | awk -v c="${REV[$r]}" 'index($1,c)==1{print $1; exit}')" || git -C "$B/src/$r" fetch -q --depth 50 origin
  fi
done
REPOS_TO_BUILD="${REPOS_TO_BUILD:-proxy java gson javalin express zod flask}"
mkdir -p "$B"/{repos,cg,graphs,graphify,codegraph}

if [ ! -x "$B/graphify/.venv/bin/graphify" ]; then
  uv venv -q -p 3.12 "$B/graphify/.venv"
  uv pip install -q -p "$B/graphify/.venv/bin/python" "graphifyy[mcp]==0.9.133"
fi
if [ ! -f "$B/codegraph/node_modules/@lzehrung/codegraph/package.json" ]; then
  (cd "$B/codegraph" && PATH="$N22:$PATH" npm init -y >/dev/null && \
   PATH="$N22:$PATH" npm i --ignore-scripts --no-audit --no-fund @lzehrung/codegraph@3.11.0)
fi

if [ ! -f "$B/jdogo/node_modules/jdogo/package.json" ]; then  # jdogo 3.0.3 for the jdogo_code arm's encoder
  mkdir -p "$B/jdogo" && (cd "$B/jdogo" && npm init -y >/dev/null && npm i --no-audit --no-fund jdogo@3.0.3)
fi

for r in $REPOS_TO_BUILD; do
  rm -rf "$B/repos/$r" "$B/cg/$r" "$B/graphs/$r"
  mkdir -p "$B/repos/$r" "$B/graphs/$r"
  git -C "${SRC[$r]}" archive "${REV[$r]}" | tar -x -C "$B/repos/$r"
  cp -a "$B/repos/$r" "$B/cg/$r"
  echo "${REV[$r]}" > "$B/graphs/$r/COMMIT"
  # Graphify writes <out>/graphify-out/; build from the cg copy so the agent's snapshot stays clean
  (cd "$B/cg/$r" && env -u ANTHROPIC_API_KEY -u OPENAI_API_KEY -u GEMINI_API_KEY \
     "$B/graphify/.venv/bin/graphify" extract . --code-only --no-cluster)
  cp -a "$B/cg/$r/graphify-out/." "$B/graphs/$r/" && rm -rf "$B/cg/$r/graphify-out"
done
echo "ready: $B"
