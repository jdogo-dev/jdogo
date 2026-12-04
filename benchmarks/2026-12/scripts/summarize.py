#!/usr/bin/env python3
"""Turn the run logs into clear results: results/summary.json, results/SUMMARY.md, results/playground_cases.json.

Every logged answer is scored again with scripts/run.py's score() (a scorer fix needs no new calls). Only answers
to the current prompts count (prompt SHA-256 must match cases/prompts.jsonl). Pooled numbers use only models that
answered every case.

SUMMARY.md starts with a scorecard, one line per JDogo feature, then the detail per block, cost per correct
answer, failure analysis and per-model tables.
"""
import collections
import glob
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# the Python SDK: JDOGO_PY, else ../jdogo-python (a workspace checkout), else the hub's sdk/python
sys.path.insert(0, os.environ.get("JDOGO_PY") or next((p for p in (os.path.join(os.path.dirname(HERE), "jdogo-python"),
    os.path.join(os.path.dirname(os.path.dirname(HERE)), "sdk", "python")) if os.path.isdir(p)), ""))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import run  # noqa: E402  (score(), the manifest, the run folder)

RUNS_DIR = run.RUNS_DIR
RANK = {"answered": 2, "empty": 1}


# ------------------------------------------------------------------ statistics

def mcnemar_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def paired(a, b):
    """a, b: {key: correct}. Difference a - b in points, 95% interval, McNemar exact p."""
    keys = sorted(set(a) & set(b))
    n = len(keys)
    if not n:
        return None
    x = sum(a[k] and not b[k] for k in keys)
    y = sum(b[k] and not a[k] for k in keys)
    d = (x - y) / n
    se = math.sqrt(max(x + y - (x - y) ** 2 / n, 0)) / n
    return {"n": n, "a_only": x, "b_only": y, "diff_pts": round(100 * d, 1),
            "ci95": [round(100 * (d - 1.96 * se), 1), round(100 * (d + 1.96 * se), 1)], "p": round(mcnemar_p(x, y), 4)}


# ------------------------------------------------------------------ loading

def load():
    cases, man = run.load_manifest()
    current = {(m["case"], m["arm"]): m["sha256"] for m in man}
    cfg = run.load_config()["models"]
    order = [m["id"] for m in cfg]
    excluded = {m["id"] for m in cfg if m.get("exclude")}   # kept on disk, left out of every result
    logs = {}
    for p in glob.glob(os.path.join(HERE, RUNS_DIR, "*.jsonl")):
        allrec = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
        if not allrec:
            continue
        latest = {}
        for r in allrec:
            k = (r["case"], r["arm"])
            if current.get(k) != r["prompt_sha256"]:
                continue
            if k not in latest or RANK.get(r["status"], 0) >= RANK.get(latest[k]["status"], 0):
                latest[k] = r
        recs = [r for r in latest.values() if r["status"] != "error"]
        for r in recs:
            if r["status"] in ("answered", "empty"):
                ok, detail = run.score(cases[r["case"]], r["arm"], r.get("content"))
                r["correct"], r["detail"] = bool(ok), detail
        if allrec[0]["model"] in excluded:
            continue
        logs[allrec[0]["model"]] = {"records": recs, "billed": sum(r.get("cost_usd") or 0 for r in allrec),
                                    "complete": len(recs) == len(man), "calls_made": len(allrec)}
    models = [m for m in order if m in logs] + [m for m in logs if m not in order]
    return cases, man, logs, models


def resolve_auto(logs):
    """ASK_AUTO is the shipped ask(): an expression is computed, NEED_ROWS falls back to the rows. The fallback answer
    is this model's JDOGO answer to the same question, and its cost is added."""
    for m, L in logs.items():
        by = {(r["case"], r["arm"]): r for r in L["records"]}
        for r in L["records"]:
            if r["arm"] != "ASK_AUTO":
                continue
            d = r.get("detail") or {}
            fb = by.get((r["case"], "JDOGO"))
            r["route"] = d.get("route", "rows")
            if r["route"] == "rows":
                r["correct"] = bool(fb and fb["correct"])
                r["fallback_cost"] = (fb or {}).get("cost_usd") or 0
                r["fallback_tokens"] = (fb or {}).get("prompt_tokens") or 0


