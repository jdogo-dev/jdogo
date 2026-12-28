"""Minimal MCP stdio client: list a server's tools and call some of them, printing sizes.

  python3 mcp_probe.py '<json list of calls>' -- <server command...>
  calls: [["tool", {args}], ...]; with no calls it lists the tools.
"""
import json
import subprocess
import sys
import time


class Client:
    def __init__(self, cmd, env=None):
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=env)
        self.n = 0
        self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "probe", "version": "1"}})
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        self.p.stdin.flush()

    def rpc(self, method, params):
        self.n += 1
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params}) + "\n")
        self.p.stdin.flush()
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise RuntimeError("server closed")
            m = json.loads(line)
            if m.get("id") == self.n:
                return m

    def call(self, tool, args):
        return self.rpc("tools/call", {"name": tool, "arguments": args})

    def close(self):
        self.p.kill()


def text_of(res):
    r = res.get("result") or {}
    return "".join(c.get("text", "") for c in r.get("content") or [] if c.get("type") == "text")


if __name__ == "__main__":
    i = sys.argv.index("--")
    calls = json.loads(sys.argv[1]) if i > 1 else []
    c = Client(sys.argv[i + 1:])
    if not calls:
        tools = c.rpc("tools/list", {})["result"]["tools"]
        print(f"{len(tools)} tools, {len(json.dumps(tools))} chars of tool definitions")
        for t in tools:
            print(f"- {t['name']}: {t.get('description', '')[:110]}")
    for tool, args in calls:
        t0 = time.time()
        res = c.call(tool, args)
        txt = text_of(res)
        print(f"=== {tool} {json.dumps(args)} -> {len(txt)} chars, {time.time() - t0:.1f}s, error={bool((res.get('result') or {}).get('isError') or res.get('error'))}")
        print(txt[:1500])
    c.close()
