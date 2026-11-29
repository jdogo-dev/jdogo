#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$DIR/../.." && pwd)"

PYTHONPATH="$REPO_ROOT/sdk/python" python3 "$DIR/agent_python.py" | node "$DIR/agent_ts.js"
