#!/usr/bin/env python3
"""Codec speed across the JDogo SDKs, on the same data and with the same method.

Every SDK times one pass over the 206 shared values of spec/fixtures/conformance_encode_vectors.json (the 200
playground shapes and the live datasets) for: compact encode, decode of the compact documents, readable
encode, and its language's standard JSON encode and decode as a baseline. Each figure is the median of 11
batches of at least 200 ms after 1 s of warm-up; with --runs N the median of N runs is kept. Throughput is in
MB/s of the equivalent minified JSON, so formats and languages compare directly. Each SDK also checks that its
compact output equals the shared bytes ("mismatches"; TypeScript checks the values JavaScript holds exactly).

    python3 scripts/bench_codecs.py                                     # java,py,ts
    python3 scripts/bench_codecs.py --sdks java,py,ts,go,dart,swift,csharp,rust,php,ruby --runs 3 --out bench.md

SDKs are found as for scripts/fuzz_codecs.py. JDOGO_<SDK>_BENCH (JDOGO_SWIFT_BENCH, JDOGO_CSHARP_BENCH, ...) may name
a prebuilt bench program, or a script that runs one, for a toolchain this machine does not have; it gets the same
two arguments.
Run it on an otherwise idle machine: timings move by 10% or more between runs.
"""
import argparse
import json
import os
import statistics
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fuzz_codecs import ALL_SDKS, ROOT, java_classpath, parse_sdks, sdk_dir  # noqa: E402
import jdogo  # noqa: E402  (path set up by fuzz_codecs)
from jdogo._legible import encode_legible_keys  # noqa: E402
from jdogo._doc import encode as doc_encode, decode as doc_decode  # noqa: E402

BENCH = os.path.join(ROOT, "scripts", "bench")
VECTORS = os.path.join(ROOT, "spec", "fixtures", "conformance_encode_vectors.json")
OPS = ("encode", "decode", "readable", "json_encode", "json_decode")
LABELS = {"java": "Java", "py": "Python", "ts": "TypeScript", "go": "Go", "dart": "Dart", "swift": "Swift",
          "csharp": "C#", "rust": "Rust", "php": "PHP", "ruby": "Ruby"}
BASELINE = {"java": "Jackson", "py": "json", "ts": "JSON.*", "go": "encoding/json", "dart": "dart:convert",
            "swift": "JSONSerialization", "csharp": "System.Text.Json", "rust": "serde_json", "php": "json_encode",
            "ruby": "JSON"}
# How to build each bench program in its own repository (None for an interpreted script), and the command that
# runs it. {out} is a path in the run's work folder, {dir} the SDK's checkout.
NATIVE = {
    "go": (["go", "build", "-o", "{out}", "./internal/cmd/bench"], ["{out}"]),
    "dart": (["dart", "compile", "exe", "tool/bench.dart", "-o", "{out}"], ["{out}"]),
    "swift": (["swift", "build", "-c", "release", "--product", "JDogoBench"], ["{dir}/.build/release/JDogoBench"]),
    "csharp": (["dotnet", "build", "tools/JDogo.Bench", "-c", "Release", "-o", "{out}"], ["{out}/jdogo-bench"]),
    "rust": (["cargo", "build", "--release", "--example", "bench"], ["{dir}/target/release/examples/bench"]),
    "php": (None, ["php", "{dir}/bin/bench.php"]),
    "ruby": (None, ["ruby", "{dir}/tools/bench.rb"]),
}


def median_ns(op):
    end = time.perf_counter() + 1.0
    while time.perf_counter() < end:
        op()
    t = time.perf_counter()
    op()
    per = max(1, int(0.2 / max(1e-9, time.perf_counter() - t)))
    batches = []
    for _ in range(11):
        t = time.perf_counter()
        for _ in range(per):
            op()
        batches.append((time.perf_counter() - t) * 1e9 / per)
    return sorted(batches)[5]


def bench_python(vectors_path):
    vectors = json.load(open(vectors_path, encoding="utf-8"))
    values = [v["data"] for v in vectors]
    compact = [v["compact"] for v in vectors]
    texts = [json.dumps(v, ensure_ascii=False) for v in values]
    sink = []

    def each(f, items):
        return lambda: sink.append([f(x) for x in items]) or sink.clear()
    return {"sdk": "py", "values": len(values),
            "mismatches": sum(doc_encode(v) != c for v, c in zip(values, compact)),
            "ns": {"encode": median_ns(each(doc_encode, values)),
                   "decode": median_ns(each(doc_decode, compact)),
                   "readable": median_ns(each(encode_legible_keys, values)),
                   "json_encode": median_ns(each(lambda v: json.dumps(v, ensure_ascii=False), values)),
                   "json_decode": median_ns(each(json.loads, texts))}}


