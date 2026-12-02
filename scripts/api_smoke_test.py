#!/usr/bin/env python3
"""Smoke test for the JDogo playground API (the backend behind https://jdogo.dev/playground).

The website, docs and playground UI live in the jdogo-website repository and have their own checks.
This one covers what the API promises: health, the service root, a lossless round trip, the encoder,
CORS for the website origin only, and JSON 404s instead of pages.

Usage:
    python3 scripts/api_smoke_test.py --url http://localhost:8095
    python3 scripts/api_smoke_test.py --url https://api.jdogo.dev --release <image tag>
"""
import argparse
import json
import sys
import urllib.error
import urllib.request

UA = {"User-Agent": "JDogoApiSmokeTest/2.2"}


def call(url, payload=None, method=None, headers=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    h = dict(UA)
    if data is not None:
        h["Content-Type"] = "application/json"
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, resp.headers, resp.read().decode("utf-8")  # case-insensitive lookups
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read().decode("utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--url", default="http://localhost:8095", help="API base URL (default %(default)s)")
    ap.add_argument("--release", help="Fail unless /api/health reports this release id")
    ap.add_argument("--origin", default="https://jdogo.dev", help="The website origin the API must allow (default %(default)s)")
    args = ap.parse_args()
    base = args.url.rstrip("/")
    SITE_ORIGIN = args.origin

    failures = 0

    def check(ok, desc):
        nonlocal failures
        print(("PASS  " if ok else "FAIL  ") + desc)
        if not ok:
            failures += 1

    try:
        status, _, body = call(base + "/api/health")
    except OSError as e:
        print(f"SKIP: API not reachable at {base} ({e})")
        return 2
    health = json.loads(body)
    check(status == 200 and health.get("status") == "UP", f"Health: {body}")
    if args.release:
        check(health.get("release") == args.release, f"Health: serving release {args.release}")

    status, headers, body = call(base + "/")
    check(status == 200 and '"service":"jdogo-playground-api"' in body, "Root: names the API service")
    check("default-src 'none'" in headers.get("Content-Security-Policy", ""), "Root: API content-security policy")

    status, _, body = call(base + "/api/openapi.json")
    check(status == 200 and json.loads(body).get("openapi", "").startswith("3.") and "/api/encode" in json.loads(body).get("paths", {}),
          "OpenAPI: /api/openapi.json describes the API")

    for path in ("/playground", "/docs/", "/no-such-page"):
        status, _, body = call(base + path)
        check(status == 404 and "<html" not in body.lower(), f"Not here: {path} answers a JSON 404, not a page")

    sample = [
        {"id": 1, "sku": "DOGO-01", "name": "Telemetry Node", "active": True, "load": 0.42},
        {"id": 2, "sku": "DOGO-02", "name": "Vector Gateway", "active": False, "load": 0.0},
    ]
    status, _, body = call(base + "/api/compare", {"data": sample, "title": "Smoke Sample"})
    jd = {f["id"]: f for f in json.loads(body).get("formats", [])}.get("jdogo", {}) if status == 200 else {}
    check(all(jd.get(k) for k in ("encodeOk", "decodeOk", "lossless", "orderKept")),
          f"Compare: JDogo round trip is lossless ({jd.get('tokensCl100k')} tokens)")

    status, _, body = call(base + "/api/encode", {"data": sample, "mode": "compact"})
    check(status == 200 and json.loads(body).get("text", "").startswith("@"), "Encode: compact text returned")

    status, headers, _ = call(base + "/api/compare/cases", headers={"Origin": SITE_ORIGIN})
    check(headers.get("Access-Control-Allow-Origin") == SITE_ORIGIN, f"CORS: {SITE_ORIGIN} may call the API")
    status, headers, _ = call(base + "/api/compare/cases", headers={"Origin": "https://evil.example"})
    check(headers.get("Access-Control-Allow-Origin") is None, "CORS: other origins get no allow header")
    status, headers, _ = call(base + "/api/encode", method="OPTIONS", headers={
        "Origin": SITE_ORIGIN, "Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "content-type"})
    check(status == 204 and "POST" in headers.get("Access-Control-Allow-Methods", ""), "CORS: preflight for POST answered")

    print(f"\n{'All checks passed' if not failures else f'{failures} check(s) failed'}.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
