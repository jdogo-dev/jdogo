#!/usr/bin/env python3
"""Malformed-input fuzzer for the JDogo decoders in Java, Python and TypeScript (and Go, Dart and Swift with --sdks).

Feeds every decoder broken and hostile text: mutations of valid encodings (truncation, deletions,
inserted delimiters, swapped bytes) plus hand-written attacks (very deep nesting, huge collections,
unterminated quotes, bad escapes, giant numbers, bare markers). A decoder may return a value or raise its
normal parse error. Anything else is a finding:

  crash  - a stack overflow, out-of-memory, null pointer, index, type or similar error
  slow   - one input took longer than --slow-ms
  differ - (informational) the decoders disagree on whether the text is valid

    python3 scripts/fuzz_malformed.py --count 3000 --seed 1
    python3 scripts/fuzz_malformed.py --count 3000 --sdks java,py,ts,go,dart,swift   # see fuzz_codecs.py
"""
import argparse
import json
import os
import random
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fuzz_codecs import ALL_SDKS, SDKS, java_classpath, parse_sdks, run_bridge, rvalue  # noqa: E402
from jdogo._doc import encode as doc_encode  # noqa: E402  (path set up by fuzz_codecs)

# The parse error each SDK is expected to raise for bad input. Subclasses count (NumberFormatException).
EXPECTED = {
    "java": {"IllegalArgumentException", "DocLimitException", "NumberFormatException", "JDogoDeserializationException"},
    # Java through DocCodec.decode(InputStream): the same parse errors
    "javab": {"IllegalArgumentException", "DocLimitException", "NumberFormatException", "JDogoDeserializationException"},
    "py": {"ValueError", "JSONDecodeError", "DecodeError", "LimitError"},  # 3.0: DecodeError and LimitError are ValueErrors
    "ts": {"Error", "SyntaxError", "DecodeError", "LimitError"},  # 3.0: both extend JDogoError, an Error
    "go": {"SyntaxError", "LimitError"},
    "dart": {"JDogoFormatException", "JDogoLimitException", "FormatException"},
    "swift": {"JDogoError"},
    "csharp": {"JDogoSyntaxException", "JDogoLimitException"},
    "rust": {"SyntaxError", "LimitError"},
    "php": {"SyntaxError", "LimitError"},
    "ruby": {"ParseError", "LimitError"},
}

ATTACKS = [
    "[" * 100_000, "{a:" * 50_000, "@a{" * 20_000 + "b", "(" * 50_000, "@a[]{" * 10_000 + "b",
    '"' + "a" * 1_000_000, '"\\u12"', '"\\uD800"', '"\\x41"', '"\\', "\\", '"',
    "@a\n" + "1\n" * 200_000, "[" + ",".join(["1"] * 200_000) + "]", "@a[]{b}\n[" + ";".join(["1"] * 200_000) + "]",
    "1" * 5000, "1e999999999", "-" * 1000, "-", "@", "@=", "@{}", "@[]", "@:", "@:a", "~", "^", "^^^", "$",
    "@a^", '@a^"', "@a@", "@a@;;;", "@a$", "@a+", "@a=", "@a?", "@a?{", "@a[]", "@a[]{", "@a{}", "@a\n^",
    "@a+\nx", "@a^p+\nq", "@a@x;y\n9", "@a@x;y\n-1", "@a+\n9223372036854775807\n1", "@{}a\n:", "@[]\n,",
    "\x00", " ", "﻿@a\n1", "@a\r\n1\r\n", "@a,a\n1,2", "@a\n1,2,3", "@a,b\n1", "[1;;2]", "[,]", "{,}",
    "{a:1,a:2}", "{:1}", "[" * 63 + "]" * 63, "[" * 65 + "]" * 65, "@a{b{c{d{e{f}}}}}\n1",
]


