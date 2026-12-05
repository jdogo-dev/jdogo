#!/usr/bin/env python3
"""Differential cross-language fuzzer for JDogo Context sync (Java, Python, TypeScript).

Generates random states (nested maps, lists, numbers, unicode, keys containing '.', '=', '"', '@end',
spaces) and mutated new states. For each case:
  1. snapshot -> wire -> parse equals original state in all three SDKs.
  2. diff -> wire -> apply equals mutated next state in all three SDKs.
  3. Wire text is identical byte for byte across Java, Python, and TypeScript.
  4. One random byte change in a snapshot wire is rejected (hash error) or still decodes to an equal state.

Usage:
    python3 scripts/fuzz_context.py --count 500 --seed 1
"""
import argparse
import json
import math
import os
import random
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)
sys.path.insert(0, os.path.join(ROOT, "sdk", "python"))
from jdogo.experimental import context as cx  # noqa: E402

FUZZ = os.path.join(ROOT, "scripts", "fuzz")

TRICKY_KEYS = [
    "user", "step", "a.b", "x=y", "@end", "sp ace", "é😀", "k_1", "$ref",
    "k.sub.part", "quotes\"inside\"", "item=10", "lead ", " trail", "mid.dle"
]

SPECIAL_VALS = [
    "true", "false", "null", "~", "^", "007", "1e5", "-0", "0", "1.0",
    "NaN", "Infinity", "", " ", "a b", "é", "東京", "😀", "\u0000",
    "line\nbreak", "tab\there", "@end", "=val", "a=b", "x,y", "item;semi"
]


def rkey(r):
    k = r.random()
    if k < 0.4:
        return r.choice(TRICKY_KEYS)
    if k < 0.7:
        parts = ["k", str(r.randint(1, 9))]
        if r.random() < 0.3:
            parts.append(r.choice([".", "=", " ", "_", "@end"]))
        return "".join(parts)
    return "key_" + str(r.randint(1, 100))


def rscalar(r):
    k = r.random()
    if k < 0.2:
        return r.choice([True, False, None])
    if k < 0.4:
        return r.choice([-100, -1, 0, 1, 42, 1000, 2**31 - 1, 2**53])
    if k < 0.55:
        return r.choice([-1.5, 1.5, 3.25, -2.5, 100.25])
    if k < 0.8:
        return r.choice(SPECIAL_VALS)
    return "val_" + str(r.randint(1, 100))


def rval(r, depth=0):
    if depth >= 2:
        return rscalar(r)
    k = r.random()
    if k < 0.6:
        return rscalar(r)
    if k < 0.8:
        # list of scalars or small maps
        n = r.randint(0, 4)
        return [rval(r, depth + 1) for _ in range(n)]
    # nested map
    n = r.randint(1, 3)
    keys = []
    while len(keys) < n:
        key = rkey(r)
        if key not in keys:
            keys.append(key)
    return {key: rval(r, depth + 1) for key in keys}


def rstate(r):
    n = r.randint(2, 6)
    keys = []
    while len(keys) < n:
        key = rkey(r)
        if key not in keys:
            keys.append(key)
    return {key: rval(r) for key in keys}


def rmutate(r, state):
    next_state = dict(state)
    keys = list(next_state.keys())
    # 1. Modify 1-3 keys
    for _ in range(r.randint(1, min(3, len(keys)))):
        k = r.choice(keys)
        next_state[k] = rval(r)
    # 2. Maybe remove a key
    if len(next_state) > 1 and r.random() < 0.4:
        del_k = r.choice(list(next_state.keys()))
        del next_state[del_k]
    # 3. Add 1-2 new keys
    for _ in range(r.randint(1, 2)):
        new_k = rkey(r)
        next_state[new_k] = rval(r)
    return next_state


