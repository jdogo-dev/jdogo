"""Writes lens_logs/: a week of application request logs, one JSONL file per day, and logs_tasks.json, the questions
with their answers computed here. Held out: written for the 4.4 multi-file / time-window question (2026-12-25), never
used to tune lens. Deterministic (seed 4401).

  python3 make_lens_logs.py

Questions span files (the whole week), single days and hours, the shape of "which services fail more and more over the
last seven days, and how many requests per hour". Answers are exact; the generator checks each one is unique.
"""
import json, random
from collections import Counter, defaultdict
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


def gen():
    rnd = random.Random(4401)
    rows_by_day = {}
    rid = 0
    for di, day in enumerate(DAYS):
        rows = []
        for svc, (routes, rate, n) in SERVICES.items():
            r5 = RISE.get(di, rate) if svc == "payments" else rate
            count = n + rnd.randint(-40, 40) + (90 if di == 4 else 0)  # 2026-12-22 is busier
            for _ in range(count):
                # busier in the afternoon (UTC); payments peaks at 14:00-15:59
                hour = min(23, max(0, int(rnd.gauss(15 if svc == "payments" else 13, 4))))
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


def main():
    rows_by_day = gen()
    OUT.mkdir(parents=True, exist_ok=True)
    for d, rs in rows_by_day.items():
        (OUT / f"{d}.jsonl").write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rs))
    ts = tasks(rows_by_day)
    out = [{"id": x["id"], "scenario": "logs", "workload": "lens_logs", "type": x["type"], "turns": [x["q"]], "expect": x["expect"]} for x in ts]
    (HERE / "logs_tasks.json").write_text(json.dumps(out, indent=2) + "\n")
    for x in out:
        print(f"{x['id']:26} {x['expect']}")
    print(sum(len(r) for r in rows_by_day.values()), "rows in", len(rows_by_day), "files")


if __name__ == "__main__":
    main()
