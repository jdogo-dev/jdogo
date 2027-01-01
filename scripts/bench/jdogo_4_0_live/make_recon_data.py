"""Writes round 22's reconciliation data and questions (ROUND_22_PLAN.md, 2026-12-31): a year of customers, monthly
invoice files and payments, with the problems a reconciliation has to find, and eight questions with their answers
computed here in plain Python. recon_answers.py computes the same answers again with DuckDB; both must agree.

  python3 make_recon_data.py               # dev set (seed 2201): lens_recon/, recon_tasks.json
  python3 make_recon_data.py --set test    # test set (seed 2202): lens_recon_test/, recon_test_tasks.json

Files: customers.csv (customer_id, name, region, tier, signup_date), invoices/2026-MM.csv (invoice_id, customer_id,
issued, due, amount), payments.jsonl (payment_id, invoice_id, paid_at, amount, method). Amounts are exact cents.
Problems planted: customer rows exported twice (those customers have no invoices, so no other answer depends on
how they are counted), invoices whose customer_id is not in customers.csv, payments whose invoice_id is not in any
invoice file, invoices paid in several parts, partly paid, overpaid and unpaid.

Questions are chosen so that the obvious wrong method gives another answer: the outstanding-balance question is
checked to have a different top 5 when invoices are joined to raw payments (an invoice counted once per payment).
"""
import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REGIONS = ["US-EAST", "US-WEST", "EU-WEST", "EU-CENTRAL", "APAC", "LATAM"]
TIERS = ["free", "pro", "enterprise"]
METHODS = ["card", "bank_transfer", "ach", "wire"]
SETS = {
    "dev": {"seed": 2201, "dir": "lens_recon", "tasks": "recon_tasks.json",
            "region": "EU-WEST", "month": "2026-06", "tier": "enterprise"},
    "test": {"seed": 2202, "dir": "lens_recon_test", "tasks": "recon_test_tasks.json",
             "region": "APAC", "month": "2026-09", "tier": "pro"},
    # second test set (2026-12-31), made after the first was used: new seed, region, month and tier
    "test2": {"seed": 2303, "dir": "lens_recon_test2", "tasks": "recon_test2_tasks.json",
              "region": "US-WEST", "month": "2026-04", "tier": "free"},
    # third test set (2027-01-01): test2 was read to tune ad89eb7, so it is no longer unseen
    "test3": {"seed": 2404, "dir": "lens_recon_test3", "tasks": "recon_test3_tasks.json",
              "region": "EU-CENTRAL", "month": "2026-11", "tier": "enterprise"},
    # fourth test set (2027-01-01): test3 was read to tune ce9dbf7
    "test4": {"seed": 2505, "dir": "lens_recon_test4", "tasks": "recon_test4_tasks.json",
              "region": "LATAM", "month": "2026-07", "tier": "pro"},
}
N_CUSTOMERS, N_DUP, N_INVOICES, N_LOST_CUSTOMER, N_ORPHAN_PAY = 2000, 4, 20000, 23, 17


def cents(c):
    return f"{c // 100}.{c % 100:02d}"


