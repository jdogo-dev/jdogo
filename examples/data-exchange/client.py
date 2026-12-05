#!/usr/bin/env python3
"""Python client for the data-exchange demo: fetches the same orders as JSON and as JDogo from
the Spring Boot service, checks they are equal, then sends them back as JDogo."""
import json
import os
import sys
import urllib.request

try:
    import jdogo
    pkg_source = "installed package"
except ImportError:
    repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.join(repo_root, "sdk", "python"))
    import jdogo  # noqa: E402
    pkg_source = "repository"

# Say exactly which SDK ran, so an old installed version is never mistaken for this checkout.
pkg_source += f" jdogo {jdogo.__version__} ({os.path.dirname(jdogo.__file__)})"



def fetch(url, accept):
    req = urllib.request.Request(url, headers={"Accept": accept})
    with urllib.request.urlopen(req) as resp:
        return resp.headers.get("Content-Type", ""), resp.read()


def main(base):
    print(f"[client] source: {pkg_source}")
    json_type, json_bytes = fetch(f"{base}/orders", "application/json")
    jdogo_type, jdogo_bytes = fetch(f"{base}/orders", "application/jdogo")
    assert json_type.startswith("application/json"), json_type
    assert jdogo_type.startswith("application/jdogo"), jdogo_type

    from_json = json.loads(json_bytes)
    from_jdogo = jdogo.decode(jdogo_bytes.decode("utf-8"))
    assert from_json == from_jdogo, "JSON and JDogo responses decode to different values"

    saved = len(json_bytes) - len(jdogo_bytes)
    print(f"GET /orders, {len(from_json)} orders")
    print(f"  Accept: application/json   {len(json_bytes):>6,} bytes  ({json_type})")
    print(f"  Accept: application/jdogo  {len(jdogo_bytes):>6,} bytes  ({jdogo_type})")
    print(f"  {saved:,} bytes saved ({saved * 100 / len(json_bytes):.1f}%), and both decode to the same orders")

    # Send the orders back as JDogo; Spring binds them to List<Order> through the starter.
    body = jdogo.encode(from_jdogo).encode("utf-8")
    req = urllib.request.Request(f"{base}/orders/summary", data=body, method="POST",
                                 headers={"Content-Type": "application/jdogo", "Accept": "application/json"})
    with urllib.request.urlopen(req) as resp:
        summary = json.loads(resp.read())
    expected = round(sum(o["amount"] for o in from_json), 2)
    assert summary["orders"] == len(from_json) and round(summary["total"], 2) == expected, summary
    print(f"POST /orders/summary with a JDogo body: the service read {summary['orders']} orders, "
          f"total {summary['total']:.2f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8089")
