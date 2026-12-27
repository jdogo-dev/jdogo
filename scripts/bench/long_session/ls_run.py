#!/usr/bin/env python3
"""Live long-session runs (L2/L3 of PREREGISTRATION.md): one 24-turn CLI conversation per (model, arm, workload, seed).

    python3 ls_run.py --phase pilot --models codex,claude-haiku --arms A,B,C,D --workloads k8s --seed 101 --cap 50
    python3 ls_run.py --phase pilot --dry-run ...      # no model: checks stacks, prompts, spend gate and scoring

Spend gate (Amendment 1): results/l2/<phase>/spend.json keeps the running total of every session in the phase. Before a
session starts, the runner stops if total + that session's estimate would exceed --cap. While a session runs, it is
stopped after the turn that brings the total past --cap (kept, marked `stopped_at_cap`). Estimates: ESTIMATE below
(round 9 scaled, Amendment 1), replaced by the mean of finished sessions of the same model and arm once there is one.

Every turn records the slice of the tool log it produced (`log_from`, `log_to`), so each `jdogo_ctx` call (snapshot,
query, ...) is counted against its turn, and scoring keeps correct and stale answers apart (ls_sessions.score).
"""
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

os.environ.setdefault("LS_SCALE", "0.27")                  # live size (Amendment 1); the data server inherits it
os.environ.setdefault("PROXY_BUILD", "v431fix-078baab")    # 4.3.1 + the removed-property fix only (Amendment 1)
import ls_stack as S  # noqa: E402
import ls_sessions as SESS  # noqa: E402
import ls_workloads as W  # noqa: E402

rb = S.rb
# agy runs only allow-listed MCP tools, and its list is built from the old benchmark's tools: add this benchmark's
# (found in the pilot: Gemini's get_pod calls were refused, giving empty answers; Amendment 1, item 9)
rb.FAIR_TOOLS = list(rb.FAIR_TOOLS) + sorted({t["name"] for ts in W.TOOLS.values() for t in ts})
HERE = Path(__file__).resolve().parent
RUNS = Path(os.environ.get("LS_RUNS", Path.home() / ".cache" / "jdogo-long-session" / "l2"))
COMPACT_AFTER = 15  # context compaction before turn 16 (section 6)
# Per-session estimate in dollars, Amendment 1 (round 9 longpoll scaled to 24 turns and ~9k-token tables)
ESTIMATE = {
    "codex": {"A": 1.64, "B": 1.36, "C": 0.61, "D": 0.61, "E": 0.75, "F": 0.9,
              # 4.4 RC check (plan section 5): ~2x the L2e Haiku sessions, highest workload of each arm
              "L2E_A": 1.60, "L2E_D3RC": 1.40,
              # rc44b rerun (Amendment 1): the first run's per-arm means
              "RC44B_A": 0.90, "RC44B_D3RC": 1.03},
    # D0..D2 (L2c): the L2b' Haiku D mean per session ($1.61 / 3 = $0.54, highest workload $0.90), raised for refreshes
    "claude-haiku": {"A": 1.31, "B": 0.96, "C": 0.30, "D": 0.30, "E": 0.35, "F": 0.5, "D0": 0.60, "D1": 0.65, "D2": 0.75, "D3": 0.80,
                     # L2e: D3's L2d mean ($0.72) raised for the time notes; D4 adds the larger tool schema and history calls
                     "L2E_A": 1.10, "L2E_D3": 0.85, "L2E_D4": 0.95},
    "gemini-neon": {"A": 16.11, "B": 10.92, "C": 4.60, "D": 4.60, "E": 3.6, "F": 6.0},
}
WHOLE = {"k8s": ["list_pods"], "orders": ["list_orders", "list_inventory"], "stats": ["list_service_stats"],
         "ci": ["list_jobs"], "sql": []}


def status_of(e):
    """The freshness status of a jdogo_ctx answer (JSON field or the text answers' first line), or None."""
    t = e.get("text") or ""
    m = re.search(r'"freshness":\{"status":"(\w+)"', t) or re.match(r"\s*Freshness: (\w+),", t)
    return m.group(1) if m else None