# ------------------------------------------------------------------ aggregation

BLOCKS = [("reading", "Reading tables (74 questions)"), ("e1", "Counting and totals (50 questions)"),
          ("d4", "Timestamps and nulls (90 questions)"), ("ctx", "Agent context sync (36 questions)"),
          ("gen", "Writing a table (20 tasks)")]


def arm_stats(rs):
    ok = sum(r["correct"] for r in rs)
    na = sum(r["status"] != "answered" for r in rs)
    cost = sum((r.get("cost_usd") or 0) + (r.get("fallback_cost") or 0) for r in rs)
    pt = sum((r.get("prompt_tokens") or 0) + (r.get("fallback_tokens") or 0) for r in rs)
    ct = sum(r.get("completion_tokens") or 0 for r in rs)
    cached = sum(r.get("cached_tokens") or 0 for r in rs)
    out = {"n": len(rs), "correct": ok, "accuracy": round(ok / len(rs), 3) if rs else None, "no_answer": na,
           "accuracy_when_answered": round(ok / (len(rs) - na), 3) if len(rs) > na else None,
           "cost_usd": round(cost, 5), "usd_per_correct": round(cost / ok, 6) if ok else None,
           "prompt_tokens": pt, "completion_tokens": ct, "avg_completion": round(ct / len(rs)) if rs else 0,
           "cached_share": round(cached / pt, 3) if pt else 0}
    routes = collections.Counter(r.get("route") for r in rs if r["arm"] == "ASK_AUTO")
    if routes:
        out["routes"] = dict(routes)
    return out


def summarize(cases, man, logs, models):
    S = {"models": {}, "pooled": {}, "total_billed_usd": round(sum(L["billed"] for L in logs.values()), 4)}
    complete = [m for m in models if logs[m]["complete"]]
    S["complete_models"] = complete
    for m in models:
        blocks = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in logs[m]["records"]:
            blocks[r["block"]][r["arm"]].append(r)
        S["models"][m] = {"billed_usd": round(logs[m]["billed"], 4), "complete": logs[m]["complete"],
                          "blocks": {b: {a: arm_stats(rs) for a, rs in arms.items()} for b, arms in blocks.items()}}
    for b, _ in BLOCKS:
        arms = collections.defaultdict(list)
        for m in complete:
            for r in logs[m]["records"]:
                if r["block"] == b:
                    arms[r["arm"]].append(r)
        if not arms:
            continue
        got = {a: {(r["model"], r["case"]): r["correct"] for r in rs} for a, rs in arms.items()}
        comps = {}
        for a, c in (("JDOGO", "JSON"), ("JDOGO", "TOON"), ("ASK_SCHEMA", "JDOGO"), ("ASK_AUTO", "JDOGO"),
                     ("ASK_AUTO", "JSON"), ("JDOGO_CTX", "JSON_PATCH"), ("JDOGO_OUT", "JSON_OUT")):
            if a in got and c in got:
                comps[f"{a} vs {c}"] = paired(got[a], got[c])
        S["pooled"][b] = {"arms": {a: arm_stats(rs) for a, rs in arms.items()}, "paired": comps}
    qt = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
    why = collections.Counter()
    for m in complete:
        for r in logs[m]["records"]:
            if r["block"] == "d4":
                x = qt[r["question_type"]][r["arm"]]
                x[0] += r["correct"]
                x[1] += 1
                x[2] += r["status"] != "answered"
            if r["arm"].startswith("ASK_") and not r["correct"]:
                why[(r["arm"], (r.get("detail") or {}).get("why") or "wrong value")] += 1
            if r["arm"] in ("JSON_OUT", "JDOGO_OUT") and not r["correct"]:
                why[(r["arm"], (r.get("detail") or {}).get("why") or "rows differ")] += 1
    S["d4_by_question_type"] = {k: {a: {"correct": v[0], "n": v[1], "no_answer": v[2]} for a, v in arms.items()}
                                for k, arms in qt.items()}
    S["failures"] = {f"{a}: {w}": n for (a, w), n in why.most_common()}
    return S


