#!/usr/bin/env python3
"""Build every case and prompt of the 2026-12 benchmark, offline and deterministic.

Blocks:
  reading  74 questions from scripts/live_test_items_v3.json (4 datasets); arms JSON, TOON, JDOGO
  e1       50 counting/aggregate questions from review/compute/items_compute.json (7 datasets);
           arms ASK_SCHEMA (model writes an expression from the schema card, JDogo computes it),
           ASK_ROWS (same, with the JDogo rows), JDOGO, TOON (model answers from rows)
  d4       90 time and null questions over slices of the six bench_time_nulls datasets;
           arms JSON, TOON, JDOGO, plus ASK_SCHEMA on the questions the compute grammar can express

Prompts put the data first and the question last, so every question on the same dataset and
arm shares a cacheable prefix. TOON is written by the reference @toon-format/toon (TOON_MODULE);
JDogo by the jdogo Python SDK on sys.path (JDOGO_PY, default ../jdogo-python).

Writes cases/cases.json, datasets/<name>.json, prompts/<sha256>.txt, cases/prompts.jsonl.
"""
import collections
import datetime as dt
import hashlib
import json
import os
import random
import re
import subprocess
import sys
from typing import List

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# the Python SDK: JDOGO_PY, else ../jdogo-python (a workspace checkout), else the hub's sdk/python
sys.path.insert(0, os.environ.get("JDOGO_PY") or next((p for p in (os.path.join(os.path.dirname(HERE), "jdogo-python"),
    os.path.join(os.path.dirname(os.path.dirname(HERE)), "sdk", "python")) if os.path.isdir(p)), ""))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import jdogo  # noqa: E402
import tiktoken  # noqa: E402

O200K = tiktoken.get_encoding("o200k_base")
SEP = "\n\nQuestion: "


# ------------------------------------------------------------------ prompts

def toon_encode_all(values):
    mod = os.environ["TOON_MODULE"]
    js = ("import fs from 'node:fs'; const t = await import(process.argv[1]);"
          "const items = JSON.parse(fs.readFileSync(0, 'utf8'));"
          "process.stdout.write(JSON.stringify(items.map(x => t.encode(JSON.parse(x)))));")
    out = subprocess.run(["node", "--input-type=module", "-e", js, mod],
                         input=json.dumps([json.dumps(v, ensure_ascii=False) for v in values]),
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


# Held-out check (JDOGO_HOLDOUT=1): D4 only, regenerated from new seeds, so the data and answers are ones no prompt
# fix was tuned on. It writes cases_holdout/ and adds two candidate-fix arms built in this script, not in the SDK.
HOLDOUT = os.environ.get("JDOGO_HOLDOUT") == "1"
SEED_BASE = int(os.environ.get("JDOGO_SEED_BASE", "2042" if HOLDOUT else "42"))
CASES_DIR = "cases_holdout" if HOLDOUT else "cases"
HOLDOUT_ARMS = ["JSON", "JDOGO", "ASK_AUTO"]   # the variant arms (JDOGO_GATED, JDOGO_NULLWORD) ran once; see cases_holdout_variants/
_NULL_CELL = re.compile(r"(?<=[=,:;\[])~(?=[ ,;\]}]|$)", re.M)


def jdogo_variant(arm: str, data, question: str) -> str:
    """JDOGO: what format_prompt sends. JDOGO_GATED: rows numbered only for count questions (saves tokens on the
    others). JDOGO_NULLWORD: nulls written as the word null instead of '~' (the JSON spelling)."""
    import jdogo.legible as L
    from jdogo.ai import is_count_question
    if arm == "JDOGO_GATED" and not is_count_question(question):
        keep = getattr(L, "NUMBER_ROWS_FROM", None)
        L.NUMBER_ROWS_FROM = 10 ** 9
        try:
            return jdogo.format_prompt(data, question)
        finally:
            L.NUMBER_ROWS_FROM = keep
    text = jdogo.format_prompt(data, question)
    if arm == "JDOGO_NULLWORD":
        head, sep, rest = text.partition("):\n")          # instruction + "Data (N rows" | data + question
        data_part, qsep, q = rest.rpartition("\n\nQuestion: ")
        assert sep and qsep, "prompt layout changed"
        assert "null" not in data_part, "the data already holds the word null"
        head = head.replace(" '~' is null.", " null means the value is null.")
        text = head + sep + _NULL_CELL.sub("null", data_part) + qsep + q
    return text


def prefix_for(arm, data, toon_text):
    """Everything before the question; identical for all questions on one dataset and arm."""
    if arm == "JSON":
        return "Data (JSON):\n" + json.dumps(data, separators=(",", ":"), ensure_ascii=False)
    if arm == "TOON":
        return "The following data is formatted in TOON format.\n\nData:\n" + toon_text
    if arm == "JDOGO":
        raise AssertionError("JDOGO prompts are built per question (the encoder reads the question)")
    if arm in ("ASK_SCHEMA", "ASK_ROWS"):
        full = jdogo.format_compute_prompt("Q", data, view="schema" if arm == "ASK_SCHEMA" else "full")
        assert full.endswith(SEP + "Q"), "format_compute_prompt layout changed"
        return full[: -len(SEP + "Q")]
    if arm == "ASK_AUTO":
        full = jdogo.compute.format_routing_prompt("Q", data)
        assert full.endswith(SEP + "Q"), "format_routing_prompt layout changed"
        return full[: -len(SEP + "Q")]
    raise ValueError(arm)


# ------------------------------------------------------------------ reading and E1

def reading_cases():
    items = json.load(open(os.path.join(HERE, "cases", "source_reading_items_v3.json")))["test_cases"]
    data, cases = {}, []
    for it in items:
        p = it["prompts"]["JSON"]
        body = p[len("Data:\n"): p.index(SEP)]
        d = json.loads(body)
        name = "reading_" + it["dataset_name"]
        if name in data:
            assert data[name] == d, "reading items disagree on dataset " + name
        data[name] = d
        cases.append({"id": "R_" + it["id"], "block": "reading", "dataset": name, "question": it["question"],
                      "expected": it["expected"], "answer_type": it["answer_type"],
                      "question_type": it["question_type"], "arms": ["JSON", "TOON", "JDOGO", "ASK_AUTO"]})
    return data, cases


def e1_cases():
    items = json.load(open(os.path.join(HERE, "cases", "source_e1_items.json")))["test_cases"]
    data, cases = {}, []
    for it in items:
        d = it["data"]
        key = hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:8]
        name = "e1_%s_%s" % (it["dataset_name"], key)
        data[name] = d
        cases.append({"id": "E_" + it["id"], "block": "e1", "dataset": name, "question": it["question"],
                      "expected": it["expected"], "answer_type": it["answer_type"],
                      "question_type": it["question_type"], "arms": ["ASK_SCHEMA", "ASK_ROWS", "JDOGO", "TOON"]})
    return data, cases


