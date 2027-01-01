"""Workloads for the live agent benchmark: seeded data, the MCP tools that serve it, the tasks and their answers.

Every expected answer is computed from the data here; a task whose answer would not be unique raises.
"""
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # jdogo/scripts
import scorers  # noqa: E402

SEED = 20261208
REGIONS = ["US-EAST", "US-WEST", "EU-WEST", "EU-CENTRAL", "APAC", "LATAM"]
TIERS = ["free", "pro", "enterprise"]
STATUSES = ["paid", "paid", "paid", "shipped", "shipped", "pending", "refunded", "cancelled"]
NAMESPACES = ["payments", "checkout", "search", "auth", "catalog", "billing", "ingest", "notify"]
POD_STATUS = ["Running"] * 14 + ["CrashLoopBackOff", "Pending", "Error", "OOMKilled", "ImagePullBackOff"]
ERRORS = {
    "CrashLoopBackOff": ["panic: nil map write in handler", "exit code 1: config key DB_URL missing", "liveness probe failed"],
    "Error": ["exit code 137", "segmentation fault in libssl", "connection refused: redis:6379"],
    "OOMKilled": ["container exceeded memory limit 512Mi", "container exceeded memory limit 1Gi"],
    "ImagePullBackOff": ["manifest unknown: tag 2.9.1", "unauthorized: registry token expired"],
    "Pending": ["0/12 nodes available: insufficient cpu", "persistentvolumeclaim not bound"],
}


def orders(n, rng, start=1):
    out = []
    for i in range(start, start + n):
        out.append({
            "id": f"ORD-{i:05d}", "customer": f"C{rng.randint(1, max(12, n // 8)):04d}", "region": rng.choice(REGIONS),
            "tier": rng.choice(TIERS), "status": rng.choice(STATUSES), "total": round(rng.uniform(5, 1200), 2),
            "items": rng.randint(1, 9), "created_at": f"2026-11-{rng.randint(1, 30):02d}T{rng.randint(0, 23):02d}:{rng.randint(0, 59):02d}:00Z",
        })
    return out


def pods(n, rng):
    out, seen = [], set()
    for _ in range(n):
        ns = rng.choice(NAMESPACES)
        name = f"{ns}-{rng.choice(['api', 'worker', 'cron', 'gateway', 'cache'])}-{rng.randrange(16**5):05x}"
        if name in seen:
            continue
        seen.add(name)
        st = rng.choice(POD_STATUS)
        out.append({
            "name": name, "namespace": ns, "status": st, "restarts": 0 if st == "Running" else rng.randint(1, 60),
            "node": f"node-{rng.randint(1, 12):02d}", "image": f"registry.local/{ns}:{rng.choice(['2.8.0', '2.8.3', '2.9.0'])}",
            "age_h": rng.randint(1, 900), "last_error": rng.choice(ERRORS[st]) if st != "Running" else None,
        })
    return out


def configs():
    return [
        {"service": "payments", "limits": {"timeout_ms": 2500, "retries": 3}, "owners": [{"team": "pay-core", "oncall": "rota-a"}], "features": {"3ds": True, "wallets": ["apple", "google"]}},
        {"service": "checkout", "limits": {"timeout_ms": 1800, "retries": 2}, "owners": [{"team": "web", "oncall": "rota-b"}], "features": {"guest": True, "wallets": []}},
        {"service": "search", "limits": {"timeout_ms": 900, "retries": 1}, "owners": [{"team": "discovery", "oncall": "rota-c"}], "features": {"typo": True, "wallets": []}},
        {"service": "auth", "limits": {"timeout_ms": 1200, "retries": 5}, "owners": [{"team": "identity", "oncall": "rota-a"}], "features": {"mfa": True, "wallets": []}},
    ]


def unique_max(counter):
    best = max(counter.values())
    keys = [k for k, v in counter.items() if v == best]
    if len(keys) != 1:
        raise ValueError(f"not unique: {keys}")
    return keys[0]


# ------------------------------------------------------------------ datasets (deterministic)

def datasets():
    rng = random.Random(SEED)
    medium = orders(50, random.Random(SEED + 1))
    large = orders(1000, random.Random(SEED + 2))
    pod_rows = pods(700, random.Random(SEED + 3))
    base = orders(250, random.Random(SEED + 4))
    # polling: turns 1-3 the same; turn 4 changes one order; turn 5 adds one, removes one and changes another
    mut1 = [dict(r, status="refunded") if r["id"] == "ORD-00010" else r for r in base]
    added = {"id": "ORD-00251", "customer": "C0007", "region": "EU-WEST", "tier": "enterprise", "status": "paid",
             "total": 640.0, "items": 4, "created_at": "2026-11-29T10:15:00Z"}
    mut2 = [dict(r, total=round(r["total"] + 100, 2)) if r["id"] == "ORD-00033" else r for r in mut1 if r["id"] != "ORD-00020"] + [added]
    del rng
    return {"config": configs(), "medium": medium, "large": large, "pods": pod_rows, "poll": [base, base, base, mut1, mut2]}


