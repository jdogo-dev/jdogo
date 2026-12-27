#!/usr/bin/env python3
"""Check every whole-table result an agent received in live sessions against the reference (no model).

For each C/D session: the agent's own list_* calls in order; full results and patches are rebuilt into the agent's
view exactly as l1_replay.py does, handles are resolved from the session's saved context folder (its last 8 versions; an older handle is counted as
unresolved, and the reference rows at its turn stand in for it, so the patches after it are still checked); the view is compared
with the generator's rows at the turn of the call. Writes results/l2/<phase>/proxy_check.json.

    python3 l2_proxy_check.py pilot
"""
import json
import os
import re
import sys
from pathlib import Path

os.environ.setdefault("LS_SCALE", "0.27")
import ls_workloads as W  # noqa: E402
from l1_replay import Decoder, apply_patch, canon, parse_full  # noqa: E402

HERE = Path(__file__).resolve().parent
TABLE = {"list_pods": ("k8s", "pods"), "list_orders": ("orders", "orders"), "list_inventory": ("orders", "inventory"),
         "list_service_stats": ("stats", "stats"), "list_jobs": ("ci", "jobs")}


def handle_rows(run_dir, handle, version):
    p = run_dir / "jdogo-context"
    for f in p.glob("*.json"):
        d = json.loads(f.read_text())
        if d.get("handle") == handle:
            for v, body in d.get("versions", []):  # the store keeps the last 8 versions of a handle
                if v == version:
                    return body.get("rows")
    return None


def main(phase):
    dec = Decoder()
    out = []
    exf = HERE / "results" / "l2" / phase / "excluded.json"
    excluded = {(x["arm"], x["workload"], x["seed"], x["started"]) for x in json.loads(exf.read_text())} if exf.exists() else set()
    for line in (HERE / "results" / "l2" / phase / "sessions.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if rec["arm"][0] not in "CDF":  # C, D, F, and L2c's D0, D1, D2
            continue
        if (rec["arm"], rec["workload"], rec.get("seed"), rec.get("started")) in excluded:
            continue  # contaminated (L2d Amendment 2): kept in sessions.jsonl, not checked
        run_dir = Path(rec["run_dir"].replace("~", str(Path.home()), 1))
        log = [json.loads(x) for x in (run_dir / "tool_log.jsonl").read_text().splitlines() if x.strip()]
        views, res = {}, {"model": rec["model"], "arm": rec["arm"], "workload": rec["workload"], "checked": 0,
                           "errors": [], "unresolved_handles": 0}
        for t in rec["turns"]:
            for e in log[t["log_from"]:t["log_to"]]:
                tool = e.get("tool")
                if tool == "jdogo_ctx" and '"status":"refreshed"' in (e.get("text") or "")[-600:]:
                    # L2c D2: the proxy called the source again under this answer, so its next replies are relative to
                    # the refreshed version (checked by l2c_check.py); the agent's view follows the source at this turn
                    src = re.search(r'"source":"(\w+)"', e["text"])
                    if src and src.group(1) in TABLE:
                        wl, table = TABLE[src.group(1)]
                        views[src.group(1)] = W.state(wl, rec["seed"], t["turn"], rec.get("schedule", "session"))[table]
                        res["refreshes"] = res.get("refreshes", 0) + 1
                    continue
                if tool not in TABLE:
                    continue
                wl, table = TABLE[tool]
                truth = W.state(wl, rec["seed"], t["turn"], rec.get("schedule", "session"))[table]
                text = e.get("text", "")
                try:
                    if text.startswith("JDogo Lazy Context Handle:"):
                        h, v = text.split()[4], int(text.split(" v")[1].split()[0])
                        rows = handle_rows(run_dir, h, v)
                        if rows is None:  # aged out of the store: take the reference as its rows, so later patches are
                            res["unresolved_handles"] += 1  # still checked (the handle itself is not)
                            views[tool] = truth
                            continue
                        views[tool] = rows
                    elif text.startswith("JDogo Delta Sync [UNCHANGED]"):
                        if tool not in views:
                            continue
                    elif text.startswith("JDogo Delta Sync [PATCH]"):
                        if tool not in views:
                            continue
                        views[tool], _ = apply_patch(views[tool], text, dec)
                    else:
                        views[tool] = parse_full(text, dec)
                    res["checked"] += 1
                    if canon(views[tool]) != canon(truth):
                        res["errors"].append({"turn": t["turn"], "tool": tool})
                except Exception as ex:  # noqa: BLE001
                    res["errors"].append({"turn": t["turn"], "tool": tool, "error": str(ex)[:200]})
        out.append(res)
        print(res["model"], res["arm"], res["workload"], "checked", res["checked"], "errors", len(res["errors"]),
              "unresolved handles", res["unresolved_handles"])
    (HERE / "results" / "l2" / phase / "proxy_check.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