def program(sdk, work, cp):
    """The command that runs this SDK's bench program, built once."""
    if sdk == "java":
        subprocess.run(["javac", "-d", os.path.join(work, "classes"), "-cp", cp,
                        os.path.join(BENCH, "CodecBench.java")], check=True)
        return ["java", "-cp", cp, "CodecBench"]
    if sdk == "ts":
        return ["node", os.path.join(BENCH, "codec_bench.js")]
    # A prebuilt program, or a wrapper script (for example one that runs the bench in a container)
    prebuilt = os.environ.get(f"JDOGO_{sdk.upper()}_BENCH")
    if prebuilt:
        return [prebuilt]
    build, run = NATIVE[sdk]
    path = os.path.join(work, f"{sdk}-bench")
    cwd = sdk_dir(sdk)
    if build:
        subprocess.run([c.format(out=path, dir=cwd) for c in build], cwd=cwd, check=True)
    return [c.format(out=path, dir=cwd) for c in run]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sdks", default="java,py,ts", help=f"SDKs to time, from {','.join(s for s in ALL_SDKS if s != 'javab')}")
    ap.add_argument("--runs", type=int, default=1, help="Runs per SDK; the median of each figure is kept")
    ap.add_argument("--vectors", default=VECTORS)
    ap.add_argument("--out", help="Also write the table (Markdown) and the raw figures (.json next to it)")
    args = ap.parse_args()
    sdks = [s for s in parse_sdks(ap, args.sdks) if s != "javab"]

    vectors = json.load(open(args.vectors, encoding="utf-8"))
    json_bytes = sum(len(json.dumps(v["data"], ensure_ascii=False, separators=(",", ":")).encode()) for v in vectors)
    compact_bytes = sum(len(v["compact"].encode()) for v in vectors)
    work = tempfile.mkdtemp(prefix="jdogo-bench-")
    cp = java_classpath(work) if "java" in sdks else None

    results = {}
    for sdk in sdks:
        cmd = None if sdk == "py" else program(sdk, work, cp)
        runs = []
        for i in range(args.runs):
            print(f"{LABELS[sdk]} run {i + 1}/{args.runs}", file=sys.stderr)
            if sdk == "py":
                runs.append(bench_python(args.vectors))
            else:
                out = os.path.join(work, f"{sdk}-{i}.json")
                subprocess.run(cmd + [args.vectors, out], check=True)
                runs.append(json.load(open(out)))
        results[sdk] = {"mismatches": runs[0]["mismatches"], "values": runs[0]["values"],
                        "ns": {op: statistics.median(r["ns"][op] for r in runs) for op in OPS}}

    def mbs(ns):
        return json_bytes / ns * 1e3

    lines = [f"{len(vectors)} values, {json_bytes / 1e6:.2f} MB as minified JSON, {compact_bytes / 1e6:.2f} MB as compact "
             f"JDogo ({100 * compact_bytes / json_bytes:.0f}%). MB/s of the equivalent minified JSON, higher is better; "
             f"median of {args.runs} run(s).", "",
             "| SDK | Compact encode | Decode | Readable encode | JSON encode (baseline) | JSON decode (baseline) | Same bytes |",
             "|---|---:|---:|---:|---:|---:|---|"]
    for sdk in sdks:
        r = results[sdk]
        n = r["ns"]
        same = "yes" if r["mismatches"] == 0 else f"{r['mismatches']} differ"
        lines.append(f"| {LABELS[sdk]} | {mbs(n['encode']):.1f} | {mbs(n['decode']):.1f} | {mbs(n['readable']):.1f} | "
                     f"{mbs(n['json_encode']):.1f} ({BASELINE[sdk]}) | {mbs(n['json_decode']):.1f} | {same} |")
    lines += ["", "Milliseconds per pass over all values:", "",
              "| SDK | " + " | ".join(OPS) + " |", "|---|" + "---:|" * len(OPS)]
    for sdk in sdks:
        lines.append(f"| {LABELS[sdk]} | " + " | ".join(f"{results[sdk]['ns'][op] / 1e6:.2f}" for op in OPS) + " |")
    table = "\n".join(lines)
    print(table)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(table + "\n")
        with open(os.path.splitext(args.out)[0] + ".json", "w", encoding="utf-8") as f:
            json.dump({"json_bytes": json_bytes, "compact_bytes": compact_bytes, "runs": args.runs, "results": results}, f, indent=1)
    return 1 if any(r["mismatches"] for r in results.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
