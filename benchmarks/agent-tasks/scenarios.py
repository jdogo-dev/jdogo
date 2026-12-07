#!/usr/bin/env python3
"""Use-case scenarios: data and tasks for the shapes where a format should matter most.

    python3 scenarios.py            # writes ./data/scn (git-ignored), the same bytes every time

The first agent tasks (agent.py) each ask for one value in one result of 150-200 rows. These add:

- large:   one large result, flat (shipments) and nested (tickets), in sizes set by the client's limit (LIMIT_CHARS):
           every file fits in one result in at least one format;
- nested:  rows with an object, a list of values, a list of objects and optional fields (tickets);
- session: several results in one task (one file per day);
- whole:   questions over every row (counts and a sum).

The data is made here from a fixed seed, so every answer is computed, not typed. `tasks()` gives the tasks in the
form agent.build_tasks() uses, with a `category`; agent.build_tasks() adds them when data/scn exists.
"""
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCN = HERE / "data" / "scn"
SEED = 20261207

CARRIERS = ["Nordpost", "Alpine Freight", "BlueLine", "Hansa Cargo", "Meridian", "QuickShip"]
CITIES = ["Berlin", "Hamburg", "Munich", "Vienna", "Zurich", "Prague", "Warsaw", "Milan", "Lyon", "Rotterdam", "Antwerp", "Graz"]
STATUSES = ["delivered", "delivered", "delivered", "delivered", "in_transit", "in_transit", "delayed", "returned"]
PLANS = ["free", "team", "business", "enterprise"]
PRIORITIES = ["low", "normal", "normal", "normal", "high", "urgent"]
T_STATUS = ["open", "open", "pending", "solved", "solved", "solved", "closed"]
TAGS = ["billing", "login", "api", "export", "invoice", "sso", "mobile", "webhook", "limits", "refund", "import", "search"]
STAFF = [f"agent_{i:02d}" for i in range(1, 15)]
PHRASES = ["asked for an update", "sent the log file", "confirmed the fix works", "could not reproduce it", "escalated to engineering",
           "requested a call back", "shared a screenshot", "reset the password", "applied a credit", "waiting on the customer",
           "linked a known issue", "changed the plan", "closed as duplicate", "reopened after a reply", "added the missing invoice"]
PRODUCTS = [f"P-{i:02d}" for i in range(1, 13)]


def stamp(rnd, day, minute):
    return f"2026-11-{day:02d}T{8 + minute // 60:02d}:{minute % 60:02d}:{rnd.randrange(60):02d}Z"


def shipments(n, rnd):
    out = []
    for i in range(n):
        day, minute = 1 + i * 28 // n, (i * 7) % 600
        r = {"id": f"SHP-{20000 + i}", "created_at": stamp(rnd, day, minute), "origin": rnd.choice(CITIES), "destination": rnd.choice(CITIES),
             "carrier": rnd.choice(CARRIERS), "weight_kg": round(rnd.uniform(0.2, 48), 1), "parcels": rnd.randrange(1, 6),
             "status": rnd.choice(STATUSES), "cost": round(rnd.uniform(4, 190), 2), "currency": "EUR"}
        out.append(r)
    return out


def tickets(n, rnd):
    out = []
    for i in range(n):
        day = 1 + i * 28 // n
        cust = rnd.randrange(1, 90)
        t = {"id": f"TCK-{4000 + i}", "opened_at": stamp(rnd, day, (i * 11) % 600), "status": rnd.choice(T_STATUS),
             "priority": rnd.choice(PRIORITIES),
             "customer": {"id": f"C{cust:04d}", "name": f"Customer {cust}", "plan": PLANS[cust % len(PLANS)]}}
        if rnd.random() < 0.7:
            t["assignee"] = rnd.choice(STAFF)
        t["tags"] = rnd.sample(TAGS, rnd.randrange(0, 4))
        comments = []
        for j in range(rnd.randrange(1, 6)):
            c = {"at": stamp(rnd, min(28, day + j), (i * 11 + j * 37) % 600), "by": rnd.choice(STAFF + [f"C{cust:04d}"] * 6),
                 "text": rnd.choice(PHRASES)}
            if rnd.random() < 0.25:
                c["internal"] = True
            comments.append(c)
        t["comments"] = comments
        if rnd.random() < 0.15:
            t["sla_breached_at"] = stamp(rnd, min(28, day + 2), (i * 13) % 600)
        out.append(t)
    return out


