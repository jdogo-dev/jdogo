"""Computes round 22's answers again with DuckDB from the written files and compares them with the answers
make_recon_data.py stored (ROUND_22_PLAN.md: the expected answers come from DuckDB, not from the lens). Exits 1 on
any difference. Needs duckdb (the CI oracle's pin, duckdb==2.0.1) in the Python that runs it.

  <python with duckdb> recon_answers.py            # dev set
  <python with duckdb> recon_answers.py --set test
"""
import argparse
import json
import sys
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
SETS = {"dev": ("lens_recon", "recon_tasks.json", "EU-WEST", "2026-06", "enterprise"),
        "test": ("lens_recon_test", "recon_test_tasks.json", "APAC", "2026-09", "pro"),
        "test2": ("lens_recon_test2", "recon_test2_tasks.json", "US-WEST", "2026-04", "free"),
        "test3": ("lens_recon_test3", "recon_test3_tasks.json", "EU-CENTRAL", "2026-11", "enterprise"),
        "test4": ("lens_recon_test4", "recon_test4_tasks.json", "LATAM", "2026-07", "pro")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=sorted(SETS), default="dev")
    d, tasks_file, region, month, tier = SETS[ap.parse_args().set]
    root = HERE / d
    db = duckdb.connect()
    db.execute(f"create table c as select * from read_csv('{root}/customers.csv', all_varchar=true)")
    db.execute(f"create table i as select invoice_id, customer_id, cast(amount as decimal(18,2)) amount "
               f"from read_csv('{root}/invoices/*.csv', all_varchar=true)")
    db.execute(f"create table p as select payment_id, invoice_id, paid_at, cast(amount as decimal(18,2)) amount "
               f"from read_json('{root}/payments.jsonl', format='newline_delimited', columns={{payment_id:'VARCHAR', "
               f"invoice_id:'VARCHAR', paid_at:'VARCHAR', amount:'DECIMAL(18,2)', method:'VARCHAR'}})")
    db.execute("create table cu as select distinct * from c")  # the repeated rows are identical
    db.execute("create table pt as select invoice_id, sum(amount) paid, count(*) n from p group by 1")
    one = lambda q: db.execute(q).fetchone()[0]  # noqa: E731
    money = lambda v: f"{v:.2f}"  # noqa: E731
    got = {
        "recon_region_invoiced": money(one(f"select sum(i.amount) from i join cu using (customer_id) where region = '{region}'")),
        "recon_top_outstanding": sorted(r[0] for r in db.execute(
            "select i.customer_id, sum(i.amount - coalesce(pt.paid, 0)) b from i join cu using (customer_id) "
            "left join pt using (invoice_id) group by 1 order by b desc limit 5").fetchall()),
        "recon_invoices_no_customer": one("select count(*) from i anti join cu using (customer_id)"),
        "recon_orphan_payments_total": money(one("select sum(amount) from p anti join i using (invoice_id)")),
        "recon_duplicate_customers": sorted(r[0] for r in db.execute(
            "select customer_id from c group by 1 having count(*) > 1").fetchall()),
        "recon_overpaid_total": money(one("select sum(pt.paid - i.amount) from i join pt using (invoice_id) where pt.paid > i.amount")),
        "recon_tier_paid_month": money(one(
            f"select sum(p.amount) from p join i using (invoice_id) join cu using (customer_id) "
            f"where tier = '{tier}' and substr(p.paid_at, 1, 7) = '{month}'")),
        "recon_unpaid_region": one(
            f"select region from i join cu using (customer_id) anti join pt using (invoice_id) where tier = '{tier}' "
            f"group by 1 order by count(*) desc limit 1"),
    }
    bad = 0
    for t in json.loads((HERE / tasks_file).read_text()):
        exp = sorted(t["expect"]) if isinstance(t["expect"], list) else t["expect"]
        ok = got[t["id"]] == exp
        bad += not ok
        print(f"{'ok  ' if ok else 'DIFF'} {t['id']:30} duckdb={got[t['id']]} generator={exp}")
    print(f"{d}: {8 - bad}/8 agree")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
