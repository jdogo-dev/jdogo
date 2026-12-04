#!/usr/bin/env python3
"""Unpack the compressed run logs and source items kept in git (*.jsonl.gz, *.json.gz) next to themselves.

    python3 scripts/unpack.py      # then summarize.py, export_site.py and the reports run as usual

Prompts are not kept: `TOON_MODULE=... python3 scripts/build_cases.py` rebuilds them byte for byte (and the
held-out and power sets with JDOGO_HOLDOUT=1 and build_power.py); each log line carries its prompt's SHA-256.
"""
import glob
import gzip
import os
import shutil

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
n = 0
for gz in glob.glob(os.path.join(HERE, "**", "*.json*.gz"), recursive=True):
    out = gz[:-3]
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(gz):
        with gzip.open(gz, "rb") as src, open(out, "wb") as dst:
            shutil.copyfileobj(src, dst)
        n += 1
print(f"unpacked {n} file(s)")
