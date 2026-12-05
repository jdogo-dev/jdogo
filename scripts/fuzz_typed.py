#!/usr/bin/env python3
"""Round-trip fuzzer for the typed format (!JDOGO/2) and the older 1.x compact format.

Same random values as scripts/fuzz_codecs.py.
  typed:  encoded by Java (JDogoCoreMapper, TYPED), Python (jdogo.typed) and TypeScript (typedEncode);
          every encoding decoded by all three.
  legacy: Python dumps/loads and TypeScript stringify/parse (the 1.x '|' format), each read by both.

    python3 scripts/fuzz_typed.py --count 1000 --seed 1
"""
import argparse
import json
import os
import random
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fuzz_codecs  # noqa: E402
from fuzz_codecs import java_classpath, js_exact, rvalue, same  # noqa: E402
import jdogo  # noqa: E402
from jdogo._typed import encode as typed_encode, decode as typed_decode  # noqa: E402

PY = {"typedencode": lambda t: {"text": typed_encode(json.loads(t))},
      "typeddecode": lambda t: {"json": json.dumps(typed_decode(t), ensure_ascii=False)},
      "legacyencode": lambda t: {"text": jdogo.encode(json.loads(t))},
      "legacydecode": lambda t: {"json": json.dumps(jdogo.decode(t), ensure_ascii=False)}}


def run(sdk, mode, items, work, cp):
    if sdk != "py":
        return fuzz_codecs.run_bridge(sdk, mode, items, work, cp)
    out = []
    for item in items:
        try:
            if item is None:
                raise ValueError("no input")
            r = PY[mode](item)
            r["ok"] = True
        except BaseException as e:  # noqa: BLE001
            r = {"ok": False, "error": f"{type(e).__name__}: {str(e).splitlines()[0] if str(e) else ''}"}
        out.append(r)
    return out


def check(name, sdks, values, texts, work, cp, show):
    total = 0
    for e in sdks:
        enc = run(e, name + "encode", texts, work, cp)
        items = [x["text"] if x["ok"] else None for x in enc]
        for d in sdks:
            dec = run(d, name + "decode", items, work, cp)
            bad = []
            for i, (v, x, y) in enumerate(zip(values, enc, dec)):
                if not x["ok"]:
                    if d == e:
                        bad.append((i, "encode failed: " + x["error"], None))
                    continue
                if not y["ok"]:
                    bad.append((i, "decode failed: " + y["error"], x["text"]))
                    continue
                strict = js_exact(v) or "ts" not in (e, d)
                if not same(v, json.loads(y["json"]), strict):
                    bad.append((i, "changed: " + y["json"][:120], x["text"]))
            total += len(bad)
            print(f"{name:>6} {e:>4} -> {d:<4} {'OK' if not bad else f'{len(bad)} of {len(values)} changed or failed'}")
            for i, msg, text in sorted(bad, key=lambda b: len(texts[b[0]]))[:show]:
                print(f"         input: {texts[i][:160]}")
                if text is not None:
                    print(f"         wire:  {text[:160]!r}")
                print(f"         {msg}")
    return total


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--count", type=int, default=500)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--show", type=int, default=2)
    ap.add_argument("--only", choices=["typed", "legacy"])
    args = ap.parse_args()
    r = random.Random(args.seed)
    values = [rvalue(r) for _ in range(args.count)]
    texts = [json.dumps(v, ensure_ascii=False) for v in values]
    work = tempfile.mkdtemp(prefix="jdogo-fuzz-typed-")
    cp = java_classpath(work)
    total = 0
    print(f"{args.count} values, seed {args.seed}\n")
    if args.only in (None, "typed"):
        total += check("typed", ("java", "py", "ts"), values, texts, work, cp, args.show)
    if args.only in (None, "legacy"):
        total += check("legacy", ("py", "ts"), values, texts, work, cp, args.show)
    shutil.rmtree(work, ignore_errors=True)
    print(f"\n{'No problems.' if not total else f'{total} problem(s) in total.'}")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
