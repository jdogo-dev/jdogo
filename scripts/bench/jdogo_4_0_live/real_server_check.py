"""Codex answers questions about a real database through the official SQLite MCP server, directly or through
@jdogo/mcp-proxy --adaptive. Reuses the live benchmark's Codex adapter, list prices and tool-output log (arm_proxy.mjs).

  python3 real_server_check.py run --arms direct,adaptive_401 --repeats 3 --round <name> --budget-usd 5
  python3 real_server_check.py report --round <name>

Server: mcp-server-sqlite (2025.4.25, with mcp<2, as in benchmarks/mcp-dogfood) on a fresh copy of
benchmarks/mcp-dogfood/data/shop.db per run. Arms:
  direct        the server as it is
  adaptive_401  @jdogo/mcp-proxy 4.0.1 as published (vendor/jdogo-v401-00fa59f7cadd), --adaptive
  adaptive_fix  ADAPTIVE_FIX_DIST (a later build under test), --adaptive
"""
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

os.environ.setdefault("RC_BUILD", "v401-00fa59f7cadd")
import run_live_benchmark as rb  # noqa: E402

HERE = Path(__file__).resolve().parent
DB = HERE.parents[2] / "benchmarks" / "mcp-dogfood" / "data" / "shop.db"
SERVER = ["uvx", "--with", "mcp<2", "mcp-server-sqlite", "--db-path"]
ARMS = {
    "direct": None,
    "adaptive_401": str(HERE / "vendor" / "jdogo-v401-00fa59f7cadd" / "mcp-proxy" / "dist"),
    "adaptive_fix": os.environ.get("ADAPTIVE_FIX_DIST", ""),
}

# Answers computed from shop.db with SQL and Python (see the round's README).
TASKS = [
    {"id": "paid_total", "q": "What is the total value of all orders that have been paid? Round to 2 decimals.", "num": 51179.19, "tol": 0.01},
    {"id": "top_spender", "q": "Which customer has spent the most across all their orders? Give the customer id.", "ids": ["C0056"]},
    {"id": "slowest_event", "q": "Which event type has the highest average latency, and what is that average in ms (1 decimal)?",
     "ids": ["add_to_cart"], "num": 537.6, "tol": 0.06},
    {"id": "staff06_rejects", "q": "Which accounts had a 'reject' action by staff_06 anywhere in their audit history? List the account ids.",
     "ids": ["ACC-0101", "ACC-0104", "ACC-0111", "ACC-0115"], "exact_ids": r"ACC-\d+"},
    {"id": "hall3_max", "q": "What is the highest temperature (temp_c) recorded by sensor hall-3?", "num": 22.9, "tol": 0.001},
    {"id": "slowest_ship", "q": "Which order took the longest from creation to shipping? Give the order id.", "ids": ["ORD-10027"]},
]
PROMPT = ("You answer questions about a shop's database by calling the tools you are given.\n\n{q}\n" + rb.workloads.ANSWER_RULE)


def score(task, answer):
    m = re.findall(r"ANSWER:\s*(.+)", answer or "")
    a = m[-1].strip() if m else ""
    if not a:
        return False
    ok = True
    if "ids" in task:
        ok &= all(i.lower() in a.lower() for i in task["ids"])
    if "exact_ids" in task:
        ok &= sorted(set(re.findall(task["exact_ids"], a))) == sorted(task["ids"])
    if "num" in task:
        nums = [float(x.replace(",", "")) for x in re.findall(r"-?\d[\d,]*\.?\d*", a.replace(task["ids"][0], "") if "ids" in task else a)]
        ok &= any(abs(n - task["num"]) <= task["tol"] for n in nums)
    return bool(ok)


