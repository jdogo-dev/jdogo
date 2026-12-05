#!/usr/bin/env python3
"""Differential fuzzer for the JDogo document codec across the Java, Python and TypeScript SDKs.

Generates random JSON values aimed at the places a text format breaks (delimiters, quotes, control
characters, number-like strings, extreme numbers, odd keys, and tables that cross Java's 64-row
inference sample with every column style the encoder optimises). Each value is encoded by all three
SDKs (Java twice: its text API and its byte-stream API) and every encoding is decoded by all four: 16 pairs per value.

    python3 scripts/fuzz_codecs.py --count 2000 --seed 1
    python3 scripts/fuzz_codecs.py --count 500 --seed 7 --keep /tmp/fuzz   # keep the batch files
    python3 scripts/fuzz_codecs.py --count 800 --seed 2 --time-deltas       # spec 2.2 time columns turned on

With --time-deltas the encoders write time columns (+t, +t3), so Java's byte-stream API, which has no such
option, sits out the encode side; every SDK still decodes every encoding.

--sdks picks the SDKs (default java,javab,py,ts). The Go, Dart, Swift, C#, Rust, PHP and Ruby SDKs join when
named, for example --sdks java,py,ts,go,dart,swift,csharp,rust,php,ruby: each is found in sdk/<lang>, else in a
sibling checkout ../jdogo-<lang>, or where JDOGO_<LANG>_DIR points (JDOGO_GO_DIR, JDOGO_CSHARP_DIR, ...). The
compiled bridges are built once per run (needs go, dart, swift, dotnet or cargo on PATH); PHP and Ruby run their
bridge script (needs php or ruby). JDOGO_<LANG>_BRIDGE may name a prebuilt bridge program instead.

Needs: built TypeScript SDK (sdk/typescript/dist), Java modules installed in ~/.m2 (mvn -o install),
node and a JDK on PATH. Exit code 1 if any pair changed or failed to read a value.
"""
import argparse
import json
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The harness writes results with json.dumps, which needs this for integers past 4,300 digits (the SDK itself
# does not: jdogo._doc reads and writes them without changing the process-wide limit).
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)
sys.path.insert(0, os.path.join(ROOT, "sdk", "python"))
from jdogo._doc import decode as doc_decode, encode as doc_encode, format_timestamp  # noqa: E402

FUZZ = os.path.join(ROOT, "scripts", "fuzz")
# "javab" is Java through its byte-stream API (DocCodec.encode(value, OutputStream) / decode(InputStream)).
SDKS = ("java", "javab", "py", "ts")
# SDKs with a fuzz bridge in their own repository: how to build it (None for an interpreted script), and the
# command that runs it. {out} is a path in the run's work folder, {dir} the SDK's checkout.
NATIVE = {
    "go": (["go", "build", "-o", "{out}", "./internal/cmd/fuzzbridge"], ["{out}"]),
    "dart": (["dart", "compile", "exe", "tool/fuzz_bridge.dart", "-o", "{out}"], ["{out}"]),
    "swift": (["swift", "build", "-c", "release", "--product", "JDogoFuzzBridge"], ["{dir}/.build/release/JDogoFuzzBridge"]),
    "csharp": (["dotnet", "build", "tools/JDogo.FuzzBridge", "-c", "Release", "-o", "{out}"], ["{out}/jdogo-fuzzbridge"]),
    "rust": (["cargo", "build", "--release", "--example", "fuzzbridge"], ["{dir}/target/release/examples/fuzzbridge"]),
    "php": (None, ["php", "{dir}/bin/fuzzbridge.php"]),
    "ruby": (None, ["ruby", "{dir}/tools/fuzzbridge.rb"]),
}
ALL_SDKS = SDKS + tuple(NATIVE)

# ------------------------------------------------------------------ generator

SPECIAL = list(",;[]{}()\"\\\n\r\t~^@$+=:?#|/' ")
TRICKY = ["true", "false", "null", "~", "^", "007", "1e5", ".5", "-0", "0", "1.0", "-1", "+1", "NaN",
          "Infinity", "", " ", "  x  ", "a b", "ORD-0001", "SKU-100", "x,y", "é", "東京", "١٢٣", "😀",
          "\u0000", "\u001f", '"quoted"', "a\\b", "@id", "$ref", "=x", "x=", "-", "--", ".", "e", "1e",
          "1.", "0x1F", "1_000", "[a]", "{a:1}", "(x)", "~~", "^^", "a;b", "line\nbreak", "tab\there"]


