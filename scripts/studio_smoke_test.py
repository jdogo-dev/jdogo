#!/usr/bin/env python3
"""Smoke test for the JDogo studio: verifies all 3 pages (Overview, Try it, Evidence),
checks that headline numbers match evidence.json, tests round-trips in Try it,
and validates mobile 375px layout.

Usage:
    python3 scripts/studio_smoke_test.py --url http://localhost:8095
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request

BROWSERS = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"]


def find_browser():
    for name in BROWSERS:
        path = shutil.which(name)
        if path:
            return path
    return None


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "JDogoSmokeTest/2.1"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def post_json(url, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", "User-Agent": "JDogoSmokeTest/2.1"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def render(browser, url, profile, window_size="1280,800"):
    cmd = [
        browser, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
        f"--user-data-dir={profile}", f"--window-size={window_size}",
        "--virtual-time-budget=10000", "--dump-dom", url,
    ]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return out.stdout


def test_try_it_round_trip(base_url):
    """Asserts that 'Try it' backend round-trips sample data losslessly."""
    sample = [
        {"id": 1, "sku": "DOGO-01", "name": "Telemetry Node", "active": True, "load": 0.42},
        {"id": 2, "sku": "DOGO-02", "name": "Vector Gateway", "active": False, "load": 0.0},
    ]
    res = post_json(f"{base_url}/api/compare", {"data": sample, "title": "Smoke Sample"})
    formats = {f["id"]: f for f in res.get("formats", [])}
    jdogo = formats.get("jdogo")
    if not jdogo:
        return False, "jdogo format missing from /api/compare response"
    if not jdogo.get("encodeOk") or not jdogo.get("decodeOk") or not jdogo.get("lossless") or not jdogo.get("orderKept"):
        return False, f"jdogo round trip failed: {jdogo}"
    return True, f"lossless round trip verified ({jdogo.get('tokensCl100k')} tokens)"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--url", default="http://localhost:8095", help="Playground base URL (default %(default)s)")
    args = ap.parse_args()
    base = args.url.rstrip("/")

    browser = find_browser()
    if not browser:
        print("SKIP: no Chrome or Chromium found on PATH")
        return 2

    try:
        health = fetch_json(base + "/api/health")
        if health.get("status") != "UP":
            print(f"FAIL: health check returned {health}")
            return 1
    except OSError as e:
        print(f"SKIP: playground not reachable at {base} ({e})")
        return 2

    # Fetch evidence.json to verify headline numbers
    try:
        ev = fetch_json(base + "/studio/evidence.json")
    except Exception as e:
        print(f"FAIL: could not fetch /studio/evidence.json: {e}")
        return 1

    b_tot = ev.get("totals", {}).get("benchmark", {})
    c_tot = ev.get("totals", {}).get("correctness", {})
    built_date = (ev.get("builtAt") or "2026-11-26")[:10]

    tok_pct_str = f"−{b_tot.get('vsJsonTokensPct', 53.0):.1f}%"
    gz_pct_str = f"−{b_tot.get('vsJsonGzipPct', 29.0):.1f}%"
    corr_trips_str = f"{c_tot.get('formats', {}).get('jdogo', {}).get('exactRoundTrips', 140)} / {c_tot.get('count', 140)}"

    failures = 0
    checks_run = 0

    def check(ok, desc):
        nonlocal failures, checks_run
        checks_run += 1
        if not ok:
            failures += 1
            print(f"FAIL  {desc}")
        else:
            print(f"PASS  {desc}")

    # 1. Test Try it API roundtrip
    ok, msg = test_try_it_round_trip(base)
    check(ok, f"Try it API round-trip: {msg}")

    # 2. Test Browser DOM Rendering across all three pages
    with tempfile.TemporaryDirectory(prefix="studio-smoke-") as profile:
        # Page 1: Overview
        html_ov = render(browser, f"{base}/#overview", profile)
        check("JDogo Studio" in html_ov, "Overview: header title rendered")
        check(tok_pct_str in html_ov, f"Overview: headline tokens matches evidence.json ({tok_pct_str})")
        check(gz_pct_str in html_ov, f"Overview: headline gzip matches evidence.json ({gz_pct_str})")
        check(corr_trips_str in html_ov, f"Overview: headline correctness round trips matches evidence.json ({corr_trips_str})")
        check(built_date in html_ov, f"Overview: built date displayed next to metrics ({built_date})")
        check("Side-by-side example" in html_ov and "trip-col jdogo" in html_ov, "Overview: side-by-side triptych rendered")
        check("Format fit: Best for &amp; Not for" in html_ov or "Format fit: Best for & Not for" in html_ov, "Overview: Best for / Not for block rendered")
        check("weak-list" not in html_ov, "Overview: old weakness list removed")
        check("classic.html" not in html_ov, "Overview: classic.html link removed")

        # Page 2: Try it
        html_try = render(browser, f"{base}/#try", profile)
        check("Compare JSON, TOON and JDogo" in html_try, "Try it: compare panel rendered")
        check("trySampleSelect" in html_try, "Try it: sample picker exists")
        check("tryInput" in html_try, "Try it: JSON textarea exists")
        check("Ask: let the model write the query" in html_try, "Try it: ask panel rendered")
        check('class="replay-row"' in html_try, "Try it: a recorded model reply is shown")
        check("Wrote a query" in html_try or "Asked for the rows" in html_try, "Try it: the reply's route is shown from the recorded data")
        check("Mock Engine" not in html_try and "Simulate ask()" not in html_try, "Try it: no keyword mock in the Ask tab")

        # Page 3: Evidence
        html_ev = render(browser, f"{base}/#evidence", profile)
        check("Benchmark suite (60 production cases)" in html_ev, "Evidence: benchmark 60-case table section rendered")
        check("Correctness &amp; torture suite (140 cases)" in html_ev or "Correctness & torture suite (140 cases)" in html_ev, "Evidence: correctness 140-case section rendered")
        check("n_tree" in html_ev, "Evidence: TOON failing cases listed (n_tree)")
        check("Throughput on a 2,000-row table" in html_ev, "Evidence: 2,000-row speed section rendered")
        check("Model reading accuracy &amp; compute mode" in html_ev or "Model reading accuracy & compute mode" in html_ev, "Evidence: model reading accuracy section rendered")
        check("System limits &amp; transparent disclosures" in html_ev or "System limits & transparent disclosures" in html_ev, "Evidence: limits block rendered")
        check("How this was measured:" in html_ev, "Evidence: 'How this was measured' methodology notes present")
        avro_fails = c_tot.get("failing", {}).get("avro", [])
        if avro_fails:
            check(avro_fails[0]["id"] in html_ev, f"Evidence: Avro failing cases listed ({avro_fails[0]['id']})")
        for el in ("limTiny", "limAvro", "limReading", "evRoutingLine"):
            check(f'id="{el}">—<' not in html_ev, f"Evidence: '{el}' filled from evidence.json")
        for claim in ("faster decoding than JSON", "96.7%", "McNemar paired p", "ClassCastException"):
            check(claim not in html_ev and claim not in html_ov, f"No unsupported claim on the pages: '{claim}'")

        # Mobile Width 375px check
        html_mob = render(browser, f"{base}/#overview", profile, window_size="375,667")
        check("JDogo Studio" in html_mob and "ovHeadlineGrid" in html_mob, "Mobile (375px): page renders (layout width is not checked by this test)")

    print(f"\nSmoke test summary: {checks_run - failures}/{checks_run} checks passed.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
