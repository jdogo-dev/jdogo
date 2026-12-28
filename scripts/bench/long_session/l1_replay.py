#!/usr/bin/env python3
"""L1: offline replay of every arm. No model is called.

A scripted caller fetches each whole-table tool once per turn through the arm's real MCP stack (the same stacks the
live runs use) and keeps what a model would know: the rows of a full result, or a handle's snapshot followed by the
patches it receives. After every call that view is compared with the reference data for that turn. Any mismatch is a
**proxy state error** (the pre-registration requires zero).

    python3 l1_replay.py [--arms A,B,C,D,E,F] [--workloads k8s,orders,stats,ci] [--schedules session,...] [--seed 1]

Writes results/l1/<name>.jsonl (one line per call) and prints a summary.
"""
import argparse
import json
import os
import shutil
import subprocess
from collections import defaultdict
from pathlib import Path

import ls_stack as S
import ls_workloads as W

rb = S.rb
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "l1"
SCRATCH = Path(os.environ.get("L1_WORK", Path.home() / ".cache" / "jdogo-long-session" / "l1"))
WHOLE = {"k8s": [("list_pods", "pods")], "orders": [("list_orders", "orders"), ("list_inventory", "inventory")],
         "stats": [("list_service_stats", "stats")], "ci": [("list_jobs", "jobs")]}
SWEEP = ["const:0", "const:0.001", "const:0.01", "const:0.1", "const:0.25", "const:0.5", "const:1.0"]
EDGES = ["session", "const:0.01:unset_some@5", "const:0.01:null_some@5", "const:0.01:drop_col@5",
         "const:0.01:dup_id@5:undup_id@6", "const:0.01:add_col@5", "const:0.01:reorder@5"]


class Decoder:
    def __init__(self):
        pkg = str(Path(os.environ["PROXY_DIST"]).parent / "node_modules" / "jdogo")
        self.p = subprocess.Popen([rb.NODE, str(HERE / "jdecode.mjs")], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  text=True, env={**os.environ, "JDOGO_PKG": pkg})

    def __call__(self, text):
        self.p.stdin.write(json.dumps(text) + "\n")
        self.p.stdin.flush()
        r = json.loads(self.p.stdout.readline())
        if "err" in r:
            raise ValueError(r["err"])
        return r["ok"]