def run_one(arm, task, rep, out_dir, round_):
    cfg = {**rb.MODELS["codex"], "arm": arm}
    run_dir = out_dir / f"{arm}-{task['id']}-{rep}"
    shutil.rmtree(run_dir, ignore_errors=True)
    (run_dir / "cwd").mkdir(parents=True)
    db = run_dir / "shop.db"
    shutil.copy(DB, db)
    below = SERVER + [str(db)]
    dist = ARMS[arm]
    if dist:
        below = [rb.NODE, str(Path(dist) / "cli.js"), "--adaptive", "--context-dir", str(run_dir / "ctx"),
                 "--insights-json", str(run_dir / "insights-1.json"), "--"] + below
    cmd = [rb.NODE, str(HERE / "arm_proxy.mjs"), "log", str(run_dir / "tool_log.jsonl"), str(run_dir / "state"), "--"] + below
    env = {"PATH": rb.ENV["PATH"], "HOME": str(Path.home()), "PROXY_DIST": rb.PROXY_DIST}
    r = rb.codex(cfg, run_dir, PROMPT.format(q=task["q"]), (cmd, env), None, "turn1")
    cost = rb.list_price(cfg, r)
    log = rb.read_log(run_dir)
    calls = [e for e in log if e.get("tool")]
    tools = {}
    for e in calls:
        tools[e["tool"]] = tools.get(e["tool"], 0) + 1
    routes = {}
    for p in run_dir.glob("insights-*.json"):
        for k, v in (json.loads(p.read_text()).get("routes") or {}).items():
            if isinstance(v, (int, float)) and v:
                routes[k] = routes.get(k, 0) + v
    return {"round": round_, "model": "codex", "cli_model": cfg["model"], "arm": arm, "proxy_dist": dist, "task_id": task["id"],
            "repeat": rep, "started": time.strftime("%Y-%m-%dT%H:%M:%S"), "answer": (r.get("answer") or "")[-1500:],
            "correct": score(task, r.get("answer")), "cost": cost, "cost_source": "list_price",
            "prompt_tokens": r.get("prompt_tokens"), "cached_tokens": r.get("cached_tokens"), "completion_tokens": r.get("completion_tokens"),
            "tool_calls": len(calls), "tools_called": tools, "tool_output_tokens": sum(e.get("tokens") or 0 for e in calls),
            "queries": [(e.get("args") or {}).get("query") or (e.get("args") or {}).get("expr") for e in calls][:12],
            "proxy_routes": routes, "error": r.get("error"), "latency_ms": r.get("latency_ms")}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "report"])
    ap.add_argument("--arms", default="direct,adaptive_401")
    ap.add_argument("--only", default="")
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--round", required=True)
    ap.add_argument("--budget-usd", type=float, default=0)
    a = ap.parse_args()
    out = HERE / "results" / "rounds" / a.round
    raw = out / "raw_runs.jsonl"
    if a.cmd == "report":
        return report(raw)
    assert a.budget_usd > 0, "--budget-usd is required"
    arms = a.arms.split(",")
    for arm in arms:
        assert arm in ARMS and (arm == "direct" or ARMS[arm]), f"arm {arm} has no proxy build"
    tasks = [t for t in TASKS if not a.only or t["id"] in a.only.split(",")]
    out.mkdir(parents=True, exist_ok=True)
    work = rb.WORK / "real-server" / a.round
    done = {(r["arm"], r["task_id"], r["repeat"]) for r in map(json.loads, raw.read_text().splitlines())} if raw.exists() else set()
    spent = sum(r["cost"] for r in map(json.loads, raw.read_text().splitlines())) if raw.exists() else 0.0
    for rep in range(1, a.repeats + 1):
        for i, t in enumerate(tasks):
            order = arms[(i + rep) % len(arms):] + arms[:(i + rep) % len(arms)]  # rotate which arm goes first
            for arm in order:
                if (arm, t["id"], rep) in done:
                    continue
                if spent >= a.budget_usd:
                    print(f"budget reached: ${spent:.4f}")
                    return
                rec = run_one(arm, t, rep, work, a.round)
                spent += rec["cost"]
                with raw.open("a") as f:
                    f.write(json.dumps(rec) + "\n")
                print(f"{arm:13} {t['id']:16} r{rep} ok={rec['correct']} cost=${rec['cost']:.4f} tools={rec['tool_calls']} "
                      f"out={rec['tool_output_tokens']} err={bool(rec['error'])} total=${spent:.4f}", flush=True)
    report(raw)


def report(raw):
    rows = [json.loads(x) for x in raw.read_text().splitlines() if x.strip()]
    arms = sorted({r["arm"] for r in rows})
    print(f"{'arm':14} {'correct':>8} {'cost':>9} {'$/correct':>10} {'tool out/run':>13} {'calls/run':>10}")
    for arm in arms:
        rs = [r for r in rows if r["arm"] == arm]
        c = sum(r["correct"] for r in rs)
        cost = sum(r["cost"] for r in rs)
        print(f"{arm:14} {c:>3}/{len(rs):<4} ${cost:>8.4f} {('$%.4f' % (cost / c)) if c else '-':>10} "
              f"{sum(r['tool_output_tokens'] for r in rs) / len(rs):>13,.0f} {sum(r['tool_calls'] for r in rs) / len(rs):>10.1f}")
    print()
    for t in TASKS:
        line = f"{t['id']:16}"
        for arm in arms:
            rs = [r for r in rows if r["arm"] == arm and r["task_id"] == t["id"]]
            if rs:
                line += f"  {arm}: {sum(r['correct'] for r in rs)}/{len(rs)} ${sum(r['cost'] for r in rs) / len(rs):.4f} out={sum(r['tool_output_tokens'] for r in rs) // len(rs)}"
        print(line)


if __name__ == "__main__":
    main()