def same(a, b):
    if isinstance(a, dict):
        if not isinstance(b, dict):
            return False
        if set(a.keys()) != set(b.keys()):
            return False
        return all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if isinstance(a, float) and isinstance(b, float) and a == 0 and b == 0:
            return math.copysign(1, a) == math.copysign(1, b)
        return a == b or float(a) == float(b)
    return a == b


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
    subprocess.run(["javac", "-d", classes, "-cp", cp, os.path.join(FUZZ, "FuzzBridge.java")], check=True)
    return classes + os.pathsep + cp


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--count", type=int, default=500)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--keep", help="Directory to keep batch files in")
    args = ap.parse_args()

    r = random.Random(args.seed)
    cases = []
    for i in range(args.count):
        s1 = rstate(r)
        s2 = rmutate(r, s1)
        cases.append({
            "tenant": f"t_{i % 5}",
            "contextId": f"ctx_{i}",
            "version": 1,
            "timestamp": 1_700_000_000_000 + i,
            "state": s1,
            "next": s2
        })

    work = args.keep or tempfile.mkdtemp(prefix="jdogo-fuzz-cx-")
    os.makedirs(work, exist_ok=True)
    cp = java_classpath(work)

    # 1. Python execution
    py_results = []
    tampered_wires = []
    for c in cases:
        snap = cx.ContextSnapshot(c["contextId"], c["tenant"], c["version"], c["timestamp"], c["state"])
        snap_wire = snap.to_wire()
        parsed_snap = cx.ContextSnapshot.from_wire(snap_wire)
        if not same(parsed_snap.state, c["state"]):
            print(f"FAIL: Python snapshot parse mismatch for {c['contextId']}")
            sys.exit(1)

        delta = cx.diff(snap, c["next"])
        delta_wire = delta.to_wire()
        parsed_delta = cx.ContextDelta.from_wire(delta_wire)
        applied = cx.apply(snap, parsed_delta)
        if not same(applied.state, c["next"]):
            print(f"FAIL: Python diff apply mismatch for {c['contextId']}")
            sys.exit(1)

        py_results.append({"snapWire": snap_wire, "deltaWire": delta_wire})

        # Generate 1 tampered wire
        nl = snap_wire.find("\n")
        end = snap_wire.rfind("@end")
        if nl != -1 and end > nl + 1:
            idx = r.randint(nl + 1, end - 1)
            flip = r.choice(["x", "0", "=", " ", "\n", "@"])
            tampered = snap_wire[:idx] + flip + snap_wire[idx + 1:]
        else:
            tampered = snap_wire + "tamper=1\n"
        tampered_wires.append(tampered)

    # 2. Run Java batch
    batch_json = [json.dumps(c, ensure_ascii=False) for c in cases]
    j_in = os.path.join(work, "java_cx_in.json")
    j_out = os.path.join(work, "java_cx_out.json")
    with open(j_in, "w", encoding="utf-8") as f:
        json.dump(batch_json, f)
    subprocess.run(["java", "-cp", cp, "FuzzBridge", "context", j_in, j_out], check=True)
    with open(j_out, encoding="utf-8") as f:
        java_results = json.load(f)

    # 3. Run TypeScript batch
    ts_in = os.path.join(work, "ts_cx_in.json")
    ts_out = os.path.join(work, "ts_cx_out.json")
    with open(ts_in, "w", encoding="utf-8") as f:
        json.dump(batch_json, f)
    subprocess.run(["node", os.path.join(FUZZ, "fuzz_bridge.js"), "context", ts_in, ts_out], check=True)
    with open(ts_out, encoding="utf-8") as f:
        ts_results = json.load(f)

    # 4. Check consistency across all three SDKs
    for i, (c, py, ja, ts) in enumerate(zip(cases, py_results, java_results, ts_results)):
        if not ja["ok"]:
            print(f"FAIL: Java error on case {i}: {ja.get('error')}")
            sys.exit(1)
        if not ts["ok"]:
            print(f"FAIL: TypeScript error on case {i}: {ts.get('error')}")
            sys.exit(1)

        # Each language reads back its own snapshot and applies its own delta correctly
        for lang, res in (("Java", ja), ("TypeScript", ts)):
            if not same(json.loads(res["parsedState"]), c["state"]):
                print(f"FAIL: {lang} snapshot parse mismatch on case {i} ({c['contextId']})")
                sys.exit(1)
            if not same(json.loads(res["appliedState"]), c["next"]):
                print(f"FAIL: {lang} diff apply mismatch on case {i} ({c['contextId']})")
                sys.exit(1)

        # Byte-for-byte check
        if py["snapWire"] != ja["snapWire"]:
            print(f"FAIL: Java snapshot wire mismatch on case {i} ({c['contextId']})")
            sys.exit(1)
        if py["snapWire"] != ts["snapWire"]:
            print(f"FAIL: TypeScript snapshot wire mismatch on case {i} ({c['contextId']})")
            sys.exit(1)

        if py["deltaWire"] != ja["deltaWire"]:
            print(f"FAIL: Java delta wire mismatch on case {i} ({c['contextId']})")
            sys.exit(1)
        if py["deltaWire"] != ts["deltaWire"]:
            print(f"FAIL: TypeScript delta wire mismatch on case {i} ({c['contextId']})")
            sys.exit(1)

    # 5. Cross-language reading: Java and TypeScript read the snapshots Python wrote
    x_in = os.path.join(work, "cross_in.json")
    x_ja_out = os.path.join(work, "cross_ja_out.json")
    x_ts_out = os.path.join(work, "cross_ts_out.json")
    with open(x_in, "w", encoding="utf-8") as f:
        json.dump([p["snapWire"] for p in py_results], f)
    subprocess.run(["java", "-cp", cp, "FuzzBridge", "context_decode", x_in, x_ja_out], check=True)
    subprocess.run(["node", os.path.join(FUZZ, "fuzz_bridge.js"), "context_decode", x_in, x_ts_out], check=True)
    for lang, path in (("Java", x_ja_out), ("TypeScript", x_ts_out)):
        with open(path, encoding="utf-8") as f:
            results = json.load(f)
        for i, (res, c) in enumerate(zip(results, cases)):
            if not res.get("ok") or not same(json.loads(res["json"]), c["state"]):
                print(f"FAIL: {lang} could not read Python's snapshot on case {i}: {res.get('error')}")
                sys.exit(1)

    # 6. Tamper test: every altered snapshot must be rejected or decode to equal state, never crash
    t_in = os.path.join(work, "tamper_in.json")
    t_ja_out = os.path.join(work, "tamper_ja_out.json")
    t_ts_out = os.path.join(work, "tamper_ts_out.json")
    with open(t_in, "w", encoding="utf-8") as f:
        json.dump(tampered_wires, f)

    subprocess.run(["java", "-cp", cp, "FuzzBridge", "context_decode", t_in, t_ja_out], check=True)
    subprocess.run(["node", os.path.join(FUZZ, "fuzz_bridge.js"), "context_decode", t_in, t_ts_out], check=True)

    with open(t_ja_out, encoding="utf-8") as f:
        tamper_ja = json.load(f)
    with open(t_ts_out, encoding="utf-8") as f:
        tamper_ts = json.load(f)

    for i, (wire, j_res, ts_res, c) in enumerate(zip(tampered_wires, tamper_ja, tamper_ts, cases)):
        # Python check
        try:
            p_snap = cx.ContextSnapshot.from_wire(wire)
            # If it decoded, state must match original
            if not same(p_snap.state, c["state"]):
                print(f"FAIL: Tampered wire accepted with altered state in Python (case {i})")
                sys.exit(1)
        except Exception:
            pass  # Expected rejection

        # Java check
        if j_res["ok"]:
            if not same(json.loads(j_res["json"]), c["state"]):
                print(f"FAIL: Tampered wire accepted with altered state in Java (case {i})")
                sys.exit(1)

        # TypeScript check
        if ts_res["ok"]:
            if not same(json.loads(ts_res["json"]), c["state"]):
                print(f"FAIL: Tampered wire accepted with altered state in TypeScript (case {i})")
                sys.exit(1)

    print(f"{args.count} context states, seed {args.seed}")
    print()
    print("  Python snapshot & delta      OK")
    print("  Java snapshot & delta        OK")
    print("  TypeScript snapshot & delta  OK")
    print("  Byte-identical wire output   OK")
    print("  Cross-language reading       OK")
    print("  Tamper rejection & safety    OK")
    print()
    print("No problems.")


if __name__ == "__main__":
    main()
