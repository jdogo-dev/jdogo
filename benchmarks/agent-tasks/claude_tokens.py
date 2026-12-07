#!/usr/bin/env python3
"""How Claude counts each format, estimated from finished Claude Code runs (no API key and no local Claude tokenizer).

    python3 claude_tokens.py runs-cli-v3 runs-cli-v4        # writes results/claude_tokens.json

The size tests count with o200k_base (OpenAI's tokenizer). Claude counts differently, and Claude Code's limit for one
tool result (25,000 tokens) uses Claude's count. For runs with exactly one tool call and two turns, the uncached input
is a fixed part (prompt, question) plus the result as Claude counts it. A least-squares fit of
`uncached = base + k[format] * o200k tokens of the result` gives k: Claude tokens per o200k token, per format.
An estimate: it includes the JSON escaping Claude Code adds around a result, and it is from one model.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WORK = Path.home() / ".cache/jdogo-cli-bench/work"
ARMS = {"direct": "json", "minjson": "minjson", "toon": "toon", "proxy": "jdogo"}


def main():
    rows = []
    for run in sys.argv[1:]:
        f = HERE / run / "claude-sonnet.jsonl"
        for line in f.read_text().splitlines() if f.exists() else []:
            r = json.loads(line)
            if r.get("error") or r["mcp_calls"] != 1 or r.get("turns") != 2:
                continue
            log = WORK / run / "claude-sonnet" / str(r["repeat"]) / r["task"] / r["arm"] / "tools.jsonl"
            if not log.exists():
                continue
            calls = [json.loads(x) for x in log.read_text().splitlines()]
            if len(calls) == 1 and calls[0].get("seenTokens", 0) > 1000:
                rows.append((ARMS[r["arm"]], r["input"] - r.get("cached", 0), calls[0]["seenTokens"]))
    fmts = list(ARMS.values())
    x = np.array([[1] + [s if a == f else 0 for f in fmts] for a, _, s in rows], float)
    y = np.array([u for _, u, _ in rows], float)
    coef = np.linalg.lstsq(x, y, rcond=None)[0]
    out = {"method": "least squares on single-read Claude Code runs: uncached input = base + k[format] * o200k tokens of the result",
           "runs": len(rows), "base_tokens": round(float(coef[0])), "mean_abs_error_tokens": round(float(np.mean(abs(x @ coef - y)))),
           "claude_tokens_per_o200k_token": {f: round(float(k), 2) for f, k in zip(fmts, coef[1:])},
           "runs_per_format": {f: sum(1 for a, _, _ in rows if a == f) for f in fmts}}
    (HERE / "results" / "claude_tokens.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
