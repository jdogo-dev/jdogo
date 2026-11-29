import os
import sys
import json
import urllib.request

# Ensure repo sdk/python is importable
repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(repo_root, "sdk", "python"))
import jdogo

def test_exchange(base_url="http://localhost:8089"):
    orders_url = f"{base_url}/orders"

    # 1. Fetch standard JSON
    req_json = urllib.request.Request(orders_url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req_json) as resp:
        json_bytes = resp.read()
        json_data = json.loads(json_bytes.decode("utf-8"))

    # 2. Fetch compact JDogo with Accept: application/jdogo
    req_jdogo = urllib.request.Request(orders_url, headers={"Accept": "application/jdogo"})
    with urllib.request.urlopen(req_jdogo) as resp:
        jdogo_bytes = resp.read()
        jdogo_text = jdogo_bytes.decode("utf-8")
        jdogo_data = jdogo.decode(jdogo_text)

    # 3. Assert exact lossless equivalence
    assert json_data == jdogo_data, "Data mismatch between JSON and JDogo decoded responses!"

    saved = len(json_bytes) - len(jdogo_bytes)
    pct = (saved / max(1, len(json_bytes))) * 100.0

    print("===============================================================")
    print("  JDOGO DATA EXCHANGE SHOWCASE: Spring Boot <-> Python")
    print("===============================================================")
    print(f"Total Orders Exchanged: {len(json_data)}")
    print(f"JSON Payload Size:      {len(json_bytes):,} bytes")
    print(f"JDogo Payload Size:     {len(jdogo_bytes):,} bytes")
    print(f"Network Savings:        {saved:,} bytes ({pct:.1f}% reduction)")
    print(f"Data Fidelity:          100% IDENTICAL (verified byte-for-value)")
    print("===============================================================\n")

if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8089"
    test_exchange(url)
