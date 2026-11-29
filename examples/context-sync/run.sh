#!/usr/bin/env bash
# Two agents, one in Python and one in TypeScript, keep one session in sync through signed deltas.
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

# The signing key is shared out of band, never sent with the envelopes. A fresh one per run.
JDOGO_SYNC_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
export JDOGO_SYNC_KEY

python3 "$DIR/agent_python.py" start "$WORK"
node "$DIR/agent_ts.js" "$WORK"
python3 "$DIR/agent_python.py" finish "$WORK"
