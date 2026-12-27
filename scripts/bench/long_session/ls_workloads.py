"""Long-session workloads: deterministic data that changes one step per turn.

state(workload, seed, step, schedule) -> {table: rows}. Pure Python, seeded, no proxy involved: this is the
reference every answer and every proxy result is checked against.

A schedule is a list of per-step plans, index 0 = step 1 (the initial state). Each plan is a dict:
  rate     fraction of rows updated at this step (0 at step 1)
  ins/dels rows inserted / deleted at this step
  events   names from EVENTS (reorder, dup_id, undup_id, add_col, drop_col)
"""
import random
import sqlite3
import zlib
from functools import lru_cache

STEPS = 24

# the pre-registered session schedule: turns 1-8 static, 9-16 1% with one insert and one delete, 17-24 25%
SESSION = ([{"rate": 0.0}] * 8 + [{"rate": 0.01, "ins": 1, "dels": 1}] * 8 + [{"rate": 0.25, "ins": 3, "dels": 3}] * 8)
SESSION = [dict(p) for p in SESSION]
SESSION[9]["events"] = ["reorder"]      # turn 10
SESSION[17]["events"] = ["dup_id"]      # turn 18
SESSION[18]["events"] = ["undup_id"]    # turn 19
SESSION[20]["events"] = ["add_col"]     # turn 21


def constant(rate, events_at=None):
    """A sweep schedule: the same change rate at every step after the first (L1 only)."""
    s = [{"rate": 0.0}] + [{"rate": rate, "ins": 1 if rate else 0, "dels": 1 if rate else 0} for _ in range(STEPS - 1)]
    for k, ev in (events_at or {}).items():
        s[k - 1] = {**s[k - 1], "events": ev}
    return s


# ---------------------------------------------------------------- generators

NAMESPACES = ["payments", "checkout", "catalog", "search", "auth", "billing", "shipping", "notify", "ledger", "reports"]
STATUSES = ["Running"] * 14 + ["Pending", "CrashLoopBackOff", "Error", "OOMKilled"]
REGIONS = ["EU-WEST", "EU-CENTRAL", "US-EAST", "US-WEST", "APAC", "LATAM"]
ORDER_ST = ["pending", "paid", "shipped", "delivered", "refunded", "cancelled"]
SERVICES = [f"{a}-{b}" for a in ("api", "web", "worker", "edge", "core") for b in ("orders", "users", "pay", "search", "cart", "media")]
EXC = ["TimeoutException", "NullPointerException", "SQLTransientConnectionException", "IllegalStateException",
       "KafkaException", "HttpClientErrorException", "OptimisticLockException"]
STAGES = ["build", "unit", "integration", "e2e", "package", "deploy"]
JOB_ST = ["success"] * 6 + ["failed", "running", "queued", "cancelled"]


def _pod(rng, i):
    ns = rng.choice(NAMESPACES)
    dep = f"{ns}-{rng.choice(['api', 'worker', 'cron', 'gateway', 'db-proxy'])}"
    st = rng.choice(STATUSES)
    return {"name": f"{dep}-{i:05d}", "namespace": ns, "deployment": dep, "node": f"node-{rng.randint(1, 40):02d}",
            "status": st, "restarts": rng.randint(0, 2) if st == "Running" else rng.randint(1, 9),
            "cpu_m": rng.randint(20, 1800), "mem_mi": rng.randint(64, 3800), "image_tag": f"v1.{rng.randint(10, 14)}.{rng.randint(0, 9)}"}


def _order(rng, i):
    return {"order_id": f"O-{100000 + i}", "customer": f"C-{rng.randint(1, 400):04d}", "region": rng.choice(REGIONS),
            "status": rng.choice(ORDER_ST), "items": rng.randint(1, 9), "total": round(rng.uniform(5, 1500), 2),
            "tier": rng.choice(["free", "pro", "pro", "enterprise"])}


def _sku(rng, i):
    return {"sku": f"SKU-{i:05d}", "name": f"item {i}", "warehouse": rng.choice(["AMS", "FRA", "IAD", "SIN"]),
            "stock": rng.randint(0, 400), "reorder_level": rng.choice([10, 20, 50])}


def _stat(rng, i):
    svc = SERVICES[i % len(SERVICES)]
    ep = f"/v{1 + i // (len(SERVICES) * 15)}/r{i // len(SERVICES) % 15}"
    req = rng.randint(100, 20000)
    err = int(req * rng.choice([0, 0, 0.001, 0.005, 0.02, 0.08]))
    return {"endpoint_id": f"{svc}:{ep}", "service": svc, "endpoint": ep, "requests": req, "errors": err,
            "p95_ms": rng.randint(20, 2400), "top_exception": rng.choice(EXC) if err else None}


def _job(rng, i):
    st = rng.choice(JOB_ST)
    return {"job_id": f"J-{50000 + i}", "pipeline": f"pl-{rng.randint(1, 60):03d}", "stage": rng.choice(STAGES),
            "status": st, "duration_s": rng.randint(20, 3600), "retries": rng.randint(0, 3) if st == "failed" else rng.randint(0, 1),
            "failed_tests": rng.randint(1, 40) if st == "failed" else 0, "commit": f"{rng.getrandbits(28):07x}"}


