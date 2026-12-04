#!/usr/bin/env python3
"""Run the 2026-12 benchmark on OpenRouter, under a hard spending cap.

    export OPENROUTER_API_KEY=...        (never written anywhere by this script)
    python3 scripts/run.py --dry-run     # projected cost from the prompt manifest and live prices
    python3 scripts/run.py --cap 40      # all models in config, cheapest first; resumes where it stopped

One JSON line per call goes to runs/<model>.jsonl: case, arm, prompt SHA-256, request parameters,
answer, score, usage, billed cost, cached tokens, provider, latency, attempts. Prompts are
referenced by hash (prompts/<sha>.txt). The key and request headers are never logged.

Cost control:
  - the global cap counts the billed cost OpenRouter returns for every call already made;
  - each model has its own budget (config); after 40 calls its cost is projected to the end,
    and the model is stopped early if the projection is over budget;
  - prompts share a prefix per (dataset, arm): one call per prefix is sent first to warm the
    provider's cache, then the rest; Anthropic models get an explicit cache breakpoint.
"""
import argparse
import collections
import concurrent.futures as cf
import datetime as dt
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# the Python SDK: JDOGO_PY, else ../jdogo-python (a workspace checkout), else the hub's sdk/python
sys.path.insert(0, os.environ.get("JDOGO_PY") or next((p for p in (os.path.join(os.path.dirname(HERE), "jdogo-python"),
    os.path.join(os.path.dirname(os.path.dirname(HERE)), "sdk", "python")) if os.path.isdir(p)), ""))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import jdogo  # noqa: E402
from scorers import strict_score  # noqa: E402

API = "https://openrouter.ai/api/v1/chat/completions"
# Run 1 (2026-12-03, SDK 2.3.0) is in runs/; run 2 (spec 2.3 fixes) logs to runs_v2/. Set JDOGO_RUNS to choose.
RUNS_DIR = os.environ.get("JDOGO_RUNS", "runs_v2")
CASES_DIR = os.environ.get("JDOGO_CASES", "cases")   # cases_holdout for the held-out check
SEP = "\n\nQuestion: "
LOCK = threading.Lock()


class Spend:
    """Billed cost so far, checked before every single call (not just when calls are queued)."""

    def __init__(self, cap, all_models, man):
        self.cap = cap
        self.total = sum(r.get("cost_usd") or 0 for m in all_models for r in read_log(m))
        self.model = collections.defaultdict(float)
        self.tokens = collections.defaultdict(int)   # o200k prompt tokens of the calls made, per model
        self.stop = {}
        self.o200k = {(x["case"], x["arm"]): x["o200k"] for x in man}
        for m in all_models:
            for r in read_log(m):
                self.model[m] += r.get("cost_usd") or 0
                self.tokens[m] += self.o200k.get((r["case"], r["arm"]), 0)

    def allow(self, model_cfg, remaining_o200k):
        m = model_cfg["id"]
        with LOCK:
            if "*" in self.stop:
                self.stop[m] = self.stop["*"]
            elif os.path.exists(os.path.join(HERE, RUNS_DIR, "STOP")):
                self.stop[m] = "STOP file"
            elif self.total >= self.cap - 0.05:
                self.stop[m] = f"global cap ${self.cap}"
            elif self.model[m] >= model_cfg["budget_usd"]:
                self.stop[m] = f"model budget ${model_cfg['budget_usd']}"
            elif self.tokens[m] >= 150_000:
                # cost per prompt token so far (output included), applied to the prompts still to send
                proj = self.model[m] + self.model[m] / self.tokens[m] * remaining_o200k
                if proj > model_cfg["budget_usd"] * 1.1:
                    self.stop[m] = f"projected ${proj:.2f} over the model budget ${model_cfg['budget_usd']}"
            return m not in self.stop

    def add(self, model_id, key, cost):
        with LOCK:
            self.total += cost
            self.model[model_id] += cost
            self.tokens[model_id] += self.o200k.get(key, 0)


SPEND = None


def load_config():
    return json.load(open(os.path.join(HERE, "config", "models.json")))


def load_manifest():
    cases = {c["id"]: c for c in json.load(open(os.path.join(HERE, CASES_DIR, "cases.json")))["cases"]}
    man = [json.loads(l) for l in open(os.path.join(HERE, CASES_DIR, "prompts.jsonl"))]
    return cases, man


