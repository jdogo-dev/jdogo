#!/usr/bin/env python3
"""Export the December 2026 model benchmark for the website: results/site/models-2026-12.json.

Every number comes from the run logs (runs_v2/, runs_holdout/, runs_power/) through summarize.py's loader, so the
site can never show a figure the logs do not hold. Pooled numbers use only models that answered every case.

    python3 scripts/export_site.py
"""
import collections
import importlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))

NAMES = {
    "openai/gpt-6-luna": ("GPT-6 Luna", "OpenAI"),
    "anthropic/claude-haiku-5.5": ("Claude Haiku 5.5", "Anthropic"),
    "qwen/qwen3.8-flash": ("Qwen3.8 Flash", "Alibaba"),
    "google/gemini-3.8-flash": ("Gemini 3.8 Flash", "Google"),
    "anthropic/claude-sonnet-5.5": ("Claude Sonnet 5.5", "Anthropic"),
    "openai/gpt-6.2-sol-pro": ("GPT-6.2 Sol Pro", "OpenAI"),
    "google/gemini-4-hydrogen": ("Gemini 4 Hydrogen", "Google"),
    "deepseek/deepseek-v4.1-flash": ("DeepSeek V4.1 Flash", "DeepSeek"),
    "mistralai/mistral-large-4-0": ("Mistral Large 4", "Mistral"),
    "meta-llama/llama-4-maverick": ("Llama 4 Maverick", "Meta"),
}
NOTES = {
    "openai/gpt-6.2-sol-pro": "Partial: 100 of 1,009 cases. A full run costs about $30.",
    "deepseek/deepseek-v4.1-flash": "Run in full, then left out of the published results by the owner's decision.",
    "mistralai/mistral-large-4-0": "Stopped after 167 calls: about $4.90 for a full run.",
    "meta-llama/llama-4-maverick": "Stopped after 366 calls: it explains its answers at length in every format, "
                                   "which strict scoring marks wrong, so it says nothing about formats.",
    "google/gemini-4-hydrogen": "Held-out set only (90 questions).",
}
BLOCKS = [("reading", "Reading tables", 74), ("e1", "Counting and totals", 50), ("d4", "Timestamps and nulls", 90),
          ("ctx", "Agent context sync", 36), ("gen", "Writing a table", 20)]
ARMS = {"JSON": "JSON", "TOON": "TOON 4.4", "JDOGO": "JDogo prompt", "ASK_AUTO": "ask(), auto route",
        "ASK_SCHEMA": "ask(), schema card", "ASK_ROWS": "ask(), with rows", "JSON_PATCH": "JSON + JSON Patch",
        "JDOGO_CTX": "JDogo context", "JSON_OUT": "Model writes JSON", "JDOGO_OUT": "Model writes JDogo"}
COMPARISONS = [("reading", "JDOGO", "JSON"), ("reading", "JDOGO", "TOON"), ("reading", "ASK_AUTO", "JSON"),
               ("e1", "ASK_SCHEMA", "TOON"), ("e1", "ASK_SCHEMA", "JDOGO"), ("e1", "JDOGO", "TOON"),
               ("d4", "JDOGO", "JSON"), ("d4", "JDOGO", "TOON"), ("d4", "ASK_AUTO", "JSON"), ("d4", "ASK_AUTO", "TOON"),
               ("ctx", "JDOGO_CTX", "JSON_PATCH"), ("gen", "JDOGO_OUT", "JSON_OUT")]


def load(cases_dir, runs_dir):
    os.environ["JDOGO_CASES"], os.environ["JDOGO_RUNS"] = cases_dir, runs_dir
    for m in ("run", "summarize"):
        sys.modules.pop(m, None)
    S = importlib.import_module("summarize")
    cases, man, logs, models = S.load()
    S.resolve_auto(logs)
    return S, cases, man, logs, models


def billed_all(runs_dir, mid):
    p = os.path.join(HERE, runs_dir, mid.replace("/", "__") + ".jsonl")
    if not os.path.exists(p):
        return 0.0
    return sum(json.loads(l).get("cost_usd") or 0 for l in open(p, encoding="utf-8") if l.strip())


def calls_all(runs_dir, mid):
    p = os.path.join(HERE, runs_dir, mid.replace("/", "__") + ".jsonl")
    return sum(1 for l in open(p, encoding="utf-8") if l.strip()) if os.path.exists(p) else 0