# ------------------------------------------------------------------ report

ARM_NAMES = {"JSON": "JSON", "TOON": "TOON 4.4", "JDOGO": "JDogo", "ASK_SCHEMA": "ask(), schema card",
             "ASK_ROWS": "ask(), with rows", "ASK_AUTO": "ask(), auto route", "JSON_PATCH": "JSON + JSON Patch",
             "JDOGO_CTX": "JDogo context", "JSON_OUT": "writes JSON", "JDOGO_OUT": "writes JDogo"}


def pct(x):
    return "–" if x is None else f"{100 * x:.1f}%"


def money(x):
    return "–" if x is None else f"${x * 1000:.3f} per 1,000"


def verdict(comp):
    if not comp:
        return "not measured"
    d, (lo, hi), p = comp["diff_pts"], comp["ci95"], comp["p"]
    if p < 0.05:
        return ("**better**" if d > 0 else "**worse**") + f" by {abs(d)} pts (p={p})"
    return f"no significant difference ({d:+} pts, 95% CI {lo} to {hi})"


def render(S, models):
    P = S["pooled"]
    L = ["# JDogo benchmark: results", "",
         f"Models that answered every case: **{len(S['complete_models'])}** "
         f"({', '.join(m.split('/')[1] for m in S['complete_models']) or 'none yet'}). "
         f"Billed so far: **${S['total_billed_usd']:.2f}**. Pooled numbers use the complete models only.", "",
         "## Scorecard", "",
         "| Feature | Compared | JDogo side | Other side | Verdict | Input tokens | Cost per correct answer |",
         "|---|---|---|---|---|---|---|"]

    def row(block, label, a, b):
        p = P.get(block)
        if not p or a not in p["arms"] or b not in p["arms"]:
            return
        A, B = p["arms"][a], p["arms"][b]
        comp = p["paired"].get(f"{a} vs {b}")
        tok = f"{100 * (A['prompt_tokens'] / B['prompt_tokens'] - 1):+.0f}%" if B["prompt_tokens"] else "–"
        L.append(f"| {label} | {ARM_NAMES[a]} vs {ARM_NAMES[b]} | {pct(A['accuracy'])} | {pct(B['accuracy'])} | "
                 f"{verdict(comp)} | {tok} | {money(A['usd_per_correct'])} vs {money(B['usd_per_correct'])} |")

    row("reading", "Reading tables", "JDOGO", "JSON")
    row("reading", "Reading tables", "JDOGO", "TOON")
    row("reading", "ask() on reading questions", "ASK_AUTO", "JSON")
    row("e1", "Exact counts and totals", "ASK_SCHEMA", "JDOGO")
    row("e1", "Counting by reading rows", "JDOGO", "TOON")
    row("d4", "Timestamps and nulls", "JDOGO", "JSON")
    row("d4", "Timestamps and nulls", "JDOGO", "TOON")
    row("d4", "ask() on time and null data", "ASK_AUTO", "JSON")
    row("ctx", "Agent context sync", "JDOGO_CTX", "JSON_PATCH")
    row("gen", "Model writes a table", "JDOGO_OUT", "JSON_OUT")
    L += ["", "Accuracy counts an answer that never came (the model spent its whole output budget) as wrong; the block "
          "tables show those separately. Cost per correct answer is the billed cost of an arm divided by its correct "
          "answers; ask() auto includes the fallback call when the model asked for the rows. Input tokens compare the "
          "billed prompt tokens of the two arms.", ""]

    for b, title in BLOCKS:
        p = P.get(b)
        if not p:
            continue
        L += [f"## {title}", "", "| Arm | Correct | No answer | Accurate when answered | Avg prompt tokens | "
              "Avg output tokens | Cached input | Cost per correct |", "|---|---|---|---|---|---|---|---|"]
        for a, x in p["arms"].items():
            extra = f" (routes: {x['routes']})" if "routes" in x else ""
            L.append(f"| {ARM_NAMES.get(a, a)}{extra} | {x['correct']}/{x['n']} ({pct(x['accuracy'])}) | {x['no_answer']} | "
                     f"{pct(x['accuracy_when_answered'])} | {round(x['prompt_tokens'] / x['n']):,} | {x['avg_completion']:,} | "
                     f"{pct(x['cached_share'])} | {money(x['usd_per_correct'])} |")
        if p["paired"]:
            L += ["", "| Paired comparison | Difference | 95% CI | McNemar p |", "|---|---|---|---|"]
            for k, c in p["paired"].items():
                if c:
                    L.append(f"| {k} | {c['diff_pts']:+} pts | {c['ci95'][0]} to {c['ci95'][1]} | {c['p']} |")
        L.append("")

    if S["d4_by_question_type"]:
        L += ["## Timestamps and nulls by question type", "", "Correct/total; answers that never came in brackets.", "",
              "| Question type | JSON | TOON | JDogo | ask() auto | ask() schema |", "|---|---|---|---|---|---|"]
        for k, arms in sorted(S["d4_by_question_type"].items()):
            def cell(a):
                if a not in arms:
                    return ""
                x = arms[a]
                return f"{x['correct']}/{x['n']}" + (f" ({x['no_answer']})" if x["no_answer"] else "")
            L.append(f"| {k} | {cell('JSON')} | {cell('TOON')} | {cell('JDOGO')} | {cell('ASK_AUTO')} | {cell('ASK_SCHEMA')} |")
        L.append("")
    if S["failures"]:
        L += ["## Why answers failed (ask() and table-writing arms)", ""] + [f"- {k}: {v}" for k, v in S["failures"].items()] + [""]

    L += ["## Per model", "", "| Model | Complete | Billed | " + " | ".join(t.split(" (")[0] for _, t in BLOCKS) + " |",
          "|---|---|---|" + "---|" * len(BLOCKS)]
    for m in models:
        M = S["models"][m]
        cells = []
        for b, _ in BLOCKS:
            arms = M["blocks"].get(b, {})
            cells.append(", ".join(f"{ARM_NAMES.get(a, a)} {x['correct']}/{x['n']}" for a, x in arms.items()) or "–")
        L.append(f"| {m} | {'yes' if M['complete'] else 'no'} | ${M['billed_usd']:.2f} | " + " | ".join(cells) + " |")
    return "\n".join(L) + "\n"


