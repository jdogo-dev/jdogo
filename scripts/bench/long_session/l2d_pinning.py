#!/usr/bin/env python3
"""L2d offline analysis (exploratory, not pre-registered): why D2 and D3 stale answers happened, and how many of
them a "live handle" (the same jdogo_ctx call without its version pin, answered over current data) would have fixed.

    python3 l2d_pinning.py l2d       # writes results/l2/<phase>/l2d_pinning.json and prints the tables

Each stale turn gets the first matching cause, in this order:
  no_tool_call        the agent answered without calling any tool
  pinned_version      a jdogo_ctx call named an explicit version, or a diff named toVersion
  refreshed_still     a jdogo_ctx answer in the turn was refreshed, and the final answer was still stale
  called_source       the agent called the source list tool itself
  unrefreshed_ctx     jdogo_ctx answers in the turn, none pinned, none refreshed
  other

Counterfactual for pinned_version: each pinned query/lookup/slice/describe call is replayed without the pin over
the generator's rows for that turn (l2d_ref.js, frozen D0 build: an independent reference). A pinned diff becomes a
diff from its fromVersion to now. The turn counts as recoverable when any replayed answer's value scores correct for
that turn (SESS.score). It is a lower bound: an answer the agent would have derived from the value (a difference, a
ranking) is not credited. Excluded (contaminated) sessions are skipped.
"""
import collections
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("LS_SCALE", "0.27")
os.environ.setdefault("LS_QUESTIONS", "2")
import ls_sessions as SESS  # noqa: E402
import ls_workloads as W  # noqa: E402
from l2_proxy_check import TABLE  # noqa: E402
from l2c_check import reference  # noqa: E402

HERE = Path(__file__).resolve().parent
COMPACT_AFTER = 15
SOURCES = {"list_pods", "list_orders", "list_inventory", "list_service_stats"}


def pinned(args):
    return args.get("version") is not None or (args.get("op") == "diff" and args.get("toVersion") is not None)


def source_of(e):
    import re
    m = re.search(r'"tool":"(\w+)"', e.get("text") or "") or re.search(r"v\d+ of (\w+) observed", e.get("text") or "")
    return m.group(1) if m else None


def values(text):
    """Candidate answer values from a reference answer (JSON value / groups / text count)."""
    t = text.lstrip()
    if t.startswith("{"):
        try:
            d = json.loads(t)
        except json.JSONDecodeError:
            return []
        out = []
        if "value" in d:
            out.append(d["value"])
        for k in ("matched_rows", "recordCount"):
            if k in d:
                out.append(d[k])
        return out
    import re
    m = re.search(r"\+(\d+) added, ~(\d+) changed, -(\d+) removed", t)
    if m:
        a, c, r = map(int, m.groups())
        return [a, c, r, a + c + r, a - r]
    m = re.search(r"showing \d+ of (\d+) match", t)
    return [int(m.group(1))] if m else []


