#!/usr/bin/env python3
"""Stdio MCP server for one long-session workload.

    STEP_FILE=<file> python3 ls_data_server.py <workload> <seed> [schedule]

The runner writes the current turn number to STEP_FILE; every tool call serves the data at that step.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ls_workloads as W  # noqa: E402

WORKLOAD, SEED = sys.argv[1], int(sys.argv[2])
SCHEDULE = sys.argv[3] if len(sys.argv) > 3 else "session"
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
        continue
    if method == "initialize":
        reply(mid, {"protocolVersion": (m.get("params") or {}).get("protocolVersion", "2025-06-18"),
                    "capabilities": {"tools": {}}, "serverInfo": {"name": f"ls-{WORKLOAD}", "version": "1.0.0"}})
    elif method == "tools/list":
        reply(mid, {"tools": W.TOOLS[WORKLOAD]})
    elif method == "tools/call":
        p = m.get("params") or {}
        if p.get("name") not in {t["name"] for t in W.TOOLS[WORKLOAD]}:
            reply(mid, {"content": [{"type": "text", "text": f"Unknown tool {p.get('name')}"}], "isError": True})
            continue
        data, err = W.serve(WORKLOAD, SEED, step(), p["name"], p.get("arguments") or {}, SCHEDULE)
        reply(mid, {"content": [{"type": "text", "text": json.dumps(data, separators=(",", ":"))}], **({"isError": True} if err else {})})
    elif method == "ping":
        reply(mid, {})
    else:
        reply(mid, error={"code": -32601, "message": f"Method not found: {method}"})