# ------------------------------------------------------------------ MCP tools per workload

TOOLS = {
    "config": [{"name": "get_service_configs", "description": "Returns the configuration of every service.",
                "inputSchema": {"type": "object", "properties": {}}}],
    "medium": [{"name": "list_recent_orders", "description": "Returns the most recent orders.",
                "inputSchema": {"type": "object", "properties": {}}}],
    "large": [{"name": "list_orders", "description": "Returns orders. Without arguments it returns all of them.",
               "inputSchema": {"type": "object", "properties": {"offset": {"type": "integer", "minimum": 0},
                                                                "limit": {"type": "integer", "minimum": 1}}}}],
    "pods": [{"name": "list_pods", "description": "Returns the cluster's pods. Without arguments it returns all of them.",
              "inputSchema": {"type": "object", "properties": {"offset": {"type": "integer", "minimum": 0},
                                                               "limit": {"type": "integer", "minimum": 1}}}}],
    "poll": [{"name": "poll_orders", "description": "Returns the current list of open orders (it changes over time).",
              "inputSchema": {"type": "object", "properties": {}}}],
}


def serve_rows(workload, args, step):
    d = datasets()
    if workload == "poll":
        return d["poll"][min(max(step, 1), 5) - 1]
    rows = d[workload]
    if workload in ("large", "pods"):
        off = int(args.get("offset") or 0)
        lim = args.get("limit")
        rows = rows[off: off + int(lim)] if lim else rows[off:]
    return rows


# ------------------------------------------------------------------ tasks

ANSWER_RULE = "Use the tools you are given. Do not guess. End your reply with one line: ANSWER: <the answer>."


def tasks():
    d = datasets()
    med, big, pod_rows = d["medium"], d["large"], d["pods"]
    out = []
    out.append({"id": "config_timeout", "workload": "config", "type": "number",
                "turns": ["What is limits.timeout_ms for the checkout service?"], "expect": 1800})

    shipped = Counter(r["customer"] for r in med if r["status"] == "shipped")
    cust = unique_max(shipped)
    cand = [r for r in med if r["customer"] == cust and r["status"] == "shipped"]
    top = max(cand, key=lambda r: r["total"])
    out.append({"id": "medium_top_order", "workload": "medium", "type": "string",
                "turns": [f"Among the recent orders of customer {cust} with status shipped, which order id has the highest total?"],
                "expect": top["id"]})
    out.append({"id": "medium_count", "workload": "medium", "type": "number",
                "turns": ["How many recent orders have region EU-WEST, status paid and a total above 500?"],
                "expect": sum(1 for r in med if r["region"] == "EU-WEST" and r["status"] == "paid" and r["total"] > 500)})

    out.append({"id": "large_count", "workload": "large", "type": "number",
                "turns": ["How many orders have status refunded and region APAC?"],
                "expect": sum(1 for r in big if r["status"] == "refunded" and r["region"] == "APAC")})
    out.append({"id": "large_sum", "workload": "large", "type": "number",
                "turns": ["What is the sum of total over orders with tier enterprise and status paid? Give 2 decimals."],
                "expect": round(sum(r["total"] for r in big if r["tier"] == "enterprise" and r["status"] == "paid"), 2)})
    avg = defaultdict(list)
    for r in big:
        if r["status"] == "paid":
            avg[r["region"]].append(r["total"])
    means = {k: round(sum(v) / len(v), 6) for k, v in avg.items()}
    out.append({"id": "large_top_region", "workload": "large", "type": "string",
                "turns": ["Considering only orders with status paid, which region has the highest average total?"],
                "expect": unique_max(means)})

    out.append({"id": "pods_crashloop", "workload": "pods", "type": "number",
                "turns": ["How many pods in namespace payments are in status CrashLoopBackOff?"],
                "expect": sum(1 for p in pod_rows if p["namespace"] == "payments" and p["status"] == "CrashLoopBackOff")})
    failing = Counter(p["namespace"] for p in pod_rows if p["status"] != "Running")
    out.append({"id": "pods_worst_ns", "workload": "pods", "type": "string",
                "turns": ["Which namespace has the most pods whose status is not Running?"], "expect": unique_max(failing)})
    target = [p for p in pod_rows if p["status"] == "OOMKilled"][7]
    out.append({"id": "pods_detail", "workload": "pods", "type": "string",
                "turns": [f"What is the last_error of pod {target['name']}?"], "expect": target["last_error"]})

    poll_turns = [f"Turn {k}: call poll_orders once and tell me how many orders it returned." for k in range(1, 6)]
    counts = [len(s) for s in d["poll"]]
    out.append({"id": "poll_changes", "workload": "poll", "type": "changes",
                "turns": poll_turns + ["Compare the current orders with what poll_orders returned in turn 1. Which order ids were "
                                       "added, which were removed, and which orders that exist in both changed? Reply on the last line "
                                       "as: ANSWER: added=<ids>; removed=<ids>; changed=<ids> (comma-separated, or none)."],
                "turn_expect": counts, "expect": {"added": ["ORD-00251"], "removed": ["ORD-00020"], "changed": ["ORD-00010", "ORD-00033"]}})
    cur = d["poll"][4]
    out.append({"id": "recover_sum", "workload": "poll", "type": "number", "compact_after": 5,
                "turns": poll_turns + ["What is the sum of total over the orders that currently have status paid? Give 2 decimals."],
                "turn_expect": counts, "expect": round(sum(r["total"] for r in cur if r["status"] == "paid"), 2)})
    return out