WORKLOADS = {
    # name: {table: (row factory, initial rows, key column)}
    "k8s": {"pods": (_pod, 600, "name")},
    "orders": {"orders": (_order, 700, "order_id"), "inventory": (_sku, 400, "sku")},
    "stats": {"stats": (_stat, 700, "endpoint_id")},
    "ci": {"jobs": (_job, 700, "job_id")},
}
# LS_SCALE multiplies every table's row count (1 = the sizes above); the data server and the reference read the same env.
SCALE = float(__import__("os").environ.get("LS_SCALE", "1"))
if SCALE != 1:
    WORKLOADS = {w: {t: (f, max(25, round(n * SCALE)), k) for t, (f, n, k) in spec.items()} for w, spec in WORKLOADS.items()}
WORKLOADS["sql"] = WORKLOADS["orders"]  # the SQL control serves the orders data through read_query


def _mutate(rng, table, row):
    """One update to an existing row, typical for its table."""
    r = dict(row)
    if table == "pods":
        r["status"] = rng.choice(STATUSES)
        if r["status"] != "Running":
            r["restarts"] += rng.randint(1, 3)
        r["cpu_m"] = max(5, r["cpu_m"] + rng.randint(-300, 300))
    elif table == "orders":
        nxt = {"pending": "paid", "paid": "shipped", "shipped": "delivered", "delivered": "refunded"}
        r["status"] = nxt.get(r["status"], r["status"]) if rng.random() < 0.8 else "cancelled"
    elif table == "inventory":
        r["stock"] = max(0, r["stock"] + rng.randint(-60, 40))
    elif table == "stats":
        r["requests"] += rng.randint(50, 3000)
        r["errors"] += rng.choice([0, 0, 1, 5, 40])
        r["p95_ms"] = max(10, r["p95_ms"] + rng.randint(-200, 400))
        if r["errors"] and not r.get("top_exception"):
            r["top_exception"] = rng.choice(EXC)
    elif table == "jobs":
        r["status"] = rng.choice(JOB_ST)
        r["duration_s"] += rng.randint(5, 300)
        r["failed_tests"] = rng.randint(1, 40) if r["status"] == "failed" else 0
    return r


def get_schedule(name):
    """'session', or 'const:<rate>' with optional ':<event>@<step>' parts, e.g. 'const:0.01:drop_col@5'."""
    if name in _SCHEDULES:
        return _SCHEDULES[name]
    parts = name.split(":")
    assert parts[0] == "const", name
    ev = {}
    for p in parts[2:]:
        e, k = p.split("@")
        ev.setdefault(int(k), []).append(e)
    return register(name, constant(float(parts[1]), ev)) and _SCHEDULES[name]


@lru_cache(maxsize=None)
def _states(workload, seed, schedule_key):
    schedule = get_schedule(schedule_key)
    spec = WORKLOADS[workload]
    rng = random.Random(f"{workload}:{seed}")
    cur = {t: [f(rng, i) for i in range(n)] for t, (f, n, _) in spec.items()}
    nxt_id = {t: n for t, (_, n, _) in spec.items()}
    dup = {}
    out = [{t: [dict(r) for r in rows] for t, rows in cur.items()}]
    for k in range(2, len(schedule) + 1):
        plan = schedule[k - 1]
        rng_k = random.Random(f"{workload}:{seed}:{k}")
        for t, (f, _, key) in spec.items():
            rows = cur[t]
            n_upd = round(len(rows) * plan.get("rate", 0))
            for i in rng_k.sample(range(len(rows)), min(n_upd, len(rows))):
                rows[i] = _mutate(rng_k, t, rows[i])
            for _ in range(plan.get("dels", 0)):
                if rows:
                    rows.pop(rng_k.randrange(len(rows)))
            for _ in range(plan.get("ins", 0)):
                rows.append(f(rng_k, nxt_id[t]))
                nxt_id[t] += 1
            for ev in plan.get("events", []):
                if ev == "reorder":
                    rng_k.shuffle(rows)
                elif ev == "dup_id":   # one row takes another row's key: no unique key for this step
                    i, j = rng_k.sample(range(len(rows)), 2)
                    dup[t] = (j, rows[j][key])
                    rows[j] = {**rows[j], key: rows[i][key]}
                elif ev == "undup_id" and t in dup:
                    j, old = dup.pop(t)
                    rows[j] = {**rows[j], key: old}
                elif ev == "add_col":
                    for i, r in enumerate(rows):
                        r["owner_team"] = f"team-{zlib.crc32(str(r[key]).encode()) % 7 + 1}"
                elif ev == "unset_some":  # an optional field left out of 3 rows (JSON without the key)
                    col = [c for c in rows[0] if c != key][-1]
                    for i in rng_k.sample(range(len(rows)), 3):
                        rows[i] = {c: v for c, v in rows[i].items() if c != col}
                elif ev == "null_some":  # the same field set to null in 3 rows
                    col = [c for c in rows[0] if c != key][-1]
                    for i in rng_k.sample(range(len(rows)), 3):
                        rows[i] = {**rows[i], col: None}
                elif ev == "drop_col":  # removes the last non-key column of the table
                    col = [c for c in rows[0] if c != key][-1]
                    for r in rows:
                        r.pop(col, None)
        out.append({t: [dict(r) for r in rows] for t, rows in cur.items()})
    return tuple(out)


