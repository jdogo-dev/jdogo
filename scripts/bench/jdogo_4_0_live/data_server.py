#!/usr/bin/env python3
"""A stdio MCP server that serves one workload's data as compact JSON text.

    python3 data_server.py <workload>      # STEP_FILE (optional): the polling step, written by the runner per turn
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workloads  # noqa: E402

WORKLOAD = sys.argv[1]
if WORKLOAD.startswith("h_"):  # the held-out set (heldout.py)
    import heldout as workloads  # noqa: E402,F811
STEP_FILE = os.environ.get("STEP_FILE")


def step():
    try:
        return int(Path(STEP_FILE).read_text().strip()) if STEP_FILE else 1
    except (OSError, ValueError):
        return 1


def reply(mid, result=None, error=None):
    msg = {"jsonrpc": "2.0", "id": mid}
    msg["error" if error else "result"] = error or result
    sys.stdout.write(json.dumps(msg, separators=(",", ":")) + "\n")
    sys.stdout.flush()


for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        m = json.loads(line)
    except json.JSONDecodeError:
        continue
    method, mid = m.get("method"), m.get("id")
    if mid is None:
        continue  # notifications
    if method == "initialize":
        reply(mid, {"protocolVersion": (m.get("params") or {}).get("protocolVersion", "2025-06-18"),
                    "capabilities": {"tools": {}}, "serverInfo": {"name": f"bench-{WORKLOAD}", "version": "1.0.0"}})
    elif method == "tools/list":
        reply(mid, {"tools": workloads.TOOLS[WORKLOAD]})
    elif method == "tools/call":
        p = m.get("params") or {}
        names = {t["name"] for t in workloads.TOOLS[WORKLOAD]}
        if p.get("name") not in names:
            reply(mid, {"content": [{"type": "text", "text": f"Unknown tool {p.get('name')}"}], "isError": True})
            continue
        rows = workloads.serve_rows(WORKLOAD, p.get("arguments") or {}, step())
        reply(mid, {"content": [{"type": "text", "text": json.dumps(rows, separators=(",", ":"))}]})
    elif method == "ping":
        reply(mid, {})
    else:
        reply(mid, error={"code": -32601, "message": f"Method not found: {method}"})
