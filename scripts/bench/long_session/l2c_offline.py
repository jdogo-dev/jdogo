#!/usr/bin/env python3
"""Offline L2c investigation (no model calls). Reads results/l2/l2c/sessions.jsonl and every session's tool_log.

1. Error split per arm: correct / stale / other wrong (no answer, or a wrong value that was never right), before and after
   the turn-16 compaction, and by question kind. Stale is a subset of wrong by definition (ls_sessions.score).
2. Cause of every stale answer (all arms):
     no_tool_call           no tool call in the turn: answered from the conversation
     called_source          called the source tool this turn and still gave an earlier value
     refreshed_still_stale  a jdogo_ctx answer this turn was refreshed, yet the answer was an earlier value
     historical             asked jdogo_ctx for an older version (explicit `version`, or label "historical")
     unrefreshed_ctx        answered with jdogo_ctx from a retained snapshot without refreshing it
     other                  anything else
3. Retrospective freshness policy (D3 in the L2d proposal): before any jdogo_ctx answer op that is not historical,
   refresh the handle if it was last observed at an earlier turn (a turn clock: one turn = one tick). Counts the extra
   upstream calls, how many of them saw changed data, and the bytes they would fetch (the source's rows as JSON).
   Stale answers it could recover:
     upper bound  every unrefreshed_ctx stale turn
     replayed     those whose own jdogo_ctx query, recomputed over the source's rows at that turn, gives the expected
                  answer (frozen D0 queryRows); other ops and set answers built from several calls are not replayed.
   These are estimates from traces, not demonstrated improvements.
4. Measured refresh latency in D2 (ms of refreshed jdogo_ctx calls vs unrefreshed ones).

    python3 l2c_offline.py l2c     # writes results/l2/<phase>/l2c_offline.json and prints a summary
"""
import json
import os
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault("LS_SCALE", "0.27")
import ls_sessions as SESS  # noqa: E402
import ls_workloads as W  # noqa: E402
from l2_proxy_check import TABLE  # noqa: E402
from l2c_check import handle_of, label_of, recompute  # noqa: E402

HERE = Path(__file__).resolve().parent
COMPACT_TURN = 16
CARD = re.compile(r"JDogo Lazy Context Handle: (ctx_\w+) \(jcp/[\d.]+ v(\d+) tool=(\w+)")
PATCH = re.compile(r"JDogo Delta Sync \[PATCH\]: (ctx_\w+)")
UNCH = re.compile(r"JDogo Delta Sync \[UNCHANGED\]: (ctx_\w+)")
NON_ANSWER = {"describe", "release"}
SOURCE_PREFIX = ("list_", "get_", "read_")


def truth(source, seed, turn):
    t = TABLE.get(source)
    return W.state(t[0], seed, turn, "session")[t[1]] if t else None


def answer_category(t):
    if t["correct"]:
        return "correct"
    if t["stale"]:
        return "stale"
    return "no_answer" if (t.get("error") or "ANSWER" not in (t.get("answer") or "")) else "wrong_value"


def analyse_session(rec, jobs):
    run_dir = Path(rec["run_dir"].replace("~", str(Path.home()), 1))
    log = [json.loads(x) for x in (run_dir / "tool_log.jsonl").read_text().splitlines() if x.strip()]
    src_of, seen = {}, {}  # handle -> source tool, handle -> turn last observed
    policy = {"extra_calls": 0, "changed": 0, "unchanged": 0, "bytes": 0, "actual_refreshes": 0}
    stale_rows, ms_ref, ms_plain = [], [], []
    for t in rec["turns"]:
        k = t["turn"]
        calls = [e for e in log[t["log_from"]:t["log_to"]] if e.get("tool")]
        cls = None
        flags = Counter()
        queries = []
        for e in calls:
            text = e.get("text") or ""
            m = CARD.search(text)
            if m:
                src_of[m.group(1)] = m.group(3)
                seen[m.group(1)] = k
            for rx in (PATCH, UNCH):
                m = rx.search(text)
                if m:
                    seen[m.group(1)] = k
            if not e["tool"].startswith("jdogo_ctx"):
                if e["tool"].startswith(SOURCE_PREFIX) and not e.get("virtual"):
                    flags["source"] += 1
                continue
            args = e.get("args") or {}
            if e.get("isError") or args.get("op") in NON_ANSWER or text.startswith("Context handle"):
                continue
            h = handle_of(e, text)
            if h and h not in src_of and args.get("handle") in src_of:
                src_of[h] = src_of[args["handle"]]
            lab = label_of(text)
            status = lab[0] if lab else None
            hist = "version" in args or status == "historical"
            if status == "refreshed":
                flags["refreshed"] += 1
                policy["actual_refreshes"] += 1
                seen[h] = k
                ms_ref.append(e.get("ms", 0))
            elif rec["arm"] == "D2":
                ms_plain.append(e.get("ms", 0))
            if hist:
                flags["historical"] += 1
                continue
            if status != "refreshed":
                flags["unrefreshed"] += 1
                if h in seen and seen[h] < k and src_of.get(h) in TABLE:  # the policy would refresh here
                    before, now = truth(src_of[h], rec["seed"], seen[h]), truth(src_of[h], rec["seed"], k)
                    policy["extra_calls"] += 1
                    policy["changed" if before != now else "unchanged"] += 1
                    policy["bytes"] += len(json.dumps(now, separators=(",", ":")))
                    seen[h] = k
                if args.get("op") == "query" and src_of.get(h) in TABLE:
                    queries.append({k2: v for k2, v in args.items() if k2 not in ("freshness", "max_age_seconds")})
        if not t["stale"] or t.get("error"):
            continue
        if not calls:
            cls = "no_tool_call"
        elif flags["source"]:
            cls = "called_source"
        elif flags["refreshed"]:
            cls = "refreshed_still_stale"
        elif flags["historical"] and not flags["unrefreshed"]:
            cls = "historical"
        elif flags["unrefreshed"]:
            cls = "unrefreshed_ctx"
        else:
            cls = "other"
        row = {"arm": rec["arm"], "workload": rec["workload"], "seed": rec["seed"], "turn": k, "kind": t["kind"],
               "cause": cls, "after_compaction": k >= COMPACT_TURN, "expect": t["expect"], "answer": (t.get("answer") or "")[-80:],
               "replay_recovers": None}
        if cls == "unrefreshed_ctx" and queries:
            src = next(src_of[h] for h in src_of if src_of[h] in TABLE)  # one source table per workload
            row["replay_jobs"] = len(queries)
            for q in queries:
                jobs.append((truth(src, rec["seed"], k), q, row, t))
        stale_rows.append(row)
    return stale_rows, policy, ms_ref, ms_plain


