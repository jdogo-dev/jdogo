"""Writes lens_logs/: a week of application request logs, one JSONL file per day, and logs_tasks.json, the questions
with their answers computed here. Held out: written for the 4.4 multi-file / time-window question (2026-12-25), never
used to tune lens. Deterministic (seed 4401).

  python3 make_lens_logs.py                  # round 19's week (seed 4401): lens_logs/, logs_tasks.json
  python3 make_lens_logs.py --set heldout    # round 21's held-out twin (seed 4521, another week, other targets):
                                             # lens_logs_heldout/, logs_heldout_tasks.json

Questions span files (the whole week), single days and hours, the shape of "which services fail more and more over the
last seven days, and how many requests per hour". Answers are exact; the generator checks each one is unique.
"""
import json, random
from collections import Counter, defaultdict
import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "lens_logs" / "app"
DAYS = [datetime(2026, 12, 18, tzinfo=timezone.utc) + timedelta(days=i) for i in range(7)]
SERVICES = {  # service: (routes, base 5xx rate, requests per day)
    "checkout": (["/api/cart", "/api/checkout", "/api/checkout/confirm"], 0.020, 520),
    "payments": (["/api/pay", "/api/pay/refund", "/api/pay/status"], 0.015, 470),
    "auth": (["/api/login", "/api/token", "/api/logout"], 0.010, 610),
    "search": (["/api/search", "/api/suggest"], 0.012, 700),
    "catalog": (["/api/items", "/api/items/detail"], 0.008, 560),
    "notify": (["/api/notify", "/api/notify/batch"], 0.018, 300),
}
# payments degrades from 2026-12-20: its 5xx rate rises every day (the "rising failures" question)
RISE = {2: 0.03, 3: 0.05, 4: 0.08, 5: 0.12, 6: 0.17}


# The held-out twin (2026-12-28, written and frozen before round 21 ran): the same schema and question shapes, another
# week, seed and targets: search degrades (5xx rising), 2027-01-12 is the busiest day.
HELDOUT = {"seed": 4521, "start": datetime(2027, 1, 11, tzinfo=timezone.utc), "rising": "search", "busy": 1, "peak": {"checkout": 11}}


def gen(seed=4401, days=None, rising="payments", busy=4, peak=None):
    days = days or DAYS
    peak = peak or {"payments": 15}
    rnd = random.Random(seed)
    rows_by_day = {}
    rid = 0
    for di, day in enumerate(days):
        rows = []
        for svc, (routes, rate, n) in SERVICES.items():
            r5 = RISE.get(di, rate) if svc == rising else rate
            count = n + rnd.randint(-40, 40) + (90 if di == busy else 0)  # round 19: 2026-12-22 is busier
            for _ in range(count):
                # busier in the afternoon (UTC); round 19: payments peaks at 14:00-15:59
                hour = min(23, max(0, int(rnd.gauss(peak.get(svc, 13), 4))))
                ts = day + timedelta(hours=hour, minutes=rnd.randint(0, 59), seconds=rnd.randint(0, 59), milliseconds=rnd.randint(0, 999))
                u = rnd.random()
                status = (rnd.choice([500, 502, 503]) if u < r5 else rnd.choice([400, 401, 404]) if u < r5 + 0.04 else rnd.choice([200, 200, 200, 201]))
                lat = int(rnd.lognormvariate(4.3, 0.5)) + (rnd.randint(200, 900) if status >= 500 else 0)
                rid += 1
                rows.append({"ts": ts.strftime("%Y-%m-%dT%H:%M:%S.") + f"{ts.microsecond // 1000:03d}Z", "service": svc,
                             "route": rnd.choice(routes), "status": status, "latency_ms": lat,
                             "request_id": f"req-{rid:06d}", "user_id": f"u{rnd.randint(1, 900):04d}"})
        rows.sort(key=lambda r: r["ts"])
        rows_by_day[day.strftime("%Y-%m-%d")] = rows
    return rows_by_day


def unique_max(counter):
    (k1, v1), (k2, v2) = counter.most_common(2)
    assert v1 > v2, f"tie: {k1} {k2} {v1}"
    return k1


def tasks(rows_by_day):
    allr = [r for rs in rows_by_day.values() for r in rs]
    t = []
    t.append({"id": "logs_checkout_5xx_week", "type": "number",
              "q": "How many requests to service checkout returned a 5xx status (500-599) over the whole week, across all the daily log files?",
              "expect": sum(1 for r in allr if r["service"] == "checkout" and r["status"] >= 500)})
    t.append({"id": "logs_top_5xx_service_day", "type": "string",
              "q": "Which service returned the most 5xx responses (status 500-599) on 2026-12-22?",
              "expect": unique_max(Counter(r["service"] for r in rows_by_day["2026-12-22"] if r["status"] >= 500))})
    rising = [s for s in SERVICES if all(
        sum(1 for r in rows_by_day[a] if r["service"] == s and r["status"] >= 500) <
        sum(1 for r in rows_by_day[b] if r["service"] == s and r["status"] >= 500)
        for a, b in zip(["2026-12-20", "2026-12-21", "2026-12-22", "2026-12-23"], ["2026-12-21", "2026-12-22", "2026-12-23", "2026-12-24"]))]
    assert len(rising) == 1, rising
    t.append({"id": "logs_rising_service", "type": "string",
              "q": "Which service's daily number of 5xx responses (status 500-599) went up every day from 2026-12-20 to 2026-12-24?",
              "expect": rising[0]})
    t.append({"id": "logs_peak_hour", "type": "string",
              "q": "In which UTC hour of 2026-12-23 did service payments handle the most requests? Answer with the hour as two digits, for example 07.",
              "expect": unique_max(Counter(r["ts"][11:13] for r in rows_by_day["2026-12-23"] if r["service"] == "payments"))})
    pay = [r["latency_ms"] for r in allr if r["route"] == "/api/pay"]
    t.append({"id": "logs_avg_latency_route", "type": "number",
              "q": "What is the average latency_ms of all requests to route /api/pay over the whole week? Give 1 decimal.",
              "expect": round(sum(pay) / len(pay), 1)})
    t.append({"id": "logs_users_503_week", "type": "number",
              "q": "How many distinct user_id values received at least one 503 response over the whole week?",
              "expect": len({r["user_id"] for r in allr if r["status"] == 503})})
    t.append({"id": "logs_busiest_day", "type": "string",
              "q": "Which date had the most requests in total, across all services? Answer as YYYY-MM-DD.",
              "expect": unique_max(Counter({d: len(rs) for d, rs in rows_by_day.items()}))})
    t.append({"id": "logs_payments_5xx_hour", "type": "number",
              "q": "On 2026-12-24, how many 5xx responses (status 500-599) did service payments return between 14:00:00 and 14:59:59 UTC?",
              "expect": sum(1 for r in rows_by_day["2026-12-24"] if r["service"] == "payments" and r["status"] >= 500 and r["ts"][11:13] == "14")})
    return t


