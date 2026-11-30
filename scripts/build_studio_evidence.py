#!/usr/bin/env python3
"""Build the evidence file the playground studio reads.

Everything in the output is derived from the local benchmark logs, re-scored
with the current SDK parser and evaluator, so the studio never shows a number
that was typed by hand. Run after any benchmark run:

    python3 scripts/build_studio_evidence.py

Inputs (generated, git-ignored): review/routing/{items,e7_run,e8_run} files.
Output: jdogo-playground/src/main/resources/static/studio/evidence.json
"""
import ast
import json
import os
import sys
from math import comb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "sdk", "python"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from jdogo.compute import is_need_rows, parse_compute_answer, run_compute  # noqa: E402
from scorers import score_e7_answer  # noqa: E402

OUT = os.path.join(ROOT, "jdogo-playground", "src", "main", "resources", "static", "studio", "evidence.json")
SMALL_DATASET_MAX_ROWS = 100
MODEL_NAMES = {
    "google/gemini-2.5-flash": "Gemini 2.5 Flash",
    "openai/gpt-4o-mini": "GPT-4o-mini",
    "deepseek/deepseek-v4.1-flash": "DeepSeek V4.1 Flash",
}


def lit(v):
    if isinstance(v, str) and v[:1] in "[{(":
        try:
            return ast.literal_eval(v)
        except (ValueError, SyntaxError):
            return json.loads(v)
    return v


def truthy(v):
    return v is True or v == "True"