# ------------------------------------------------------------------ D4: time and null

def ts(s):
    return dt.datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S")


def d4_cases():
    import bench_time_nulls as b
    gens = dict(b.DATASETS)
    seeds = {n: SEED_BASE + i for i, (n, _) in enumerate(b.DATASETS)}
    full = {n: gens[n](random.Random(seeds[n])) for n in gens}
    sl = {"d4_event_log": full["event_log_ms"][:200], "d4_orders": full["order_lifecycle"][:150],
          "d4_sensor": full["sensor_stream_10s"][:240], "d4_patch_feed": full["patch_feed_null_vs_absent"][:150],
          "d4_audit_trail": full["audit_trail_nested"][:20], "d4_profiles": full["sparse_profiles"][:150]}
    cases = []
    NUM, STR = "Respond with only the number.", "Respond with only the value, exactly as written in the data."
    TS = "Respond with only the timestamp, exactly as written in the data (for example 2026-11-01T08:05:51Z)."

    def add(ds, qid, q, exp, atype, qtype, ask=False):
        cases.append({"id": f"D_{ds[3:]}_{qid}", "block": "d4", "dataset": ds, "question": q, "expected": str(exp),
                      "answer_type": atype, "question_type": qtype,
                      "arms": ["JSON", "TOON", "JDOGO", "ASK_AUTO"] + (["ASK_SCHEMA"] if ask else [])})

    # ---- event log (ms timestamps; error null 95%)
    ds, R = "d4_event_log", sl["d4_event_log"]
    w0, w1 = R[40]["ts"][:16] + ":00.000Z", R[120]["ts"][:16] + ":00.000Z"
    add(ds, 1, f"How many events have a null error? {NUM}", sum(r["error"] is None for r in R), "number", "null_count", True)
    add(ds, 2, f"How many events have the error E_TIMEOUT? {NUM}", sum(r["error"] == "E_TIMEOUT" for r in R), "number", "filter_count", True)
    add(ds, 3, f"How many events have a ts at or after {w0} and before {w1}? {NUM}",
        sum(w0 <= r["ts"] < w1 for r in R), "number", "time_window_count", True)
    x = R[77]
    add(ds, 4, f"Which user had the event at {x['ts']}? {STR}", x["user"], "string", "time_lookup")
    x = R[150]
    add(ds, 5, f"What was the event type at {x['ts']}? {STR}", x["event"], "string", "time_lookup")
    first_auth = next((r for r in R if r["error"] == "E_AUTH"), None) or next(r for r in R if r["error"])
    add(ds, 6, f"What is the ts of the first event with the error {first_auth['error']}? {TS}", first_auth["ts"], "string", "time_reverse_lookup")
    add(ds, 7, f"What is the ts of the last event in the data? {TS}", R[-1]["ts"], "string", "time_extreme")
    add(ds, 8, f"How many checkout events have a non-null error? {NUM}",
        sum(r["event"] == "checkout" and r["error"] is not None for r in R), "number", "null_count", True)
    x = R[33]
    add(ds, 9, f"What is the latency_ms of the event at {x['ts']}? {NUM}", x["latency_ms"], "number", "time_lookup")
    u = collections.Counter(r["user"] for r in R).most_common(1)[0][0]
    add(ds, 10, f"How many events belong to the user {u}? {NUM}", sum(r["user"] == u for r in R), "number", "filter_count", True)
    add(ds, 11, f"How many login events have a ts at or after {w0} and before {w1}? {NUM}",
        sum(r["event"] == "login" and w0 <= r["ts"] < w1 for r in R), "number", "time_window_count", True)
    add(ds, 12, f"What is the largest latency_ms? {NUM}", max(r["latency_ms"] for r in R), "number", "max", True)
    secs = int((ts(R[-1]["ts"]) - ts(R[0]["ts"])).total_seconds())
    add(ds, 13, f"How many whole seconds passed between the first and the last event (ignore milliseconds)? {NUM}",
        secs, "number", "time_difference")
    c = collections.Counter(r["error"] for r in R if r["error"])
    top = c.most_common(2)
    if len(top) > 1 and top[0][1] == top[1][1]:
        raise SystemExit("tie in event_log error counts; change the slice")
    add(ds, 14, f"Which error code occurs most often? {STR}", top[0][0], "string", "aggregate_lookup")
    add(ds, 15, f"How many events have a non-null error? {NUM}", sum(r["error"] is not None for r in R), "number", "null_count", True)

    # ---- orders (paid_at null while unpaid; shipped_at absent until shipped)
    ds, R = "d4_orders", sl["d4_orders"]
    add(ds, 1, f"How many orders are unpaid (paid_at is null)? {NUM}", sum(r["paid_at"] is None for r in R), "number", "null_count", True)
    add(ds, 2, f"How many orders have a shipped_at? {NUM}", sum("shipped_at" in r for r in R), "number", "absent_count", True)
    add(ds, 3, f"How many orders are paid but have no shipped_at? {NUM}",
        sum(r["paid_at"] is not None and "shipped_at" not in r for r in R), "number", "null_absent_count", True)
    add(ds, 4, f"How many orders have a coupon that is not null? {NUM}", sum(r["coupon"] is not None for r in R), "number", "null_count", True)
    c = collections.Counter(r["coupon"] for r in R if r["coupon"]).most_common(2)
    if len(c) > 1 and c[0][1] == c[1][1]:
        raise SystemExit("tie in coupon counts")
    add(ds, 5, f"Which coupon is used most often? {STR}", c[0][0], "string", "aggregate_lookup")
    x = R[42]
    add(ds, 6, f"What is the created_at of {x['id']}? {TS}", x["created_at"], "string", "lookup")
    x = next(r for r in R[60:] if r["paid_at"])
    add(ds, 7, f"What is the paid_at of {x['id']}? {TS}", x["paid_at"], "string", "lookup")
    x = R[99]
    add(ds, 8, f"Which customer placed {x['id']}? {STR}", x["customer"], "string", "lookup")
    x = R[17]
    add(ds, 9, f"What is the total of {x['id']}? {NUM}", x["total"], "number", "lookup")
    t0, t1 = R[30]["created_at"], R[90]["created_at"]
    add(ds, 10, f"How many orders have a created_at at or after {t0} and before {t1}? {NUM}",
        sum(t0 <= r["created_at"] < t1 for r in R), "number", "time_window_count", True)
    add(ds, 11, f"What is the sum of total over the unpaid orders (paid_at is null)? Round to 2 decimals. {NUM}",
        round(sum(r["total"] for r in R if r["paid_at"] is None), 2), "number", "sum", True)
    add(ds, 12, f"How many orders have a total above 500 and paid_at null? {NUM}",
        sum(r["total"] > 500 and r["paid_at"] is None for r in R), "number", "null_count", True)
    add(ds, 13, f"What is the latest shipped_at in the data? {TS}", max(r["shipped_at"] for r in R if "shipped_at" in r), "string", "time_extreme")
    x = next(r for r in R[110:] if "shipped_at" in r)
    hrs = int((ts(x["shipped_at"]) - ts(x["created_at"])).total_seconds() // 3600)
    add(ds, 14, f"How many whole hours passed between created_at and shipped_at for {x['id']}? {NUM}", hrs, "number", "time_difference")
    add(ds, 15, f"How many distinct customers are there? {NUM}", len({r["customer"] for r in R}), "number", "distinct_count", True)

    # ---- sensor (every 10 s; dropped readings are null)
    ds, R = "d4_sensor", sl["d4_sensor"]
    add(ds, 1, f"How many readings have a null temp_c? {NUM}", sum(r["temp_c"] is None for r in R), "number", "null_count", True)
    add(ds, 2, f"How many readings have a null humidity? {NUM}", sum(r["humidity"] is None for r in R), "number", "null_count", True)
    add(ds, 3, f"At what time is the first reading with a null temp_c? {TS}", next(r["at"] for r in R if r["temp_c"] is None), "string", "time_reverse_lookup")
    x = next(r for r in R[50:] if r["temp_c"] is not None)
    add(ds, 4, f"What is temp_c at {x['at']}? {NUM}", x["temp_c"], "number", "time_lookup")
    x = next(r for r in R[180:] if r["humidity"] is not None)
    add(ds, 5, f"What is the humidity at {x['at']}? {NUM}", x["humidity"], "number", "time_lookup")
    t0, t1 = R[60]["at"], R[150]["at"]
    add(ds, 6, f"How many readings have an at time at or after {t0} and before {t1}? {NUM}",
        sum(t0 <= r["at"] < t1 for r in R), "number", "time_window_count", True)
    temps = [r["temp_c"] for r in R if r["temp_c"] is not None]
    add(ds, 7, f"What is the highest temp_c? {NUM}", max(temps), "number", "max", True)
    add(ds, 8, f"What is the lowest temp_c? {NUM}", min(temps), "number", "min", True)
    hums = [r["humidity"] for r in R if r["humidity"] is not None]
    add(ds, 9, f"What is the average humidity over the non-null readings, rounded to 2 decimals? {NUM}",
        round(sum(hums) / len(hums), 2), "number", "avg", True)
    add(ds, 10, f"At what time does temp_c first reach its highest value? {TS}", next(r["at"] for r in R if r["temp_c"] == max(temps)), "string", "time_reverse_lookup")
    thr = sorted(temps)[len(temps) // 2]
    add(ds, 11, f"How many readings have temp_c above {thr}? {NUM}", sum(t > thr for t in temps), "number", "filter_count", True)
    add(ds, 12, f"How many readings have both temp_c and humidity null? {NUM}",
        sum(r["temp_c"] is None and r["humidity"] is None for r in R), "number", "null_count", True)
    add(ds, 13, f"What is the at time of the last reading? {TS}", R[-1]["at"], "string", "time_extreme")
    add(ds, 14, f"How many readings have humidity of 50 or more and an at time at or after {t0} and before {t1}? {NUM}",
        sum(r["humidity"] is not None and r["humidity"] >= 50 and t0 <= r["at"] < t1 for r in R), "number", "time_window_count", True)
    add(ds, 15, f"What is the sensor name? {STR}", R[0]["sensor"], "string", "constant")

    # ---- PATCH feed (absent = unchanged, null = cleared)
    ds, R = "d4_patch_feed", sl["d4_patch_feed"]
    F = ("email", "phone", "address")
    cleared = lambda r: [f for f in F if f in r and r[f] is None]
    changed = lambda r: [f for f in F if r.get(f) is not None]
    x = next(r for r in R[20:] if len(cleared(r)) == 1)
    add(ds, 1, f"PATCH {x['seq']} cleared exactly one field (set it to null). Which field? {STR}", cleared(x)[0], "string", "null_vs_absent")
    x = next(r for r in R[60:] if len(changed(r)) == 1)
    add(ds, 2, f"PATCH {x['seq']} set exactly one field to a new value. Which field? {STR}", changed(x)[0], "string", "null_vs_absent")
    add(ds, 3, f"How many patches cleared the email (email is null, not just missing)? {NUM}",
        sum("email" in r and r["email"] is None for r in R), "number", "null_vs_absent_count", True)
    add(ds, 4, f"How many patches set the email to a new value (email present and not null)? {NUM}",
        sum(r.get("email") is not None for r in R), "number", "null_vs_absent_count", True)
    add(ds, 5, f"How many patches left the phone unchanged (no phone field at all)? {NUM}",
        sum("phone" not in r for r in R), "number", "null_vs_absent_count")
    x = next(r for r in R[80:] if r.get("email"))
    add(ds, 6, f"What new email did PATCH {x['seq']} set? {STR}", x["email"], "string", "lookup")
    x = R[45]
    add(ds, 7, f"Which user_id does PATCH {x['seq']} belong to? {STR}", x["user_id"], "string", "lookup")
    x = R[123]
    add(ds, 8, f"What is the changed_at of PATCH {x['seq']}? {TS}", x["changed_at"], "string", "lookup")
    t0, t1 = R[25]["changed_at"], R[100]["changed_at"]
    add(ds, 9, f"How many patches have a changed_at at or after {t0} and before {t1}? {NUM}",
        sum(t0 <= r["changed_at"] < t1 for r in R), "number", "time_window_count", True)
    add(ds, 10, f"How many patches cleared at least one field? {NUM}", sum(bool(cleared(r)) for r in R), "number", "null_vs_absent_count")
    add(ds, 11, f"How many patches have none of email, phone or address (they change nothing)? {NUM}",
        sum(not any(f in r for f in F) for r in R), "number", "null_vs_absent_count")
    add(ds, 12, f"What is the seq of the last patch that cleared the address? {NUM}",
        max(r["seq"] for r in R if "address" in r and r["address"] is None), "number", "null_vs_absent")
    add(ds, 13, f"How many patches cleared the phone (phone is null, not just missing)? {NUM}",
        sum("phone" in r and r["phone"] is None for r in R), "number", "null_vs_absent_count", True)
    x = next(r for r in R[10:] if r.get("phone"))
    add(ds, 14, f"What new phone did PATCH {x['seq']} set? {STR}", x["phone"], "string", "lookup")
    add(ds, 15, f"How many distinct user_id values are there? {NUM}", len({r["user_id"] for r in R}), "number", "distinct_count", True)

    # ---- audit trail (nested history)
    ds, R = "d4_audit_trail", sl["d4_audit_trail"]
    add(ds, 1, f"How many accounts are still open (closed_at is null)? {NUM}", sum(r["closed_at"] is None for r in R), "number", "null_count", True)
    x = R[7]
    add(ds, 2, f"When was {x['account']} opened? {TS}", x["opened_at"], "string", "lookup")
    x = R[11]
    add(ds, 3, f"How many history entries does {x['account']} have? {NUM}", len(x["history"]), "number", "nested_count")
    x = next(r for r in R if any(h["action"] == "approve" for h in r["history"]))
    add(ds, 4, f"Who made the first approve action on {x['account']}? {STR}", next(h["by"] for h in x["history"] if h["action"] == "approve"), "string", "nested_lookup")
    x = R[4]
    add(ds, 5, f"What is the last action in the history of {x['account']}? {STR}", x["history"][-1]["action"], "string", "nested_lookup")
    x = R[15]
    add(ds, 6, f"When did the last history entry of {x['account']} happen? {TS}", x["history"][-1]["at"], "string", "nested_time_lookup")
    add(ds, 7, f"How many accounts have 10 or more history entries? {NUM}", sum(len(r["history"]) >= 10 for r in R), "number", "nested_count", True)
    add(ds, 8, f"How many history entries, across all accounts, have a note that is not null? {NUM}",
        sum(h["note"] is not None for r in R for h in r["history"]), "number", "nested_null_count")
    closed = [r for r in R if r["closed_at"]]
    add(ds, 9, f"Which account was closed last? {STR}", max(closed, key=lambda r: r["closed_at"])["account"], "string", "time_extreme")
    t0, t1 = R[3]["opened_at"], R[14]["opened_at"]
    add(ds, 10, f"How many accounts have an opened_at at or after {t0} and before {t1}? {NUM}",
        sum(t0 <= r["opened_at"] < t1 for r in R), "number", "time_window_count", True)
    x = max(R, key=lambda r: sum(h["action"] == "reject" for h in r["history"]))
    add(ds, 11, f"How many reject actions does {x['account']} have? {NUM}", sum(h["action"] == "reject" for h in x["history"]), "number", "nested_count")
    x = R[9]
    add(ds, 12, f"Which staff member made the first history entry of {x['account']}? {STR}", x["history"][0]["by"], "string", "nested_lookup")
    add(ds, 13, f"How many open accounts (closed_at null) were opened before {t1}? {NUM}",
        sum(r["closed_at"] is None and r["opened_at"] < t1 for r in R), "number", "time_window_count", True)
    x = closed[len(closed) // 2]
    add(ds, 14, f"How many whole hours passed between opened_at and closed_at for {x['account']}? {NUM}",
        int((ts(x["closed_at"]) - ts(x["opened_at"])).total_seconds() // 3600), "number", "time_difference")
    add(ds, 15, f"How many accounts have at least one reject action in their history? {NUM}",
        sum(any(h["action"] == "reject" for h in r["history"]) for r in R), "number", "nested_count")

    # ---- sparse profiles (absent 60%, null 10%)
    ds, R = "d4_profiles", sl["d4_profiles"]
    add(ds, 1, f"How many profiles have a company that is not null? {NUM}", sum(r.get("company") is not None for r in R), "number", "null_vs_absent_count", True)
    add(ds, 2, f"How many profiles have company set to null (the field is there, with a null value)? {NUM}",
        sum("company" in r and r["company"] is None for r in R), "number", "null_vs_absent_count", True)
    add(ds, 3, f"How many profiles have no company field at all? {NUM}", sum("company" not in r for r in R), "number", "null_vs_absent_count")
    x = next(r for r in R[30:] if r.get("title"))
    add(ds, 4, f"What is the title of the profile with id {x['id']}? {STR}", x["title"], "string", "lookup")
    x = next(r for r in R[50:] if r.get("last_login"))
    add(ds, 5, f"What is the last_login of the profile with id {x['id']}? {TS}", x["last_login"], "string", "lookup")
    logins = sorted(r["last_login"] for r in R if r.get("last_login"))
    t0 = logins[len(logins) // 2]
    add(ds, 6, f"How many profiles have a last_login at or after {t0}? {NUM}", sum(t0 <= r.get("last_login", "") for r in R if r.get("last_login")), "number", "time_window_count", True)
    x = next(r for r in R[70:] if r.get("city"))
    add(ds, 7, f"What is the city of the profile with id {x['id']}? {STR}", x["city"], "string", "lookup")
    add(ds, 8, f"How many profiles have a non-null company but no non-null title? {NUM}",
        sum(r.get("company") is not None and r.get("title") is None for r in R), "number", "null_vs_absent_count", True)
    add(ds, 9, f"How many profiles have nickname set to null (the field is there, with a null value)? {NUM}",
        sum("nickname" in r and r["nickname"] is None for r in R), "number", "null_vs_absent_count", True)
    latest = max((r for r in R if r.get("last_login")), key=lambda r: r["last_login"])
    if sum(r.get("last_login") == latest["last_login"] for r in R) > 1:
        raise SystemExit("tie on latest last_login")
    add(ds, 10, f"What is the id of the profile with the most recent last_login? {NUM}", latest["id"], "number", "time_extreme")
    cc = collections.Counter(r["country"] for r in R if r.get("country")).most_common(1)[0][0]
    add(ds, 11, f"How many profiles have country {cc}? {NUM}", sum(r.get("country") == cc for r in R), "number", "filter_count", True)
    web = collections.Counter(r["website"] for r in R if r.get("website"))
    w = next(k for k, v in web.items() if v == 1)
    add(ds, 12, f"What is the name of the profile whose website is {w}? {STR}", next(r["name"] for r in R if r.get("website") == w), "string", "reverse_lookup")
    add(ds, 13, f"How many profiles have both a non-null nickname and a non-null bio? {NUM}",
        sum(r.get("nickname") is not None and r.get("bio") is not None for r in R), "number", "null_vs_absent_count", True)
    x = R[88]
    add(ds, 14, f"Besides id and name, how many fields does the profile with id {x['id']} have (count a field even if its value is null)? {NUM}",
        len(x) - 2, "number", "null_vs_absent_count")
    x = next(r for r in R[100:] if r.get("birthday"))
    add(ds, 15, f"What is the birthday of the profile with id {x['id']}? {STR}", x["birthday"], "string", "lookup")
    return sl, cases


# ------------------------------------------------------------------ context sync (JDogo context wire vs JSON Patch)

CTX_LEGEND = ("Agent context in JDogo context format. The SNAPSHOT lists the state, one field=value per line (objects "
              "in {}, lists in [], '~' is null). Each DELTA after it is applied in order: '+path=value' adds a field, "
              "'~path=value' replaces it, '-path' removes it; a path names nested fields with dots.")
PATCH_LEGEND = ("Agent context as JSON. The state is followed by updates in JSON Patch (RFC 6902), applied in order: "
                "'add' adds a field, 'replace' replaces it, 'remove' removes it; a path names nested fields with '/'.")


def _wire_body(env: str) -> str:
    return env.split("---\n")[-1].strip()


def _patch(muts) -> List[dict]:
    out = []
    for m in muts:
        path = "/" + m.path.replace(".", "/")
        if m.op == "remove":
            out.append({"op": "remove", "path": path})
        else:
            out.append({"op": "add" if m.op == "add" else "replace", "path": path, "value": m.value})
    return out


def _get(state, path):
    cur = state
    for k in path.split("."):
        if not isinstance(cur, dict) or k not in cur:
            return "missing"
        cur = cur[k]
    return cur


def ctx_cases():
    from jdogo import context as cx
    import copy
    r = random.Random(7)
    scenarios = []
    for sc in range(4):
        st = {"account": {"id": "ACC-%04d" % r.randint(1000, 9999), "tier": r.choice(["gold", "silver", "bronze"]),
                          "owner": r.choice(["ana", "li", "omar", "kim"]), "region": r.choice(["eu", "us", "apac"])},
              "ticket": {"id": "T-%05d" % r.randint(10000, 99999), "status": "open", "priority": r.choice(["p1", "p2", "p3"]),
                         "opened_at": "2026-11-0%dT0%d:00:00Z" % (r.randint(1, 9), r.randint(1, 9)), "assignee": None},
              "steps_done": ["triage"], "notes": "first contact by email", "sla_hours": r.choice([4, 8, 24]),
              "flags": {"vip": r.random() < 0.5, "escalated": False}}
        states = [copy.deepcopy(st)]
        cur = copy.deepcopy(st)
        cur["ticket"]["status"] = "in_progress"; cur["ticket"]["assignee"] = r.choice(["bo", "eve", "raj"])
        cur["steps_done"] = cur["steps_done"] + ["diagnose"]; cur["eta"] = "2026-11-1%dT12:00:00Z" % r.randint(0, 9)
        states.append(copy.deepcopy(cur))
        cur["flags"]["escalated"] = True; del cur["notes"]; cur["ticket"]["priority"] = "p1"; cur["sla_hours"] = 2
        states.append(copy.deepcopy(cur))
        cur["ticket"]["status"] = r.choice(["resolved", "waiting_customer"]); cur["steps_done"] = cur["steps_done"] + ["fix"]
        cur["account"]["owner"] = r.choice(["ana", "li", "omar", "kim"]); cur["eta"] = None
        states.append(copy.deepcopy(cur))
        scenarios.append(states)
    data, cases = {}, []
    for i, states in enumerate(scenarios):
        snap = cx.create_snapshot("acme", "case-%d" % i, states[0], version=1, timestamp=1)
        wire = [_wire_body(cx.encode_envelope(snap, "agent-a"))]
        patches, base = [], snap
        for v, nxt in enumerate(states[1:], start=2):
            d = cx.diff(base, nxt)
            wire.append(_wire_body(cx.encode_envelope(d, "agent-a")))
            patches.append(_patch(d.mutations))
            base = cx.create_snapshot("acme", "case-%d" % i, nxt, version=v, timestamp=v)
        name = "ctx_case_%d" % i
        items = [snap] + [cx.diff(cx.create_snapshot("acme", "case-%d" % i, states[v - 1], version=v, timestamp=v),
                                  states[v]) for v in range(1, len(states))]
        data[name] = {"jdogo": cx.CONTEXT_MODEL_INSTRUCTION + "\n\n" + cx.format_for_model(items),
                      "jdogo_wire": CTX_LEGEND + "\n\n" + "\n".join(wire),
                      "json": PATCH_LEGEND + "\n\nState:\n" + json.dumps(states[0], separators=(",", ":"))
                      + "".join("\n\nUpdate %d:\n%s" % (k + 1, json.dumps(pt, separators=(",", ":"))) for k, pt in enumerate(patches)),
                      "final": states[-1]}
        fin = states[-1]
        qs = [("ticket.status", "What is the ticket status after all updates?"),
              ("ticket.assignee", "Who is the ticket assignee after all updates?"),
              ("ticket.priority", "What is the ticket priority after all updates?"),
              ("account.owner", "Who owns the account after all updates?"),
              ("sla_hours", "What is sla_hours after all updates?"),
              ("eta", "What is the eta after all updates? If it is null, answer with the single word null."),
              ("notes", "What are the notes after all updates? If the field was removed, answer with the single word missing."),
              ("flags.escalated", "Is the case escalated after all updates? Answer true or false."),
              ("steps_done", "How many steps are in steps_done after all updates?")]
        for j, (path, q) in enumerate(qs):
            v = _get(fin, path)
            if path == "steps_done":
                v = len(v)
            exp = "null" if v is None else ("true" if v is True else "false" if v is False else str(v))
            cases.append({"id": "X_%d_%d" % (i, j), "block": "ctx", "dataset": name,
                          "question": q + " Respond with only the value.", "expected": exp,
                          "answer_type": "number" if isinstance(v, (int, float)) and not isinstance(v, bool) else "string",
                          "question_type": "context_" + path.split(".")[-1], "arms": ["JSON_PATCH", "JDOGO_CTX"]})
    return data, cases


# ------------------------------------------------------------------ generation (model writes JDogo vs JSON)

def gen_cases():
    r = random.Random(11)
    cities = ["Oslo", "Bergen", "Lyon", "Porto", "Gent", "Turku", "Basel", "Graz"]
    data, cases = {}, []
    for t in range(20):
        n = r.choice([6, 8, 10, 12, 15, 20])
        rows = []
        for i in range(n):
            rows.append({"id": "S-%d" % (100 + t * 50 + i), "from": r.choice(cities), "to": r.choice(cities),
                         "date": "2026-11-%02d" % r.randint(1, 28), "weight_kg": round(r.uniform(0.5, 40), 1),
                         "fragile": r.random() < 0.3, "note": None if r.random() < 0.6 else r.choice(["leave at door", "call first"])})
        prose = " ".join("Shipment %s goes from %s to %s on %s, weighs %s kg, is %sfragile%s." % (
            x["id"], x["from"], x["to"], x["date"], x["weight_kg"], "" if x["fragile"] else "not ",
            "" if x["note"] is None else ", note: " + x["note"]) for x in rows)
        name = "gen_%d" % t
        data[name] = {"prose": prose, "rows": rows}
        cases.append({"id": "G_%d" % t, "block": "gen", "dataset": name,
                      "question": "Return every shipment as a table with the columns id, from, to, date, weight_kg, fragile, note "
                                  "(note is null when there is none), in the order given.",
                      "expected": json.dumps(rows), "answer_type": "rows", "question_type": "generate_%d_rows" % n,
                      "arms": ["JSON_OUT", "JDOGO_OUT"]})
    return data, cases


def gen_prompt(arm: str, d: dict, question: str) -> str:
    if arm == "JSON_OUT":
        fmt = ("Respond with only a JSON array of objects, one per row, with exactly these keys. "
               "Do not include markdown code fences or prose.")
    else:
        from jdogo.adapters import JDogoOutputParser
        fmt = JDogoOutputParser(fields=["id", "from", "to", "date", "weight_kg", "fragile", "note"]).get_format_instructions()
    return "Text:\n" + d["prose"] + SEP + question + "\n\n" + fmt


def main():
    data, cases = {}, []
    for fn in ((d4_cases,) if HOLDOUT else (reading_cases, e1_cases, d4_cases, ctx_cases, gen_cases)):
        d, c = fn()
        data.update(d)
        cases += c
    if HOLDOUT:
        data = {k + "_h": v for k, v in data.items()}
        for c in cases:
            c.update(id="H" + c["id"], dataset=c["dataset"] + "_h", arms=HOLDOUT_ARMS)
    names = sorted(n for n in data if not n.startswith(("ctx_", "gen_")))
    toon = dict(zip(names, toon_encode_all([data[n] for n in names])))
    os.makedirs(os.path.join(HERE, "datasets"), exist_ok=True)
    os.makedirs(os.path.join(HERE, CASES_DIR), exist_ok=True)
    for n in names:
        with open(os.path.join(HERE, "datasets", n + ".json"), "w", encoding="utf-8") as f:
            json.dump(data[n], f, ensure_ascii=False)
    prefixes, manifest = {}, []
    for c in cases:
        for arm in c["arms"]:
            dd = data[c["dataset"]]
            if arm == "JDOGO":
                text = jdogo.format_prompt(dd, c["question"])   # exactly what the SDK sends for this question
            elif arm in ("JDOGO_GATED", "JDOGO_NULLWORD"):
                text = jdogo_variant(arm, dd, c["question"])
            elif arm in ("JSON_OUT", "JDOGO_OUT"):
                text = gen_prompt(arm, dd, c["question"])
            elif arm in ("JSON_PATCH", "JDOGO_CTX"):
                text = (dd["json"] if arm == "JSON_PATCH" else dd["jdogo"]) + SEP + c["question"]
            else:
                key = (c["dataset"], arm)
                if key not in prefixes:
                    prefixes[key] = prefix_for(arm, dd, toon[c["dataset"]])
                # compute and routing prompts drop the answer-format sentence themselves (spec 2.3 rule 4.5)
                q = jdogo.compute._question_for_compute(c["question"]) if arm.startswith("ASK_") else c["question"]
                text = prefixes[key] + SEP + q
            sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
            with open(os.path.join(HERE, "prompts", sha + ".txt"), "w", encoding="utf-8") as f:
                f.write(text)
            manifest.append({"case": c["id"], "block": c["block"], "dataset": c["dataset"], "arm": arm, "sha256": sha,
                             "o200k": len(O200K.encode(text))})
    meta = {"built": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "jdogo_python": jdogo.__version__,
            "toon": "@toon-format/toon (TOON_MODULE)", "counts": collections.Counter(c["block"] for c in cases),
            "calls_per_model": len(manifest)}
    with open(os.path.join(HERE, CASES_DIR, "cases.json"), "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "cases": cases}, f, indent=1, ensure_ascii=False)
    with open(os.path.join(HERE, CASES_DIR, "prompts.jsonl"), "w", encoding="utf-8") as f:
        for m in manifest:
            f.write(json.dumps(m) + "\n")
    tok = collections.defaultdict(int)
    for m in manifest:
        tok[(m["block"], m["arm"])] += m["o200k"]
    print(json.dumps(meta, default=str))
    for k in sorted(tok):
        print(k, tok[k])
    print("total o200k per model:", sum(tok.values()))


if __name__ == "__main__":
    main()