def rstr(r, short=False):
    k = r.random()
    if k < 0.35:
        return r.choice(TRICKY)
    n = r.randint(0, 6 if short else 14)
    alphabet = SPECIAL + list("abcXYZ019 -_.") + ["é", "東", "😀"]
    return "".join(r.choice(alphabet) for _ in range(n))


def rnum(r):
    k = r.random()
    if k < 0.25:
        return r.randint(-20, 120)
    if k < 0.35:
        return r.choice([2 ** 31, -2 ** 31 - 1, 2 ** 53, 2 ** 53 + 1, 2 ** 63 - 1, -2 ** 63, 10 ** 20, -10 ** 19])
    if k < 0.6:
        return round(r.uniform(-1000, 1000), r.randint(0, 6))
    return r.choice([0.5, -0.5, 0.1, 1e300, -1e-7, 1e-7, 123.456, 2.5e-5, 1e21, 1e15, 3.0, -0.0, 0.0,
                     9007199254740993.0, 1.7976931348623157e308, 5e-324])


def rkey(r):
    if r.random() < 0.7:
        return r.choice(["id", "name", "a", "b", "value", "type", "items", "user", "created_at", "x"]) + (
            "" if r.random() < 0.6 else str(r.randint(0, 9)))
    return rstr(r, short=True)


def rscalar(r):
    k = r.random()
    if k < 0.4:
        return rstr(r)
    if k < 0.75:
        return rnum(r)
    if k < 0.9:
        return r.random() < 0.5
    return None


def rvalue(r, depth=0):
    k = r.random()
    if depth > 3 or k < 0.3:
        return rscalar(r)
    if k < 0.45:
        return [rvalue(r, depth + 1) for _ in range(r.randint(0, 5))]
    if k < 0.6:
        return {rkey(r): rvalue(r, depth + 1) for _ in range(r.randint(0, 5))}
    return rtable(r, depth)


TIME_MIN, TIME_MAX = -62135596800, 253402300799  # 0001-01-01T00:00:00Z .. 9999-12-31T23:59:59Z
# Timestamp-like strings a time column must leave as text: not canonical, or not a real instant.
TIME_ODD = ["2026-02-29T00:00:00Z", "2026-11-31T10:00:00Z", "2016-12-31T23:59:60Z", "2026-01-01T24:00:00Z",
            "0000-01-01T00:00:00Z", "2026-01-01T00:00:00z", "2026-01-01T00:00:00+00:00", "2026-01-01 00:00:00Z",
            "2026-01-01T00:00:00.5Z", "2026-01-01T00:00:00.123456Z", "10000-01-01T00:00:00Z", "2026-1-01T00:00:00Z"]


def time_column(r, nrows):
    """UTC timestamps (spec 2.2 time columns): sorted or not, whole seconds or milliseconds, near the ends of the
    range, sometimes with a value that must keep the column as text (in the first rows, or a null or number after
    Java's 64-row sample, where every SDK falls back to plain cells)."""
    millis = r.random() < 0.4
    unit = 1000 if millis else 1
    kind = r.choice(["sorted", "sorted", "random", "edges", "same"])
    if kind == "edges":
        lo, hi = r.choice([(TIME_MIN, TIME_MIN + 10 ** 6), (TIME_MAX - 10 ** 6, TIME_MAX), (-10 ** 5, 10 ** 5)])
        vals = [r.randint(lo * unit, hi * unit + unit - 1) for _ in range(nrows)]
    elif kind == "random":
        vals = [r.randint(TIME_MIN * unit, TIME_MAX * unit + unit - 1) for _ in range(nrows)]
    else:
        t = r.randint(0, 4 * 10 ** 9) * unit
        vals = []
        for _ in range(nrows):
            vals.append(t)
            if kind == "sorted":
                t += r.randint(-5, 10 ** 6) * (unit if r.random() < 0.7 else 1)
    out = [format_timestamp(3 if millis else 0, v) for v in vals]
    k = r.random()
    if k < 0.15:
        out[r.randrange(min(nrows, 64))] = r.choice(TIME_ODD)
    elif k < 0.25 and nrows > 65:
        out[r.randrange(64, nrows)] = r.choice([None, 5])
    elif k < 0.3:
        out[r.randrange(nrows)] = format_timestamp(0 if millis else 3, 0)  # one value at the other precision
    return out


