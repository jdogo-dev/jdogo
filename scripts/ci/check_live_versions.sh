#!/usr/bin/env bash
# Compares what is live with what is released, so a deploy that never ran is noticed:
#   - api.jdogo.dev's OpenAPI version and jdogo.dev's footer version = the latest hub release;
#   - jdogo.dev's release feed names the latest @jdogo/mcp-proxy on npm.
# Usage: scripts/ci/check_live_versions.sh [hub-version]   (default: the latest GitHub release of jdogo-dev/jdogo)
set -uo pipefail
API=${API_URL:-https://api.jdogo.dev}
SITE=${SITE_URL:-https://jdogo.dev}

want=${1:-}
if [ -z "$want" ]; then
  want=$(curl -fsS -H "Accept: application/vnd.github+json" ${GH_TOKEN:+-H "Authorization: Bearer $GH_TOKEN"} \
    https://api.github.com/repos/jdogo-dev/jdogo/releases/latest | python3 -c 'import sys,json;print(json.load(sys.stdin)["tag_name"].lstrip("v"))') \
    || { echo "::error::could not read the latest hub release"; exit 2; }
fi
proxy=$(curl -fsS https://registry.npmjs.org/@jdogo%2fmcp-proxy | python3 -c 'import sys,json;print(json.load(sys.stdin)["dist-tags"]["latest"])') \
  || { echo "::error::could not read @jdogo/mcp-proxy from npm"; exit 2; }

fail=0
check() { # name, live, wanted
  if [ "$2" = "$3" ]; then echo "ok    $1: $2"; else echo "::error::$1 is ${2:-unreadable}, the release is $3"; fail=1; fi
}

api=$(curl -fsS -m 20 "$API/api/openapi.json" | python3 -c 'import sys,json;print(json.load(sys.stdin)["info"]["version"])' 2>/dev/null)
check "api.jdogo.dev (OpenAPI version)" "$api" "$want"
echo "      api.jdogo.dev health: $(curl -fsS -m 20 "$API/api/health" 2>/dev/null)"

site=$(curl -fsS -m 20 "$SITE/" | grep -o 'Version [0-9][0-9.]*[0-9]' | head -1 | cut -d' ' -f2)
check "jdogo.dev (footer version)" "$site" "$want"

feed=$(curl -fsS -m 20 "$SITE/releases.xml" 2>/dev/null)
if grep -q "MCP proxy $proxy\b" <<<"$feed"; then
  echo "ok    jdogo.dev release feed names MCP proxy $proxy"
else
  echo "::error::jdogo.dev's release feed has no entry for MCP proxy $proxy (latest on npm)"; fail=1
fi

[ $fail = 0 ] && echo "Live versions match the releases (hub $want, proxy $proxy)."
exit $fail