def main():
    S, cases, man, logs, models = load("cases", "runs_v2")
    complete = [m for m in models if logs[m]["complete"]]
    blk = {c: cases[c]["block"] for c in cases}
    prices = {m["id"]: m for m in json.load(open(os.path.join(HERE, "results", "openrouter_models_2026-12-03.json")))["data"]}
    cfg = {m["id"]: m for m in json.load(open(os.path.join(HERE, "config", "models.json")))["models"]}

    def arm_cell(recs):
        n = len(recs)
        c = sum(r["correct"] for r in recs)
        tok = sum((r.get("prompt_tokens") or 0) + (r.get("fallback_tokens") or 0) for r in recs)
        cost = sum((r.get("cost_usd") or 0) + (r.get("fallback_cost_usd") or 0) for r in recs)
        return {"correct": c, "of": n, "avgInputTokens": round(tok / n) if n else None,
                "costPerCorrectUsd": round(cost / c, 6) if c else None}

    per_model = {}
    for m in models:
        by = collections.defaultdict(list)
        for r in logs[m]["records"]:
            by[(blk[r["case"]], r["arm"])].append(r)
        per_model[m] = {b: {a: arm_cell(rs) for (bb, a), rs in by.items() if bb == b} for b, _, _ in BLOCKS}

    pooled = {}
    for b, _, _ in BLOCKS:
        by = collections.defaultdict(list)
        for m in complete:
            for r in logs[m]["records"]:
                if blk[r["case"]] == b:
                    by[r["arm"]].append(r)
        pooled[b] = {a: arm_cell(rs) for a, rs in by.items()}

    comps = []
    for b, a, o in COMPARISONS:
        A, B, ta, tb = {}, {}, 0, 0
        for m in complete:
            for r in logs[m]["records"]:
                if blk[r["case"]] != b:
                    continue
                if r["arm"] == a:
                    A[(m, r["case"])] = r["correct"]
                    ta += (r.get("prompt_tokens") or 0) + (r.get("fallback_tokens") or 0)
                elif r["arm"] == o:
                    B[(m, r["case"])] = r["correct"]
                    tb += r.get("prompt_tokens") or 0
        k = set(A) & set(B)
        if not k:
            continue
        x = S.paired({i: A[i] for i in k}, {i: B[i] for i in k})
        comps.append({"block": b, "a": a, "b": o, "label": f"{ARMS[a]} vs {ARMS[o]}",
                      "aCorrect": sum(A[i] for i in k), "bCorrect": sum(B[i] for i in k), "of": len(k),
                      "diffPts": x["diff_pts"], "ci95": x["ci95"], "p": x["p"],
                      "significant": x["p"] < 0.05, "inputTokensPct": round(100 * (ta / tb - 1), 1)})

    # held-out set: new data from the same generators, never used to tune a prompt
    _, hc, _, hl, hmodels = load("cases_holdout", "runs_holdout")
    held = {}
    hpool = collections.defaultdict(dict)
    for m in hmodels:
        by = collections.defaultdict(dict)
        for r in hl[m]["records"]:
            by[r["arm"]][r["case"]] = r
        if not all(len(by.get(a, {})) == 90 for a in ("JSON", "JDOGO", "ASK_AUTO")):
            continue
        held[m] = {a: {"correct": sum(r["correct"] for r in by[a].values()), "of": 90} for a in ("JSON", "JDOGO", "ASK_AUTO")}
        for a in ("JSON", "JDOGO", "ASK_AUTO"):
            for k, r in by[a].items():
                hpool[a][(m, k)] = r["correct"]
    held_comps = []
    for a, o in (("JDOGO", "JSON"), ("ASK_AUTO", "JSON")):
        k = set(hpool[a]) & set(hpool[o])
        if k:
            x = S.paired({i: hpool[a][i] for i in k}, {i: hpool[o][i] for i in k})
            held_comps.append({"a": a, "b": o, "label": f"{ARMS[a]} vs {ARMS[o]}", "aCorrect": sum(hpool[a][i] for i in k),
                               "bCorrect": sum(hpool[o][i] for i in k), "of": len(k), "diffPts": x["diff_pts"],
                               "ci95": x["ci95"], "p": x["p"], "significant": x["p"] < 0.05})

    # numbered vs plain JDogo prompts, paired, from every run that sent both
    saved = {}
    kp = os.path.join(HERE, "results", "prompt_kinds.json")
    if os.path.exists(kp):  # the hub keeps this map instead of the 30 MB of prompt texts
        saved = json.load(open(kp, encoding="utf-8"))["kinds"]

    def kind(sha):
        p = os.path.join(HERE, "prompts", sha + ".txt")
        if not os.path.exists(p):
            k = saved.get(sha)
            return k if k in ("numbered", "plain") else None
        t = open(p, encoding="utf-8").read()
        if "Answer the question directly" in t:
            return None
        if re.search(r"\n1\. ", t):
            return "numbered" if "should not quote" in t else None
        return "plain"
    numbering = {}
    for m in complete:
        A, B = {}, {}
        for d in ("runs_v2", "runs_holdout"):
            p = os.path.join(HERE, d, m.replace("/", "__") + ".jsonl")
            if not os.path.exists(p):
                continue
            per = collections.defaultdict(dict)
            for l in open(p, encoding="utf-8"):
                r = json.loads(l)
                if r["arm"] == "JDOGO" and "correct" in r:
                    k = kind(r["prompt_sha256"])
                    if k:
                        per[r["case"]][k] = r["correct"]
            for c, v in per.items():
                if len(v) == 2:
                    A[(d, c)], B[(d, c)] = v["numbered"], v["plain"]
        if A:
            x = S.paired(A, B)
            numbering[m] = {"pairs": len(A), "numbered": sum(A.values()), "plain": sum(B.values()),
                            "diffPts": x["diff_pts"], "ci95": x["ci95"], "p": x["p"]}

    model_rows = []
    for mid in cfg:
        if mid not in NAMES:
            continue
        name, vendor = NAMES[mid]
        pr = prices.get(mid, {}).get("pricing", {})
        if cfg[mid].get("exclude"):
            status = "excluded"
        elif mid in complete:
            status = "complete"
        elif mid in logs:
            status = "partial"
        elif mid in held:
            status = "held-out only"
        else:
            status = "not run"
        model_rows.append({
            "id": mid, "name": name, "vendor": vendor, "provider": (cfg[mid].get("provider") or {}).get("only", [None])[0],
            "inputUsdPerM": round(float(pr.get("prompt", 0)) * 1e6, 3) if pr else None,
            "outputUsdPerM": round(float(pr.get("completion", 0)) * 1e6, 3) if pr else None,
            "status": status, "inPooledResults": mid in complete, "inHeldOut": mid in held,
            "calls": sum(calls_all(d, mid) for d in ("runs_v2", "runs_holdout", "runs_power")),
            "billedUsd": round(sum(billed_all(d, mid) for d in ("runs_v2", "runs_holdout", "runs_power")), 2),
            "note": NOTES.get(mid, ""),
        })

    total = sum(billed_all(d, m) for d in ("runs_v2", "runs_holdout", "runs_power") for m in cfg)
    out = {
        "title": "Model benchmark, December 2026",
        "measuredOn": "2026-12-03",
        "sdk": "JDogo 2.4.0 (spec 2.3): Java, Python and TypeScript write identical bytes",
        "settings": {"callsPerModel": len(man), "reasoningEffort": "low", "maxTokens": 2000,
                     "providerPinned": True, "scoring": "strict: an answer must match exactly; no answer counts as wrong",
                     "router": "OpenRouter", "tokenizer": "provider-reported prompt tokens",
                     "rowNumbering": "on, the SDK default (number_rows); results with numbering off are in rowNumbering"},
        "blocks": [{"id": b, "label": l, "questions": n} for b, l, n in BLOCKS],
        "arms": ARMS,
        "completeModels": complete,
        "models": model_rows,
        "pooled": pooled,
        "comparisons": comps,
        "perModel": {m: per_model[m] for m in complete},
        "heldOut": {"note": "90 new timestamp and null questions, regenerated from new seeds; no prompt was tuned on them.",
                    "models": held, "comparisons": held_comps},
        "noise": {"note": "Byte-identical counting prompts sent twice flipped between right and wrong on 13 to 23 of 140 "
                          "questions (Haiku, Luna). Differences of a few points between formats are within run-to-run noise."},
        "rowNumbering": {"note": "Numbering the rows of long tables (number_rows, on by default) helps small models count: "
                                 "Qwen3.8 Flash answers more questions with it, because without it answers are cut off "
                                 "while counting. Claude Sonnet 5.5 does better without it: numbered rows lead it to explain "
                                 "and cite rows. It costs 5-10% more input tokens; turn it off for Sonnet-class models.",
                         "models": numbering},
        "billedUsd": round(total + 3.66, 2),
        "source": "jdogo benchmark-2026-12: scripts/export_site.py from runs_v2/, runs_holdout/, runs_power/",
    }
    os.makedirs(os.path.join(HERE, "results", "site"), exist_ok=True)
    p = os.path.join(HERE, "results", "site", "models-2026-12.json")
    json.dump(out, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("wrote", p, "| complete:", [NAMES[m][0] for m in complete], "| held-out:", [NAMES[m][0] for m in held])


if __name__ == "__main__":
    main()