def heldout_tasks(rows_by_day):
    """The same eight shapes as tasks(), with other filters and targets. Answers computed here, each checked unique."""
    d = sorted(rows_by_day)
    allr = [r for rs in rows_by_day.values() for r in rs]
    is4 = lambda r: 400 <= r["status"] <= 499
    is5 = lambda r: r["status"] >= 500
    t = []
    t.append({"id": "hl_login_4xx_week", "type": "number",
              "q": "How many requests to route /api/login returned a 4xx status (400-499) over the whole week, across all the daily log files?",
              "expect": sum(1 for r in allr if r["route"] == "/api/login" and is4(r))})
    t.append({"id": "hl_top_4xx_service_day", "type": "string",
              "q": f"Which service returned the most 4xx responses (status 400-499) on {d[3]}?",
              "expect": unique_max(Counter(r["service"] for r in rows_by_day[d[3]] if is4(r)))})
    span = d[3:7]  # 2027-01-14 to 2027-01-17: search's count ties on the two days before (29 and 29), so "every day" starts here
    rising = [s for s in SERVICES if all(
        sum(1 for r in rows_by_day[a] if r["service"] == s and is5(r)) < sum(1 for r in rows_by_day[b] if r["service"] == s and is5(r))
        for a, b in zip(span, span[1:]))]
    assert len(rising) == 1, rising
    t.append({"id": "hl_rising_service", "type": "string",
              "q": f"Which service's daily number of 5xx responses (status 500-599) went up every day from {span[0]} to {span[-1]}?",
              "expect": rising[0]})
    t.append({"id": "hl_peak_hour", "type": "string",
              "q": f"In which UTC hour of {d[4]} did service checkout handle the most requests? Answer with the hour as two digits, for example 07.",
              "expect": unique_max(Counter(r["ts"][11:13] for r in rows_by_day[d[4]] if r["service"] == "checkout"))})
    lat = [r["latency_ms"] for r in allr if r["route"] == "/api/search"]
    t.append({"id": "hl_avg_latency_route", "type": "number",
              "q": "What is the average latency_ms of all requests to route /api/search over the whole week? Give 1 decimal.",
              "expect": round(sum(lat) / len(lat), 1)})
    t.append({"id": "hl_users_502_week", "type": "number",
              "q": "How many distinct user_id values received at least one 502 response over the whole week?",
              "expect": len({r["user_id"] for r in allr if r["status"] == 502})})
    t.append({"id": "hl_busiest_day", "type": "string",
              "q": "Which date had the most requests in total, across all services? Answer as YYYY-MM-DD.",
              "expect": unique_max(Counter({x: len(rs) for x, rs in rows_by_day.items()}))})
    t.append({"id": "hl_search_5xx_hour", "type": "number",
              "q": f"On {d[5]}, how many 5xx responses (status 500-599) did service search return between 16:00:00 and 16:59:59 UTC?",
              "expect": sum(1 for r in rows_by_day[d[5]] if r["service"] == "search" and is5(r) and r["ts"][11:13] == "16")})
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=["round19", "heldout"], default="round19")
    held = ap.parse_args().set == "heldout"
    if held:
        h = HELDOUT
        rows_by_day = gen(h["seed"], [h["start"] + timedelta(days=i) for i in range(7)], h["rising"], h["busy"], h["peak"])
        out_dir, tasks_file, ts = HERE / "lens_logs_heldout" / "app", HERE / "logs_heldout_tasks.json", heldout_tasks(rows_by_day)
    else:
        rows_by_day = gen()
        out_dir, tasks_file, ts = OUT, HERE / "logs_tasks.json", tasks(rows_by_day)
    out_dir.mkdir(parents=True, exist_ok=True)
    for d, rs in rows_by_day.items():
        (out_dir / f"{d}.jsonl").write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rs))
    workload = "lens_logs_heldout" if held else "lens_logs"
    out = [{"id": x["id"], "scenario": "logs", "workload": workload, "type": x["type"], "turns": [x["q"]], "expect": x["expect"]} for x in ts]
    tasks_file.write_text(json.dumps(out, indent=2) + "\n")
    for x in out:
        print(f"{x['id']:26} {x['expect']}")
    print(sum(len(r) for r in rows_by_day.values()), "rows in", len(rows_by_day), "files")


if __name__ == "__main__":
    main()