def column(r, nrows):
    """One column of a table, in one of the styles the encoder has a special form for."""
    style = r.choice(["const", "prefix", "prefix0", "dict", "delta", "bool", "float", "str", "mixed",
                      "late", "nested", "list", "objlist", "null", "affix", "affix", "constobj", "time", "time"])
    if style == "time":
        return time_column(r, nrows)
    if style == "affix":
        # Shared prefixes and suffixes, including the header's own marker characters (+ $ ^ @ = , ;):
        # a '$' inside an unquoted prefix once decoded to different text in Python and TypeScript.
        pre = r.choice(["", "", "$US-PAY-", "PAY+X-", "a^b-", "@at:", "x$y^z+-", "#tag_", 'q"x-', "c,d-", "e;f-",
                        "g=h/", "tenant_", "ORD-", "Mr ", " x-"])
        suf = r.choice(["", "@company.internal", "$x/END", "^x/END", "/a+b", ".io$", "-v1^", ":8080", "_tmp",
                        "@x,y", "/a;b", " Inc", "-y "])
        mids = [r.choice(["alpha", "beta", "gamma", "delta", "0", "007", "12", "x y", "~", "^", "true", "1e5", " pad", "pad ", "  "])
                + (str(i) if r.random() < 0.5 else "") for i in range(nrows)]
        return [pre + m + suf for m in mids]
    if style == "constobj":
        v = r.choice([["s3:Get", "s3:Put"], [1, 2.5, None], [], {}, {"k": "v", "n": 1}, {"a:b": [True]},
                      [{"x": 1}], ["$x", "^", "+"]])
        return [v] * nrows
    if style == "const":
        v = rscalar(r)
        return [v] * nrows
    if style == "prefix":
        p = r.choice(["ORD-", "SKU-", "usr_", "tenant_", "id"])
        s = r.randint(0, 100000)
        return [p + str(s + i * r.choice([1, 1, 2, 10])) for i in range(nrows)]
    if style == "prefix0":
        p = r.choice(["ORD-", "X"])
        return [p + str(i).zfill(r.choice([3, 5])) for i in range(nrows)]
    if style == "dict":
        vals = [rstr(r, short=True) or "v" for _ in range(r.randint(2, 5))]
        return [r.choice(vals) for _ in range(nrows)]
    if style == "delta":
        s = r.randint(-1000, 10 ** 6)
        return [s + i * r.randint(1, 3) for i in range(nrows)]
    if style == "bool":
        return [r.random() < 0.5 for _ in range(nrows)]
    if style == "float":
        return [round(r.uniform(-100, 100), 2) for _ in range(nrows)]
    if style == "str":
        return [rstr(r) for _ in range(nrows)]
    if style == "late":
        # Uniform for the first 64 rows, then different: the case Java's sampled inference must handle.
        cut = min(64, nrows - 1)
        base = [r.choice(["A", "B", "C"]) for _ in range(cut)]
        tail_kind = r.choice(["newstr", "float", "null", "zeros", "int"])
        tail = {"newstr": lambda i: "Z" + str(i), "float": lambda i: i + 0.5, "null": lambda i: None,
                "zeros": lambda i: "A" + str(i).zfill(4), "int": lambda i: i}[tail_kind]
        return base + [tail(i) for i in range(nrows - cut)]
    if style == "nested":
        keys = [rkey(r) for _ in range(r.randint(1, 3))]
        return [{k: rscalar(r) for k in keys if r.random() < 0.8} for _ in range(nrows)]
    if style == "list":
        return [[rscalar(r) for _ in range(r.randint(0, 3))] for _ in range(nrows)]
    if style == "objlist":
        keys = [rkey(r) for _ in range(r.randint(1, 3))]
        return [[{k: rscalar(r) for k in keys if r.random() < 0.7} for _ in range(r.randint(0, 3))] for _ in range(nrows)]
    if style == "null":
        return [None] * nrows
    return [rscalar(r) for _ in range(nrows)]


def rtable(r, depth):
    nrows = r.choice([1, 2, 3, 8, 20, 70, 120])
    ncols = r.randint(1, 6)
    keys = []
    while len(keys) < ncols:
        k = rkey(r)
        if k not in keys:
            keys.append(k)
    cols = {k: column(r, nrows) for k in keys}
    sparse = r.random() < 0.3
    rows = []
    for i in range(nrows):
        row = {}
        for k in keys:
            if sparse and r.random() < 0.25:
                continue
            row[k] = cols[k][i]
        rows.append(row)
    return rows if depth == 0 or r.random() < 0.5 else {rkey(r): rows}


