#!/usr/bin/env python3
"""L2d offline feasibility replay for time-addressed snapshots (exploratory; no proxy change, no model calls).

    python3 l2d_temporal.py l2d      # writes results/l2/<phase>/l2d_temporal.json and prints the case table

For every stale turn whose question needs the data of an earlier turn N ("since turn 16", "in turn 20", "since the
previous turn"), it rebuilds what the proxy actually held, from the session's tool log:
  - each observation of the workload's source: a source call (handle card, PATCH or UNCHANGED reply) or a refreshed
    jdogo_ctx answer, with the turn it happened in and the version it produced or confirmed;
  - which versions were still retained when the question was asked (the store keeps the last 8 per handle).

Each case is then one of:
  exact_retained       the source was observed during turn N and that version was still retained: a reference to
                       "the snapshot observed at turn N" (timestamp, label or client turn reference) resolves it exactly
  exact_evicted        observed during turn N, but the version was evicted before the question
  bracketed            not observed during turn N; the same version was observed before and after N, so the data at N
                       is probably, not provably, that version
  not_established      not observed during turn N and not bracketed: the state at N is unknown to the proxy; the
                       closest earlier snapshot is reported with whether silently substituting it would have been right
                       (ground truth), which is the error a "closest snapshot" design would make

"Actual" recoverability counts only exact_retained. "Theoretical" recoverability uses the benchmark's ground truth
(the generator's state at turn N), which no deployed proxy has. Retained rows of exact cases are checked against the
generator's state at turn N where the store's final dump still holds them. Excluded sessions are skipped.
"""
import collections
import json
import os
import re
import sys
from pathlib import Path

os.environ.setdefault("LS_SCALE", "0.27")
os.environ.setdefault("LS_QUESTIONS", "2")
import ls_sessions as SESS  # noqa: E402
import ls_workloads as W  # noqa: E402
from l1_replay import canon  # noqa: E402
from l2_proxy_check import TABLE, handle_rows  # noqa: E402

HERE = Path(__file__).resolve().parent
COMPACT_AFTER = 15
MAX_VERSIONS = 8
SOURCE = {"k8s": "list_pods", "orders": "list_orders", "stats": "list_service_stats"}
SEEN = [re.compile(r"JDogo Lazy Context Handle: (ctx_\w+) \(jcp/[\d.]+ v(\d+) tool=(\w+)"),
        re.compile(r"JDogo Delta Sync \[PATCH\]: (ctx_\w+) \(v\d+->v(\d+) tool=(\w+)"),
        re.compile(r"JDogo Delta Sync \[UNCHANGED\]: (ctx_\w+) \(v(\d+) tool=(\w+)")]


def ref_turn(q, turn):
    m = re.search(r"(?:since|in) turn (\d+)", q)
    if m:
        return int(m.group(1))
    if "previous turn" in q:
        return turn - 1
    return None


def observations(log, rec, source):
    """[(turn, version)] of every observation of `source`, in order, and handle -> tool."""
    obs, tool_of = [], {}
    for t in rec["turns"]:
        for e in log[t["log_from"]:t["log_to"]]:
            text = e.get("text") or ""
            for rx in SEEN:
                for m in rx.finditer(text):
                    tool_of.setdefault(m.group(1), m.group(3))
                    if m.group(3) == source:
                        obs.append((t["turn"], int(m.group(2))))
            if e.get("tool") == "jdogo_ctx" and tool_of.get((e.get("args") or {}).get("handle")) == source:
                m = re.match(r"\s*Freshness: refreshed, v(\d+) of", text)
                if not m and '"status":"refreshed"' in text:
                    m = re.search(r'"version":(\d+)', text)
                if m:
                    obs.append((t["turn"], int(m.group(1))))
    return obs, tool_of


