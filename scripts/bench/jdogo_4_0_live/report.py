"""REPORT.md from results/raw_runs.jsonl. Every figure is computed here from the raw records; nothing is typed in."""
import json
import time
from collections import defaultdict
from pathlib import Path

ARMS = ["raw_json", "fair_json_query", "toon", "jdogo_3_0", "jdogo_4_0_rc", "gcf",
        "json_query_delta", "json_unified", "json_unified_delta", "jdogo_no_delta", "jdogo_no_lazy", "headroom"]

# Tasks whose wording, not the data path, decides the answer. They stay in every table below except the headline one.
WORDING_FAULTS = {
    "shop_out_of_stock": "turn 4 asks what went out of stock since the first check but never asks for a fresh check, and the data "
                         "changes after check 3; arms that answer from their three checks are marked wrong. The reworded "
                         "shop_out_of_stock_v2 asks for the fresh check, and every arm answered it correctly (round 5).",
}


def summarize(runs):
    n = len(runs)
    ok = sum(1 for r in runs if r["exact_correct"])
    cost = sum(r.get("cost") or 0 for r in runs)
    return {"runs": n, "correct": ok, "acc": ok / n if n else 0, "cost": cost, "cpt": cost / ok if ok else None,
            "inp": sum(r["prompt_tokens"] for r in runs),
            "uncached": sum(r["prompt_tokens"] - (r.get("cached_tokens") or 0) for r in runs), "out": sum(r["completion_tokens"] for r in runs),
            "tool_out": sum(r.get("tool_output_tokens") or 0 for r in runs),
            "turns": sum(r["agent_turns"] for r in runs) / n if n else 0, "calls": sum(r["tool_calls"] for r in runs) / n if n else 0,
            "lat": sum(r["end_to_end_latency_ms"] for r in runs) / n / 1000 if n else 0}


def pct(a, b):
    return "n/a" if a is None or not b else f"{(a - b) / b * 100:+.1f}%"


