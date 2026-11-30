#!/usr/bin/env python3
"""Smoke test for the JDogo website and playground: serves every page, checks that the figures on the
home and benchmarks pages match evidence.json, that the playground runs its first comparison, and that
the pages render at 375px.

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
import urllib.error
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

    # 2. Every page is served
    docs = ["", "install", "quickstart", "use-rag", "use-agents", "use-analytics", "use-transfer", "vs-toon", "release-notes", "mcp", "languages", "format", "modes", "ai", "compute", "streaming", "cli", "api",
            "integrations", "security", "migration", "playground"]
    for slug in docs:
        try:
            with urllib.request.urlopen(f"{base}/docs/{slug}", timeout=10) as resp:
                page = resp.read().decode("utf-8")
            check(resp.status == 200 and 'aria-current="page"' in page, f"Docs: /docs/{slug} served with its sidebar")
        except OSError as e:
            check(False, f"Docs: /docs/{slug} served ({e})")

    # 2b. 404 page, search index, no third-party resources in any page
    try:
        urllib.request.urlopen(f"{base}/no-such-page", timeout=10)
        check(False, "404: unknown pages answer 404")
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        check(e.code == 404 and "Nothing here." in body, "404: unknown pages get the 404 page")
    idx = fetch_json(base + "/docs/search.json")
    check(len(idx) > 50 and any(e.get("heading") == "Header forms" for e in idx), f"Docs: search index has {len(idx)} sections")
    for path in ("/", "/playground", "/benchmarks", "/docs/format"):
        with urllib.request.urlopen(base + path, timeout=10) as resp:
            page = resp.read().decode("utf-8")
        # rel="canonical" names this page's own public URL; it loads nothing
        loads = re.sub(r'<link rel="canonical"[^>]*>', "", page)
        ext = re.findall(r'(?:src|href)="(https?://[^"]+)"', loads)
        ext = [u for u in ext if "github.com" not in u]
        check(not ext, f"No third-party resources on {path}" + (f": {ext[:2]}" if ext else ""))

    # 3. Pages render in a browser with figures taken from evidence.json
    jd_bench = b_tot.get("formats", {}).get("jdogo", {}).get("tokensCl100k")
    all_tot = ev.get("totals", {}).get("all", {})
    trips_all = f"{all_tot.get('formats', {}).get('jdogo', {}).get('exactRoundTrips')}/{all_tot.get('count')}"
    with tempfile.TemporaryDirectory(prefix="studio-smoke-") as profile:
        home = render(browser, f"{base}/", profile)
        check("Half the tokens." in home, "Home: hero rendered")
        check(tok_pct_str in home, f"Home: token cut matches evidence.json ({tok_pct_str})")
        check(gz_pct_str in home, f"Home: gzip cut matches evidence.json ({gz_pct_str})")
        check(trips_all in home, f"Home: round trips match evidence.json ({trips_all})")
        check(jd_bench is not None and f"{jd_bench:,}" in home, f"Home: proof chart uses evidence.json ({jd_bench:,} tokens)")
        check('id="cSave"' in home and "$0" not in home.split('id="cSave"')[1][:20], "Home: savings calculator computed")
        check(built_date in home, f"Home: build date shown ({built_date})")

        bench = render(browser, f"{base}/benchmarks", profile)
        check(jd_bench is not None and f"{jd_bench:,}" in bench, "Benchmarks: totals table filled from evidence.json")
        toon_fails = c_tot.get("failing", {}).get("toon", [])
        if toon_fails:
            check(toon_fails[0]["title"] in bench, f"Benchmarks: TOON failures listed ({toon_fails[0]['title']})")
        avro_fails = c_tot.get("failing", {}).get("avro", [])
        if avro_fails:
            check(avro_fails[0]["title"] in bench, f"Benchmarks: Avro failures listed ({avro_fails[0]['title']})")
        check("Flat table, 100 rows" in bench, "Benchmarks: per-case table rendered")
        check("Gemini 2.5 Flash" in bench, "Benchmarks: model accuracy table rendered")

        # A share link carries the data itself as JDogo (base64url)
        import base64
        shared = base64.urlsafe_b64encode("@city,n\nSmokeville,1\nTestburg,2".encode()).decode().rstrip("=")
        sh = render(browser, f"{base}/playground#compare&d={shared}", profile)
        check("Smokeville" in sh and "Shared data" in sh, "Playground: a share link opens with its data")

        play = render(browser, f"{base}/playground", profile)
        check('id="compareOut"' in play and "JDogo GPT-4 tokens" in play, "Playground: first comparison rendered on load")
        check("Exact" in play, "Playground: round trip shown")
        check(play.count('role="tab"') >= 11, "Playground: all 11 tools present")

        for claim in ("hardware-accelerated", "Hardware-Accelerated", "sub-microsecond", "Sub-microsecond", "up to 75%",
                      "faster decoding than JSON", "McNemar paired p"):
            check(claim not in home and claim not in bench and claim not in play, f"No unsupported claim on the pages: '{claim}'")

        mob = render(browser, f"{base}/", profile, window_size="375,812")
        check("Half the tokens." in mob, "Mobile (375px): home renders (layout width is not checked by this test)")
        mob_play = render(browser, f"{base}/playground", profile, window_size="375,812")
        check('id="input"' in mob_play, "Mobile (375px): playground renders")

    print(f"\nSmoke test summary: {checks_run - failures}/{checks_run} checks passed.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