class CapReached(Exception):
    pass


class Ledger:
    def __init__(self, path, cap):
        self.path, self.cap = path, cap
        self.data = json.loads(path.read_text()) if path.exists() else {"total": 0.0, "sessions": []}

    def estimate(self, model, arm):
        done = [s["cost"] for s in self.data["sessions"] if s["model"] == model and s["arm"] == arm and s.get("complete")]
        key = f"L2E_{arm}" if SESS.QUESTIONS == 3 and f"L2E_{arm}" in ESTIMATE[model] else arm
        if os.environ.get("RC44_BUILD", "").startswith("rc44-") and os.environ["RC44_BUILD"] != "rc44-b2fa620" and f"RC44B_{arm}" in ESTIMATE[model]:
            key = f"RC44B_{arm}"
        return sum(done) / len(done) if done else ESTIMATE[model][key]

    def add(self, rec):
        self.data["total"] = round(self.data["total"] + rec["cost"], 6)
        self.data["sessions"].append({k: rec.get(k) for k in ("model", "arm", "workload", "seed", "cost", "complete", "stopped_at_cap")})
        self.path.write_text(json.dumps(self.data, indent=1))


L2E_T0 = 1_798_452_000_000  # 2026-12-28T10:00:00Z: turn k's clock in question set 3 (L2e) is T0 + (k-1) min
assert time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(L2E_T0 / 1000)) == "2026-12-28T10:00:00Z"


def events_so_far(upto):
    """Question set 3: the events every arm was told about by turn `upto`, repeated after compaction."""
    ev = [SESS.EVENTS[k] for k in sorted(SESS.EVENTS) if k <= upto]
    return (" Events so far: " + " ".join(ev)) if ev else ""


def compact_summary(run_dir, upto):
    """What survives compaction: the latest result of each whole-table tool, exactly as the agent received it."""
    latest = {}
    for e in rb.read_log(run_dir):
        if e.get("tool") and not e.get("virtual") and e.get("tool") != "jdogo_ctx":
            latest[e["tool"]] = e.get("text", "")
    parts = "\n\n".join(f"{t}:\n<<<\n{x}\n>>>" for t, x in latest.items()) or "(no tool result)"
    timing = ""
    if SESS.QUESTIONS == 3:  # L2e: the same timing facts for every arm
        timing = (f" One question was asked each minute, from {SESS.clock_of(1)} to {SESS.clock_of(upto)} UTC on {SESS.DAY}."
                  + events_so_far(upto))
    return (f"The earlier conversation was compacted to save context. Summary: you answered {upto} questions about this "
            f"live data with the tools you are given.{timing} The latest result of each tool you called, exactly as you "
            f"received it:\n{parts}\n\n")