def main(phase):
    recs = [json.loads(x) for x in (HERE / "results" / "l2" / phase / "sessions.jsonl").read_text().splitlines()]
    cats = defaultdict(Counter)
    kinds = defaultdict(lambda: defaultdict(Counter))
    jobs, stale, pol, latency = [], [], defaultdict(Counter), defaultdict(list)
    for rec in recs:
        for t in rec["turns"]:
            c = answer_category(t)
            phase_ = "after" if t["turn"] >= COMPACT_TURN else "before"
            cats[rec["arm"]][c] += 1
            cats[rec["arm"]][f"{c}_{phase_}"] += 1
            kinds[rec["arm"]][t["kind"]][c] += 1
        rows, p, ms_r, ms_p = analyse_session(rec, jobs)
        stale += rows
        pol[rec["arm"]].update(p)
        latency["refreshed"] += ms_r
        latency["unrefreshed_D2"] += ms_p

    # replay: does the agent's own query over the true rows give the expected answer?
    got = recompute([(r, a) for r, a, _, _ in jobs])
    for (_, _, row, t), res in zip(jobs, got):
        v = res.get("value") if isinstance(res, dict) else None
        if v is None:
            continue
        ans = "ANSWER: " + (", ".join(map(str, v)) if isinstance(v, list) else str(v))
        q = SESS.session(row["workload"], row["seed"])[t["turn"] - 1]
        ok = SESS.score(q, ans)[0]
        row["replay_recovers"] = bool(row["replay_recovers"]) or ok
    for row in stale:
        row.pop("replay_jobs", None)

    by_arm = {}
    for arm in sorted(cats):
        rs = [r for r in stale if r["arm"] == arm]
        causes = Counter(r["cause"] for r in rs)
        causes_after = Counter(r["cause"] for r in rs if r["after_compaction"])
        upper = causes["unrefreshed_ctx"]
        replayed = sum(1 for r in rs if r["replay_recovers"])
        by_arm[arm] = {"answers": dict(cats[arm]), "stale_causes": dict(causes), "stale_causes_after_compaction": dict(causes_after),
                       "policy_recoverable_upper": upper, "policy_recoverable_replayed": replayed,
                       "policy_recoverable_after_compaction_upper": causes_after["unrefreshed_ctx"],
                       "policy_upstream": dict(pol[arm]),
                       "by_kind": {k: dict(v) for k, v in sorted(kinds[arm].items())}}
    lat = {k: {"n": len(v), "median_ms": statistics.median(v) if v else None, "p90_ms": sorted(v)[int(0.9 * (len(v) - 1))] if v else None}
           for k, v in latency.items()}
    out = {"phase": phase, "by_arm": by_arm, "latency": lat, "stale_turns": stale}
    (HERE / "results" / "l2" / phase / "l2c_offline.json").write_text(json.dumps(out, indent=1))
    for arm, d in by_arm.items():
        a = d["answers"]
        print(f"{arm}: correct {a.get('correct', 0)} stale {a.get('stale', 0)} wrong_value {a.get('wrong_value', 0)} no_answer {a.get('no_answer', 0)}"
              f" | stale before/after {a.get('stale_before', 0)}/{a.get('stale_after', 0)}"
              f" | wrong_value before/after {a.get('wrong_value_before', 0)}/{a.get('wrong_value_after', 0)}")
        print(f"   stale causes {d['stale_causes']}  after compaction {d['stale_causes_after_compaction']}")
        print(f"   policy: recoverable upper {d['policy_recoverable_upper']} (after compaction {d['policy_recoverable_after_compaction_upper']}),"
              f" replayed {d['policy_recoverable_replayed']}; upstream {d['policy_upstream']}")
    print("latency", lat)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "l2c")
