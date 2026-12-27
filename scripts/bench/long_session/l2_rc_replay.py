#!/usr/bin/env python3
"""4.4 release-candidate replay, no model: every stored D3 session of L2d and L2e is replayed call for call through
the frozen D3 build and through a candidate build, each over the same mock data server, step file and clock file the
live run used. Every reply the client would get is compared after normalising handle names.

A difference is allowed only where the candidate changes behaviour on purpose:
  H1  CONFLICTING_FRESHNESS_REQUEST (version together with freshness latest/max_age)
  H2  "No refresh was made" (a query no data can satisfy is answered before any refresh)
  H3  an error reply that now starts with a "Freshness:" line
  and, when an H2 skip leaves the store one refresh behind, the later replies of that session ("knock-on"), which are
  listed for review rather than passed silently.
Anything else is a regression. The frozen build's replay is also compared with the text logged in the live run
(fidelity of the replay itself).

    python3 l2_rc_replay.py --candidate <dist dir> [--frozen <dist dir>] [--phases l2d,l2e] [--limit N]

The candidate needs --refresh-read-only for the four list tools: the mock server gives no readOnlyHint, and 4.4 refuses
automatic refresh of tools without one unless the operator confirms them (the frozen build has no such gate).
Writes results/l2/rc_replay.json.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIVE = HERE.parent / "jdogo_4_0_live"
FROZEN = LIVE / "vendor" / "jdogo-v431fix-policy-3ecbe0d" / "mcp-proxy" / "dist"
TOOLS = "list_pods,list_orders,list_inventory,list_service_stats"
POLICY = ",".join(f"{t}=max_age:30" for t in TOOLS.split(","))
L2E_T0 = 1_798_452_000_000
HANDLE = re.compile(r"ctx_[0-9a-f]{16}")
SNAP = re.compile(r"Snapshot taken (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z)")


class Proxy:
    def __init__(self, dist, extra, workload, seed, schedule, work, scale, questions):
        self.work = Path(work)
        (self.work / "step").write_text("1")
        env = {**os.environ, "STEP_FILE": str(self.work / "step"), "LS_SCALE": str(scale), "LS_QUESTIONS": str(questions)}
        cmd = ["node", str(Path(dist) / "cli.js"), "--adaptive", "--refresh-tools", TOOLS, *extra, "--refresh-policy", POLICY,
               "--clock-file", str(self.work / "clock"), "--context-dir", str(self.work / "ctx"),
               "--", sys.executable, str(HERE / "ls_data_server.py"), workload, str(seed), schedule]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=env, cwd=HERE)
        self.n = 0
        self.call("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}})
        self.call("tools/list", {})

    def call(self, method, params):
        self.n += 1
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params}) + "\n")
        self.p.stdin.flush()
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise RuntimeError("proxy exited")
            m = json.loads(line)
            if m.get("id") == self.n:
                return m

    def tool(self, name, args):
        r = self.call("tools/call", {"name": name, "arguments": args})["result"]
        c = r.get("content") or [{}]
        return c[0].get("text", ""), bool(r.get("isError"))

    def turn(self, step, clock):
        (self.work / "step").write_text(str(step))
        (self.work / "clock").write_text(str(clock))

    def close(self):
        self.p.stdin.close()
        self.p.wait(timeout=30)


def normaliser():
    ids = {}
    return lambda s: HANDLE.sub(lambda m: ids.setdefault(m.group(0), f"ctx_H{len(ids) + 1}"), s)


def iso_ms(s):
    import datetime as dt
    return int(dt.datetime.strptime(s.replace("Z", "+0000"), "%Y-%m-%dT%H:%M:%S.%f%z" if "." in s else "%Y-%m-%dT%H:%M:%S%z").timestamp() * 1000)


def replay(dist, extra, sess, log, reconnect=False):
    clock0 = L2E_T0 if sess.get("questions") == 3 else None
    if clock0 is None:  # L2d: the run's start time; the first card shows the clock of the turn it came in
        for t in sess["turns"]:
            m = next((SNAP.search(log[i].get("text") or "") for i in range(t["log_from"], t["log_to"]) if SNAP.search(log[i].get("text") or "")), None)
            if m:
                clock0 = iso_ms(m.group(1)) - (t["turn"] - 1) * 60_000
                break
    with tempfile.TemporaryDirectory(prefix="rc-replay-") as w:
        (Path(w) / "clock").write_text(str(clock0))
        px = Proxy(dist, extra, sess["workload"], sess["seed"], sess.get("schedule") or "session", w,
                   sess.get("ls_scale") or 1, sess.get("questions") or 2)
        out = []
        handles = {}  # live handle -> this replay's handle, paired in order of appearance
        try:
            for t in sess["turns"]:
                k = t["turn"]
                px.turn(k, clock0 + (k - 1) * 60_000)
                if reconnect and k > 1:  # the CLIs start one process per turn: each turn is a new MCP session
                    px.call("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}})
                    px.call("tools/list", {})
                for i in range(t["log_from"], t["log_to"]):
                    e = log[i]
                    if "tool" not in e:
                        continue
                    args = json.dumps(e.get("args") or {})
                    for live, mine in handles.items():
                        args = args.replace(live, mine)
                    text, err = px.tool(e["tool"], json.loads(args))
                    lh = [h for h in dict.fromkeys(HANDLE.findall(e.get("text") or "")) if h not in handles]
                    mh = [h for h in dict.fromkeys(HANDLE.findall(text)) if h not in handles.values()]
                    for live, mine in zip(lh, mh):
                        handles[live] = mine
                    out.append({"turn": k, "i": i, "tool": e["tool"], "text": text, "isError": err, "logged": e.get("text") or ""})
        finally:
            px.close()
        return out


def classify(f, c):
    if f == c:
        return "same"
    if "CONFLICTING_FRESHNESS_REQUEST" in c:
        return "H1"
    if "No refresh was made" in c:
        return "H2"
    if c.startswith("Freshness: ") and c.split("\n", 1)[-1] == f:
        return "H3"
    return "diff"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--frozen", default=str(FROZEN))
    ap.add_argument("--phases", default="l2d,l2e")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--reconnect", action="store_true", help="a new initialize + tools/list at every turn, as the live CLIs did")
    ap.add_argument("--out", default="rc_replay.json")
    ap.add_argument("--arm", default="D3", help="the arm whose recorded sessions are replayed (D3RC: the Codex RC check)")
    ap.add_argument("--frozen-read-only", action="store_true", help="the frozen build also needs --refresh-read-only (a 4.4 build)")
    a = ap.parse_args()
    report = {"frozen": a.frozen.replace(str(Path.home()), "~"), "candidate": a.candidate.replace(str(Path.home()), "~"),
              "reconnect_per_turn": a.reconnect, "sessions": []}
    totals = {"calls": 0, "same": 0, "H1": 0, "H2": 0, "H3": 0, "knock_on": 0, "regression": 0, "fidelity_diff": 0}
    done = 0
    for phase in a.phases.split(","):
        latest = {}  # a rerun reuses the run folder: only the last record of a cell matches its tool log
        for line in open(HERE / "results" / "l2" / phase / "sessions.jsonl"):
            r = json.loads(line)
            if r["arm"] == a.arm and r.get("complete"):
                key = (r["workload"], r["seed"])
                if key not in latest or r["started"] > latest[key]["started"]:
                    latest[key] = r
        for s in latest.values():
            if a.limit and done >= a.limit:
                break
            run_dir = Path(s["run_dir"].replace("~", str(Path.home()), 1))
            log = [json.loads(x) for x in open(run_dir / "tool_log.jsonl")]
            fr = replay(a.frozen, ["--refresh-read-only", TOOLS] if a.frozen_read_only else [], s, log, a.reconnect)
            ca = replay(a.candidate, ["--refresh-read-only", TOOLS], s, log, a.reconnect)
            nf, nc, nl = normaliser(), normaliser(), normaliser()
            rows, h2_seen = [], False
            for x, y in zip(fr, ca):
                f, c, lg = nf(x["text"]), nc(y["text"]), nl(x["logged"])
                k = classify(f, c)
                if k == "H2":
                    h2_seen = True
                if k == "diff":
                    k = "knock_on" if h2_seen else "regression"
                totals["calls"] += 1
                totals[k] += 1
                fid = f == lg
                if not fid:
                    totals["fidelity_diff"] += 1
                if k != "same" or not fid:
                    rows.append({"turn": x["turn"], "log_index": x["i"], "tool": x["tool"], "class": k, "replay_matches_live_log": fid,
                                 "frozen": f[:400], "candidate": c[:400], **({} if fid else {"live_log": lg[:400]})})
            report["sessions"].append({"phase": phase, "workload": s["workload"], "seed": s["seed"], "calls": len(fr), "differences": rows})
            print(f"{phase} {s['workload']} {s['seed']}: {len(fr)} calls, {sum(1 for r in rows if r['class'] != 'same')} differ, "
                  f"{sum(1 for r in rows if not r['replay_matches_live_log'])} replay-vs-live", flush=True)
            done += 1
    report["totals"] = totals
    out = HERE / "results" / "l2" / a.out
    out.write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(totals))


if __name__ == "__main__":
    main()