_SCHEDULES = {}


def register(name, schedule):
    _SCHEDULES[name] = schedule
    return name


register("session", SESSION)

# L2e (PREREGISTRATION_L2E.md): data changes from turn 2, so a question about an earlier minute has a different answer
# from the current one. More change after the deployment (turn 5, 10:04) and the rollback (turn 12, 10:11).
L2E = [{"rate": 0.0}] + [{"rate": 0.03, "ins": 1, "dels": 1}] * 3 + [{"rate": 0.08, "ins": 2, "dels": 1}] * 4 \
    + [{"rate": 0.03, "ins": 1, "dels": 1}] * 3 + [{"rate": 0.08, "ins": 1, "dels": 2}] * 5 + [{"rate": 0.12, "ins": 2, "dels": 2}] * 8
L2E = [dict(p) for p in L2E]
L2E[9]["events"] = ["reorder"]    # turn 10
L2E[20]["events"] = ["add_col"]   # turn 21: owner_team appears (a schema change)
assert len(L2E) == STEPS
register("l2e", L2E)


def state(workload, seed, step, schedule="session"):
    """The data at a step (1-based), as {table: rows}. Steps past the schedule's end keep the last state."""
    st = _states(workload, seed, schedule)
    return st[min(max(step, 1), len(st)) - 1]


def key_of(workload, table):
    return WORKLOADS[workload][table][2]


# ---------------------------------------------------------------- MCP tools per workload

def _t(name, desc, props=None, req=None):
    return {"name": name, "description": desc,
            "inputSchema": {"type": "object", "properties": props or {}, **({"required": req} if req else {})}}


TOOLS = {
    "k8s": [_t("list_pods", "Returns every pod in the cluster with its current status, restarts and resource use."),
            _t("get_pod", "Returns one pod by name.", {"name": {"type": "string"}}, ["name"])],
    "orders": [_t("list_orders", "Returns every order with its current status and total."),
               _t("list_inventory", "Returns every SKU with its current stock."),
               _t("get_order", "Returns one order by id.", {"order_id": {"type": "string"}}, ["order_id"])],
    "stats": [_t("list_service_stats", "Returns request, error and latency counters for every service endpoint."),
              _t("list_errors", "Returns the endpoints of one service that have errors.", {"service": {"type": "string"}}, ["service"])],
    "ci": [_t("list_jobs", "Returns every CI job with its stage, status and duration."),
           _t("get_job", "Returns one CI job by id.", {"job_id": {"type": "string"}}, ["job_id"])],
    "sql": [_t("read_query", "Runs a read-only SQL query on the shop database (tables: orders, inventory) and returns the rows.",
               {"query": {"type": "string"}}, ["query"]),
            _t("list_tables", "Lists the tables and their columns.")],
}


def serve(workload, seed, step, tool, args, schedule="session"):
    """What the data server returns for a tool call: (rows or object, is_error)."""
    s = state(workload, seed, step, schedule)
    if workload == "sql":
        if tool == "list_tables":
            return [{"table": t, "columns": ", ".join(rows[0].keys())} for t, rows in s.items()], False
        db = sqlite3.connect(":memory:")
        for t, rows in s.items():
            cols = list(dict.fromkeys(c for r in rows for c in r))
            db.execute(f"create table {t} ({', '.join(cols)})")
            db.executemany(f"insert into {t} values ({', '.join('?' * len(cols))})", [[r.get(c) for c in cols] for r in rows])
        try:
            q = str(args.get("query", ""))
            if not q.lstrip().lower().startswith(("select", "with")):
                return {"error": "only SELECT queries are allowed"}, True
            cur = db.execute(q)
            names = [d[0] for d in cur.description]
            return [dict(zip(names, r)) for r in cur.fetchall()], False
        except sqlite3.Error as e:
            return {"error": str(e)}, True
    whole = {"list_pods": "pods", "list_orders": "orders", "list_inventory": "inventory", "list_service_stats": "stats", "list_jobs": "jobs"}
    if tool in whole:
        return s[whole[tool]], False
    if tool == "get_pod":
        return next((r for r in s["pods"] if r["name"] == args.get("name")), {"error": "no such pod"}), False
    if tool == "get_order":
        return next((r for r in s["orders"] if r["order_id"] == args.get("order_id")), {"error": "no such order"}), False
    if tool == "get_job":
        return next((r for r in s["jobs"] if r["job_id"] == args.get("job_id")), {"error": "no such job"}), False
    if tool == "list_errors":
        return [r for r in s["stats"] if r["service"] == args.get("service") and r["errors"] > 0], False
    return {"error": f"unknown tool {tool}"}, True
