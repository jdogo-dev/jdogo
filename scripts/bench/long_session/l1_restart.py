#!/usr/bin/env python3
"""L1: proxy restart in the middle of a session (arm D, --adaptive --context-dir), with and without --session-id.

The caller keeps its view across the restart, as a model keeps the conversation. After the restart the next result
must either continue from the version the caller holds (a patch from that version, or UNCHANGED) or start over
(a new handle). A patch from any other version, or a view that no longer matches the data, is a proxy state error.

    python3 l1_restart.py      # writes results/l1/restart.json
"""
import json
import shutil
from pathlib import Path

import l1_replay as R
import ls_stack as S
import ls_workloads as W

rb = S.rb


def run(session_id):
    run_dir = R.SCRATCH / f"restart-{'sid' if session_id else 'nosid'}"
    shutil.rmtree(run_dir, ignore_errors=True)
    run_dir.mkdir(parents=True)
    flags = ["--adaptive"] + (["--session-id", "bench-restart"] if session_id else [])
    old = rb.JDOGO_ARMS["jdogo_4_0_rc"]
    rb.JDOGO_ARMS["jdogo_4_0_rc"] = flags
    S.use_workload("k8s", 1, "session")
    dec = R.Decoder()
    view, ver, events = None, None, []
    try:
        for part, steps in ((1, (1, 9)), (2, (10, 11))):
            (run_dir / "step").write_text(str(steps[0]))
            dm = rb.Daemon("jdogo_4_0_rc", "k8s", run_dir)
            st = rb.Stack(dm)
            for k in steps:
                (run_dir / "step").write_text(str(k))
                text = st.tool("list_pods")
                head = text.split("\n")[0][:160]
                if text.startswith("JDogo Lazy Context Handle:"):
                    h, v = text.split()[4], int(text.split(" v")[1].split()[0])
                    view, ver, route = R.snapshot(st, h, v), v, "handle"
                elif text.startswith("JDogo Delta Sync [UNCHANGED]"):
                    route = "unchanged"
                else:
                    fv = int(text.split("(v")[1].split("->")[0])
                    route = "patch" if fv == ver else f"patch from v{fv} but caller holds v{ver}"
                    if fv == ver:
                        view, _ = R.apply_patch(view, text, dec)
                        ver = int(text.split("->v")[1].split()[0])
                ok = route in ("handle", "unchanged", "patch") and R.canon(view) == R.canon(W.state("k8s", 1, k)["pods"])
                events.append({"proxy_process": part, "turn": k, "route": route, "ok": ok, "head": head})
            st.close()
            dm.stop()
    finally:
        rb.JDOGO_ARMS["jdogo_4_0_rc"] = old
    return events


if __name__ == "__main__":
    out = {"with_session_id": run(True), "without_session_id": run(False)}
    (R.OUT / "restart.json").write_text(json.dumps(out, indent=1))
    for k, ev in out.items():
        print(k)
        for e in ev:
            print("  process", e["proxy_process"], "turn", e["turn"], e["route"], "ok" if e["ok"] else "STATE ERROR", "|", e["head"][:100])
