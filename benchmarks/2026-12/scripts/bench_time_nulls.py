#!/usr/bin/env python3
"""Timestamps and nulls: JDogo against JSON and TOON 4.4, measured offline.

Six seeded datasets where real payloads hurt most: event logs, order lifecycles, sensor
streams, PATCH feeds (absent = unchanged, null = cleared), nested audit trails and sparse
profiles. For every format it records o200k and cl100k tokens, raw and gzipped bytes, and
whether decoding gives back exactly the input: same keys, null kept apart from absent, same
timestamp strings. JDogo is also encoded by the Java, Python and TypeScript SDKs, which must
write the same bytes and read each other's output.

    TOON_MODULE=<dir>/node_modules/@toon-format/toon/dist/index.mjs \\
      python3 scripts/bench_time_nulls.py --out benchmarks/results/time_nulls

No network and no model calls. Same seed, same numbers.
"""
import argparse
import datetime as dt
import gzip
import json
import os
import random
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "sdk", "python"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import jdogo  # noqa: E402
from jdogo import doc_decode, doc_encode  # noqa: E402
try:
    import fuzz_codecs as fc  # noqa: E402  (Java and TypeScript bridges; in the hub's scripts/)
except ImportError:  # the dataset generators work without it
    fc = None
import tiktoken  # noqa: E402

O200K = tiktoken.get_encoding("o200k_base")
CL100K = tiktoken.get_encoding("cl100k_base")
EPOCH = dt.datetime(2026, 11, 1, 8, 0, 0, tzinfo=dt.timezone.utc)