SMOKE = ["config_timeout", "medium_count", "large_sum", "pods_detail", "poll_changes", "recover_sum"]


# ------------------------------------------------------------------ scoring

def final_answer(text):
    m = re.findall(r"ANSWER\s*:\s*(.+)", text or "", flags=re.I)
    return m[-1].strip() if m else None


def _ids(s, pat=r"ORD-\d{5}"):
    if s is None or re.fullmatch(r"\s*(none|-|n/a)?\s*", s, flags=re.I):
        return set()
    return set(re.findall(pat, s))


def score(task, text):
    """(exact, semantic): exact uses the ANSWER line only; semantic also accepts the answer stated in the reply."""
    ans = final_answer(text)
    pat = task.get("id_pattern", r"ORD-\d{5}")
    if task["type"] == "idset":
        exp = set(task["expect"])
        exact = ans is not None and _ids(ans, pat) == exp
        return exact, exact
    if task["type"] == "changes":
        def parse(s):
            parts = {k: None for k in ("added", "removed", "changed")}
            for k in parts:
                m = re.search(rf"{k}\s*=\s*([^;\n]*)", s or "", flags=re.I)
                parts[k] = _ids(m.group(1), pat) if m else None
            return parts
        exp = {k: set(v) for k, v in task["expect"].items()}
        got = parse(ans)
        exact = all(got[k] == exp[k] for k in exp)
        return exact, exact or parse(text) == exp
    exp = task["expect"]
    if task["type"] == "money":  # round 22: exact to the cent ("$1,145,939.26", "1145939.26 USD"); no tolerance
        from decimal import Decimal, InvalidOperation

        def cents(s):
            m = re.fullmatch(r"\s*(?:USD|\$)?\s*([-+]?[\d,]*\.?\d+)\s*(?:USD|dollars)?\s*\.?\s*", s or "", flags=re.I)
            try:
                return Decimal(m.group(1).replace(",", "")) if m else None
            except InvalidOperation:
                return None
        # as for numbers: the amount first, then words or a note in brackets ("$203,553.89 (across 820 invoices)",
        # fixed after the round 22 pilot); never a hedge or a range ("about ...", "... or ...", "... to ...")
        lead = re.match(r"\s*((?:USD|\$)?\s*[-+]?[\d,]*\.?\d+)(?:\s*(?:USD|dollars))?(?=\s*(?:\(|[A-Za-z]|$))(?!\s+(?:or|to|and)\b|\s*[-–~])", ans or "")
        exact = ans is not None and (cents(ans) == Decimal(exp) or bool(lead) and cents(lead.group(1)) == Decimal(exp))
        return exact, exact
    if task["type"] == "number":
        unit = re.fullmatch(r"\s*\$?([-+]?[\d,]*\.?\d+)\s*[A-Za-z%]{0,8}\s*\.?\s*", ans or "")  # "1800 ms", "$72,097.77"
        # round 21 (2026-12-28): the number first, then words ("167 distinct user_id values ..."); never a hedge or a
        # range ("167 or 168", "160-170", "about 167"): those keep failing
        lead = None if unit else re.match(r"\s*\$?([-+]?[\d,]*\.?\d+)\s+(?!(?:or|to|and|-|–|~)\b|[-–~])[A-Za-z]", ans or "")
        unit = unit or lead
        exact = ans is not None and scorers.strict_score(unit.group(1) if unit else ans, exp, "number")
        return exact, exact or scorers.strict_score(text or "", exp, "number")
    norm = lambda s: re.sub(r"[\s`*\"'.]+", " ", (s or "")).strip().lower()  # noqa: E731
    exact = ans is not None and norm(ans) == norm(exp)
    return exact, exact or norm(exp) in norm(text)


def score_turn(expected_count, text):
    ans = final_answer(text) or text or ""
    nums = re.findall(r"\d+", ans.replace(",", ""))
    return bool(nums) and int(nums[-1]) == expected_count


if __name__ == "__main__":
    for t in tasks():
        print(t["id"], json.dumps(t["expect"]))
