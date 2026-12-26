"""Offline classification of stale answers (answers that were right at an earlier turn but are wrong now).

For every stale turn of the chosen sessions it reads the turn's tool calls from the run's tool_log and the versions
the proxy had sent up to then, and assigns one cause:

  no_tool_call         the agent called no tool at all and answered from its context
  no_source_refresh    it used tools, but never called the source tool this turn, so the proxy held no newer data
                       (it queried the handle it already had, at the latest version the proxy knew)
  outdated_version     it queried a handle at an older version than the newest one the proxy had already sent
  ignored_update       it called the source tool this turn (got a patch, UNCHANGED or a new handle) and still
                       answered with the earlier value
  other                none of the above

Each stale turn also records whether it came after the turn-16 compaction. Usage:
  python3 l2_stale.py <phase> <model> <arm> [<phase> <model> <arm> ...]   -> JSON on stdout
"""
import json, os, re, sys
from pathlib import Path

HERE = Path(__file__).parent
SOURCE_PREFIX = ("list_", "get_", "read_")
CARD = re.compile(r"JDogo Lazy Context Handle: (ctx_\w+) \(jcp/[\d.]+ v(\d+)")
PATCH = re.compile(r"JDogo Delta Sync \[PATCH\]: (ctx_\w+) \(v(\d+)->v(\d+)")
UNCH = re.compile(r"JDogo Delta Sync \[UNCHANGED\]: (ctx_\w+) \(v(\d+)")


def sessions(phase, model, arm):
    best = {}
    for l in open(HERE / "results" / "l2" / phase / "sessions.jsonl"):
        r = json.loads(l)
        if r["model"] != model or r["arm"] != arm:
            continue
        k = r["workload"]
        if k not in best or (r["complete"], len(r["turns"])) > (best[k]["complete"], len(best[k]["turns"])):
            best[k] = r
    return best.values()


def classify(r):
    log = [json.loads(x) for x in open(os.path.expanduser(r["run_dir"]) + "/tool_log.jsonl") if x.strip()]
    latest = {}  # handle -> newest version the proxy had sent
    out = []
    pos = 0

    def absorb(c):
        t = c.get("text") or ""
        for rx, vi in ((CARD, 2), (PATCH, 3), (UNCH, 2)):
            m = rx.search(t)
            if m:
                latest[m.group(1)] = max(latest.get(m.group(1), 0), int(m.group(vi)))

    for t in r["turns"]:
        lo, hi = int(t["log_from"]), int(t["log_to"])
        for c in log[pos:lo]:
            absorb(c)
        before = dict(latest)
        calls = [c for c in log[lo:hi] if c.get("tool")]
        for c in log[lo:hi]:
            absorb(c)
        pos = hi
        if not t["stale"] or t.get("error"):
            continue
        src = [c for c in calls if c["tool"].startswith(SOURCE_PREFIX) and not c.get("virtual")]
        ctx = [c for c in calls if c["tool"] == "jdogo_ctx"]
        old_ver = False
        for c in ctx:
            a = c.get("args") or {}
            h = a.get("handle")
            m = re.search(r'"version":(\d+)', c.get("text") or "") or re.search(r"\(v(\d+)\)", c.get("text") or "")
            v = int(a["version"]) if isinstance(a.get("version"), int) else (int(m.group(1)) if m else None)
            if h in before and v is not None and v < before[h]:
                old_ver = True
        if not calls:
            cause = "no_tool_call"
        elif src:
            cause = "ignored_update"
        elif old_ver:
            cause = "outdated_version"
        elif ctx:
            cause = "no_source_refresh"
        else:
            cause = "other"
        out.append({"workload": r["workload"], "turn": t["turn"], "kind": t["kind"], "cause": cause,
                    "after_compaction": int(t["turn"]) >= 16, "expect": t["expect"], "answer": t["answer"][-60:],
                    "tools": [c["tool"] + (":" + (c.get("args") or {}).get("op", "") if c["tool"] == "jdogo_ctx" else "") for c in calls]})
    return out


def main(argv):
    res = {}
    for i in range(0, len(argv), 3):
        phase, model, arm = argv[i:i + 3]
        rows = [x for r in sessions(phase, model, arm) for x in classify(r)]
        causes = {}
        for x in rows:
            causes[x["cause"]] = causes.get(x["cause"], 0) + 1
        res[f"{phase}/{model}/{arm}"] = {"stale": len(rows), "causes": causes,
                                          "after_compaction": sum(x["after_compaction"] for x in rows),
                                          "by_kind": {k: sum(1 for x in rows if x["kind"] == k) for k in sorted({x["kind"] for x in rows})},
                                          "turns": rows}
    json.dump(res, sys.stdout, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
