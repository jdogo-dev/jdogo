#!/usr/bin/env python3
"""L2c proxy correctness (PREREGISTRATION_L2C.md section 7), no model.

1. Whole-table results: l2_proxy_check.py's check (the agent's view of every list_* result against the generator).
2. Refreshed answers: every jdogo_ctx answer labelled "refreshed" must be what the source's rows at its turn give,
   and name a tool in REFRESH_TOOLS. Query answers are recomputed over the generator's rows with the frozen D0
   build's queryRows (l2c_query.js) and compared field by field (handle, version and label aside); other ops compare
   the version's rows from the session's context folder (kept 8 versions; older ones are counted unchecked). A
   mismatch is a silent proxy error; a tool outside the list is an unauthorized refresh.
3. Labels: every successful jdogo_ctx answer in D1/D2 carries a freshness label. Answers labelled "unverified" are
   counted as read-from-a-stale-snapshot when their version differs from the source at that turn (a diagnostic,
   not an error: the label said it might be).

4. L2d (D3): refreshed answers of every op are checked against an independent reference (l2d_ref.js: a fresh store of
   the frozen D0 build fed the generator's rows, two versions for a diff), so evicted versions no longer go unchecked;
   an explicit historical query (`version`, diff `toVersion`) answered as "refreshed" is a historical violation.

5. L2e (D4 = D3 + --temporal): the same checks; `at`, diff `from`/`to` count as historical asks like `version`, and the
   data schedule is the session's own ("l2e"). The temporal answers themselves are checked by l2e_check.py.

    python3 l2c_check.py l2c          # writes results/l2/<phase>/l2c_check.json
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("LS_SCALE", "0.27")
import ls_workloads as W  # noqa: E402
from l1_replay import canon  # noqa: E402
from l2_proxy_check import TABLE, handle_rows  # noqa: E402

HERE = Path(__file__).resolve().parent
D0_BUILD = HERE.parent / "jdogo_4_0_live" / "vendor" / "jdogo-v431fix-query-1fe4ffb"
IGNORED = {"handle", "version", "freshness", "handle_changed", "trigger", "temporal"}
REFRESH_TOOLS = {"list_pods", "list_orders", "list_inventory", "list_service_stats"}
TEXT_LABEL = re.compile(r"^Freshness: (\w+), v(\d+) of (\S+) observed")
VERSION_SEEN = [re.compile(r"JDogo Lazy Context Handle: ctx_\w+ \(jcp/[\d.]+ v(\d+) tool=(\w+)"),
                re.compile(r"JDogo Delta Sync \[PATCH\]: ctx_\w+ \(v\d+->v(\d+) tool=(\w+)"),
                re.compile(r"JDogo Delta Sync \[UNCHANGED\]: ctx_\w+ \(v(\d+) tool=(\w+)")]
DROP = {"handle", "version", "freshness", "handle_changed", "trigger", "availableVersions", "fingerprint", "jsonTokens", "ttlSeconds",
        "temporal"}  # L2e: D4's resolution note (checked by l2e_check.py)


def norm_answer(text, op):
    """An answer without what legitimately differs from the reference: freshness line, handle names, version numbers."""
    t = text.lstrip()
    if t.startswith("Freshness:"):
        t = t.split("\n", 1)[1] if "\n" in t else ""
    if t.startswith("{"):
        try:
            d = json.loads(t)
            if op == "describe":
                return json.dumps({"fields": d.get("fields"), "recordCount": d.get("recordCount")}, sort_keys=True)
            return json.dumps({k: v for k, v in d.items() if k not in DROP}, sort_keys=True)
        except json.JSONDecodeError:
            pass
    t = re.sub(r"ctx_\w+", "ctx_H", t)
    t = re.sub(r"v\d+->v\d+", "vA->vB", t)
    return re.sub(r"\(v\d+", "(vN", t)


def reference(jobs):
    """Reference answers for [(tool, [rows, ...], args)] from l2d_ref.js."""
    if not jobs:
        return []
    inp = "".join(json.dumps({"tool": t, "versions": v, "args": a}) + "\n" for t, v, a in jobs)
    p = subprocess.run(["node", str(HERE / "l2d_ref.js"), str(D0_BUILD)], input=inp, capture_output=True, text=True, check=True)
    return [json.loads(x) for x in p.stdout.splitlines()]


def label_of(text):
    """(status, version, source) from a jdogo_ctx answer, or None when it has no freshness label."""
    t = text.lstrip()
    if t.startswith("{"):
        try:
            f = json.loads(t).get("freshness")
        except json.JSONDecodeError:
            return None
        return (f["status"], f["version"], f["source"]) if f else None
    m = TEXT_LABEL.match(t)
    return (m.group(1), int(m.group(2)), m.group(3)) if m else None


def handle_of(e, text):
    t = text.lstrip()
    if t.startswith("{"):
        try:
            d = json.loads(t)
            if isinstance(d.get("handle_changed"), dict):
                return d["handle_changed"]["to"]
            if d.get("handle"):
                return d["handle"]
        except json.JSONDecodeError:
            pass
    return (e.get("args") or {}).get("handle")


def recompute(jobs):
    """Answers of the frozen build's queryRows for [(rows, args)], in order."""
    if not jobs:
        return []
    inp = "".join(json.dumps({"rows": r, "args": a}) + "\n" for r, a in jobs)
    p = subprocess.run(["node", str(HERE / "l2c_query.js"), str(D0_BUILD)], input=inp, capture_output=True, text=True, check=True)
    return [json.loads(x) for x in p.stdout.splitlines()]


