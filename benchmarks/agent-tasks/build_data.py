#!/usr/bin/env python3
"""Builds the data the agent tasks run against, from files in this repository and one pinned clone.

    python3 build_data.py            # writes ./data (git-ignored)

- data/orders.json, data/events.json: the December benchmark's d4_orders and d4_event_log datasets
- data/audit.json, profiles.json, sensor.json, patches.json: d4_audit_trail (nested), d4_profiles (sparse),
  d4_sensor (numbers over time), d4_patch_feed (an update log)
- data/shop.db: the same rows as SQLite tables orders and events (nested values as JSON text)
- data/repo: jdogo-python at a pinned commit (needs read access to the repository)
- data/web/: orders.json and events.json again, for the fetch tasks' local HTTP server
"""
import json
import shutil
import sqlite3
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATASETS = HERE.parent / "2026-12" / "datasets"
DATA = HERE / "data"
REPO_URL = "https://github.com/jdogo-dev/jdogo-python.git"
REPO_COMMIT = "a78eba98fa2aaacf4f8b454e539543a082e3595f"  # jdogo-python v3.0.1


def flat(row):
    out = {}
    for k, v in row.items():
        if isinstance(v, dict):
            for k2, v2 in v.items():
                out[f"{k}_{k2}"] = v2
        elif isinstance(v, list):
            out[k] = json.dumps(v)
        else:
            out[k] = v
    return out


def main():
    if DATA.exists():
        shutil.rmtree(DATA)
    (DATA / "web").mkdir(parents=True)
    orders = json.loads((DATASETS / "d4_orders.json").read_text())
    events = json.loads((DATASETS / "d4_event_log.json").read_text())
    more = {name: json.loads((DATASETS / f"d4_{src}.json").read_text())
            for name, src in (("audit", "audit_trail"), ("profiles", "profiles"), ("sensor", "sensor"), ("patches", "patch_feed"))}
    for name, rows in [("orders.json", orders), ("events.json", events)] + [(f"{k}.json", v) for k, v in more.items()]:
        text = json.dumps(rows, indent=2) + "\n"
        (DATA / name).write_text(text)
        (DATA / "web" / name).write_text(text)

    db = sqlite3.connect(DATA / "shop.db")
    for table, rows in [("orders", orders), ("events", events)] + list(more.items()):
        rows = [flat(r) for r in rows]
        cols = list(dict.fromkeys(k for r in rows for k in r))
        db.execute(f"create table {table} ({', '.join(cols)})")
        db.executemany(f"insert into {table} values ({','.join('?' * len(cols))})", [[r.get(c) for c in cols] for r in rows])
    db.commit()
    db.close()

    subprocess.run(["git", "clone", "-q", REPO_URL, str(DATA / "repo")], check=True)
    subprocess.run(["git", "-C", str(DATA / "repo"), "checkout", "-q", REPO_COMMIT], check=True)
    print(f"data ready: {len(orders)} orders, {len(events)} events, repo at {REPO_COMMIT[:7]}")


if __name__ == "__main__":
    main()