def main(phase):
    d = HERE / "results" / "l2" / phase
    exf = d / "excluded.json"
    excluded = {(x["arm"], x["workload"], x["seed"], x["started"]) for x in json.loads(exf.read_text())} if exf.exists() else set()
    recs = [json.loads(x) for x in (d / "sessions.jsonl").read_text().splitlines() if x.strip()]
    recs = [r for r in recs if r["complete"] and r["arm"] in ("D2", "D3")
            and (r["arm"], r["workload"], r["seed"], r.get("started")) not in excluded]
    cases = []
    for r in recs:
        run_dir = Path(r["run_dir"].replace("~", str(Path.home()), 1))
        log = [json.loads(x) for x in (run_dir / "tool_log.jsonl").read_text().splitlines() if x.strip()]
        source = SOURCE[r["workload"]]
        table = TABLE[source]
        obs, tool_of = observations(log, r, source)
        handle = next((h for h, tl in tool_of.items() if tl == source), None)
        sess = SESS.session(r["workload"], r["seed"])
        for t in r["turns"]:
            if not t["stale"]:
                continue
            q = sess[t["turn"] - 1]["q"]
            n = ref_turn(q, t["turn"])
            if n is None:
                continue
            k = t["turn"]
            before = [(tt, v) for tt, v in obs if tt < k]  # what the proxy held when the question came
            latest = max((v for _, v in before), default=0)
            at_n = [v for tt, v in before if tt == n]
            truth_n = canon(W.state(table[0], r["seed"], n, "session")[table[1]])
            calls = [e for e in log[t["log_from"]:t["log_to"]] if e.get("tool")]
            pin = any((e.get("args") or {}).get("version") is not None or ((e.get("args") or {}).get("op") == "diff"
                      and (e.get("args") or {}).get("toVersion") is not None) for e in calls if e["tool"] == "jdogo_ctx")
            case = {"pinned": pin, "no_tool_call": not calls, "arm": r["arm"], "workload": r["workload"], "seed": r["seed"], "turn": k, "ref_turn": n,
                    "kind": t["kind"], "after_compaction": k > COMPACT_AFTER, "latest_version": latest}
            if at_n:
                v = at_n[-1]
                case["version_at_ref"] = v
                case["class"] = "exact_retained" if v > latest - MAX_VERSIONS else "exact_evicted"
                rows = handle_rows(run_dir, handle, v) if handle else None
                case["rows_match_truth"] = None if rows is None else canon(rows) == truth_n
            else:
                prev = [(tt, v) for tt, v in before if tt < n]
                nxt = [(tt, v) for tt, v in before if n < tt]
                pv = prev[-1][1] if prev else None
                case["closest_earlier_version"] = pv
                case["closest_earlier_turn"] = prev[-1][0] if prev else None
                bracket = pv is not None and nxt and nxt[0][1] == pv
                case["class"] = "bracketed" if bracket else "not_established"
                if prev:  # would silently using the closest earlier snapshot have been right?
                    case["closest_equals_truth"] = canon(W.state(table[0], r["seed"], prev[-1][0], "session")[table[1]]) == truth_n
            cases.append(case)
    summary = {}
    for arm in ("D2", "D3"):
        for scope in ("all", "after_compaction", "pinned_after_compaction"):
            cs = [c for c in cases if c["arm"] == arm and (scope == "all" or c["after_compaction"])
                  and (scope != "pinned_after_compaction" or c["pinned"])]
            summary[f"{arm}_{scope}"] = {"cases": len(cs), **collections.Counter(c["class"] for c in cs),
                                         "closest_substitution_wrong": sum(1 for c in cs if c.get("closest_equals_truth") is False)}
    out = {"summary": summary, "cases": cases}
    (d / "l2d_temporal.json").write_text(json.dumps(out, indent=1))
    for c in cases:
        if c["arm"] == "D3" and c["after_compaction"]:
            print({k: v for k, v in c.items() if k not in ("arm",)})
    for k, v in summary.items():
        print(k, v)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