def day_orders(day, n, rnd):
    out = []
    for i in range(n):
        o = {"order": f"ORD-{day:02d}{i:03d}", "at": stamp(rnd, day, i * 9), "customer": f"C{rnd.randrange(1, 40):03d}",
             "product": rnd.choice(PRODUCTS), "qty": rnd.randrange(1, 9), "total": round(rnd.uniform(5, 400), 2),
             "status": rnd.choice(["paid", "paid", "paid", "paid", "refunded", "pending"])}
        if o["status"] == "refunded":
            o["refund_reason"] = rnd.choice(["damaged", "late", "wrong item", "changed mind"])
        out.append(o)
    return out


# Claude Code shows the model no data of a tool result above about this many characters, only an error; the model
# then has to ask for parts. Measured on 478 results in the saved transcripts of these runs: the largest result shown
# had 49,331 characters, the smallest refused 50,535, the same in every format. The count is of the text as the client
# holds it, {"content": "..."} with its escapes, so each line break and each quote of the original counts twice.
#
# What a format saves matters most where it brings a result under this line, so the large files are sized by it.
# Rows that fit, measured with the proxy and TOON as the runs use them (characters per row in brackets):
#
#              JSON        minified    TOON        JDogo
#   shipments  161 (310)   215 (232)   558 (89)    626 (79)
#   tickets     62 (802)    94 (528)    98 (515)   145 (341)
#
#   file             fits
#   shipments_190    all but JSON
#   shipments_400    TOON and JDogo
#   shipments_590    JDogo only; a narrow tier: only files of 559 to 626 rows fall in it (12%)
#   tickets_80       all but JSON
#   tickets_120      JDogo only; files of 99 to 145 rows fall in it (48%)
#
# Files that no format fits (shipments_1500, tickets_300) are data only, not tasks: there the model has to guess a
# part by line numbers, and which end it tries first decided the run, not the format (runs-cli-v5).
LIMIT_CHARS = 50_000
LARGE = ("shipments_190", "shipments_400", "shipments_590", "tickets_80", "tickets_120")
FILES = {"shipments_200": ("shipments", 200), "shipments_190": ("shipments", 190), "shipments_400": ("shipments", 400),
         "shipments_590": ("shipments", 590), "shipments_1500": ("shipments", 1500),
         "tickets_60": ("tickets", 60), "tickets_80": ("tickets", 80), "tickets_120": ("tickets", 120),
         "tickets_300": ("tickets", 300)}
DAYS = 8
DAY_ROWS = 60


def data():
    """Every scenario file, name -> rows. The same values each time."""
    out = {}
    for name, (kind, n) in FILES.items():
        rnd = random.Random(f"{SEED}:{name}")
        out[name] = shipments(n, rnd) if kind == "shipments" else tickets(n, rnd)
    for d in range(1, DAYS + 1):
        out[f"day_{d:02d}"] = day_orders(d, DAY_ROWS, random.Random(f"{SEED}:day{d}"))
    return out


def build():
    SCN.mkdir(parents=True, exist_ok=True)
    for name, rows in data().items():
        (SCN / f"{name}.json").write_text(json.dumps(rows, indent=2) + "\n")
    print(f"scenario data ready: {len(data())} files in {SCN}")


def only(xs):
    assert len(xs) == 1, xs
    return xs[0]


