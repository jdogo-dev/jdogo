#!/usr/bin/env python3
"""Check the headline token and size figures against a running JDogo playground.

    python3 scripts/reproduce_transfer.py [--playground URL] [--evidence FILE]

For each of the 200 built-in cases the playground encodes the payload in every format and reports bytes, tokens
(cl100k and o200k) and whether it decoded back exactly. This script compares those with the recorded evidence that
the website renders and prints the benchmark-set totals (the 60 production payloads). Timings are not compared.
Default playground: https://api.jdogo.dev. Your own: docker run -p 8080:8080 ghcr.io/jdogo-dev/jdogo-studio:<version>.
"""
import argparse, json, os, sys, time
from urllib.error import URLError
from urllib.request import Request, urlopen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEYS = ("ok", "roundTrip", "bytes", "gzip", "cl100k", "o200k")


def get(url, body=None):
    req = Request(url, data=None if body is None else json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    for attempt in range(5):
        try:
            with urlopen(req, timeout=300) as r:
                return json.loads(r.read())
        except (ConnectionResetError, URLError, TimeoutError):
            if attempt == 4:
                raise
            time.sleep(1 + 2 * attempt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--playground", default="https://api.jdogo.dev")
    ap.add_argument("--evidence", default=os.path.join(ROOT, "benchmarks/results/3.0.1/evidence/evidence.json"))
    a = ap.parse_args()
    rec = {c["id"]: c for c in json.load(open(a.evidence))["transfer"]}
    live = get(a.playground.rstrip("/") + "/api/compare/cases")
    bad, totals = 0, {}
    for c in live:
        r = get(a.playground.rstrip("/") + "/api/compare", {"caseId": c["id"]})
        old = rec.get(c["id"])
        if old is None:
            print(f"  FAIL  {c['id']}: not in the evidence"); bad += 1; continue
        for f in r["formats"]:
            new = {"ok": bool(f["encodeOk"]),
                   "roundTrip": (bool(f["encodeOk"] and f["decodeOk"] and f["lossless"] and f["orderKept"])
                                 if f.get("decodeMeasured", True) else None),
                   "bytes": f["bytes"], "gzip": f.get("gzipBytes"), "cl100k": f["tokensCl100k"], "o200k": f["tokensO200k"]}
            o = {k: old["formats"].get(f["id"], {}).get(k) for k in KEYS}
            if new != o:
                bad += 1
                print(f"  FAIL  {c['id']} {f['id']}: " + ", ".join(f"{k} {o[k]} -> {new[k]}" for k in KEYS if o[k] != new[k]))
            if old.get("set") == "benchmark":
                totals[f["id"]] = totals.get(f["id"], 0) + new["o200k"]
    print(f"  {'PASS' if not bad else 'FAIL'}  {len(live)} cases from {a.playground}: tokens, bytes and round trips "
          + ("match the evidence" if not bad else f"differ in {bad} format results"))
    if "jdogo" in totals and "json" in totals:
        j, js = totals["jdogo"], totals["json"]
        print(f"  60 production payloads, o200k: JDogo {j:,} vs JSON {js:,} ({(j - js) / js:+.1%})"
              + (f" and TOON {totals['toon']:,} ({(j - totals['toon']) / totals['toon']:+.1%})" if "toon" in totals else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
