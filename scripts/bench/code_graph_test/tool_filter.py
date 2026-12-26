"""Stdio MCP pass-through that removes named tools from tools/list (and refuses calls to them).

  python3 tool_filter.py <tool,tool,...> -- <server command...>

Used to hide Graphify's GitHub PR tools (they call the network) and codegraph's write tool from the agent.
"""
import json
import subprocess
import sys
import threading

i = sys.argv.index("--")
DROP = set(sys.argv[1].split(",")) if i > 1 else set()
child = subprocess.Popen(sys.argv[i + 1:], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
list_ids = set()
lock = threading.Lock()


def out(line):
    with lock:
        sys.stdout.write(line if line.endswith("\n") else line + "\n")
        sys.stdout.flush()


def from_server():
    for line in child.stdout:
        try:
            m = json.loads(line)
        except ValueError:
            out(line)
            continue
        if m.get("id") in list_ids and isinstance(m.get("result"), dict):
            list_ids.discard(m["id"])
            m["result"]["tools"] = [t for t in m["result"].get("tools", []) if t.get("name") not in DROP]
            line = json.dumps(m)
        out(line)
    sys.exit(0)


threading.Thread(target=from_server, daemon=True).start()
for line in sys.stdin:
    try:
        m = json.loads(line)
    except ValueError:
        m = None
    if isinstance(m, dict) and m.get("method") == "tools/list":
        list_ids.add(m.get("id"))
    if isinstance(m, dict) and m.get("method") == "tools/call" and (m.get("params") or {}).get("name") in DROP:
        out(json.dumps({"jsonrpc": "2.0", "id": m.get("id"), "error": {"code": -32601, "message": "tool not available"}}))
        continue
    child.stdin.write(line)
    child.stdin.flush()
child.stdin.close()
child.wait()