def tasks():
    d = data()
    p = lambda name: f"{SCN}/{name}.json"  # noqa: E731
    read = lambda name: [("read_text_file", {"path": p(name)})]  # noqa: E731
    t = []

    def add(cat, tid, prompt, expect, files):
        t.append({"id": tid, "server": "filesystem", "category": cat, "prompt": prompt, "expect": [str(x) for x in expect],
                  "script": [s for f in files for s in read(f)]})

    # large: one value near the end of a large result
    for name in [n for n in LARGE if n.startswith("shipments")]:
        rows = d[name]
        r = rows[int(len(rows) * 0.83)]
        add("large", f"lg_{name}", f"In the file {p(name)}, which carrier handled shipment {r['id']}, and what did it cost?",
            [r["carrier"], r["cost"]], [name])
    for name in [n for n in LARGE if n.startswith("tickets")]:
        rows = d[name]
        r = next(x for x in rows[int(len(rows) * 0.8):] if x.get("assignee") and len(x["comments"]) >= 3)
        add("large", f"lg_{name}", f"In the file {p(name)}, who is the assignee of ticket {r['id']}, and who wrote its last comment?",
            [r["assignee"], r["comments"][-1]["by"]], [name])

    # nested: an object, a list of objects, optional fields
    tk = d["tickets_60"]
    a = next(x for x in tk[20:] if len(x["comments"]) >= 4)
    add("nested", "ne_first_comment", f"In the file {p('tickets_60')}, what is the text of the first comment on ticket {a['id']}?",
        [a["comments"][0]["text"]], ["tickets_60"])
    b = next(x for x in tk[35:] if sum(1 for c in x["comments"] if c.get("internal")) >= 1 and len(x["comments"]) >= 3)
    add("nested", "ne_internal_count", f"In the file {p('tickets_60')}, how many comments on ticket {b['id']} are marked internal?",
        [sum(1 for c in b["comments"] if c.get("internal"))], ["tickets_60"])
    c = next(x for x in tk[45:] if x.get("sla_breached_at"))
    add("nested", "ne_plan_of_breach", f"In the file {p('tickets_60')}, ticket {c['id']} breached its SLA. What plan is its customer on, and when was the SLA breached?",
        [c["customer"]["plan"], c["sla_breached_at"]], ["tickets_60"])

    # session: several results in one task
    days = [f"day_{i:02d}" for i in range(1, DAYS + 1)]
    listing = f"{SCN}/day_01.json to {SCN}/day_{DAYS:02d}.json"
    target = d["day_07"][41]
    add("session", "se_find_order", f"The files {listing} hold one day of orders each; read them with the tool, one file at a time, starting with "
        f"day_01. Do not guess the file from the order number. Which product was ordered in {target['order']}, and what was its total?",
        [target["product"], target["total"]], days[:7])
    cust = "C017"
    per_day = {n: sum(1 for o in d[n] if o["customer"] == cust) for n in days[:6]}
    add("session", "se_customer_days", f"The files {SCN}/day_01.json to {SCN}/day_06.json hold one day of orders each. In how many of these 6 files "
        f"does customer {cust} have at least one order?", [sum(1 for v in per_day.values() if v)], days[:6])

    # whole: every row counts
    sh = d["shipments_200"]
    add("whole", "wh_row_count", f"How many shipments are in the file {p('shipments_200')}?", [len(sh)], ["shipments_200"])
    add("whole", "wh_returned", f"In the file {p('shipments_200')}, how many shipments have the status 'returned'?",
        [sum(1 for x in sh if x["status"] == "returned")], ["shipments_200"])
    delayed = {k: sum(1 for x in sh if x["carrier"] == k and x["status"] == "delayed") for k in CARRIERS}
    car = next(k for k in CARRIERS if 3 <= delayed[k] <= 8)
    add("whole", "wh_delayed_parcels", f"In the file {p('shipments_200')}, what is the total number of parcels in the delayed shipments of carrier {car}?",
        [sum(x["parcels"] for x in sh if x["carrier"] == car and x["status"] == "delayed")], ["shipments_200"])
    add("whole", "wh_urgent", f"In the file {p('tickets_60')}, how many tickets have the priority 'urgent'?",
        [sum(1 for x in tk if x["priority"] == "urgent")], ["tickets_60"])
    return t


if __name__ == "__main__":
    build()
    for x in tasks():
        print(f"{x['category']:8s} {x['id']:20s} -> {', '.join(x['expect'])}")