def run_session(model, arm_letter, workload, seed, out_dir, ledger, dry):
    arm = S.ARMS[arm_letter]
    cfg = {**rb.MODELS[model], "arm": arm}
    turns = SESS.session(workload, seed)
    schedule = "l2e" if SESS.QUESTIONS == 3 else "session"
    # short path: the stack's Unix socket lives in run_dir, and socket paths over 108 bytes are truncated (and collide)
    import hashlib
    run_dir = RUNS / hashlib.sha1(f"{out_dir.name}|{model}|{arm_letter}|{workload}|{seed}".encode()).hexdigest()[:12]
    import shutil
    shutil.rmtree(run_dir, ignore_errors=True)
    (run_dir / "cwd").mkdir(parents=True)
    S.use_workload(workload, seed, schedule)
    rec = {"model": model, "cli": cfg["cli"], "arm": arm_letter, "arm_name": arm, "workload": workload, "seed": seed,
           "proxy_build": S.build_of(arm), "ls_scale": W.SCALE, "questions": SESS.QUESTIONS, "schedule": schedule,
           "run_dir": str(run_dir).replace(str(Path.home()), "~"), "started": time.strftime("%Y-%m-%dT%H:%M:%S"), "turns": [], "cost": 0.0, "complete": False, "stopped_at_cap": False}
    (run_dir / "step").write_text("1")
    clock0 = L2E_T0 if SESS.QUESTIONS == 3 else int(time.time() * 1000)  # L2e: the clock the prompts name
    (run_dir / "clock").write_text(str(clock0))  # D3's data clock (--clock-file): one turn = 60 s; other arms ignore it
    daemon = rb.Daemon(arm, workload, run_dir)
    session = None
    try:
        for t in turns:
            k = t["turn"]
            (run_dir / "step").write_text(str(k))
            (run_dir / "clock").write_text(str(clock0 + (k - 1) * 60_000))
            prompt = t["q"] + "\n" + rb.workloads.ANSWER_RULE
            if SESS.QUESTIONS == 3:  # L2e: every arm is told the time (and any event) at the start of each turn
                prompt = SESS.time_note(k) + " " + prompt
            if k == 1:
                prompt = "You answer questions about live data by calling the tools you are given.\n\n" + prompt
            if k == COMPACT_AFTER + 1:
                prompt = compact_summary(run_dir, COMPACT_AFTER) + "You answer questions about live data by calling the tools you are given.\n\n" + prompt
                session = None
            log_from = len(rb.read_log(run_dir))
            if dry:
                st = rb.Stack(daemon)
                if arm in ("jdogo_fresh_refresh", "jdogo_fresh_policy", "jdogo_fresh_temporal"):  # exercise the refresh path: data moved since the last turn
                    seen = re.findall(r"ctx_[0-9a-f]{16}", " ".join(e.get("text", "") for e in rb.read_log(run_dir) if e.get("tool")))
                    if seen:  # D2: the agent asks; D3: the policy refreshes on its own, then a historical query must not
                        ask = {"freshness": "latest"} if arm == "jdogo_fresh_refresh" else {}
                        st.tool("jdogo_ctx", {"op": "query", "handle": seen[0], "expr": "count", **ask})
                        if arm == "jdogo_fresh_policy" and k > 2:
                            st.tool("jdogo_ctx", {"op": "query", "handle": seen[0], "expr": "count", "version": 1})
                        if arm == "jdogo_fresh_temporal" and k > 2:  # D4: an exact past minute, an unobserved one, history
                            at = lambda m: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime((clock0 + m) / 1000))  # noqa: E731
                            st.tool("jdogo_ctx", {"op": "query", "handle": seen[0], "expr": "count", "at": {"as_of": at(60_000)}})
                            st.tool("jdogo_ctx", {"op": "query", "handle": seen[0], "expr": "count", "at": {"as_of": at(90_000)}})
                            if k == 5:
                                st.tool("jdogo_ctx", {"op": "checkpoint", "handle": seen[0], "label": "deployment"})
                            st.tool("jdogo_ctx", {"op": "history", "handle": seen[0]})
                for tool in WHOLE[workload]:
                    st.tool(tool)
                st.close()
                r = {"answer": "ANSWER: " + (", ".join(map(str, t["expect"])) if isinstance(t["expect"], list) else str(t["expect"])),
                     "cost": 0.0, "cost_source": "dry_run"}
            else:
                r = rb.ADAPTERS[cfg["cli"]](cfg, run_dir, prompt, daemon.server(), session, f"turn{k}")
                if r.get("cost") is None:
                    r["cost"], r["cost_source"] = rb.list_price(cfg, r), "list_price"
            session = r.get("session") or session
            log = rb.read_log(run_dir)
            calls = [e for e in log[log_from:] if e.get("tool")]
            correct, stale = SESS.score(t, r.get("answer"))
            usage = turn_usage(run_dir / f"turn{k}.out", cfg["cli"])
            rec["turns"].append({
                "turn": k, "kind": t["kind"], "expect": t["expect"], "correct": correct, "stale": stale,
                **({"category": t["category"], "ref_turns": t["ref_turns"], "unknown_answer": SESS.is_unknown(r.get("answer")),
                    "temporal_mismatch": SESS.temporal_mismatch(t, r.get("answer")),
                    "temporal_args": [{x: (e.get("args") or {}).get(x) for x in ("op", "at", "from", "to", "label", "version", "fromVersion", "toVersion") if (e.get("args") or {}).get(x) is not None}
                                      for e in calls if e["tool"] == "jdogo_ctx" and any((e.get("args") or {}).get(x) is not None for x in ("at", "from", "to", "label", "version", "fromVersion", "toVersion")) or (e["tool"] == "jdogo_ctx" and (e.get("args") or {}).get("op") in ("history", "checkpoint"))],
                    "temporal_refusals": [m for e in calls if e["tool"] == "jdogo_ctx" for m in re.findall(r"^(?:from: |to: )?(NOT_OBSERVED_AT|NOT_RETAINED|BEFORE_FIRST_OBSERVATION|IN_THE_FUTURE|UNKNOWN_LABEL|UNKNOWN_VERSION|BAD_TIME|BAD_SELECTOR|BAD_LABEL|CONFLICTING_FRESHNESS_REQUEST)", e.get("text") or "")]}
                   if SESS.QUESTIONS == 3 else {}),
                "answer": (r.get("answer") or "")[-1500:], "log_from": log_from, "log_to": len(log),
                "tool_calls": len(calls), "tool_output_tokens": sum(e.get("tokens") or 0 for e in calls),
                "ctx_ops": [((e.get("args") or {}).get("op")) for e in calls if e["tool"] == "jdogo_ctx"],
                "refresh_asks": [((e.get("args") or {}).get("freshness")) for e in calls
                                 if e["tool"] == "jdogo_ctx" and (e.get("args") or {}).get("freshness") in ("latest", "max_age")],
                # JSON answers carry "status":"refreshed"; text answers (slice, diff, snapshot) start "Freshness: refreshed"
                "refreshed": sum(1 for e in calls if e["tool"] == "jdogo_ctx" and status_of(e) == "refreshed"),
                "refresh_failed": sum(1 for e in calls if e["tool"] == "jdogo_ctx" and status_of(e) == "refresh_failed"),
                "historical": sum(1 for e in calls if e["tool"] == "jdogo_ctx" and status_of(e) == "historical"),
                "refresh_triggers": [m for e in calls if e["tool"] == "jdogo_ctx" for m in re.findall(r'\\?"trigger\\?":\\?"(\w+)', e.get("text") or "")],
                "after_compaction": k > COMPACT_AFTER,
                **usage,
                "tools": [e["tool"] for e in calls],
                **{x: r.get(x) for x in ("prompt_tokens", "cached_tokens", "completion_tokens", "cost", "cost_source",
                                          "agent_turns", "latency_ms", "error")}})
            rec["cost"] = round(rec["cost"] + (r.get("cost") or 0), 6)
            if ledger.data["total"] + rec["cost"] > ledger.cap:
                rec["stopped_at_cap"] = True
                break
            if r.get("error") and not r.get("answer"):
                break
        rec["complete"] = len(rec["turns"]) == len(turns) and not rec["stopped_at_cap"]
    finally:
        daemon.stop()
    for x in ("prompt_tokens", "cached_tokens", "completion_tokens", "tool_calls", "tool_output_tokens"):
        rec[x] = sum(tt.get(x) or 0 for tt in rec["turns"])
    rec["correct"] = sum(bool(tt["correct"]) for tt in rec["turns"])
    rec["stale"] = sum(bool(tt["stale"]) for tt in rec["turns"])
    rec["snapshots"] = sum(tt["ctx_ops"].count("snapshot") for tt in rec["turns"])
    for x in ("model_requests", "uncached_input_tokens", "cache_write_tokens", "cache_read_tokens"):
        vals = [tt.get(x) for tt in rec["turns"]]
        rec[x] = sum(v for v in vals if v is not None) if any(v is not None for v in vals) else None
    rec["refresh_asks"] = sum(len(tt.get("refresh_asks") or []) for tt in rec["turns"])
    ins = run_dir / "insights-1.json"
    if ins.exists():
        try:
            rec["proxy_freshness"] = json.loads(ins.read_text()).get("freshness")
        except json.JSONDecodeError:
            rec["proxy_freshness"] = None
    return rec