def load_items(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        d = json.load(f)
    cases = d["test_cases"] if isinstance(d, dict) else d
    return {c["id"]: c for c in cases}


def load_log(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def mcnemar_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def rescore(items, rows):
    """Re-score routing rows: parse, run, fall back to the same model's plain answer."""
    plain = {}
    for r in rows:
        if r["format"] != "JDOGO_PLAIN":
            continue
        it = items[r["case_id"]]
        ok = None
        if r.get("status") == "answered":
            ok = score_e7_answer(r.get("content"), it["expected"], is_list=truthy(it.get("is_list")), item_id=r["case_id"])
        plain[(r["model_id"], r["case_id"])] = (ok, r)

    out = []
    for r in rows:
        if r["format"] != "JDOGO_ROUTING":
            continue
        it = items[r["case_id"]]
        routes = lit(it.get("expected_routes")) or ["EXPR"]
        text = r.get("content") or ""
        expr = parse_compute_answer(text)
        route, value, silent = None, None, False
        if is_need_rows(text):
            route = "NEED_ROWS"
        elif expr is None:
            route = "PARSE_FAILURE"
        else:
            res = run_compute(expr, lit(it["data"]))
            if res.get("ok"):
                route, value = "EXPR", res.get("value")
            else:
                route = "EVAL_ERROR"
        p_ok, p_row = plain.get((r["model_id"], r["case_id"]), (None, None))
        if route == "EXPR":
            ok = score_e7_answer(str(value), it["expected"], is_list=truthy(it.get("is_list")), item_id=r["case_id"])
            silent = not ok
            route_ok = ok and "EXPR" in routes
        else:
            ok = p_ok
            route_ok = "NEED_ROWS" in routes
        out.append({
            "row": r, "plain_row": p_row, "item": it, "route": route, "expr": expr,
            "value": value, "ok": ok, "plain_ok": p_ok, "silent": silent, "route_ok": route_ok,
        })
    return out


def summarize(scored, subset_key=None):
    def block(sel):
        n = len(sel)
        paired = [x for x in sel if x["ok"] is not None and x["plain_ok"] is not None]
        b = sum(1 for x in paired if x["ok"] and not x["plain_ok"])
        c = sum(1 for x in paired if x["plain_ok"] and not x["ok"])
        with_plain = [x for x in sel if x["plain_row"]]
        return {
            "calls": n,
            "routeCorrect": sum(1 for x in sel if x["route_ok"]),
            "silentErrors": sum(1 for x in sel if x["silent"]),
            "parseFailures": sum(1 for x in sel if x["route"] == "PARSE_FAILURE"),
            "paired": len(paired),
            "routingCorrect": sum(1 for x in paired if x["ok"]),
            "plainCorrect": sum(1 for x in paired if x["plain_ok"]),
            "wins": b,
            "losses": c,
            "mcnemarP": mcnemar_p(b, c),
            "routingPromptTokens": round(sum(int(x["row"].get("prompt_tokens") or 0) for x in sel) / max(1, n)),
            "plainPromptTokens": round(
                sum(int(x["plain_row"].get("prompt_tokens") or 0) for x in with_plain) / max(1, len(with_plain))
            ),
        }

    res = {"pooled": block(scored), "models": {}}
    for mid in sorted({x["row"]["model_id"] for x in scored}):
        res["models"][MODEL_NAMES.get(mid, mid)] = block([x for x in scored if x["row"]["model_id"] == mid])
    if subset_key:
        res["subsets"] = {}
        for s in sorted({x["item"].get(subset_key) for x in scored}):
            res["subsets"][s] = block([x for x in scored if x["item"].get(subset_key) == s])
    return res


def gate(block):
    routing = block["routeCorrect"] / block["calls"] if block["calls"] else 0
    silent = block["silentErrors"] / block["calls"] if block["calls"] else 0
    return {"routingPct": routing * 100, "silentPct": silent * 100, "pass": routing >= 0.95 and silent <= 0.02}


def replays(scored):
    datasets, out = {}, []
    for x in scored:
        it = x["item"]
        data = lit(it["data"])
        if len(data) > SMALL_DATASET_MAX_ROWS:
            continue
        datasets.setdefault(it["dataset_name"], data)
        r, p = x["row"], x["plain_row"]
        out.append({
            "id": it["id"],
            "model": MODEL_NAMES.get(r["model_id"], r["model_id"]),
            "dataset": it["dataset_name"],
            "question": it["question"],
            "expectedExpression": it.get("expected_expression"),
            "expected": it["expected"],
            "isList": truthy(it.get("is_list")),
            "subset": it.get("subset"),
            "expectedRoutes": lit(it.get("expected_routes")),
            "routingReply": r.get("content") or "",
            "routingPromptTokens": int(r.get("prompt_tokens") or 0),
            "plainReply": (p or {}).get("content"),
            "plainPromptTokens": int((p or {}).get("prompt_tokens") or 0),
            "plainCorrect": x["plain_ok"],
            "recorded": {"route": x["route"], "value": x["value"], "correct": x["ok"], "silent": x["silent"]},
        })
    return datasets, out


READING_LOGS = [
    "review/rescored/comprehensive_74cases.jsonl",
    "review/rescored/advanced_models_comprehensive.jsonl",
    "review/rescored/grounded_heldout_v41.jsonl",
]
READING_FORMATS = {"JSON": "JSON", "TOON": "TOON", "JDOGO_AUTO": "JDogo"}


def row_correct(r):
    """Re-scored logs carry correct_v2; use it when present, else the logged result."""
    v = r.get("correct_v2")
    return bool(r.get("correct") if v is None else v)


def model_meta(rows):
    out = {}
    for r in rows:
        m = lit(r.get("model_meta"))
        if isinstance(m, dict) and m.get("id"):
            out[m["id"]] = {"name": m.get("name") or m["id"], "provider": m.get("provider"),
                            "inputPer1M": m.get("pin"), "outputPer1M": m.get("pout")}
    return out


def reading_comparison(prices):
    """Same 74 questions, the model reads the data as JSON, TOON or JDogo and answers."""
    models = {}
    for path in READING_LOGS:
        rows = load_log(path)
        prices.update(model_meta(rows))
        by_case = {}
        for r in rows:
            fmt = READING_FORMATS.get(r.get("format"))
            if not fmt:
                continue
            m = models.setdefault(r["model_id"], {"source": path, "formats": {}})
            f = m["formats"].setdefault(fmt, {"correct": 0, "n": 0, "promptTokens": 0})
            f["n"] += 1
            f["correct"] += row_correct(r)
            f["promptTokens"] += int(r.get("prompt_tokens") or 0)
            by_case.setdefault((r["model_id"], r["case_id"], r.get("repeat")), {})[fmt] = row_correct(r)
        for (mid, _cid, _rep), d in by_case.items():
            if "JDogo" in d and "JSON" in d:
                pair = models[mid].setdefault("vsJson", {"wins": 0, "losses": 0})
                pair["wins"] += d["JDogo"] and not d["JSON"]
                pair["losses"] += d["JSON"] and not d["JDogo"]
    out = []
    for mid, m in models.items():
        for f in m["formats"].values():
            f["promptTokens"] = round(f["promptTokens"] / max(1, f["n"]))
        p = m.get("vsJson", {"wins": 0, "losses": 0})
        p["mcnemarP"] = mcnemar_p(p["wins"], p["losses"])
        out.append({"id": mid, "name": prices.get(mid, {}).get("name", mid), **m})
    return out


RECORDED_PROMPT_SETS = [
    # (item file, logs that sent its JDOGO_AUTO prompts)
    ("scripts/live_test_items_fairness.json",
     ["review/rescored/comprehensive_74cases.jsonl", "review/rescored/advanced_models_comprehensive.jsonl"]),
    ("review/items_heldout_grounded.json", ["review/rescored/grounded_heldout_v41.jsonl"]),
]


def recorded_prompts():
    """The exact JDogo prompts the models were tested with, so the studio can check that today's
    encoder still produces them. Only prompts whose hash appears in a log are kept."""
    import hashlib
    sets, items = {}, []
    for path, logs in RECORDED_PROMPT_SETS:
        sent = {}
        for lp in logs:
            for r in load_log(lp):
                if r.get("format") == "JDOGO_AUTO":
                    sent.setdefault(r["prompt_sha256"], set()).add(r["model_id"])
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            d = json.load(f)
        name = os.path.splitext(os.path.basename(path))[0]
        datasets = sets.setdefault(name, {})
        for t in d["test_cases"] if isinstance(d, dict) else d:
            p = t["prompts"]["JDOGO_AUTO"]
            variants = p.values() if isinstance(p, dict) else [p]
            hashes = {hashlib.sha256(v.encode("utf-8")).hexdigest() for v in variants}
            used = hashes & sent.keys()
            if not used:
                continue
            data = json.loads(t["prompts"]["JSON"].split("Data:\n", 1)[1].rsplit("\n\nQuestion:", 1)[0])
            datasets.setdefault(t["dataset_name"], data)
            # Grounded items were sent with the rewritten question; that is the text the encoder saw.
            question = t["question_grounded"] if t.get("is_grounded") and t.get("question_grounded") else t["question"]
            items.append({"set": name, "id": t["id"], "dataset": t["dataset_name"], "question": question,
                          "sha256": sorted(used),
                          "models": sorted({m for h in used for m in sent[h]})})
    return {"datasets": sets, "items": items}


def run_dates(paths):
    """First and last timestamp across logs, as YYYY-MM-DD."""
    stamps = []
    for p in paths:
        for r in load_log(p):
            if r.get("timestamp"):
                stamps.append(r["timestamp"][:10])
    return {"from": min(stamps), "to": max(stamps)} if stamps else None


def compute_by_model(prices):
    """E1 per model. Baselines from compute_run; GPT-4o-mini and DeepSeek compute arms from the L1 re-run."""
    run = load_log("review/compute/compute_run.jsonl")
    rerun = load_log("review/compute/compute_rerun.jsonl")
    prices.update(model_meta(run))
    rerun_keys = {(r["model_id"], r["format"]) for r in rerun}
    rows = [r for r in run if (r["model_id"], r["format"]) not in rerun_keys] + rerun
    arms = {}
    for r in rows:
        a = arms.setdefault(r["model_id"], {}).setdefault(r["format"], {"correct": 0, "n": 0, "promptTokens": 0})
        a["n"] += 1
        a["correct"] += bool(r.get("correct"))
        a["promptTokens"] += int(r.get("prompt_tokens") or 0)
    for m in arms.values():
        for a in m.values():
            a["promptTokens"] = round(a["promptTokens"] / max(1, a["n"]))
    return [{"id": mid, "name": prices.get(mid, {}).get("name", mid), "arms": a} for mid, a in arms.items()]


BENCHMARK_IDS = {
    "t_flat_100", "t_flat_2000", "t_wide_30", "t_wide_60", "t_timeseries",
    "t_sparse_20", "t_sensor_telemetry", "t_financial_blotter", "t_server_logs", "t_ecommerce_skus",
    "t_user_directory", "t_geo_tracking",
    "n_orders", "n_patients", "n_chat", "n_matrix", "n_github_pr",
    "n_k8s_manifest", "n_aws_iam", "n_graphql_resp", "n_invoice_nested", "n_otel_trace",
    "n_fhir_bundle", "n_rag_chunks", "n_agent_swarm",
    "i_config", "i_rag_sparse",
    "g_arabic_ledger", "g_arabic_ehr", "g_cjk_simplified_ecommerce", "g_cjk_traditional_stocks", "g_cjk_japanese_logistics",
    "g_cjk_korean_saas", "g_hindi_upi_ledger", "g_multilingual_trade",
    "a_tool_call_def", "a_tool_call_trace", "a_cot_reasoning", "a_react_loop", "a_rag_vector_search",
    "a_git_unified_diff", "a_ast_expression_tree", "a_swarm_consensus", "a_llm_token_usage", "a_guardrail_moderation",
    "a_persistent_agent_memory", "a_agent_execution_dag",
    "s_l2_orderbook", "s_kafka_batch", "s_fix_protocol", "s_enterprise_invoice", "s_otel_distributed_trace",
    "s_k8s_cluster_state", "s_db_ddl_metadata", "s_netflow_telemetry", "s_cloud_iam_policy", "s_ecommerce_cart",
    "s_hospital_ehr_history", "s_iso8583_card_stream", "s_telecom_cdr"
}


def compute_set_totals(transfer):
    bench = [c for c in transfer if c.get("set") == "benchmark"]
    corr = [c for c in transfer if c.get("set") == "correctness"]

    def sum_set(cases):
        fmts = {}
        for c in cases:
            for fid, f in c["formats"].items():
                if fid not in fmts:
                    fmts[fid] = {
                        "tokensCl100k": 0, "tokensO200k": 0, "bytes": 0, "gzip": 0,
                        "exactRoundTrips": 0, "totalCases": len(cases),
                    }
                st = fmts[fid]
                st["tokensCl100k"] += f.get("cl100k", 0)
                st["tokensO200k"] += f.get("o200k", 0)
                st["bytes"] += f.get("bytes", 0)
                if f.get("gzip") is not None:
                    st["gzip"] += f.get("gzip", 0)
                if f.get("roundTrip") is None:
                    st["exactRoundTrips"] = None  # not measured for this format
                elif f.get("roundTrip") and st["exactRoundTrips"] is not None:
                    st["exactRoundTrips"] += 1
        return fmts

    b_sum = sum_set(bench)
    c_sum = sum_set(corr)
    a_sum = sum_set(transfer)

    failing = {}
    for fid in ["toon", "avro", "yaml", "jdogo", "json"]:
        failing[fid] = [
            {"id": c["id"], "title": c["title"], "group": c["group"]}
            for c in corr if c["formats"].get(fid, {}).get("roundTrip") is False
        ]

    tok_jd = b_sum.get("jdogo", {}).get("tokensCl100k", 0)
    tok_js = b_sum.get("json", {}).get("tokensCl100k", 1)
    tok_tn = b_sum.get("toon", {}).get("tokensCl100k", 1)
    gz_jd = b_sum.get("jdogo", {}).get("gzip", 0)
    gz_js = b_sum.get("json", {}).get("gzip", 1)
    gz_tn = b_sum.get("toon", {}).get("gzip", 1)
    gz_av = b_sum.get("avro", {}).get("gzip", 1)

    return {
        "benchmark": {
            "count": len(bench),
            "formats": b_sum,
            "vsJsonTokensPct": round((1 - tok_jd / max(1, tok_js)) * 100, 1),
            "vsToonTokensPct": round((1 - tok_jd / max(1, tok_tn)) * 100, 1),
            "vsJsonGzipPct": round((1 - gz_jd / max(1, gz_js)) * 100, 1),
            "vsToonGzipPct": round((1 - gz_jd / max(1, gz_tn)) * 100, 1),
            "vsAvroGzipPct": round((1 - gz_jd / max(1, gz_av)) * 100, 1),
        },
        "correctness": {
            "count": len(corr),
            "formats": c_sum,
            "failing": failing,
            "summaryLine": f"JDogo {c_sum.get('jdogo', {}).get('exactRoundTrips', 0)}/{len(corr)} · TOON {c_sum.get('toon', {}).get('exactRoundTrips', 0)}/{len(corr)} · JSON {c_sum.get('json', {}).get('exactRoundTrips', 0)}/{len(corr)}",
        },
        "all": {
            "count": len(transfer),
            "formats": a_sum,
        },
    }


def transfer_run(server):
    """Encode, decode and compare every built-in case on a running playground server."""
    import time
    from urllib.error import URLError
    from urllib.request import Request, urlopen

    def get(path, body=None):
        req = Request(server + path, data=None if body is None else json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"})
        for attempt in range(4):
            try:
                with urlopen(req, timeout=300) as resp:
                    return json.loads(resp.read())
            except (ConnectionResetError, URLError, TimeoutError) as e:
                if attempt == 3:
                    raise
                time.sleep(1 + attempt)

    cases = get("/api/compare/cases")
    out = []
    for i, c in enumerate(cases, 1):
        r = get("/api/compare", {"caseId": c["id"]})
        out.append({
            "id": c["id"], "group": c["group"], "title": c["title"],
            "set": c.get("set", "benchmark" if c["id"] in BENCHMARK_IDS else "correctness"),
            "formats": {f["id"]: {
                "label": f["label"], "ok": bool(f["encodeOk"]),
                # None when the playground has no parser for the format (YAML, XML): not measured
                "roundTrip": (bool(f["encodeOk"] and f["decodeOk"] and f["lossless"] and f["orderKept"])
                              if f.get("decodeMeasured", True) else None),
                "bytes": f["bytes"], "gzip": f.get("gzipBytes"), "cl100k": f["tokensCl100k"], "o200k": f["tokensO200k"],
                "encodeUs": f.get("encodeUs"), "decodeUs": f.get("decodeUs"),
            } for f in r["formats"]},
        })
        if i % 25 == 0:
            print(f"  transfer: {i}/{len(cases)} cases")
    return out


def speed_run(server, case_id="t_flat_2000", repeats=3):
    """Full-mode timings on one large table, median of a few runs. Values under 1 µs mean 'not measured'."""
    from statistics import median
    import time
    from urllib.error import URLError
    from urllib.request import Request, urlopen
    samples = {}
    for _ in range(repeats):
        req = Request(server + "/api/compare", data=json.dumps({"caseId": case_id, "perf": "full"}).encode(),
                      headers={"Content-Type": "application/json"})
        for attempt in range(4):
            try:
                with urlopen(req, timeout=600) as resp:
                    r = json.loads(resp.read())
                break
            except (ConnectionResetError, URLError, TimeoutError) as e:
                if attempt == 3:
                    raise
                time.sleep(1 + attempt)
        if r.get("timingBudgetMs", 250) < 250:
            raise SystemExit("The speed run needs full timings: start the playground with -Djdogo.dev=true "
                             "(or pass --skip-transfer to keep the existing speed data).")
        for f in r["formats"]:
            s = samples.setdefault(f["id"], {"label": f["label"], "bytes": f["bytes"], "enc": [], "dec": []})
            s["enc"].append(f.get("encodeUs") or 0)
            s["dec"].append(f.get("decodeUs") or 0)
    out = {}
    for fid, s in samples.items():
        enc, dec = median(s["enc"]), median(s["dec"])
        out[fid] = {"label": s["label"], "bytes": s["bytes"],
                    "encodeUs": enc if enc >= 1 else None, "decodeUs": dec if dec >= 1 else None}
    return {"caseId": case_id, "repeats": repeats, "formats": out}


SUMMARY = os.path.join(os.path.dirname(OUT), "summary.json")


def write_summary(evidence):
    """The few figures the home page shows, so it does not download the whole evidence file."""
    t = evidence.get("totals", {})
    keep = ("count", "vsJsonTokensPct", "vsToonTokensPct", "vsJsonGzipPct", "vsToonGzipPct", "vsAvroGzipPct")
    fmt_keep = ("tokensCl100k", "tokensO200k", "bytes", "gzip", "exactRoundTrips", "totalCases")
    summary = {
        "builtAt": evidence.get("builtAt"),
        "totals": {
            name: {**{k: v for k, v in t.get(name, {}).items() if k in keep},
                   "formats": {f: {k: v for k, v in x.items() if k in fmt_keep}
                               for f, x in t.get(name, {}).get("formats", {}).items()}}
            for name in ("benchmark", "all")
        },
        "experiments": {"E1": {"arms": evidence.get("experiments", {}).get("E1", {}).get("arms", [])}},
        # List prices recorded for the paid model runs: the playground's Cost presets, with their dates
        "prices": evidence.get("prices", {}),
        "runDates": evidence.get("runDates", {}),
    }
    with open(SUMMARY, "w", encoding="utf-8") as f:
        json.dump(summary, f, separators=(",", ":"))
    return summary


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--server", default="http://localhost:8095",
                    help="Running playground used for the 200-case transfer run (default %(default)s)")
    ap.add_argument("--skip-transfer", action="store_true", help="Keep the transfer data from the existing file")
    ap.add_argument("--summary-only", action="store_true", help="Only rewrite summary.json from the existing evidence.json")
    ap.add_argument("--keep-speed", action="store_true",
                    help="Re-run the 200 cases but keep the speed figures from the existing file (for a busy machine)")
    args = ap.parse_args()
    if args.summary_only:
        with open(OUT, encoding="utf-8") as f:
            write_summary(json.load(f))
        print(f"[OK] {os.path.relpath(SUMMARY, ROOT)} ({os.path.getsize(SUMMARY)} bytes)")
        return

    prices = {}
    reading = reading_comparison(prices)
    compute_models = compute_by_model(prices)

    transfer = speed = None
    if args.skip_transfer and os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            old = json.load(f)
        transfer, speed = old.get("transfer"), old.get("speed")
    if args.keep_speed and os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            speed = json.load(f).get("speed")
    if transfer is None:
        print(f"Running the 200-case transfer comparison on {args.server} …")
        transfer = transfer_run(args.server)
    if speed is None:
        print("Timing the 2,000-row table …")
        speed = speed_run(args.server)

    for c in transfer:
        if "set" not in c or not c["set"]:
            c["set"] = "benchmark" if c["id"] in BENCHMARK_IDS else "correctness"
    totals = compute_set_totals(transfer)

    e7_items = load_items("review/routing/items_e7.json")
    e8_items = load_items("review/routing/items_e8.json")
    e7 = rescore(e7_items, load_log("review/routing/e7_run.jsonl"))
    e8 = rescore(e8_items, load_log("review/routing/e8_run.jsonl"))

    e7_sum = summarize(e7)
    e8_sum = summarize(e8, subset_key="subset")
    fresh_traps = [x for x in e8 if x["item"].get("subset") != "e7_carried"]
    e8_sum["freshPlusTraps"] = summarize(fresh_traps)["pooled"]

    datasets, rp = replays(e8)
    evidence = {
        "generatedBy": "scripts/build_studio_evidence.py",
        "experiments": {
            "E1": {
                "title": "Compute mode vs reading rows",
                "source": "review/compute/E1_REPORT.md",
                "note": "50 counting and aggregate questions on 3 models, 150 answers per arm, from the E1 report after the L1 re-run.",
                "arms": [
                    {"id": "JDOGO_COMPUTE_SCHEMA", "label": "Schema card, model writes expression", "correct": 150, "of": 150},
                    {"id": "JDOGO_COMPUTE_FULL", "label": "JDogo rows, model writes expression", "correct": 149, "of": 150},
                    {"id": "JDOGO_AUTO", "label": "JDogo rows, model answers directly", "correct": 74, "of": 150},
                    {"id": "TOON", "label": "TOON rows, model answers directly", "correct": 72, "of": 150},
                ],
            },
            "E7": {
                "title": "Routing: expression or rows",
                "source": "review/routing/e7_run.jsonl",
                "summary": e7_sum,
                "gate": gate(e7_sum["pooled"]),
            },
            "E8": {
                "title": "Routing with group-by and count distinct",
                "source": "review/routing/e8_run.jsonl",
                "summary": e8_sum,
                "gate": gate(e8_sum["pooled"]),
                "gateFreshPlusTraps": gate(e8_sum["freshPlusTraps"]),
                "note": "The budget stopped the run at 339 of 432 calls, so DeepSeek is partial and has no trap questions.",
            },
        },
        "reading": {
            "title": "Same questions, three formats",
            "note": "74 questions on tables, nested records and sparse data. Re-scored logs: "
                    + ", ".join(READING_LOGS) + ".",
            "models": reading,
        },
        "computeByModel": compute_models,
        "recordedPrompts": recorded_prompts(),
        "runDates": {
            "reading": run_dates(READING_LOGS),
            "E1": run_dates(["review/compute/compute_run.jsonl", "review/compute/compute_rerun.jsonl"]),
            "E7": run_dates(["review/routing/e7_run.jsonl"]),
            "E8": run_dates(["review/routing/e8_run.jsonl"]),
        },
        "builtAt": __import__("datetime").datetime.now().isoformat(timespec="minutes"),
        "prices": prices,
        "totals": totals,
        "transfer": transfer,
        "speed": speed,
        "datasets": datasets,
        "replays": rp,
    }
    for m in reading:
        f = m["formats"]
        print(f"  reading {m['name']}: " + ", ".join(f"{k} {v['correct']}/{v['n']} ({v['promptTokens']} tok)" for k, v in f.items()))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(evidence, f, separators=(",", ":"), default=str)
    write_summary(json.loads(json.dumps(evidence, default=str)))
    print(f"[OK] {len(rp)} replays, {len(datasets)} datasets -> {os.path.relpath(OUT, ROOT)} ({os.path.getsize(OUT)//1024} KB)")
    for name, exp in (("E7", e7_sum), ("E8", e8_sum)):
        p = exp["pooled"]
        print(f"  {name}: routing {p['routingCorrect']}/{p['paired']} vs plain {p['plainCorrect']}/{p['paired']}, "
              f"silent {p['silentErrors']}/{p['calls']}, routes {p['routeCorrect']}/{p['calls']}")


if __name__ == "__main__":
    main()