def gen(seed):
    rng = random.Random(seed)
    customers = []
    for i in range(1, N_CUSTOMERS + 1):
        customers.append({"customer_id": f"CUS-{i:05d}", "name": f"Customer {i}", "region": rng.choice(REGIONS),
                          "tier": rng.choices(TIERS, [5, 3, 2])[0],
                          "signup_date": (date(2023, 1, 1) + timedelta(days=rng.randrange(1300))).isoformat()})
    dup = rng.sample(range(N_CUSTOMERS), N_DUP)  # exported twice; these customers get no invoices
    billable = [c["customer_id"] for i, c in enumerate(customers) if i not in dup]
    # a few customers carry many large invoices, so the balance question has clear leaders
    weights = [rng.paretovariate(1.6) for _ in billable]
    lost = [f"CUS-{9000 + i:05d}" for i in range(N_LOST_CUSTOMER)]  # not in customers.csv
    lost_at = set(rng.sample(range(N_INVOICES), N_LOST_CUSTOMER))
    invoices, payments = [], []
    p = 0
    for i in range(N_INVOICES):
        issued = date(2026, 1, 1) + timedelta(days=rng.randrange(365))
        cid = lost.pop() if i in lost_at else rng.choices(billable, weights)[0]
        amount = rng.randrange(2000, 900000)  # cents
        inv = {"invoice_id": f"INV-{i + 1:06d}", "customer_id": cid, "issued": issued.isoformat(),
               "due": (issued + timedelta(days=30)).isoformat(), "amount": amount}
        invoices.append(inv)
        kind = rng.choices(["full", "split", "partial", "over", "unpaid"], [60, 18, 6, 4, 12])[0]
        if kind == "unpaid":
            continue
        if kind == "full":
            parts = [amount]
        elif kind == "split":
            n = rng.choice([2, 2, 3])
            cuts = sorted(rng.sample(range(1, amount), n - 1))
            parts = [b - a for a, b in zip([0] + cuts, cuts + [amount])]
        elif kind == "partial":
            parts = [rng.randrange(amount // 5, amount - 1)]
        else:
            parts = [amount + rng.randrange(100, 50000)]
        t = datetime.combine(issued, datetime.min.time(), timezone.utc)
        for part in parts:
            t = t + timedelta(days=rng.randrange(1, 40), seconds=rng.randrange(86400))
            p += 1
            payments.append({"payment_id": f"PAY-{p:06d}", "invoice_id": inv["invoice_id"],
                             "paid_at": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "amount": part, "method": rng.choice(METHODS)})
    for _ in range(N_ORPHAN_PAY):  # no such invoice
        p += 1
        t = datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=rng.randrange(365 * 86400))
        payments.append({"payment_id": f"PAY-{p:06d}", "invoice_id": f"INV-{900000 + p:06d}",
                         "paid_at": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "amount": rng.randrange(1000, 300000),
                         "method": rng.choice(METHODS)})
    rng.shuffle(payments)
    rows = customers + [dict(customers[i]) for i in dup]
    rng.shuffle(rows)
    return rows, invoices, payments, sorted(customers[i]["customer_id"] for i in dup)


def write(out, customers, invoices, payments):
    out.mkdir(parents=True, exist_ok=True)
    for f in out.rglob("*"):
        if f.is_file():
            f.unlink()
    with (out / "customers.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, ["customer_id", "name", "region", "tier", "signup_date"])
        w.writeheader()
        w.writerows(customers)
    (out / "invoices").mkdir(exist_ok=True)
    by_month = defaultdict(list)
    for inv in sorted(invoices, key=lambda x: (x["issued"], x["invoice_id"])):
        by_month[inv["issued"][:7]].append(inv)
    for m, rows in by_month.items():
        with (out / "invoices" / f"{m}.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, ["invoice_id", "customer_id", "issued", "due", "amount"])
            w.writeheader()
            w.writerows({**r, "amount": cents(r["amount"])} for r in rows)
    with (out / "payments.jsonl").open("w") as f:
        for r in payments:
            # amounts as JSON numbers with two decimals, the way exports write them
            f.write(json.dumps({**r, "amount": "@@"}).replace('"@@"', cents(r["amount"])) + "\n")


def answers(customers, invoices, payments, s):
    cust = {}
    for c in customers:
        cust.setdefault(c["customer_id"], c)
    inv_ids = {i["invoice_id"] for i in invoices}
    paid = defaultdict(int)
    npay = Counter()
    for p in payments:
        paid[p["invoice_id"]] += p["amount"]
        npay[p["invoice_id"]] += 1
    known = [i for i in invoices if i["customer_id"] in cust]
    a = {}
    a["region_invoiced"] = cents(sum(i["amount"] for i in known if cust[i["customer_id"]]["region"] == s["region"]))
    bal = defaultdict(int)
    naive = defaultdict(int)
    for i in known:
        bal[i["customer_id"]] += i["amount"] - paid[i["invoice_id"]]
        # joined to raw payments: the invoice amount once per payment (left join: once when unpaid)
        naive[i["customer_id"]] += i["amount"] * max(1, npay[i["invoice_id"]]) - paid[i["invoice_id"]]
    top = sorted(bal, key=lambda k: -bal[k])
    assert bal[top[4]] > bal[top[5]], "top 5 balance tie"
    naive_top = sorted(naive, key=lambda k: -naive[k])[:5]
    assert set(naive_top) != set(top[:5]), "the fan-out mistake gives the same top 5"
    a["top_outstanding"] = top[:5]
    a["invoices_no_customer"] = sum(1 for i in invoices if i["customer_id"] not in cust)
    a["orphan_payments_total"] = cents(sum(p["amount"] for p in payments if p["invoice_id"] not in inv_ids))
    a["duplicate_customers"] = sorted(k for k, n in Counter(c["customer_id"] for c in customers).items() if n > 1)
    a["overpaid_total"] = cents(sum(paid[i["invoice_id"]] - i["amount"] for i in invoices if paid[i["invoice_id"]] > i["amount"]))
    inv = {i["invoice_id"]: i for i in invoices}
    a["tier_paid_month"] = cents(sum(p["amount"] for p in payments if p["paid_at"][:7] == s["month"] and p["invoice_id"] in inv
                                     and inv[p["invoice_id"]]["customer_id"] in cust
                                     and cust[inv[p["invoice_id"]]["customer_id"]]["tier"] == s["tier"]))
    unpaid = Counter(cust[i["customer_id"]]["region"] for i in known
                     if not npay[i["invoice_id"]] and cust[i["customer_id"]]["tier"] == s["tier"])
    (r1, n1), (_, n2) = unpaid.most_common(2)
    assert n1 > n2, "unpaid region tie"
    a["unpaid_region"] = r1
    return a


def tasks(a, s, workload):
    q = [
        ("recon_region_invoiced", "money",
         f"What is the total amount invoiced in 2026 to customers in region {s['region']}? Count each invoice once."),
        ("recon_top_outstanding", "idset",
         "Which 5 customers have the largest outstanding balance, where a customer's balance is the sum of their invoice "
         "amounts minus the sum of the payments made against those invoices? Give the 5 customer IDs."),
        ("recon_invoices_no_customer", "number",
         "How many invoices name a customer_id that does not appear in the customer list?"),
        ("recon_orphan_payments_total", "money",
         "Some payments reference an invoice_id that does not exist in any invoice file. What is the total amount of those payments?"),
        ("recon_duplicate_customers", "idset",
         "Which customer IDs appear more than once in the customer list?"),
        ("recon_overpaid_total", "money",
         "Some invoices received more in payments than the invoice amount. Summed over those invoices, by how much were "
         "they overpaid in total (payments minus invoice amount)?"),
        ("recon_tier_paid_month", "money",
         f"What is the total of payments received in {s['month']} (by payment date, UTC) against invoices of {s['tier']}-tier customers?"),
        ("recon_unpaid_region", "string",
         f"Among invoices of {s['tier']}-tier customers that have received no payment at all, which region has the most?"),
    ]
    keys = ["region_invoiced", "top_outstanding", "invoices_no_customer", "orphan_payments_total",
            "duplicate_customers", "overpaid_total", "tier_paid_month", "unpaid_region"]
    out = []
    for (tid, typ, text), k in zip(q, keys):
        t = {"id": tid, "scenario": "recon", "workload": workload, "type": typ, "turns": [text], "expect": a[k]}
        if typ == "idset":
            t["id_pattern"] = r"CUS-\d{5}"
        out.append(t)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=sorted(SETS), default="dev")
    s = SETS[ap.parse_args().set]
    # the first seed from the set's own that passes the checks in answers() (no ties, the fan-out mistake shows)
    for seed in range(s["seed"], s["seed"] + 1000, 1000 // 50):
        customers, invoices, payments, dup = gen(seed)
        try:
            a = answers(customers, invoices, payments, s)
            break
        except AssertionError as e:
            print(f"seed {seed}: {e}, next")
    write(HERE / s["dir"], customers, invoices, payments)
    a["seed"] = seed
    assert a["duplicate_customers"] == dup
    (HERE / s["tasks"]).write_text(json.dumps(tasks(a, s, s["dir"]), indent=1) + "\n")
    print(json.dumps(a, indent=1))
    print(f"seed {seed}: {len(customers)} customer rows, {len(invoices)} invoices, {len(payments)} payments -> {s['dir']}/")


if __name__ == "__main__":
    main()