def turn_usage(out_file, cli):
    """Exact counts from the CLI's own output, where it reports them: model requests and the input split (uncached,
    cache write, cache read). Claude Code's JSON gives num_turns (one per model request) and usage; others: None."""
    keys = ("model_requests", "uncached_input_tokens", "cache_write_tokens", "cache_read_tokens")
    if cli != "claude" or not out_file.exists():
        return dict.fromkeys(keys)
    try:
        d = json.loads(out_file.read_text().split("\n--- stderr ---\n")[0])
    except (json.JSONDecodeError, IndexError):
        return dict.fromkeys(keys)
    u = d.get("usage") or {}
    return {"model_requests": d.get("num_turns"), "uncached_input_tokens": u.get("input_tokens"),
            "cache_write_tokens": u.get("cache_creation_input_tokens"), "cache_read_tokens": u.get("cache_read_input_tokens")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True)
    ap.add_argument("--models", default="codex,claude-haiku")
    ap.add_argument("--arms", default="A,B,C,D")
    ap.add_argument("--workloads", default="k8s")
    ap.add_argument("--seed", type=int, default=101)
    ap.add_argument("--seeds", default=None, help="comma list; overrides --seed (L2c: independent sessions per arm)")
    ap.add_argument("--cap", type=float, required=True, help="dollars for the whole phase, across invocations")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--stop-ratio", type=float, default=0, help="stop when a session costs more than this x its estimate")
    a = ap.parse_args()
    out_dir = HERE / "results" / "l2" / (a.phase + ("-dry" if a.dry_run else ""))
    out_dir.mkdir(parents=True, exist_ok=True)
    import fcntl
    lock = open(out_dir / "run.lock", "w")
    try:  # one runner per phase: two runners share run dirs and the ledger (L2d Amendment 2)
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit(f"another ls_run.py holds {out_dir / 'run.lock'}; stop it first")
    ledger = Ledger(out_dir / "spend.json", a.cap)
    raw = out_dir / "sessions.jsonl"
    seeds = [int(x) for x in a.seeds.split(",")] if a.seeds else [a.seed]
    # seed outermost: each seed finishes every workload and arm before the next starts, so a cap stop leaves whole replicates
    for model, seed, wl, arm in ((m, sd, w, ar) for m in a.models.split(",") for sd in seeds
                                 for w in a.workloads.split(",") for ar in a.arms.split(",")):
        if any(x["model"] == model and x["arm"] == arm and x["workload"] == wl and x["seed"] == seed and x.get("complete")
               for x in ledger.data["sessions"]):
            continue  # resume: a session already complete in this phase is not run again
        est = 0.0 if a.dry_run else ledger.estimate(model, arm)
        if ledger.data["total"] + est > a.cap:
            print(f"STOP before {model} {arm} {wl}: spent ${ledger.data['total']:.2f} + estimate ${est:.2f} > cap ${a.cap:.2f}", flush=True)
            return 3
        est_one = 0.0 if a.dry_run else ledger.estimate(model, arm)
        rec = run_session(model, arm, wl, seed, out_dir, ledger, a.dry_run)
        ledger.add(rec)
        with raw.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        print(f"done {model} {arm} {wl} seed {seed}: {rec['correct']}/{len(rec['turns'])} correct, {rec['stale']} stale, "
              f"${rec['cost']:.2f} (phase total ${ledger.data['total']:.2f}){' STOPPED AT CAP' if rec['stopped_at_cap'] else ''}", flush=True)
        if rec["stopped_at_cap"]:
            return 3
        if a.stop_ratio and est_one and rec["cost"] > a.stop_ratio * est_one:  # plan section 5: per-session stop rule
            print(f"STOP after {model} {arm} {wl} seed {seed}: ${rec['cost']:.2f} > {a.stop_ratio} x estimate ${est_one:.2f}", flush=True)
            return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