# ------------------------------------------------------------------ comparison

def is_index_key(k):
    return k == "0" or (k[:1] in "123456789" and k.isdigit() and int(k) < 2 ** 32 - 1)


def js_exact(v):
    """Whether JavaScript's own JSON.parse keeps this value exactly (big integers, index-like keys, -0)."""
    if isinstance(v, bool) or v is None or isinstance(v, str):
        return True
    if isinstance(v, int):
        return abs(v) <= 2 ** 53
    if isinstance(v, float):
        return not (v == 0 and math.copysign(1, v) < 0)
    if isinstance(v, list):
        return all(js_exact(x) for x in v)
    return all(not is_index_key(k) and js_exact(x) for k, x in v.items())


def same(a, b, strict=True):
    if isinstance(a, dict):
        if not isinstance(b, dict):
            return False
        ka, kb = list(a), list(b)
        if (ka if strict else sorted(ka)) != (kb if strict else sorted(kb)):
            return False
        return all(same(a[k], b[k], strict) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(same(x, y, strict) for x, y in zip(a, b))
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if strict:
            if isinstance(a, float) and isinstance(b, float) and a == 0 and b == 0:
                return math.copysign(1, a) == math.copysign(1, b)
            return a == b
        return a == b or float(a) == float(b)
    return a == b


# ------------------------------------------------------------------ runners

def java_classpath(work):
    cp_file = os.path.join(work, "cp.txt")
    res = subprocess.run(["mvn", "-q", "-o", "-pl", "jdogo-playground", "dependency:build-classpath",
                          f"-Dmdep.outputFile={cp_file}"], cwd=ROOT, capture_output=True)
    if res.returncode != 0:
        subprocess.run(["mvn", "-q", "-pl", "jdogo-playground", "dependency:build-classpath",
                        f"-Dmdep.outputFile={cp_file}"], cwd=ROOT, check=True)
    with open(cp_file) as f:
        cp = f.read().strip()
    classes = os.path.join(work, "classes")
    os.makedirs(classes, exist_ok=True)
    core_classes = os.path.join(ROOT, "sdk", "java", "jdogo-core", "target", "classes")
    full_cp = classes + os.pathsep + core_classes + os.pathsep + cp
    subprocess.run(["javac", "-d", classes, "-cp", full_cp, os.path.join(FUZZ, "FuzzBridge.java")], check=True)
    return full_cp


def sdk_dir(lang):
    """Where the checkout of an SDK with a compiled bridge is: JDOGO_<LANG>_DIR, sdk/<lang>, or ../jdogo-<lang>."""
    for d in (os.environ.get(f"JDOGO_{lang.upper()}_DIR"), os.path.join(ROOT, "sdk", lang),
              os.path.join(os.path.dirname(ROOT), f"jdogo-{lang}")):
        if d and os.path.isdir(d):
            return d
    sys.exit(f"no {lang} SDK: set JDOGO_{lang.upper()}_DIR, or check it out at sdk/{lang} or ../jdogo-{lang}")


_bridges = {}


def native_bridge(sdk, work):
    """Builds the SDK's fuzz bridge once per run (compiled SDKs) and returns the command that runs it."""
    if sdk not in _bridges:
        prebuilt = os.environ.get(f"JDOGO_{sdk.upper()}_BRIDGE")
        if prebuilt:
            _bridges[sdk] = [prebuilt]
        else:
            build, program = NATIVE[sdk]
            out = os.path.join(work, f"{sdk}-bridge")
            cwd = sdk_dir(sdk)
            if build:
                subprocess.run([c.format(out=out, dir=cwd) for c in build], cwd=cwd, check=True)
            _bridges[sdk] = [c.format(out=out, dir=cwd) for c in program]
    return _bridges[sdk]


def run_bridge(sdk, mode, items, work, cp):
    src = os.path.join(work, f"{sdk}_{mode}_in.json")
    dst = os.path.join(work, f"{sdk}_{mode}_out.json")
    with open(src, "w", encoding="utf-8") as f:
        json.dump(items, f)
    if sdk in ("java", "javab"):
        jmode = mode + "bytes" if sdk == "javab" and mode != "reencode" else mode
        subprocess.run(["java", "-Xss64m", "-cp", cp, "FuzzBridge", jmode, src, dst], check=True)
    elif sdk == "ts":
        subprocess.run(["node", os.path.join(FUZZ, "fuzz_bridge.js"), mode, src, dst], check=True)
    elif sdk in NATIVE:
        subprocess.run([*native_bridge(sdk, work), mode, src, dst], check=True)
    else:
        import time
        out = []
        for item in items:
            t0 = time.perf_counter()
            try:
                if mode == "encode":
                    r = {"ok": True, "text": doc_encode(json.loads(item))}
                elif mode == "timeencode":
                    r = {"ok": True, "text": doc_encode(json.loads(item), time_deltas=True)}
                elif mode == "reencode":
                    if item is None:
                        raise ValueError("no input")
                    r = {"ok": True, "text": doc_encode(doc_decode(item))}
                else:
                    if item is None:
                        raise ValueError("no input")
                    r = {"ok": True, "json": json.dumps(doc_decode(item), ensure_ascii=False)}
            except BaseException as e:  # noqa: BLE001 - every failure is a finding, RecursionError included
                r = {"ok": False, "error": f"{type(e).__name__}: {str(e).splitlines()[0] if str(e) else ''}",
                     "errorType": type(e).__name__}
            r["ms"] = (time.perf_counter() - t0) * 1000
            out.append(r)
        with open(dst, "w", encoding="utf-8") as f:
            json.dump(out, f)
    with open(dst, encoding="utf-8") as f:
        return json.load(f)


def is_byte_identical_candidate(v):
    """Spec 2.3: every SDK writes the same compact bytes, tables and all numbers included, for any value JavaScript
    holds exactly (JSON.parse rounds integers past 2^53 and moves integer-like keys first)."""
    if isinstance(v, float):
        return True
    if isinstance(v, (int, str, bool)) or v is None:
        return js_exact(v)
    if isinstance(v, list):
        return all(is_byte_identical_candidate(x) for x in v)
    if isinstance(v, dict):
        return all(not is_index_key(k) and is_byte_identical_candidate(x) for k, x in v.items())
    return False


def parse_sdks(ap, text):
    sdks = tuple(s.strip() for s in text.split(",") if s.strip())
    unknown = [s for s in sdks if s not in ALL_SDKS]
    if unknown or not sdks:
        ap.error(f"unknown SDK {', '.join(unknown)}: choose from {','.join(ALL_SDKS)}")
    return sdks


def has_whole_float(v):
    """A float with no fraction (5.0) somewhere in v. JavaScript reads it as the integer 5, so TypeScript cannot
    tell it from an equal integer next to it and may write a ditto mark where the others write the number."""
    if isinstance(v, float):
        return v == v and abs(v) != float("inf") and v == int(v)
    if isinstance(v, list):
        return any(has_whole_float(x) for x in v)
    if isinstance(v, dict):
        return any(has_whole_float(x) for x in v.values())
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--count", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--keep", help="Directory to keep the batch files and findings in")
    ap.add_argument("--show", type=int, default=3, help="Examples to print per encoder/decoder pair")
    ap.add_argument("--time-deltas", action="store_true", help="Encode with spec 2.2 time columns turned on")
    ap.add_argument("--sdks", default=",".join(SDKS), help=f"SDKs to compare, from {','.join(ALL_SDKS)}")
    args = ap.parse_args()
    sdks = parse_sdks(ap, args.sdks)
    encoders = tuple(s for s in sdks if s != "javab") if args.time_deltas else sdks
    enc_mode = "timeencode" if args.time_deltas else "encode"

    r = random.Random(args.seed)
    values = [rvalue(r) for _ in range(args.count)]
    texts = [json.dumps(v, ensure_ascii=False) for v in values]
    work = args.keep or tempfile.mkdtemp(prefix="jdogo-fuzz-")
    os.makedirs(work, exist_ok=True)
    cp = java_classpath(work) if {"java", "javab"} & set(sdks) else None

    enc = {sdk: run_bridge(sdk, enc_mode, texts, work, cp) for sdk in encoders}
    findings = {}

    # Verify byte-identity across SDK encoders for values JavaScript represents exactly
    byte_diffs = []
    for i, v in enumerate(values):
        if not is_byte_identical_candidate(v):
            continue
        compared = [sdk for sdk in encoders if not (sdk == "ts" and has_whole_float(v))]
        valid_encs = {sdk: enc[sdk][i]["text"] for sdk in compared if enc[sdk][i].get("ok")}
        if len(valid_encs) == len(compared):
            ref_sdk = "java" if "java" in compared else compared[0]
            ref = valid_encs[ref_sdk]
            for sdk in compared:
                if valid_encs[sdk] != ref:
                    byte_diffs.append((i, f"encoder byte diff: {sdk} wrote {valid_encs[sdk][:80]!r} != {ref_sdk} {ref[:80]!r}", ref))
                    break
    if byte_diffs:
        findings[("encoders", "bytes")] = byte_diffs

    # Decode each SDK's own document and encode the decoded value again: the new document must still hold the
    # same value (bytes may differ: decoding puts keys in header order). A decoded sparse table once lost
    # columns here in Java (rows sharing one schema object were read as full rows).
    if not args.time_deltas:
        for e in encoders:
            items = [x["text"] if x["ok"] else None for x in enc[e]]
            again = run_bridge(e, "reencode", items, work, cp)
            back = run_bridge("py", "decode", [y.get("text") if y.get("ok") else None for y in again], work, cp)
            bad = []
            for i, (v, x, y, z) in enumerate(zip(values, enc[e], again, back)):
                if not x["ok"]:
                    continue
                if not y.get("ok"):
                    bad.append((i, "re-encode failed: " + y.get("error", ""), x["text"]))
                elif not z.get("ok") or not same(v, json.loads(z["json"]), js_exact(v) or e != "ts"):
                    bad.append((i, "re-encoded document changed the value: " + y["text"][:120], x["text"]))
            findings[(e, "reencode")] = bad

    for e in encoders:
        items = [x["text"] if x["ok"] else None for x in enc[e]]
        for d in sdks:
            dec = run_bridge(d, "decode", items, work, cp)
            bad = []
            for i, (v, x, y) in enumerate(zip(values, enc[e], dec)):
                if not x["ok"]:
                    if d == e:  # report an encoder failure once
                        bad.append((i, "encode failed: " + x["error"], None))
                    continue
                if not y["ok"]:
                    bad.append((i, "decode failed: " + y["error"], x["text"]))
                    continue
                strict = js_exact(v) or "ts" not in (e, d)
                if not same(v, json.loads(y["json"]), strict):
                    bad.append((i, "changed: " + y["json"][:160], x["text"]))
            findings[(e, d)] = bad

    # Any JSON text is a JDogo document: formatted JSON (indentation, spaces after ',' and ':') must decode to
    # the same value in every SDK, as compact JSON does.
    for label, fmt in (("indented", {"indent": 2}), ("spaced", {"separators": (", ", ": ")})):
        items = [json.dumps(v, ensure_ascii=False, **fmt) for v in values]
        for d in sdks:
            dec = run_bridge(d, "decode", items, work, cp)
            bad = []
            for i, (v, y) in enumerate(zip(values, dec)):
                if not y["ok"]:
                    bad.append((i, "decode failed: " + y["error"], items[i]))
                elif not same(v, json.loads(y["json"]), js_exact(v) or d != "ts"):
                    bad.append((i, "changed: " + y["json"][:160], items[i]))
            findings[(label, d)] = bad

    total = 0
    print(f"{args.count} values, seed {args.seed}" + (", time columns on" if args.time_deltas else "") + "\n")
    for (e, d), bad in findings.items():
        total += len(bad)
        print(f"{e:>8} -> {d:<5} {'OK' if not bad else f'{len(bad)} problem(s)'}")
        for i, msg, text in sorted(bad, key=lambda b: len(texts[b[0]]))[: args.show]:
            print(f"      input: {texts[i][:200]}")
            if text is not None:
                print(f"      wire:  {text[:200]!r}")
            print(f"      {msg}")
    if args.keep:
        with open(os.path.join(work, "findings.json"), "w", encoding="utf-8") as f:
            json.dump({f"{e}->{d}": [{"input": texts[i], "wire": t, "problem": m} for i, m, t in bad]
                       for (e, d), bad in findings.items()}, f, ensure_ascii=False, indent=1)
    else:
        shutil.rmtree(work, ignore_errors=True)
    print(f"\n{'No problems.' if not total else f'{total} problem(s) in total.'}")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