def main():
    cases, man, logs, models = load()
    resolve_auto(logs)
    S = summarize(cases, man, logs, models)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(S, open(os.path.join(HERE, "results", "summary.json"), "w"), indent=1)
    md = render(S, models)
    open(os.path.join(HERE, "results", "SUMMARY.md"), "w").write(md)
    tok = collections.defaultdict(dict)
    for x in man:
        tok[x["case"]][x["arm"]] = {"sha256": x["sha256"], "o200k": x["o200k"]}
    res = collections.defaultdict(lambda: collections.defaultdict(dict))
    for m in models:
        for r in logs[m]["records"]:
            res[r["case"]][r["arm"]][m] = {"correct": r["correct"], "answer": (r.get("content") or "")[:300],
                                            "cost_usd": r.get("cost_usd"), "prompt_tokens": r.get("prompt_tokens"),
                                            "completion_tokens": r.get("completion_tokens"), "route": r.get("route")}
    out = [{**{k: c[k] for k in ("id", "block", "dataset", "question", "expected", "answer_type", "question_type")},
            "arms": {a: {**tok[c["id"]].get(a, {}), "results": res[c["id"]].get(a, {})} for a in c["arms"]}}
           for c in cases.values()]
    json.dump({"datasets_dir": "datasets/", "prompts_dir": "prompts/", "cases": out},
              open(os.path.join(HERE, "results", "playground_cases.json"), "w"), ensure_ascii=False)
    print(md)


if __name__ == "__main__":
    main()