def mutate(r, text):
    if not text:
        return r.choice(ATTACKS)
    k = r.random()
    i = r.randrange(len(text))
    if k < 0.25:
        return text[:i]
    if k < 0.45:
        return text[:i] + text[i + 1:]
    if k < 0.7:
        return text[:i] + r.choice(list(',;[]{}()"\\\n~^@$+=:?')) + text[i:]
    if k < 0.85:
        j = r.randrange(len(text))
        a, b = sorted((i, j))
        return text[:a] + text[b:a:-1] + text[b:] if b > a else text
    return text[:i] + text[i:i + 20] * r.randint(2, 50) + text[i:]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--count", type=int, default=2000, help="Mutated inputs (the attacks are added on top)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--slow-ms", type=float, default=1000.0)
    ap.add_argument("--show", type=int, default=4)
    ap.add_argument("--dump", help="Write each disagreement, with every decoder's result or error, to this JSON file")
    ap.add_argument("--sdks", default=",".join(SDKS), help=f"SDKs to compare, from {','.join(ALL_SDKS)}")
    args = ap.parse_args()
    sdks = parse_sdks(ap, args.sdks)

    r = random.Random(args.seed)
    bases = []
    while len(bases) < 200:
        try:
            bases.append(doc_encode(rvalue(r)))
        except Exception:  # noqa: BLE001
            pass
    inputs = ATTACKS + [mutate(r, r.choice(bases)) for _ in range(args.count)]
    work = tempfile.mkdtemp(prefix="jdogo-malformed-")
    cp = java_classpath(work) if {"java", "javab"} & set(sdks) else None
    results = {sdk: run_bridge(sdk, "decode", inputs, work, cp) for sdk in sdks}

    crashes = {sdk: [] for sdk in sdks}
    slow = {sdk: [] for sdk in sdks}
    differ = []
    for i, text in enumerate(inputs):
        oks = {}
        for sdk in sdks:
            res = results[sdk][i]
            oks[sdk] = res["ok"]
            if not res["ok"] and res.get("errorType") not in EXPECTED[sdk]:
                crashes[sdk].append((i, res["error"]))
            if res.get("ms", 0) > args.slow_ms:
                slow[sdk].append((i, res["ms"]))
        if len(set(oks.values())) > 1:
            differ.append((i, oks))

    show = lambda t: repr(t[:120]) + (f" … ({len(t):,} chars)" if len(t) > 120 else "")  # noqa: E731
    print(f"{len(inputs):,} inputs ({len(ATTACKS)} attacks + {args.count:,} mutations), seed {args.seed}\n")
    total = 0
    for sdk in sdks:
        total += len(crashes[sdk]) + len(slow[sdk])
        print(f"{sdk:<4} crashes: {len(crashes[sdk])}   slow (> {args.slow_ms:.0f} ms): {len(slow[sdk])}")
        seen = set()
        for i, err in crashes[sdk]:
            kind = err.split(":")[0]
            if kind in seen or len(seen) >= args.show:
                continue
            seen.add(kind)
            print(f"      {err[:140]}\n        input: {show(inputs[i])}")
        for i, ms in sorted(slow[sdk], key=lambda x: -x[1])[: args.show]:
            print(f"      slow {ms:,.0f} ms  input: {show(inputs[i])}")
    print(f"\nDecoders disagree on validity for {len(differ)} input(s) (informational).")
    for i, oks in differ[: args.show]:
        print(f"      accepted by {[s for s, ok in oks.items() if ok]}: {show(inputs[i])}")
    if args.dump:
        with open(args.dump, "w", encoding="utf-8") as f:
            json.dump([{"input": inputs[i], **{sdk: results[sdk][i].get("json", "ERR " + results[sdk][i].get("error", ""))
                                               for sdk in sdks}} for i, _ in differ], f, ensure_ascii=False, indent=1)
    print(f"\n{'No crashes or slow inputs.' if not total else f'{total} finding(s).'}")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