def prices():
    p = os.path.join(HERE, "results", "openrouter_models_2026-12-03.json")
    return {m["id"]: m for m in json.load(open(p))["data"]}


def log_path(model):
    return os.path.join(HERE, RUNS_DIR, model.replace("/", "__") + ".jsonl")


def read_log(model):
    out = []
    p = log_path(model)
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            if line.strip():
                out.append(json.loads(line))
    return out


def spent_total(models):
    return sum(r.get("cost_usd") or 0 for m in models for r in read_log(m))


# ------------------------------------------------------------------ scoring

DATA_CACHE = {}


def dataset(name):
    if name not in DATA_CACHE:
        DATA_CACHE[name] = json.load(open(os.path.join(HERE, "datasets", name + ".json"), encoding="utf-8"))
    return DATA_CACHE[name]


def _rows_equal(got, want) -> bool:
    if not isinstance(got, list) or len(got) != len(want):
        return False
    for g, w in zip(got, want):
        if not isinstance(g, dict) or set(g) != set(w):
            return False
        for k, v in w.items():
            x = g[k]
            if isinstance(v, bool) or v is None or isinstance(v, str):
                if x != v:
                    return False
            elif not isinstance(x, (int, float)) or isinstance(x, bool) or abs(x - v) > 1e-9:
                return False
    return True


def score(case, arm, content):
    """(correct, detail). ASK arms: the model's expression is computed locally by JDogo."""
    if content is None:
        return False, {"why": "no answer"}
    if arm in ("JSON_OUT", "JDOGO_OUT"):
        want = json.loads(case["expected"])
        text = content.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        try:
            if arm == "JSON_OUT":
                got = json.loads(text)
            else:
                from jdogo.adapters import JDogoOutputParser
                got = JDogoOutputParser().parse(text)
        except Exception as e:  # noqa: BLE001 - a parse failure is the finding
            return False, {"why": "parse error: " + type(e).__name__}
        return _rows_equal(got, want), {"parsed_rows": len(got) if isinstance(got, list) else None}
    if arm == "ASK_AUTO":
        expr = jdogo.parse_compute_answer(content)
        if not expr:
            # ask() falls back to the rows: scored with this model's JDOGO answer to the same question
            return False, {"route": "rows", "why": "NEED_ROWS" if "NEED_ROWS" in content.upper() else "unparseable"}
        r = jdogo.run_compute(expr, dataset(case["dataset"]))
        if not r.get("ok"):
            return False, {"route": "rows", "expr": expr, "why": r.get("error")}
        v = r["value"]
        if isinstance(v, float):
            v = round(v, 2)
        return strict_score(str(v), case["expected"], case["answer_type"]), {"route": "compute", "expr": expr, "value": v}
    if arm.startswith("ASK_"):
        expr = jdogo.parse_compute_answer(content)
        if not expr or "NEED_ROWS" in expr.upper():
            return False, {"expr": expr, "why": "no expression"}
        r = jdogo.run_compute(expr, dataset(case["dataset"]))
        if not r.get("ok"):
            return False, {"expr": expr, "why": r.get("error")}
        v = r["value"]
        if isinstance(v, float):
            v = round(v, 2)
        return strict_score(str(v), case["expected"], case["answer_type"]), {"expr": expr, "value": v}
    return strict_score(content, case["expected"], case["answer_type"]), {}


# ------------------------------------------------------------------ requests

def build_request(model_cfg, supported, text):
    prefix, question = text.split(SEP, 1)
    if model_cfg["id"].startswith("anthropic/"):
        content = [{"type": "text", "text": prefix, "cache_control": {"type": "ephemeral"}},
                   {"type": "text", "text": SEP.lstrip("\n") + question}]
    else:
        content = text
    body = {"model": model_cfg["id"], "messages": [{"role": "user", "content": content}],
            "max_tokens": model_cfg.get("max_tokens", 2000), "usage": {"include": True}}
    if "reasoning" in supported:
        body["reasoning"] = {"effort": model_cfg.get("reasoning_effort", "low"), "exclude": True}
    if "temperature" in supported:
        body["temperature"] = 0
    if "seed" in supported:
        body["seed"] = 7
    if model_cfg.get("provider"):
        body["provider"] = model_cfg["provider"]   # one provider, so its prompt cache can hit
    return body