def main(phase):
    d = HERE / "results" / "l2" / phase
    exf = d / "excluded.json"
    excluded = {(x["arm"], x["workload"], x["seed"], x["started"]) for x in json.loads(exf.read_text())} if exf.exists() else set()
    recs = [json.loads(x) for x in (d / "sessions.jsonl").read_text().splitlines() if x.strip()]
    recs = [r for r in recs if r["complete"] and (r["arm"], r["workload"], r["seed"], r.get("started")) not in excluded]
    causes = {a: collections.Counter() for a in ("A", "D2", "D3")}
    causes_after = {a: collections.Counter() for a in ("A", "D2", "D3")}
    jobs, owners = [], []  # replay jobs and (arm, workload, seed, turn, after)
    pinned_turns = collections.defaultdict(set)
    pin_kinds = {a: collections.Counter() for a in ("A", "D2", "D3")}
    pin_kinds_after = {a: collections.Counter() for a in ("A", "D2", "D3")}
    for r in recs:
        run_dir = Path(r["run_dir"].replace("~", str(Path.home()), 1))
        log = [json.loads(x) for x in (run_dir / "tool_log.jsonl").read_text().splitlines() if x.strip()]
        sess = SESS.session(r["workload"], r["seed"])
        import re
        tool_of = {}  # handle -> source tool, from the proxy's handle cards
        for e in log:
            for m in re.finditer(r"(ctx_[0-9a-f]{16}) \((?:jcp/[\d.]+ )?v[\d>-]+v?\d* tool=(\w+)", e.get("text") or ""):
                tool_of.setdefault(m.group(1), m.group(2))
        for t in r["turns"]:
            if not t["stale"]:
                continue
            calls = [e for e in log[t["log_from"]:t["log_to"]] if e.get("tool")]
            ctx = [e for e in calls if e["tool"] == "jdogo_ctx"]
            after = t["turn"] > COMPACT_AFTER
            if not calls:
                c = "no_tool_call"
            elif any(pinned(e.get("args") or {}) for e in ctx):
                c = "pinned_version"
                key = (r["arm"], r["workload"], r["seed"], t["turn"], after)
                for e in ctx:
                    a = dict(e.get("args") or {})
                    if not pinned(a):
                        continue
                    src = tool_of.get(a.get("handle")) or source_of(e)
                    table = TABLE.get(src)
                    if not table or a.get("op") not in ("query", "lookup", "slice", "describe", "diff", "snapshot"):
                        continue
                    now = W.state(table[0], r["seed"], t["turn"], "session")[table[1]]
                    versions = [now]
                    if a.get("op") == "diff":
                        fv = int(a.get("fromVersion") or 1)
                        # the turn whose data the agent's fromVersion held: the fv-th distinct fetch of this source
                        fetch_turns = []
                        for tt in r["turns"][:t["turn"] - 1]:
                            for x in log[tt["log_from"]:tt["log_to"]]:
                                if x.get("tool") == src and tt["turn"] not in fetch_turns:
                                    fetch_turns.append(tt["turn"])
                        if fv - 1 < len(fetch_turns):
                            versions = [W.state(table[0], r["seed"], fetch_turns[fv - 1], "session")[table[1]], now]
                        else:
                            continue
                    jobs.append((src, versions, a))
                    owners.append((key, sess[t["turn"] - 1]))
                pinned_turns[r["arm"]].add(key)
                # what a pinned stale turn needed (from the question type):
                #   current_from_pinned  the question is about current data; a live reference answers it
                #   live_end             "since turn 1 / now": a diff whose end should have been current
                #   temporal_baseline    "since turn N" / "in turn 20" / "since the previous turn": the agent needed the
                #                        version that was current at turn N and picked a wrong one; a live reference
                #                        alone does not fix this, a time-addressed snapshot would
                q = sess[t["turn"] - 1]["q"]
                pk = ("current_from_pinned" if t["kind"] not in ("changes", "two_versions")
                      else "live_end" if t["kind"] == "changes" and "did not exist in turn 1" in q else "temporal_baseline")
                pin_kinds[r["arm"]][pk] += 1
                if after:
                    pin_kinds_after[r["arm"]][pk] += 1
            elif any('refreshed' in (e.get("text") or "")[:200] for e in ctx):
                c = "refreshed_still"
            elif any(e["tool"] in SOURCES for e in calls):
                c = "called_source"
            elif ctx:
                c = "unrefreshed_ctx"
            else:
                c = "other"
            causes[r["arm"]][c] += 1
            if after:
                causes_after[r["arm"]][c] += 1
    answers = reference(jobs)
    recovered = collections.defaultdict(set)
    for (key, turn_def), ans in zip(owners, answers):
        if ans["isError"]:
            continue
        for v in values(ans["text"]):
            ok, _ = SESS.score(turn_def, "ANSWER: " + (", ".join(map(str, v)) if isinstance(v, list) else str(v)))
            if ok:
                recovered[key[0]].add(key)
                break
    out = {"causes": {a: dict(c) for a, c in causes.items()},
           "causes_after_compaction": {a: dict(c) for a, c in causes_after.items()},
           "pinned_turns": {a: len(v) for a, v in pinned_turns.items()},
           "pinned_recoverable": {a: len(v) for a, v in recovered.items()},
           "pinned_recoverable_after_compaction": {a: sum(1 for k in v if k[4]) for a, v in recovered.items()},
           "pinned_after_compaction": {a: sum(1 for k in v if k[4]) for a, v in pinned_turns.items()},
           "pinned_kinds": {a: dict(c) for a, c in pin_kinds.items()},
           "pinned_kinds_after_compaction": {a: dict(c) for a, c in pin_kinds_after.items()},
           "replayed_calls": len(jobs), "recoverable_turns": {a: sorted(list(k[1:4]) for k in v) for a, v in recovered.items()}}
    (d / "l2d_pinning.json").write_text(json.dumps(out, indent=1))
    for a in ("A", "D2", "D3"):
        print(a, "stale causes", dict(causes[a]), "| after compaction", dict(causes_after[a]))
    print("pinned turns", out["pinned_turns"], "after compaction", out["pinned_after_compaction"])
    print("pinned kinds", out["pinned_kinds"], "| after compaction", out["pinned_kinds_after_compaction"])
    print("recoverable with a live handle (lower bound)", out["pinned_recoverable"], "after compaction", out["pinned_recoverable_after_compaction"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