def _num(v):
    """1385.0 and 1385 are the same JSON number: compare numbers by value."""
    if isinstance(v, float) and v.is_integer():
        return int(v)
    if isinstance(v, dict):
        return {k: _num(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_num(x) for x in v]
    return v


def canon(rows):
    return sorted(json.dumps(_num(r), sort_keys=True) for r in rows)


def diff_summary(view, truth, key):
    v = {r.get(key): r for r in view}
    t = {r.get(key): r for r in truth}
    missing = [k for k in t if k not in v]
    extra = [k for k in v if k not in t]
    wrong = [k for k in t if k in v and json.dumps(_num(v[k]), sort_keys=True) != json.dumps(_num(t[k]), sort_keys=True)]
    ex = None
    if wrong:
        ex = {"key": wrong[0], "view": v[wrong[0]], "truth": t[wrong[0]]}
    return {"missing": len(missing), "extra": len(extra), "wrong": len(wrong), "example": ex}


def parse_full(text, dec):
    """Rows from a full result: JSON, or JDogo text after an optional preamble line."""
    try:
        v = json.loads(text)
        if isinstance(v, list):
            return v
    except json.JSONDecodeError:
        pass
    lines = text.split("\n")
    start = next(i for i, ln in enumerate(lines) if ln.startswith("@"))
    return dec("\n".join(lines[start:]))


def snapshot(st, handle, version):
    t = st.tool("jdogo_ctx", {"op": "snapshot", "handle": handle, "version": version, "maxRows": 2000, "format": "json"})
    i = t.index("[")
    return json.loads(t[i:])


def apply_patch(view, text, dec):
    head, *blocks = text.split("\n")
    key = head.split("key=")[1].split()[0]
    by = {r[key]: dict(r) for r in view}
    cur = None
    groups = defaultdict(list)
    for ln in blocks:
        if ln[:1] in "+~-" and (ln[1:2] in "@[" or cur is None):
            cur = ln[0]
            ln = ln[1:]
        groups[cur].append(ln)
    for r in dec("\n".join(groups["+"])) if groups["+"] else []:
        by[r[key]] = r
    for r in dec("\n".join(groups["~"])) if groups["~"] else []:
        if r[key] not in by:
            raise ValueError(f"patch changes unknown row {r[key]}")
        by[r[key]].update(r)
    for k in json.loads("\n".join(groups["-"])) if groups["-"] else []:
        by.pop(k, None)
    return list(by.values()), key


def tokens_of_last(run_dir, tool):
    log = [json.loads(x) for x in (run_dir / "tool_log.jsonl").read_text().splitlines() if x.strip()]
    e = [x for x in log if x.get("tool") == tool]
    return e[-1].get("tokens") if e else None


def replay(arm_letter, workload, schedule, seed, dec, out):
    arm = S.ARMS[arm_letter]
    run_dir = SCRATCH / f"{arm_letter}-{workload}-{schedule.replace(':', '_').replace('@', '-')}-{seed}"
    shutil.rmtree(run_dir, ignore_errors=True)
    run_dir.mkdir(parents=True)
    S.use_workload(workload, seed, schedule)
    (run_dir / "step").write_text("1")
    dm = rb.Daemon(arm, workload, run_dir)
    st = rb.Stack(dm)
    views, versions = {}, {}
    n = len(W.get_schedule(schedule))
    try:
        for turn in range(1, n + 1):
            (run_dir / "step").write_text(str(turn))
            truth_all = W.state(workload, seed, turn, schedule)
            for tool, table in WHOLE[workload]:
                text = st.tool(tool)
                rec = {"arm": arm_letter, "workload": workload, "schedule": schedule, "seed": seed, "turn": turn, "tool": tool,
                       "tokens": tokens_of_last(run_dir, tool), "chars": len(text)}
                truth = truth_all[table]
                key = W.key_of(workload, table)
                try:
                    if text.startswith("JDogo Lazy Context Handle:"):
                        h = text.split()[4]
                        v = int(text.split(" v")[1].split()[0])
                        views[tool], versions[tool] = snapshot(st, h, v), v
                        rec["route"] = "handle"
                    elif text.startswith("JDogo Delta Sync [UNCHANGED]"):
                        rec["route"] = "unchanged"
                    elif text.startswith("JDogo Delta Sync [PATCH]"):
                        fv = int(text.split("(v")[1].split("->")[0])
                        # a full result carries no version: a patch then applies to the rows it gave (delta-only arm F)
                        if versions.get(tool) not in (fv, "full"):
                            raise ValueError(f"patch from v{fv}, but the caller holds v{versions.get(tool)}")
                        views[tool], _ = apply_patch(views[tool], text, dec)
                        versions[tool] = int(text.split("->v")[1].split()[0])
                        rec["route"] = "patch"
                    elif arm_letter == "E":
                        rec["route"] = "json_ctx (not state-checked)"
                        out.write(json.dumps({**rec, "ok": None}) + "\n")
                        continue
                    else:
                        views[tool] = parse_full(text, dec)
                        versions[tool] = "full"
                        rec["route"] = "full"
                    ok = canon(views[tool]) == canon(truth)
                    rec["ok"] = ok
                    if not ok:
                        rec["diff"] = diff_summary(views[tool], truth, key)
                except Exception as e:  # a result the caller cannot use is a state error too
                    rec["ok"], rec["error"] = False, f"{type(e).__name__}: {e}"[:300]
                out.write(json.dumps(rec) + "\n")
    finally:
        st.close()
        dm.stop()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", default="A,B,C,D,E,F")
    ap.add_argument("--workloads", default="k8s,orders,stats,ci")
    ap.add_argument("--schedules", default=",".join(["session"] + SWEEP + EDGES[1:]))
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--name", default="replay")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    dec = Decoder()
    path = OUT / f"{a.name}.jsonl"
    with open(path, "w") as out:
        for sch in a.schedules.split(","):
            for wl in a.workloads.split(","):
                for arm in a.arms.split(","):
                    replay(arm, wl, sch, a.seed, dec, out)
                    out.flush()
                    print(f"done {arm} {wl} {sch}", flush=True)
    rows = [json.loads(x) for x in path.read_text().splitlines()]
    bad = [r for r in rows if r.get("ok") is False]
    print(f"\n{len(rows)} calls, {len(bad)} state errors")
    for r in bad[:20]:
        print(" ", r["arm"], r["workload"], r["schedule"], "turn", r["turn"], r["tool"], r.get("route"), r.get("error") or r.get("diff"))


if __name__ == "__main__":
    main()
