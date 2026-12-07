#!/usr/bin/env python3
"""Check that the figures the READMEs quote come from the recorded benchmark evidence.

READMEs are written by hand, so after a new benchmark one can keep quoting the old run (the SDK READMEs quoted
the November model run until 3.0). This check reads README files and fails on:

  * model results   "N of M" where M is a block size of the newest model run (models-2026-12.json): N must be a
                    count that run recorded for that block. Block sizes of older runs (150, 444) are stale.
  * token counts    a number of 1,000 or more on a line that talks about tokens must be in the evidence files.
  * token savings   "−N%" or "N% fewer" about tokens must be a saving the evidence gives: against JSON or TOON,
                    for any tokenizer of the format benchmark or for a model-run comparison, written either with
                    one decimal or rounded down to a whole percent (the website's rule).

    python3 scripts/check_readme_figures.py                    # README.md
    python3 scripts/check_readme_figures.py --sdks             # also sdk/*/README.md at their pins
    python3 scripts/check_readme_figures.py path/to/README.md  # any README, such as an SDK worktree's
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "benchmarks" / "evidence"
MODELS = EVIDENCE / "models-2026-12.json"
# The chat benchmark in coding agents (Claude Code, Codex, Antigravity): its token and cost savings
AGENTS = ROOT / "benchmarks" / "agent-tasks" / "results" / "benchmark.json"
STALE_SIZES = {150: "the November run's counting block (3 models x 50)",
               444: "the November reading block (6 models x 74)"}


def ints(node, out: set[int]) -> set[int]:
    if isinstance(node, bool):
        return out
    if isinstance(node, (int, float)) and float(node).is_integer():
        out.add(int(node))
    elif isinstance(node, dict):
        for v in node.values():
            ints(v, out)
    elif isinstance(node, list):
        for v in node:
            ints(v, out)
    return out


def model_counts(models: dict) -> dict[int, set[int]]:
    """For each block size of the model run, the counts it recorded (pooled and per-model arms, comparisons)."""
    counts: dict[int, set[int]] = {}
    for blocks in [models["pooled"], *models["perModel"].values()]:
        for arms in blocks.values():
            for a in arms.values():
                counts.setdefault(a["of"], set()).add(a["correct"])
    for c in models["comparisons"]:
        counts.setdefault(c["of"], set()).update({c["aCorrect"], c["bCorrect"]})
    return counts


def savings(evidence: dict, models: dict, agents: dict | None = None) -> set[str]:
    """Every token saving the evidence supports, as written: '53.6' and its round-down '53'."""
    pct: list[float] = []
    for total in evidence["totals"].values():
        f = total["formats"]
        for key, v in f["jdogo"].items():
            if not key.startswith("tokens") or not isinstance(v, (int, float)):
                continue
            for base in ("json", "toon"):
                b = f.get(base, {}).get(key)
                if b:
                    pct.append((1 - v / b) * 100)
    for c in models["comparisons"]:
        pct.append(-c["inputTokensPct"])
    for arms in models["pooled"].values():  # an arm against JSON or TOON in the same block
        for base in ("JSON", "TOON"):
            if base in arms:
                for a in arms.values():
                    if a["avgInputTokens"] < arms[base]["avgInputTokens"]:
                        pct.append((1 - a["avgInputTokens"] / arms[base]["avgInputTokens"]) * 100)
    for r in (agents or {}).get("chat", {}).get("jdogo_against", []):
        for key in ("input_pct", "cost_pct"):
            if isinstance(r.get(key), (int, float)):
                pct.append(-r[key])
    out = set()
    for p in pct:
        if p > 0:
            out.add(f"{p:.1f}")
            out.add(str(math.floor(p + 1e-9)))
    return out


SAVING = re.compile(r"[−-](\d+(?:\.\d)?)%(?=[^.;|]*\btokens\b|\s+(?:vs|against)\b)"
                    r"|\b(\d+(?:\.\d)?)% fewer (?:prompt |input )?tokens")
COUNT = re.compile(r"\b(\d[\d,]*) of (\d[\d,]*)\b")
BIG = re.compile(r"(?<![\d.])(\d{1,3}(?:,\d{3})+|\d{4,})(?![\d.%×])")


def check(path: Path, known: set[int], counts: dict[int, set[int]], saved: set[str]) -> list[str]:
    problems = []
    fence = False
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        where = f"{path}:{n}"
        for m in COUNT.finditer(line):
            got, of = int(m.group(1).replace(",", "")), int(m.group(2).replace(",", ""))
            if of in STALE_SIZES:
                problems.append(f"{where}: '{m.group(0)}' is from {STALE_SIZES[of]}; use the December 2026 run")
            elif of in counts and got not in counts[of]:
                problems.append(f"{where}: '{m.group(0)}' is not a count the December 2026 run recorded for a block of {of}")
        if re.search(r"\btokens?\b", line, re.I):
            for m in BIG.finditer(re.sub(r"\]\([^)]*\)|https?://\S+", "", line)):
                if int(m.group(1).replace(",", "")) not in known:
                    problems.append(f"{where}: '{m.group(1)}' is not in the benchmark evidence")
            for m in SAVING.finditer(line):
                value = m.group(1) or m.group(2)
                if value not in saved:
                    problems.append(f"{where}: a saving of {value}% is not in the benchmark evidence "
                                    "(one decimal, or rounded down to a whole percent)")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("readmes", nargs="*", type=Path)
    ap.add_argument("--sdks", action="store_true", help="also check sdk/*/README.md")
    a = ap.parse_args()
    paths = a.readmes or [ROOT / "README.md"]
    if a.sdks:
        paths += sorted(p for p in (ROOT / "sdk").glob("*/README.md"))

    models = json.loads(MODELS.read_text())
    evidence = json.loads((EVIDENCE / "evidence.json").read_text())
    known: set[int] = set()
    for f in EVIDENCE.glob("*.json"):
        ints(json.loads(f.read_text()), known)
    agents = json.loads(AGENTS.read_text()) if AGENTS.exists() else None
    counts, saved = model_counts(models), savings(evidence, models, agents)

    problems = [p for path in paths for p in check(path, known, counts, saved)]
    for p in problems:
        print(p)
    print(f"{len(paths)} README(s) checked against {EVIDENCE.relative_to(ROOT)}: "
          + ("OK" if not problems else f"{len(problems)} problem(s)"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