def post(body, key, timeout=180):
    req = urllib.request.Request(API, data=json.dumps(body).encode("utf-8"), method="POST",
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
                                          "X-Title": "JDogo benchmark"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def call(model_cfg, supported, case, m, key, remaining):
    if not SPEND.allow(model_cfg, remaining()):
        return None
    text = open(os.path.join(HERE, "prompts", m["sha256"] + ".txt"), encoding="utf-8").read()
    body = build_request(model_cfg, supported, text)
    rec = {"run": RUN_ID, "ts": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           "model": model_cfg["id"], "case": case["id"], "block": case["block"], "dataset": case["dataset"],
           "arm": m["arm"], "question_type": case["question_type"], "answer_type": case["answer_type"],
           "expected": case["expected"], "prompt_sha256": m["sha256"], "prompt_o200k": m["o200k"],
           "params": {k: v for k, v in body.items() if k not in ("messages", "model")}}
    errors, t0 = [], time.time()
    for attempt in range(1, 4):
        try:
            status, resp = post(body, key)
            ch = (resp.get("choices") or [{}])[0]
            msg = ch.get("message") or {}
            u = resp.get("usage") or {}
            content = msg.get("content")
            ok, detail = score(case, m["arm"], content)
            rec.update({"status": "answered" if content else "empty", "content": content,
                        "finish_reason": ch.get("finish_reason"), "correct": bool(ok), "detail": detail,
                        "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"),
                        "cached_tokens": (u.get("prompt_tokens_details") or {}).get("cached_tokens"),
                        "cache_write_tokens": (u.get("prompt_tokens_details") or {}).get("cache_write_tokens"),
                        "reasoning_tokens": (u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                        "cost_usd": u.get("cost"), "provider": resp.get("provider"),
                        "response_model": resp.get("model"), "http_status": status})
            break
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:500]
            errors.append({"http": e.code, "body": detail})
            if e.code in (401, 402):
                # the key expired, was revoked or ran out of credit: nothing else can succeed, stop the whole run
                with LOCK:
                    SPEND.stop["*"] = f"HTTP {e.code} from OpenRouter: {detail[:120]}"
                break
            if e.code in (400, 403, 404):
                break
        except Exception as e:  # timeouts, resets
            errors.append({"error": type(e).__name__ + ": " + str(e)[:200]})
        time.sleep(2 ** attempt)
    else:
        pass
    if "status" not in rec:
        rec.update({"status": "error", "correct": False, "cost_usd": 0})
    rec.update({"attempts": len(errors) + (0 if rec["status"] == "error" else 1), "errors": errors,
                "latency_ms": int((time.time() - t0) * 1000)})
    SPEND.add(model_cfg["id"], (case["id"], m["arm"]), rec.get("cost_usd") or 0)
    with LOCK:
        with open(log_path(model_cfg["id"]), "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


# ------------------------------------------------------------------ driver

def projected(model_cfg, man, price):
    p = price["pricing"]
    pin, pout = float(p["prompt"]), float(p["completion"])
    pread = float(p.get("input_cache_read", pin))
    tk = model_cfg.get("tokenizer_factor", 1.0)
    groups = collections.Counter((m["dataset"], m["arm"]) for m in man)
    inp = sum(m["o200k"] for m in man) * tk
    nocache = inp * pin + len(man) * model_cfg.get("est_output_tokens", 400) * pout
    cached_share = 0.85 * (1 - len(groups) / len(man))
    cached = inp * ((1 - cached_share) * pin + cached_share * pread) + len(man) * model_cfg.get("est_output_tokens", 400) * pout
    return nocache, cached


def run_model(model_cfg, supported, cases, man, key, cap, all_models, workers):
    mid = model_cfg["id"]
    # an empty answer cut off by the token limit is retried; any other answer is final
    # an empty answer cut off by the token limit is retried; any other answer is final,
    # as long as it was asked with the current prompt (a rebuilt prompt is asked again)
    current = {(m["case"], m["arm"]): m["sha256"] for m in man}
    done = {(r["case"], r["arm"]) for r in read_log(mid)
            if current.get((r["case"], r["arm"])) == r["prompt_sha256"]
            and (r["status"] == "answered" or (r["status"] == "empty" and (
                r.get("finish_reason") != "length"
                # cut off at the current limit is a final "no answer"; only a lower old limit is retried
                or (r.get("params") or {}).get("max_tokens") == model_cfg.get("max_tokens", 2000))))}
    todo = [m for m in man if (m["case"], m["arm"]) not in done]
    print(f"\n== {mid}: {len(done)} done, {len(todo)} to go, budget ${model_cfg['budget_usd']}", flush=True)
    if not todo:
        return "complete"
    first, rest, seen = [], [], set()
    for m in todo:
        k = (m["dataset"], m["arm"])
        (rest if k in seen else first).append(m)
        seen.add(k)
    left = {(m["case"], m["arm"]): m["o200k"] for m in todo}
    remaining = lambda: sum(left.values())

    def one(m):
        r = call(model_cfg, supported, cases[m["case"]], m, key, remaining)
        with LOCK:
            left.pop((m["case"], m["arm"]), None)
        return r

    for batch in (first, rest):
        with cf.ThreadPoolExecutor(max_workers=workers) as ex:
            for k, r in enumerate(ex.map(one, batch), 1):
                if k % 50 == 0:
                    log = read_log(mid)
                    print(f"   {len(log)} calls, ${sum(x.get('cost_usd') or 0 for x in log):.4f}, "
                          f"accuracy so far {sum(x['correct'] for x in log) / max(1, len(log)):.0%}", flush=True)
        if mid in SPEND.stop:
            break
    log = read_log(mid)
    print(f"   {mid}: {len(log)} calls, ${sum(x.get('cost_usd') or 0 for x in log):.4f}"
          + (f" -- stopped: {SPEND.stop[mid]}" if mid in SPEND.stop else ""), flush=True)
    return SPEND.stop.get(mid, "complete")


RUN_ID = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cap", type=float, default=40.0)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--models", nargs="*")
    ap.add_argument("--limit", type=int, default=0, help="only the first N prompts per model (smoke test)")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    cfg = load_config()
    cases, man = load_manifest()
    if args.limit:
        man = man[: args.limit]
    pr = prices()
    models = [m for m in cfg["models"] if not args.models or m["id"] in args.models]
    all_ids = [m["id"] for m in cfg["models"]]
    tot = [0, 0]
    for m in models:
        nc, c = projected(m, man, pr[m["id"]])
        tot[0] += nc
        tot[1] += c
        print(f"{m['id']:34s} calls {len(man)}  projected ${c:6.2f} (no caching ${nc:6.2f})  budget ${m['budget_usd']}")
    print(f"{'TOTAL':34s} projected ${tot[1]:.2f} (no caching ${tot[0]:.2f}); cap ${args.cap}; already spent ${spent_total(all_ids):.4f}")
    if args.dry_run:
        return
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        sys.exit("OPENROUTER_API_KEY is not set in this shell")
    # Check the key before the first paid call: valid, not expired, enough credit left for the cap.
    try:
        req = urllib.request.Request("https://openrouter.ai/api/v1/key", headers={"Authorization": "Bearer " + key})
        with urllib.request.urlopen(req, timeout=30) as r:
            info = json.loads(r.read().decode("utf-8")).get("data", {})
        left = info.get("limit_remaining")
        print(f"key ok: usage ${info.get('usage', 0):.2f}, limit {info.get('limit')}, remaining {left}", flush=True)
        if left is not None and left < args.cap:
            print(f"warning: the key has ${left:.2f} left, below the ${args.cap} cap", flush=True)
    except urllib.error.HTTPError as e:
        sys.exit(f"the key was rejected (HTTP {e.code}): check that it is valid and not expired")
    os.makedirs(os.path.join(HERE, RUNS_DIR), exist_ok=True)
    global SPEND
    SPEND = Spend(args.cap, all_ids, man)
    status = {}
    for m in models:
        if SPEND.total >= args.cap - 0.05:
            status[m["id"]] = "skipped: cap reached"
            continue
        supported = pr[m["id"]].get("supported_parameters") or []
        status[m["id"]] = run_model(m, supported, cases, man, key, args.cap, all_ids, args.workers)
        if os.path.exists(os.path.join(HERE, RUNS_DIR, "STOP")) or "*" in SPEND.stop:
            break
    print("\n== status", json.dumps(status, indent=1))
    print(f"== total spent ${spent_total(all_ids):.4f} of cap ${args.cap}")
    with open(os.path.join(HERE, RUNS_DIR, "DONE"), "w") as f:
        f.write(json.dumps({"run": RUN_ID, "status": status, "spent": spent_total(all_ids)}))


if __name__ == "__main__":
    main()
