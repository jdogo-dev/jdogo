#!/usr/bin/env python3
"""Differential fuzzer for the JDogo streaming writers and readers (Java, Python, TypeScript).

Random tables (the same generator as scripts/fuzz_codecs.py) are written row by row with each SDK's
stream writer. Every output is read back by every SDK twice: with the whole-document decoder and with
the stream reader (TypeScript's is fed in random-sized pieces). 3 writers x 6 readers per table.

    python3 scripts/fuzz_streams.py --count 500 --seed 1

Needs the same setup as fuzz_codecs.py. Exit code 1 if any writer/reader pair changed or failed a table.
"""
import argparse
import io
import json
import os
import random
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fuzz_codecs import ROOT, js_exact, java_classpath, rtable, same  # noqa: E402
import fuzz_codecs  # noqa: E402
from jdogo._doc import decode as doc_decode  # noqa: E402
from jdogo.stream import StreamReader as JDogoStreamReader, StreamWriter as JDogoStreamWriter  # noqa: E402

SDKS = ("java", "py", "ts")


def column_order(rows, names):
    """A table has one column order, so each row comes back in the header's order: compare in that order."""
    return [{k: row[k] for k in names if k in row} for row in rows]


def columns(rows):
    names = []
    for row in rows:
        for k in row:
            if k not in names:
                names.append(k)
    return names


def py_item(mode, item):
    if mode == "streamwrite":
        spec = json.loads(item)
        buf = io.StringIO()
        w = JDogoStreamWriter(buf)
        w.write_header(*spec["columns"])
        for row in spec["rows"]:
            w.write_row(row)
        return {"text": buf.getvalue()}
    if item is None:
        raise ValueError("no input")
    if mode == "decode":
        return {"json": json.dumps(doc_decode(item), ensure_ascii=False)}
    return {"json": json.dumps(list(JDogoStreamReader(io.StringIO(item))), ensure_ascii=False)}


def run(sdk, mode, items, work, cp):
    if sdk != "py":
        return fuzz_codecs.run_bridge(sdk, mode, items, work, cp)
    out = []
    for item in items:
        try:
            r = py_item(mode, item)
            r["ok"] = True
        except BaseException as e:  # noqa: BLE001
            r = {"ok": False, "error": f"{type(e).__name__}: {str(e).splitlines()[0] if str(e) else ''}"}
        out.append(r)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--count", type=int, default=300)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--show", type=int, default=3)
    args = ap.parse_args()

    r = random.Random(args.seed)
    tables = []
    while len(tables) < args.count:
        rows = rtable(r, 0)
        names = columns(rows)
        # A one-column table cannot hold a row without that column (it would be a blank line): writers
        # refuse it, which is checked separately below.
        if len(names) == 1 and any(not row for row in rows):
            continue
        if names:
            tables.append({"columns": names, "rows": rows})
    specs = [json.dumps(t, ensure_ascii=False) for t in tables]
    work = tempfile.mkdtemp(prefix="jdogo-fuzz-streams-")
    cp = java_classpath(work)

    total = 0
    print(f"{len(tables)} tables, seed {args.seed}\n")
    for w in SDKS:
        written = run(w, "streamwrite", specs, work, cp)
        failed = [(i, x["error"]) for i, x in enumerate(written) if not x["ok"]]
        texts = [x["text"] if x["ok"] else None for x in written]
        if failed:
            total += len(failed)
            print(f"{w:>4} writer: {len(failed)} table(s) not written")
            for i, e in failed[: args.show]:
                print(f"      input: {specs[i][:200]}\n      {e}")
        for d in SDKS:
            for mode in ("decode", "streamread"):
                got = run(d, mode, texts, work, cp)
                bad = []
                for i, (t, x, y) in enumerate(zip(tables, written, got)):
                    if not x["ok"]:
                        continue
                    if not y["ok"]:
                        bad.append((i, "read failed: " + y["error"]))
                        continue
                    strict = js_exact(t["rows"]) or "ts" not in (w, d)
                    if not same(column_order(t["rows"], t["columns"]), json.loads(y["json"]), strict):
                        bad.append((i, "changed: " + y["json"][:160]))
                total += len(bad)
                label = f"{w:>4} writer -> {d:<4} {mode:<10}"
                print(f"{label} {'OK' if not bad else f'{len(bad)} problem(s)'}")
                for i, msg in bad[: args.show]:
                    print(f"      input: {specs[i][:200]}\n      wire:  {texts[i][:200]!r}\n      {msg}")

    # A row without the only column must be refused, not written as a blank line that readers skip.
    for w in SDKS:
        x = run(w, "streamwrite", [json.dumps({"columns": ["a"], "rows": [{"a": 1}, {}]})], work, cp)[0]
        if x["ok"]:
            total += 1
            print(f"{w:>4} writer wrote a row with no cells as {x['text']!r} (readers skip blank lines)")
    shutil.rmtree(work, ignore_errors=True)
    print(f"\n{'No problems.' if not total else f'{total} problem(s) in total.'}")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