def table(groups, title):
    lines = [f"### {title}", "", "| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | "
             "Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for g in sorted(groups):
        s = {a: summarize(groups[g][a]) for a in ARMS if groups[g].get(a)}
        for a in ARMS:
            if a not in s:
                continue
            x = s[a]
            cpt = f"${x['cpt']:.4f}" if x["cpt"] is not None else "no correct run"
            lines.append(f"| {g} | {a} | {x['runs']} | {x['correct']} ({x['acc']:.0%}) | {x['inp']:,} | {x['uncached']:,} | {x['out']:,} | {x['tool_out']:,} | "
                         f"${x['cost']:.4f} | {x['turns']:.1f} | {x['calls']:.1f} | {x['lat']:.0f} | {cpt} | "
                         f"{pct(x['cpt'], s.get('raw_json', {}).get('cpt')) if a != 'raw_json' else '—'} | "
                         f"{pct(x['cpt'], s.get('fair_json_query', {}).get('cpt')) if a != 'fair_json_query' else '—'} |")
    return lines


def write(raw, path):
    by_model, by_wl, overall = defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list))
    for r in raw:
        by_model[r["model"]][r["arm"]].append(r)
        by_wl[r["workload"] + " / " + r["task_id"]][r["arm"]].append(r)
        overall["all"][r["arm"]].append(r)
    src = sorted({(r["model"], r.get("cost_source")) for r in raw})
    out = ["# JDogo adaptive MCP proxy: live agent benchmark", "",
           f"Built {time.strftime('%Y-%m-%d %H:%M')} from `results/raw_runs.jsonl` ({len(raw)} runs). Every figure below is computed from that file by `report.py`.", "",
           "Agents are the local CLIs on the user's own accounts (Claude Code, Codex, Gemini CLI), each answering through one MCP server. "
           "Multi-turn tasks resume the same CLI session, so earlier turns are re-sent and billed. One MCP stack per run stays alive across "
           "the CLI's invocations, as in an interactive session.", "",
           "**Cost source per model:** " + "; ".join(f"{m}: {'reported by the CLI' if c == 'provider_reported' else 'tokens x list price (results/prices.json)'}" for m, c in src), "",
           "Input tokens include each CLI's own system prompt and tool definitions, re-sent every agent turn; they are large and the same in every arm. "
           "Tool-output tokens are what the MCP layer sent, counted with o200k_base (an estimate for Claude and Gemini).", ""]
    out += table(overall, "All runs") + [""]
    if any(r["task_id"] in WORDING_FAULTS for r in raw):
        clean = defaultdict(lambda: defaultdict(list))
        for r in raw:
            if r["task_id"] not in WORDING_FAULTS:
                clean[r["model"]][r["arm"]].append(r)
        out += ["Tasks left out of the next table, because their wording decides the answer:", ""]
        out += [f"- `{t}`: {why}" for t, why in WORDING_FAULTS.items() if any(r["task_id"] == t for r in raw)] + [""]
        out += table(clean, "By model, without those tasks") + [""]
    out += table(by_model, "By model") + [""]
    out += table(by_wl, "By workload and task") + [""]
    reps = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for r in raw:
        reps[r["model"]][r["arm"]][r.get("repeat", 1)].append(r)
    if any(len(v) > 1 for m in reps.values() for v in m.values()):
        out += ["### Spread across repeats", "",
                "Cost per correct task in each repeat. Records with `seeded_from` were reused from an earlier round, not run again.", "",
                "| Model | Arm | Per repeat | Lowest | Highest | Reused repeats |", "|---|---|---|---:|---:|---|"]
        for m in sorted(reps):
            for a in ARMS:
                if a not in reps[m]:
                    continue
                per = {k: summarize(v) for k, v in sorted(reps[m][a].items())}
                cpts = [x["cpt"] for x in per.values() if x["cpt"] is not None]
                cells = "; ".join(f"{k}: {x['correct']}/{x['runs']}, " + (f"${x['cpt']:.4f}" if x["cpt"] is not None else "no correct run") for k, x in per.items())
                seeded = sorted({k for k, v in reps[m][a].items() if any(r.get("seeded_from") for r in v)})
                out.append(f"| {m} | {a} | {cells} | " + (f"${min(cpts):.4f} | ${max(cpts):.4f}" if cpts else "n/a | n/a")
                           + f" | {', '.join(map(str, seeded)) or 'none'} |")
        out.append("")
    # where the RC lost or tied
    out += ["### Where jdogo_4_0_rc lost or tied", "", "Per model and task, against the best other arm on accuracy, then cost per correct task.", ""]
    cells = defaultdict(lambda: defaultdict(list))
    for r in raw:
        cells[(r["model"], r["task_id"])][r["arm"]].append(r)
    found = False
    for key in sorted(cells):
        s = {a: summarize(v) for a, v in cells[key].items()}
        if "jdogo_4_0_rc" not in s or len(s) < 2:
            continue
        rc = s["jdogo_4_0_rc"]
        for a, x in s.items():
            if a == "jdogo_4_0_rc":
                continue
            worse_acc = rc["acc"] < x["acc"]
            worse_cost = rc["acc"] == x["acc"] and rc["cpt"] is not None and x["cpt"] is not None and rc["cpt"] >= x["cpt"]
            if worse_acc or worse_cost or (rc["cpt"] is None and x["cpt"] is None):
                found = True
                why = "lower accuracy" if worse_acc else ("both had no correct run" if rc["cpt"] is None else "same accuracy, cost per correct task not lower")
                out.append(f"- {key[0]} / {key[1]}: vs {a}: {why} (RC {rc['correct']}/{rc['runs']}, "
                           f"{'$%.4f' % rc['cpt'] if rc['cpt'] else 'n/a'}; {a} {x['correct']}/{x['runs']}, {'$%.4f' % x['cpt'] if x['cpt'] else 'n/a'})")
    if not found:
        out.append("- none in these runs")
    out += ["", "### jdogo_4_0_rc proxy routes and query checks", "", "| Model | Task | Routes (summed) | jdogo_query verified | Tools called |", "|---|---|---|---|---|"]
    for r in raw:
        if r["arm"] == "jdogo_4_0_rc":
            routes = ", ".join(f"{k}={v}" for k, v in (r.get("proxy_routes") or {}).items() if v)
            out.append(f"| {r['model']} | {r['task_id']} | {routes} | {r.get('jdogo_query_verified')} | {json.dumps(r.get('tools_called'))} |")
    out += ["", "### Failed runs", ""]
    bad = [r for r in raw if not r["exact_correct"]]
    out += [f"- {r['model']} / {r['arm']} / {r['task_id']}: answer `{(r.get('final_answer') or '').strip().splitlines()[-1][:120] if r.get('final_answer') else '(none)'}`"
            f"{'; errors: ' + str(r['retries_or_errors']) if r['retries_or_errors'] else ''}" for r in bad] or ["- none"]
    Path(path).write_text("\n".join(out) + "\n")