def iso(t, ms=False):
    s = t.strftime("%Y-%m-%dT%H:%M:%S")
    return (s + ".%03dZ" % (t.microsecond // 1000)) if ms else s + "Z"


# ------------------------------------------------------------------ datasets

def event_log(r):
    """1,000 API events with millisecond times; the error field is null on 95% of them."""
    t, rows = EPOCH, []
    kinds = ["login", "search", "view", "add_to_cart", "checkout", "logout", "refresh", "export"]
    for i in range(1000):
        t += dt.timedelta(milliseconds=r.randint(5, 4000))
        rows.append({"ts": iso(t, ms=True), "user": "u_%03d" % r.randint(1, 120), "event": r.choice(kinds),
                     "latency_ms": r.randint(3, 900),
                     "error": None if r.random() < 0.95 else r.choice(["E_TIMEOUT", "E_AUTH", "E_RATE"])})
    return rows


def order_lifecycle(r):
    """500 orders: paid_at is null while unpaid; shipped_at is absent until the order ships."""
    t, rows = EPOCH, []
    for i in range(500):
        t += dt.timedelta(seconds=r.randint(20, 900))
        row = {"id": "ORD-%05d" % (10000 + i), "created_at": iso(t), "customer": "C%04d" % r.randint(1, 400),
               "total": round(r.uniform(5, 900), 2), "currency": "EUR",
               "paid_at": None if r.random() < 0.15 else iso(t + dt.timedelta(seconds=r.randint(5, 3600))),
               "coupon": None if r.random() < 0.8 else r.choice(["WELCOME10", "BF25", "VIP"])}
        if row["paid_at"] and r.random() < 0.7:
            row["shipped_at"] = iso(t + dt.timedelta(hours=r.randint(2, 72)))
        rows.append(row)
    return rows


def sensor_stream(r):
    """2,000 readings every 10 s; a dropped reading is null, not missing."""
    rows, temp = [], 21.0
    for i in range(2000):
        temp = round(temp + r.uniform(-0.2, 0.2), 1)
        rows.append({"at": iso(EPOCH + dt.timedelta(seconds=10 * i)), "sensor": "hall-3",
                     "temp_c": None if r.random() < 0.03 else temp,
                     "humidity": None if r.random() < 0.03 else r.randint(35, 60)})
    return rows


def patch_feed(r):
    """300 PATCH events: an absent field is unchanged, null clears it. Losing that difference changes data."""
    t, rows = EPOCH, []
    for i in range(300):
        t += dt.timedelta(seconds=r.randint(1, 600))
        row = {"seq": 5000 + i, "changed_at": iso(t), "user_id": "U%05d" % r.randint(1, 2000)}
        for f, val in (("email", lambda: "user%d@example.com" % r.randint(1, 9999)),
                       ("phone", lambda: "+49 30 %07d" % r.randint(0, 9999999)),
                       ("address", lambda: "%d Main St" % r.randint(1, 300))):
            p = r.random()
            if p < 0.25:
                row[f] = None          # cleared
            elif p < 0.45:
                row[f] = val()         # changed
            # else absent: unchanged
        rows.append(row)
    return rows


def audit_trail(r):
    """40 accounts, each with a nested history of 5 to 15 timestamped actions."""
    out, t = [], EPOCH
    for a in range(40):
        hist = []
        for _ in range(r.randint(5, 15)):
            t += dt.timedelta(seconds=r.randint(30, 7200))
            hist.append({"at": iso(t), "action": r.choice(["create", "update", "approve", "reject", "close"]),
                         "by": "staff_%02d" % r.randint(1, 25), "note": None if r.random() < 0.7 else "checked"})
        out.append({"account": "ACC-%04d" % (100 + a), "opened_at": hist[0]["at"],
                    "closed_at": None if r.random() < 0.6 else hist[-1]["at"], "history": hist})
    return out


def sparse_profiles(r):
    """400 profiles with 10 optional fields: present 30%, null 10%, absent 60%."""
    fields = ["nickname", "bio", "website", "company", "title", "city", "country", "birthday", "avatar", "last_login"]
    rows = []
    for i in range(400):
        row = {"id": 1000 + i, "name": "Person %d" % i}
        for f in fields:
            p = r.random()
            if p < 0.3:
                row[f] = iso(EPOCH - dt.timedelta(days=r.randint(0, 900))) if f == "last_login" else "%s_%d" % (f, r.randint(1, 50))
            elif p < 0.4:
                row[f] = None
        rows.append(row)
    return rows


DATASETS = [("event_log_ms", event_log), ("order_lifecycle", order_lifecycle), ("sensor_stream_10s", sensor_stream),
            ("patch_feed_null_vs_absent", patch_feed), ("audit_trail_nested", audit_trail),
            ("sparse_profiles", sparse_profiles)]


# ------------------------------------------------------------------ formats

def toon_run(mode, items, work):
    """Encode (JSON texts in) or decode (TOON texts in) with the reference @toon-format/toon module."""
    mod = os.environ.get("TOON_MODULE")
    if not mod:
        return None
    src, dst = os.path.join(work, f"toon_{mode}_in.json"), os.path.join(work, f"toon_{mode}_out.json")
    with open(src, "w", encoding="utf-8") as f:
        json.dump(items, f)
    js = ("import fs from 'node:fs'; const t = await import(process.argv[1]);"
          "const [mode, src, dst] = process.argv.slice(2); const items = JSON.parse(fs.readFileSync(src, 'utf8'));"
          "const out = items.map(x => { try { return {ok: true, v: mode === 'encode' ? t.encode(JSON.parse(x))"
          " : JSON.stringify(t.decode(x))}; } catch (e) { return {ok: false, error: String(e)}; } });"
          "fs.writeFileSync(dst, JSON.stringify(out));")
    subprocess.run(["node", "--input-type=module", "-e", js, mod, mode, src, dst], check=True)
    with open(dst, encoding="utf-8") as f:
        return json.load(f)


def gz(s):
    return len(gzip.compress(s.encode("utf-8"), compresslevel=9, mtime=0))


def measure(text):
    return {"o200k": len(O200K.encode(text)), "cl100k": len(CL100K.encode(text)),
            "bytes": len(text.encode("utf-8")), "gzip": gz(text)}


def timed(fn, reps=5):
    best = float("inf")
    for _ in range(reps):
        t0 = time.perf_counter()
        out = fn()
        best = min(best, time.perf_counter() - t0)
    return out, round(best * 1000, 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default=None, help="directory for results.json and results.md")
    ap.add_argument("--no-java", action="store_true", help="skip the Java bridge (needs mvn install)")
    args = ap.parse_args()

    data = {name: gen(random.Random(args.seed + i)) for i, (name, gen) in enumerate(DATASETS)}
    texts = {n: json.dumps(v, ensure_ascii=False) for n, v in data.items()}
    work = tempfile.mkdtemp(prefix="bench_tn_")
    names = list(data)

    # Python encodes and decodes; timings are Python's.
    results = {}
    for n in names:
        v = data[n]
        js, js_ms = timed(lambda: json.dumps(v, separators=(",", ":"), ensure_ascii=False))
        jd, jd_ms = timed(lambda: doc_encode(v))
        jt, jt_ms = timed(lambda: doc_encode(v, time_deltas=True))
        _, jsd_ms = timed(lambda: json.loads(js))
        jd_back, jdd_ms = timed(lambda: doc_decode(jd))
        jt_back, jtd_ms = timed(lambda: doc_decode(jt))
        receipt = jdogo.optimize(v).receipt
        results[n] = {
            "rows": len(v),
            "formats": {
                "json": dict(measure(js), exact=fc.same(json.loads(js), v), encodeMs=js_ms, decodeMs=jsd_ms),
                "jdogo": dict(measure(jd), exact=fc.same(jd_back, v, strict=False), encodeMs=jd_ms, decodeMs=jdd_ms),
                "jdogo_time": dict(measure(jt), exact=fc.same(jt_back, v, strict=False), encodeMs=jt_ms, decodeMs=jtd_ms,
                                   timeColumns=jt.split("\n", 1)[0].count("+t")),
            },
            "prompt": {"chosen": receipt["chosen"], "instructionTokens": receipt["instructionTokens"],
                       "savedTokens": receipt["savedTokens"], "savedPercent": receipt["savedPercent"]},
            "texts": {"jdogo": jd, "jdogo_time": jt},
        }

    # TOON 4.4 reference encoder.
    enc = toon_run("encode", [texts[n] for n in names], work)
    if enc is not None:
        dec = toon_run("decode", [e["v"] if e["ok"] else "" for e in enc], work)
        for n, e, d in zip(names, enc, dec):
            if not e["ok"]:
                results[n]["formats"]["toon"] = {"error": e["error"]}
                continue
            back = json.loads(d["v"]) if d["ok"] else None
            results[n]["formats"]["toon"] = dict(measure(e["v"]), exact=back is not None and fc.same(back, data[n], strict=False))

    # The three SDKs must write the same JDogo bytes and read each other's output.
    sdks = ["py", "ts"] + ([] if args.no_java else ["java"])
    cp = None if args.no_java else fc.java_classpath(work)
    cross = {}
    for mode, key in (("encode", "jdogo"), ("timeencode", "jdogo_time")):
        outs = {s: fc.run_bridge(s, mode, [texts[n] for n in names], work, cp) for s in sdks}
        for i, n in enumerate(names):
            enc_texts = {s: outs[s][i].get("text") for s in sdks}
            same_bytes = len(set(enc_texts.values())) == 1 and None not in enc_texts.values()
            reads = True
            for reader in sdks:
                dec = fc.run_bridge(reader, "decode", [enc_texts[w] for w in sdks], work, cp)
                for d in dec:
                    reads &= bool(d.get("ok")) and fc.same(json.loads(d["json"]), data[n], strict=False)
            cross.setdefault(n, {})[key] = {"sameBytes": same_bytes, "allRead": reads}

    for n in names:
        results[n]["crossSdk"] = cross[n]

    summary = {"seed": args.seed, "sdks": sdks, "toon": "@toon-format/toon " + (os.environ.get("TOON_VERSION", "4.4.0") if enc else "not run"),
               "datasets": {n: {k: v for k, v in r.items() if k != "texts"} for n, r in results.items()}}
    md = render(summary)
    print(md)
    if args.out:
        os.makedirs(args.out, exist_ok=True)
        with open(os.path.join(args.out, "results.json"), "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)
        with open(os.path.join(args.out, "results.md"), "w", encoding="utf-8") as f:
            f.write(md)
        for n in names:
            with open(os.path.join(args.out, f"{n}.json"), "w", encoding="utf-8") as f:
                f.write(texts[n])
            for k in ("jdogo", "jdogo_time"):
                with open(os.path.join(args.out, f"{n}.{k}.jdogo"), "w", encoding="utf-8") as f:
                    f.write(results[n]["texts"][k])


def pct(a, b):
    return "%+.1f%%" % ((a - b) * 100.0 / b) if b else "n/a"


def render(s):
    L = ["# Timestamps and nulls: JDogo vs JSON vs TOON 4.4", "",
         f"Seed {s['seed']}; SDKs cross-checked: {', '.join(s['sdks'])}; TOON: {s['toon']}.", "",
         "## Tokens (o200k) and gzipped bytes", "",
         "| Dataset | Rows | JSON | TOON 4.4 | JDogo | JDogo + time columns | JDogo+t vs JSON | JDogo+t vs TOON | Gzip JSON → JDogo+t |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    tot = {"json": 0, "toon": 0, "jdogo": 0, "jdogo_time": 0}
    for n, r in s["datasets"].items():
        f = r["formats"]
        toon = f.get("toon", {})
        for k in tot:
            tot[k] += f.get(k, {}).get("o200k", 0)
        L.append(f"| {n} | {r['rows']} | {f['json']['o200k']:,} | {toon.get('o200k', 0):,} | {f['jdogo']['o200k']:,} | "
                 f"{f['jdogo_time']['o200k']:,} | {pct(f['jdogo_time']['o200k'], f['json']['o200k'])} | "
                 f"{pct(f['jdogo_time']['o200k'], toon.get('o200k', 0))} | {f['json']['gzip']:,} → {f['jdogo_time']['gzip']:,} B |")
    L.append(f"| **Total** | | **{tot['json']:,}** | **{tot['toon']:,}** | **{tot['jdogo']:,}** | **{tot['jdogo_time']:,}** | "
             f"**{pct(tot['jdogo_time'], tot['json'])}** | **{pct(tot['jdogo_time'], tot['toon'])}** | |")
    L += ["", "## Exact round trips (null kept apart from absent, timestamps as the same strings)", "",
          "| Dataset | JSON | TOON 4.4 | JDogo | JDogo + time | Same bytes in all SDKs | Every SDK reads every SDK |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    yn = lambda b: "yes" if b else "**NO**"
    for n, r in s["datasets"].items():
        f, c = r["formats"], r["crossSdk"]
        L.append(f"| {n} | {yn(f['json']['exact'])} | {yn(f.get('toon', {}).get('exact'))} | {yn(f['jdogo']['exact'])} | "
                 f"{yn(f['jdogo_time']['exact'])} | {yn(c['jdogo']['sameBytes'] and c['jdogo_time']['sameBytes'])} | "
                 f"{yn(c['jdogo']['allRead'] and c['jdogo_time']['allRead'])} |")
    L += ["", "## Model-facing prompt (optimize(), instruction included)", "",
          "| Dataset | Chosen | Instruction tokens | Saved vs JSON |", "| --- | --- | --- | --- |"]
    for n, r in s["datasets"].items():
        p = r["prompt"]
        L.append(f"| {n} | {p['chosen']} | {p['instructionTokens']} | {p['savedTokens']:,} ({p['savedPercent']}%) |")
    L += ["", "Time columns (`+t`) are a transfer option: they store differences, which a model should not be asked to add up. "
          "Prompts use plain JDogo, where timestamps stay readable and shared prefixes are written once.", "",
          "## Python speed (best of 5, ms)", "", "| Dataset | JSON enc | JDogo enc | JDogo+t enc | JSON dec | JDogo dec | JDogo+t dec |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    for n, r in s["datasets"].items():
        f = r["formats"]
        L.append(f"| {n} | {f['json']['encodeMs']} | {f['jdogo']['encodeMs']} | {f['jdogo_time']['encodeMs']} | "
                 f"{f['json']['decodeMs']} | {f['jdogo']['decodeMs']} | {f['jdogo_time']['decodeMs']} |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