def main(phase):
    out = []
    exf = HERE / "results" / "l2" / phase / "excluded.json"
    excluded = {(x["arm"], x["workload"], x["seed"], x["started"]) for x in json.loads(exf.read_text())} if exf.exists() else set()
    for line in (HERE / "results" / "l2" / phase / "sessions.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if rec["arm"] not in ("D1", "D2", "D3", "D4", "D3RC"):  # D3RC: the 4.4 RC check (RC44_CODEX_PLAN.md)
            continue
        if (rec["arm"], rec["workload"], rec["seed"], rec.get("started")) in excluded:
            continue  # contaminated (L2d Amendment 2): kept in sessions.jsonl, not checked or reported
        run_dir = Path(rec["run_dir"].replace("~", str(Path.home()), 1))
        sched = rec.get("schedule", "session")
        log = [json.loads(x) for x in (run_dir / "tool_log.jsonl").read_text().splitlines() if x.strip()]
        res = {"model": rec["model"], "arm": rec["arm"], "workload": rec["workload"], "seed": rec["seed"],
               "ctx_answers": 0, "unlabelled": 0, "refreshed": 0, "refresh_checked": 0, "refresh_unchecked": 0, "refresh_failed": 0,
               "silent_errors": [], "unauthorized": [], "unverified": 0, "unverified_stale": 0, "historical": 0,
               "historical_refreshed": [], "historical_agent_conflict": [], "historical_automatic": [], "refresh_by_op": {}}
        jobs = []  # refreshed query answers to recompute: (rows, args, answer, turn, tool)
        ref_jobs = []  # other refreshed ops: ((tool, versions, args), answer text, op, turn, tool)
        turn_of = {}  # (tool, version) -> the turn the proxy first sent that version
        for t in rec["turns"]:
            for e in log[t["log_from"]:t["log_to"]]:
                for rx in VERSION_SEEN:
                    m = rx.search(e.get("text") or "")
                    if m:
                        turn_of.setdefault((m.group(2), int(m.group(1))), t["turn"])
                if e.get("tool") != "jdogo_ctx" or e.get("isError"):
                    continue
                text = e.get("text", "")
                if text.startswith("Context handle") or '"isError"' in text:
                    continue
                res["ctx_answers"] += 1
                lab = label_of(text)
                if lab is None:
                    if (e.get("args") or {}).get("op") not in ("release", "history", "checkpoint"):  # D4 metadata ops: no data, no label
                        res["unlabelled"] += 1
                    continue
                status, version, source = lab
                table = TABLE.get(source)
                truth = W.state(table[0], rec["seed"], t["turn"], sched)[table[1]] if table else None
                rows = handle_rows(run_dir, handle_of(e, text), version)
                if status == "refreshed":
                    turn_of.setdefault((source, version), t["turn"])
                    res["refreshed"] += 1
                    raw_args = e.get("args") or {}
                    op = raw_args.get("op")
                    res["refresh_by_op"][op] = res["refresh_by_op"].get(op, 0) + 1
                    if source not in REFRESH_TOOLS:
                        res["unauthorized"].append({"turn": t["turn"], "tool": source})
                    if raw_args.get("version") is not None or raw_args.get("at") is not None or (
                            op == "diff" and (raw_args.get("toVersion") is not None or raw_args.get("to") is not None)):
                        # original E5: every refreshed historical query. Amendment 1 splits them: the agent itself asked
                        # for fresh data in the same call (version + freshness latest/max_age), or the proxy refreshed
                        # on its own (policy or schema trigger, or no freshness ask at all)
                        ev = {"turn": t["turn"], "op": op, "freshness": raw_args.get("freshness")}
                        res["historical_refreshed"].append(ev)
                        trig = re.search(r'"trigger":"(\w+)"', text)
                        agent = raw_args.get("freshness") in ("latest", "max_age") and (trig is None or trig.group(1) == "agent")
                        res["historical_agent_conflict" if agent else "historical_automatic"].append(ev)
                    args = {k: v for k, v in raw_args.items() if k not in ("freshness", "max_age_seconds", "version", "at", "from", "to")}
                    if op == "diff" and raw_args.get("from") is not None:  # D4: the proxy resolved `from`; the answer names it
                        mv = re.search(r"\(v(\d+)->v\d+", text)
                        if mv:
                            args["fromVersion"] = int(mv.group(1))
                    if truth is not None and args.get("op") == "query" and text.lstrip().startswith("{"):
                        jobs.append((truth, args, json.loads(text), t["turn"], source))
                    elif truth is not None and op in ("slice", "snapshot", "lookup", "describe"):
                        ref_jobs.append(((source, [truth], args), text, op, t["turn"], source))
                    elif truth is not None and op == "diff" and (source, int(args.get("fromVersion") or 0)) in turn_of:
                        before = W.state(table[0], rec["seed"], turn_of[(source, int(args["fromVersion"]))], sched)[table[1]]
                        ref_jobs.append(((source, [before, truth], args), text, op, t["turn"], source))
                    elif rows is not None and truth is not None:
                        res["refresh_checked"] += 1
                        if canon(rows) != canon(truth):
                            res["silent_errors"].append({"turn": t["turn"], "tool": source, "version": version})
                    else:
                        res["refresh_unchecked"] += 1  # aged out of the store (8 versions)
                elif status == "refresh_failed":
                    res["refresh_failed"] += 1
                elif status == "historical":
                    res["historical"] += 1
                elif status == "unverified":
                    res["unverified"] += 1
                    if rows is not None and truth is not None and canon(rows) != canon(truth):
                        res["unverified_stale"] += 1
        for (_, text, op, turn, source), want in zip(ref_jobs, reference([j for j, *_ in ref_jobs])):
            res["refresh_checked"] += 1
            if want["isError"] or norm_answer(text, op) != norm_answer(want["text"], op):
                res["silent_errors"].append({"turn": turn, "tool": source, "op": op, "got": norm_answer(text, op)[:200], "want": norm_answer(want["text"], op)[:200]})
        for (_, _, got, turn, source), want in zip(jobs, recompute([(r, a) for r, a, *_ in jobs])):
            res["refresh_checked"] += 1
            g = {k: v for k, v in got.items() if k not in IGNORED}
            w = {k: v for k, v in want.items() if k not in IGNORED}
            if g != w:
                res["silent_errors"].append({"turn": turn, "tool": source, "got": str(g)[:200], "want": str(w)[:200]})
        out.append(res)
        print(res["arm"], res["workload"], res["seed"], "ctx answers", res["ctx_answers"], "unlabelled", res["unlabelled"],
              "refreshed", res["refreshed"], f"(checked {res['refresh_checked']}, unchecked {res['refresh_unchecked']})", "silent errors", len(res["silent_errors"]),
              "unauthorized", len(res["unauthorized"]), "unverified", res["unverified"], f"(stale {res['unverified_stale']})")
    path = HERE / "results" / "l2" / phase / "l2c_check.json"
    path.write_text(json.dumps(out, indent=1))
    bad = sum(len(r["silent_errors"]) + len(r["unauthorized"]) + r["unlabelled"] + len(r["historical_automatic"]) for r in out)
    conflict = sum(len(r["historical_agent_conflict"]) for r in out)
    orig = sum(len(r["historical_refreshed"]) for r in out)
    print(f"{len(out)} sessions; stop-rule events (silent errors + unauthorized + unlabelled + automatic historical refreshes): {bad}")
    print(f"refreshed historical queries: {orig} (original E5 count); agent-requested version+latest conflicts: {conflict}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
