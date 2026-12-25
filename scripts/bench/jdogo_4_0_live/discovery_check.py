"""Tool discovery check: does Codex offer the lens tools to the model on a cold start?

Each trial is a fresh `codex exec` with the lens server attached (as in lens_check.py) and one question: is a tool
named lens_list available? It measures discovery only, separately from answer accuracy. Variants alternate so that
machine load affects them equally:
  default   the server as in rounds 14 and 17
  required  the same plus `mcp_servers.data.required=true` (Codex waits for a required server before the session)

  python3 discovery_check.py --trials 30 --out results/discovery/<name>
"""
import argparse, json, shutil, time
from pathlib import Path
import lens_check as lc
import run_live_benchmark as rb

PROMPT = ("Look at the tools available to you right now. Is there a tool whose name contains `lens_list`? "
          "Do not call any tool except to look up the list of tools. Reply with exactly YES or NO.")


def trial(variant, i, out):
    run_dir = out / f"{variant}-{i}"
    shutil.rmtree(run_dir, ignore_errors=True)
    (run_dir / "cwd").mkdir(parents=True)
    below, path = lc.server("lens")
    cmd = [rb.NODE, str(lc.HERE / "arm_proxy.mjs"), "log", str(run_dir / "tool_log.jsonl"), str(run_dir / "state"), "--"] + below
    env = {"PATH": path, "HOME": str(Path.home()), "PROXY_DIST": rb.PROXY_DIST}
    cfg = {**rb.MODELS["codex"], "arm": "lens"}
    orig = rb.sh
    def sh(c, *a, **k):
        if variant == "required":
            j = c.index("-m")
            c = c[:j] + ["-c", "mcp_servers.data.required=true"] + c[j:]
        return orig(c, *a, **k)
    rb.sh = sh
    try:
        r = rb.codex(cfg, run_dir, PROMPT, (cmd, env), None, "turn1")
    finally:
        rb.sh = orig
    ans = (r.get("answer") or "").strip().upper()
    cost = rb.list_price(cfg, r)
    return {"variant": variant, "trial": i, "found": ans.endswith("YES") or ans == "YES", "answer": r.get("answer", "")[:200],
            "latency_ms": r.get("latency_ms"), "prompt_tokens": r.get("prompt_tokens"), "cached_tokens": r.get("cached_tokens"),
            "completion_tokens": r.get("completion_tokens"), "error": r.get("error"), "cost": cost,
            "started": time.strftime("%Y-%m-%dT%H:%M:%S")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=30)
    ap.add_argument("--variants", default="default,required")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    raw = out / "trials.jsonl"
    done = {(r["variant"], r["trial"]) for r in map(json.loads, raw.read_text().splitlines())} if raw.exists() else set()
    work = Path.home() / ".cache" / "jdogo-live-bench" / "discovery" / out.name
    for i in range(1, a.trials + 1):
        for v in a.variants.split(","):
            if (v, i) in done:
                continue
            rec = trial(v, i, work)
            with raw.open("a") as f:
                f.write(json.dumps(rec) + "\n")
            print(f"{v:9} {i:3} found={rec['found']} {rec['latency_ms']}ms {rec['answer'][:40]!r}", flush=True)
    rows = [json.loads(x) for x in raw.read_text().splitlines()]
    for v in a.variants.split(","):
        rs = [r for r in rows if r["variant"] == v]
        print(f"{v}: {sum(r['found'] for r in rs)}/{len(rs)} found")


if __name__ == "__main__":
    main()
