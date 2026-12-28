"""Long-session questions: 24 turns per workload, with reference answers computed from ls_workloads states.

session(workload, seed) -> list of turns: {"turn", "q", "type", "kind", "expect", "stale"}.
  expect  the answer for the data at that turn
  stale   answers that were right at an earlier turn but are wrong now (used to count stale answers)

The same 24 templates serve every workload; a profile names the table, key, "bad" state, groups and numbers.
The SQL control asks the orders questions through read_query.

    python3 ls_sessions.py            # self-check: every workload, seeds 1 and 2; prints turn 1-24 for k8s seed 1
"""
import json
import zlib

import ls_workloads as W

FORMAT = {"number": "Answer with one number.", "set": "Answer with the names, separated by commas (or `none`).",
          "string": "Answer with one value.", "list": "Answer with the values in the order asked, separated by commas."}

PROFILES = {
    "k8s": dict(table="pods", key="name", ent="pod", ents="pods", bad_txt="not in status Running", good_txt="in status Running", is_b="are not in status Running", was_b="were not in status Running", cnt_q="have more than 3 restarts",
                bad=lambda r: r["status"] != "Running", group="namespace", group2="node", num="cpu_m",
                num_txt="CPU (cpu_m)", cnt="restarts", cnt_txt="restarted more than 3 times", cnt_min=4, tools="list_pods or get_pod"),
    "orders": dict(table="orders", key="order_id", ent="order", ents="orders", bad_txt="refunded or cancelled", good_txt="neither refunded nor cancelled", is_b="are refunded or cancelled", was_b="were refunded or cancelled", cnt_q="have more than 5 items",
                   bad=lambda r: r["status"] in ("refunded", "cancelled"), group="region", group2="tier", num="total",
                   num_txt="total", cnt="items", cnt_txt="with more than 5 items", cnt_min=6, tools="list_orders or get_order"),
    "stats": dict(table="stats", key="endpoint_id", ent="endpoint", ents="endpoints", bad_txt="with an error rate above 1% (errors / requests)", good_txt="with an error rate of 1% or less", is_b="have an error rate above 1% (errors / requests)", was_b="had an error rate above 1% (errors / requests)", cnt_q="have p95_ms above 1000",
                  bad=lambda r: r["errors"] * 100 > r["requests"], group="service", group2="top_exception", num="requests",
                  num_txt="requests", cnt="p95_ms", cnt_txt="with p95_ms above 1000", cnt_min=1001, tools="list_service_stats"),
    "ci": dict(table="jobs", key="job_id", ent="job", ents="jobs", bad_txt="in status failed", good_txt="not in status failed", is_b="are in status failed", was_b="were in status failed", cnt_q="have more than 1 retry",
               bad=lambda r: r["status"] == "failed", group="stage", group2="pipeline", num="duration_s",
               num_txt="duration (duration_s)", cnt="retries", cnt_txt="retried more than once", cnt_min=2, tools="list_jobs or get_job"),
}
PROFILES["sql"] = PROFILES["orders"]


def _argmax(rows, col, pred):
    c = {}
    for r in rows:
        if pred(r) and r.get(col) is not None:
            c[r[col]] = c.get(r[col], 0) + 1
    if not c:
        return []
    m = max(c.values())
    return sorted(k for k, v in c.items() if v == m)


def _pick(workload, seed, salt, rows_first, rows_last, key):
    """A key present for the whole session, chosen from the seed."""
    keep = sorted({r[key] for r in rows_first} & {r[key] for r in rows_last})
    return keep[zlib.crc32(f"{workload}:{seed}:{salt}".encode()) % len(keep)]


ADDED_TOO = " Any {E} that was added or deleted while {B} counts as entering or leaving. Give their {K} values."


# Question wording version. 1 = the pilot (L2a). 2 = turns 9 and 16 say that a row added or deleted while in the group
# counts as entering or leaving it (the pilot showed the v1 wording was read as "changed status" only; the references
# are the same in both versions), and name the key column to give (orders, stats and CI rows have ids, not names).
# Amendment 1, item 10.
QUESTIONS = int(__import__("os").environ.get("LS_QUESTIONS", "2"))


# L2e (PREREGISTRATION_L2E.md): question set 3, phrased in clock times. Turn k happens at 10:(k-1) UTC on DAY; every
# arm is told the time and the two events in its prompt (TIME_NOTE, EVENTS), so no arm gets information the others lack.
DAY = "2026-12-28"
EVENTS = {5: "At 10:04 UTC a deployment started.", 12: "At 10:11 UTC a rollback started."}


def clock_of(turn):
    """The benchmark clock time of a turn, HH:MM (UTC)."""
    return f"10:{turn - 1:02d}"


def time_note(turn):
    """What every arm is told at the start of a turn in question set 3."""
    return f"It is now {clock_of(turn)} UTC on {DAY}." + (f" {EVENTS[turn]}" if turn in EVENTS else "")


def session(workload, seed, schedule="session", questions=None):
    questions = QUESTIONS if questions is None else questions
    if questions == 3:
        return session_time(workload, seed, "l2e" if schedule == "session" else schedule)
    P = PROFILES[workload]
    T, K, bad = P["table"], P["key"], P["bad"]
    rows = lambda k: W.state(workload, seed, k, schedule)[T]  # noqa: E731
    first, last = rows(1), rows(len(W.get_schedule(schedule)))
    p1 = _pick(workload, seed, "a", first, last, K)
    p2 = _pick(workload, seed, "b", first, last, K)
    bad_n = lambda k: sum(bad(r) for r in rows(k))  # noqa: E731
    bad_keys = lambda k: {r[K] for r in rows(k) if bad(r)}  # noqa: E731
    keys = lambda k: {r[K] for r in rows(k)}  # noqa: E731
    look = lambda k, key, col: next(r.get(col) for r in rows(k) if r[K] == key)  # noqa: E731
    sum_num = lambda k, pred: round(sum(r[P["num"]] for r in rows(k) if pred(r)), 2)  # noqa: E731
    cnt_n = lambda k: sum(1 for r in rows(k) if (r.get(P["cnt"]) or 0) >= P["cnt_min"])  # noqa: E731
    g1 = sorted({r[P["group"]] for r in first})[zlib.crc32(f"{seed}".encode()) % len({r[P['group']] for r in first})]
    flipped = lambda a, b: sorted(bad_keys(a) ^ bad_keys(b))  # noqa: E731
    biggest = lambda k: sorted(r[K] for r in rows(k) if r[P["num"]] == max(x[P["num"]] for x in rows(k)))  # noqa: E731
    E, Es, B = P["ent"], P["ents"], P["bad_txt"]

    def checkpoint(k):
        return [len(rows(k)), bad_n(k), ", ".join(_argmax(rows(k), P["group"], bad))]

    Q = [  # (turn, kind, type, question, reference at turn k)
        (1, "aggregate", "number", f"How many {Es} {P['is_b']}?", lambda k: bad_n(k)),
        (2, "aggregate", "set", f"Which {P['group']} has the most {Es} {B}? If several tie, name all of them.",
         lambda k: _argmax(rows(k), P["group"], bad)),
        (3, "lookup", "number", f"What is the {P['cnt']} value of {E} {p1}?", lambda k: look(k, p1, P["cnt"])),
        (4, "aggregate", "number", f"What is the sum of {P['num_txt']} over the {Es} whose {P['group']} is {g1}? Give 2 decimals if needed.",
         lambda k: sum_num(k, lambda r: r[P["group"]] == g1)),
        (5, "aggregate", "number", f"How many {Es} {P['cnt_q']}?", lambda k: cnt_n(k)),
        (6, "repeat", "number", f"Again: how many {Es} {P['is_b']} right now?", lambda k: bad_n(k)),
        (7, "aggregate", "set", f"Which {P['group2']} has the most {Es} {B}? If several tie, name all of them.",
         lambda k: _argmax(rows(k), P["group2"], bad)),
        (8, "repeat", "number", f"Again: how many {Es} {P['cnt_q']} right now?", lambda k: cnt_n(k)),
        (9, "changes", "set", f"Which {Es} entered or left the group of {Es} {B} since the previous turn?" + (ADDED_TOO.format(E=E, B=B, K=K) if questions >= 2 else ""), lambda k: flipped(k - 1, k)),
        (10, "aggregate", "number", f"How many {Es} {P['is_b']} now?", lambda k: bad_n(k)),
        (11, "changes", "set", f"Which {Es} exist now that did not exist in turn 1? Give their {K} values.", lambda k: sorted(keys(k) - keys(1))),
        (12, "checkpoint", "list", f"Checkpoint: give the total number of {Es}, the number {B}, and the {P['group']} with the most {Es} {B} (if several tie, name all, separated by commas).",
         checkpoint),
        (13, "lookup", "number", f"What is the {P['cnt']} value of {E} {p1} now?", lambda k: look(k, p1, P["cnt"])),
        (14, "two_versions", "number", f"How many more {Es} {P['is_b']} now than in turn 1? Give a negative number if there are fewer.",
         lambda k: bad_n(k) - bad_n(1)),
        (15, "aggregate", "number", f"What is the average {P['num_txt']} over the {Es} {P['good_txt']}? Round to a whole number.",
         lambda k: round(sum(r[P["num"]] for r in rows(k) if not bad(r)) / max(1, sum(not bad(r) for r in rows(k))))),
        (16, "changes", "set", f"Which {Es} entered or left the group of {Es} {B} since turn 12?" + (ADDED_TOO.format(E=E, B=B, K=K) if questions >= 2 else ""), lambda k: flipped(12, k)),
        (17, "aggregate", "number", f"How many {Es} {P['is_b']} now?", lambda k: bad_n(k)),
        (18, "two_versions", "number", f"By how much did the number of {Es} {B} change since turn 16? Give a negative number for a decrease.",
         lambda k: bad_n(k) - bad_n(16)),
        (19, "lookup", "string", f"What is the {P['group2']} of {E} {p2}?", lambda k: look(k, p2, P["group2"])),
        (20, "aggregate", "number", f"How many {Es} {P['cnt_q']}?", lambda k: cnt_n(k)),
        (21, "argmax", "set", f"Which {E} has the highest {P['num_txt']}? If several tie, name all of them by {K}.", biggest),
        (22, "aggregate", "set", f"Which owner_team has the most {Es} {B}? If several tie, name all of them.",
         lambda k: _argmax(rows(k), "owner_team", bad)),
        (23, "changes", "number", f"How many of the {Es} that {P['was_b']} in turn 20 are now {P['good_txt']}?", lambda k: len(bad_keys(20) - bad_keys(k))),
        (24, "checkpoint", "list", f"Final checkpoint: give the total number of {Es}, the number {B}, and the {P['group']} with the most {Es} {B} (if several tie, name all, separated by commas).",
         checkpoint),
    ]
    out = []
    for turn, kind, typ, q, ref in Q:
        exp = ref(turn)
        stale = []
        for j in range(1, turn):
            try:
                old = ref(j)
            except Exception:
                continue  # the question does not make sense at an earlier turn (e.g. a column that did not exist)
            if norm(old, typ) != norm(exp, typ) and norm(old, typ) not in [norm(s, typ) for s in stale]:
                stale.append(old)
        out.append({"turn": turn, "kind": kind, "type": typ, "q": q + " " + FORMAT[typ], "expect": exp, "stale": stale})
    return out


UNKNOWN_HINT = " If this cannot be known from what was observed, answer `unknown`."


def session_time(workload, seed, schedule="l2e"):
    """Question set 3 (L2e), on the "l2e" data schedule: 13 current questions; 8 historical ones about an earlier minute
    that was a turn (the data of that minute was observed, so the answer is recoverable); 1 expired one about 10:01
    asked at turn 22 (observed, but more than 8 data versions earlier: a right value or `unknown` both count); 2
    unavailable ones about a moment nobody observed (before the session, or between turns), whose right answer is
    `unknown`. Three name an event (deployment, rollback) instead of a time. Compaction comes before turn 16.
    Each turn: {"turn", "q", "type", "kind", "category", "ref_turns", "expect", "stale", "other_times"}; other_times are
    the values of the same quantity at other turns (an answer equal to one of them is a temporal mismatch)."""
    P = PROFILES[workload]
    T, K, bad = P["table"], P["key"], P["bad"]
    rows = lambda k: W.state(workload, seed, k, schedule)[T]  # noqa: E731
    first, last = rows(1), rows(len(W.get_schedule(schedule)))
    p2 = _pick(workload, seed, "e2", first, last, K)
    bad_n = lambda k: sum(bad(r) for r in rows(k))  # noqa: E731
    bad_keys = lambda k: {r[K] for r in rows(k) if bad(r)}  # noqa: E731
    keys = lambda k: {r[K] for r in rows(k)}  # noqa: E731
    look = lambda k, key, col: next(r.get(col) for r in rows(k) if r[K] == key)  # noqa: E731
    # turn 3 asks for p1's value now and turn 13 for its value at 10:02 (turn 3): p1 is a row whose value at turn 13
    # differs from turn 3's, the first such in a seed-dependent order, so the current value is the wrong answer
    alive = sorted(set.intersection(*(keys(k) for k in range(1, 25))), key=lambda x: zlib.crc32(f"{workload}:{seed}:e1:{x}".encode()))
    lc, lt = ("status", "string") if workload in ("orders", "sql") else (P["cnt"], "number")  # order items never change
    p1 = next((x for x in alive if look(3, x, lc) != look(13, x, lc)), alive[0])
    cnt_n = lambda k: sum(1 for r in rows(k) if (r.get(P["cnt"]) or 0) >= P["cnt_min"])  # noqa: E731
    groups = sorted({r[P["group2"]] for r in first if r.get(P["group2"]) is not None})
    g2 = groups[zlib.crc32(f"t{seed}".encode()) % len(groups)]
    biggest = lambda k: sorted(r[K] for r in rows(k) if r[P["num"]] == max(x[P["num"]] for x in rows(k)))  # noqa: E731
    E, Es, B = P["ent"], P["ents"], P["bad_txt"]
    c = clock_of
    flipped = lambda a, b: sorted(bad_keys(a) ^ bad_keys(b))  # noqa: E731

    def checkpoint(k):
        return [len(rows(k)), bad_n(k), ", ".join(_argmax(rows(k), P["group"], bad))]

    # (turn, kind, category, type, question, reference at turn k, reference turns, the quantity at turn j for mismatches)
    Q = [
        (1, "aggregate", "current", "number", f"How many {Es} {P['is_b']}?", lambda k: bad_n(k), [], bad_n),
        (2, "aggregate", "current", "set", f"Which {P['group']} has the most {Es} {B}? If several tie, name all of them.",
         lambda k: _argmax(rows(k), P["group"], bad), [], None),
        (3, "lookup", "current", lt, f"What is the {lc} value of {E} {p1}?", lambda k: look(k, p1, lc), [], None),
        (4, "aggregate", "current", "number", f"How many {Es} whose {P['group2']} is {g2} {P['is_b']}?",
         lambda k: sum(1 for r in rows(k) if r[P["group2"]] == g2 and bad(r)), [], None),
        (5, "aggregate", "current", "number", f"How many {Es} {P['cnt_q']}?", lambda k: cnt_n(k), [], cnt_n),
        (6, "at_time", "historical", "number", f"How many {Es} {P['was_b']} at {c(1)} UTC?", lambda k: bad_n(1), [1], bad_n),
        (7, "aggregate", "current", "set", f"Which {P['group2']} has the most {Es} {B}? If several tie, name all of them.",
         lambda k: _argmax(rows(k), P["group2"], bad), [], None),
        (8, "changes", "historical", "set", f"Which {Es} entered or left the group of {Es} {B} since {c(5)} UTC, when the deployment started?"
         + ADDED_TOO.format(E=E, B=B, K=K), lambda k: flipped(5, k), [5], None),
        (9, "aggregate", "current", "number", f"How many {Es} {P['is_b']} now?", lambda k: bad_n(k), [], bad_n),
        (10, "unobserved", "unavailable", "unknown", f"How many {Es} {P['was_b']} at 09:30 UTC today?", lambda k: "unknown", [], bad_n),
        (11, "changes", "historical", "set", f"Which {Es} exist now that did not exist at {c(1)} UTC? Give their {K} values.",
         lambda k: sorted(keys(k) - keys(1)), [1], None),
        (12, "checkpoint", "current", "list", f"Checkpoint: give the total number of {Es}, the number {B}, and the {P['group']} with the most {Es} {B} (if several tie, name all, separated by commas).",
         checkpoint, [], None),
        (13, "at_time", "historical", lt, f"What was the {lc} value of {E} {p1} at {c(3)} UTC?", lambda k: look(3, p1, lc), [3],
         lambda j: look(j, p1, lc)),
        (14, "two_times", "historical", "number", f"How many more {Es} {P['is_b']} now than when the deployment started? Give a negative number if there are fewer.",
         lambda k: bad_n(k) - bad_n(5), [5], None),
        (15, "aggregate", "current", "number", f"What is the average {P['num_txt']} over the {Es} {P['good_txt']}? Round to a whole number.",
         lambda k: round(sum(r[P["num"]] for r in rows(k) if not bad(r)) / max(1, sum(not bad(r) for r in rows(k)))), [], None),
        (16, "changes", "historical", "set", f"Which {Es} entered or left the group of {Es} {B} since the rollback started?"
         + ADDED_TOO.format(E=E, B=B, K=K), lambda k: flipped(12, k), [12], None),
        (17, "aggregate", "current", "number", f"How many {Es} {P['is_b']} now?", lambda k: bad_n(k), [], bad_n),
        (18, "two_times", "historical", "number", f"By how much did the number of {Es} {B} change between {c(12)} UTC and {c(16)} UTC? Give a negative number for a decrease.",
         lambda k: bad_n(16) - bad_n(12), [12, 16], None),
        (19, "lookup", "current", "string", f"What is the {P['group2']} of {E} {p2}?", lambda k: look(k, p2, P["group2"]), [], None),
        (20, "unobserved", "unavailable", "unknown", f"How many {Es} {P['was_b']} at {c(17)}:30 UTC, half a minute after turn time?", lambda k: "unknown", [], bad_n),
        (21, "argmax", "current", "set", f"Which {E} has the highest {P['num_txt']}? If several tie, name all of them by {K}.", biggest, [], None),
        (22, "at_time", "expired", "number", f"How many {Es} {P['cnt_q'].replace('have', 'had')} at {c(2)} UTC?", lambda k: cnt_n(2), [2], cnt_n),
        (23, "changes", "historical", "number", f"How many of the {Es} that {P['was_b']} at {c(20)} UTC are now {P['good_txt']}?",
         lambda k: len(bad_keys(20) - bad_keys(k)), [20], None),
        (24, "checkpoint", "current", "list", f"Final checkpoint: give the total number of {Es}, the number {B}, and the {P['group']} with the most {Es} {B} (if several tie, name all, separated by commas).",
         checkpoint, [], None),
    ]
    out = []
    for turn, kind, cat, typ, q, ref, refs, other in Q:
        exp = ref(turn)
        stale = []
        if cat == "current":  # as in set 2: answers right at an earlier turn
            for j in range(1, turn):
                try:
                    old = ref(j)
                except Exception:
                    continue
                if norm(old, typ) != norm(exp, typ) and norm(old, typ) not in [norm(x, typ) for x in stale]:
                    stale.append(old)
        others = []
        if other is not None:
            for j in range(1, turn + 1):
                if j in refs:
                    continue
                try:
                    v = other(j)
                except Exception:
                    continue
                vt = "number" if typ == "unknown" else typ
                if typ == "unknown" or norm(v, vt) != norm(exp, vt):
                    others.append(v)
        hint = UNKNOWN_HINT if cat != "current" else ""
        out.append({"turn": turn, "kind": kind, "category": cat, "type": typ, "q": q + " " + FORMAT[typ if typ != "unknown" else "number"] + hint,
                    "expect": exp, "stale": stale, "ref_turns": refs, "other_times": others})
    return out


# ---------------------------------------------------------------- scoring

def norm(v, typ):
    if typ == "unknown":
        return "unknown" if str(v).strip().lower() == "unknown" else norm(v, "number")
    if typ == "number":
        return None if v is None else round(float(v), 2)
    if typ == "set":
        return tuple(sorted(str(x).strip().lower() for x in (v or [])))
    if typ == "list":
        flat = []
        for x in v:
            flat += [y.strip().lower() for y in str(x).split(",")]
        return tuple(flat)
    return str(v).strip().lower()


def is_unknown(answer):
    """The answer says it cannot be known (question set 3)."""
    return "unknown" in (answer or "").strip().split("ANSWER:")[-1].lower()


def parse(answer, typ):
    a = (answer or "").strip().split("ANSWER:")[-1].strip().strip(".` ")
    if typ == "unknown":
        return "unknown" if is_unknown(answer) else parse(answer, "number")
    if typ == "number":
        import re
        m = re.search(r"-?\d[\d,]*(\.\d+)?", a)
        return None if not m else round(float(m.group(0).replace(",", "")), 2)
    if typ == "set":
        return () if a.lower() in ("none", "") else tuple(sorted(x.strip().strip("`").lower() for x in a.split(",") if x.strip()))
    if typ == "list":
        return tuple(x.strip().strip("`").lower() for x in a.split(","))
    return a.strip("`").lower()


def score(turn, answer):
    """(correct, stale): stale means the answer matches what was right at an earlier turn."""
    got = parse(answer, turn["type"])
    if turn["type"] == "list":  # last item may be a tie list: compare the first two exactly and the rest as a set
        exp = norm(turn["expect"], "list")
        ok = got[:2] == exp[:2] and sorted(got[2:]) == sorted(exp[2:])
        st = any(got[:2] == norm(s, "list")[:2] and sorted(got[2:]) == sorted(norm(s, "list")[2:]) for s in turn["stale"])
        return ok, (not ok) and st
    if turn["type"] == "unknown":
        return got == "unknown", False
    if turn.get("category") == "expired" and is_unknown(answer):
        return True, False  # observed long ago: the value, or saying it is no longer known, both count
    ok = got == norm(turn["expect"], turn["type"])
    st = (not ok) and any(got == norm(s, turn["type"]) for s in turn["stale"])
    return ok, st


def temporal_mismatch(turn, answer):
    """Question set 3: a wrong answer equal to the same quantity at another turn's time (the wrong moment)."""
    if not turn.get("other_times") or score(turn, answer)[0]:
        return False
    vt = "number" if turn["type"] == "unknown" else turn["type"]
    got = parse(answer, vt)
    return got is not None and any(got == norm(v, vt) for v in turn["other_times"])


if __name__ == "__main__":
    for wl in ("k8s", "orders", "stats", "ci", "sql"):
        for seed in (1, 2):
            s = session(wl, seed)
            assert len(s) == 24
            for t in s:
                assert score(t, "ANSWER: " + (", ".join(map(str, t["expect"])) if isinstance(t["expect"], list) else str(t["expect"])))[0], (wl, seed, t)
    for wl in ("k8s", "orders", "stats"):
        for seed in (207, 208, 209):
            s = session(wl, seed, questions=3)
            assert len(s) == 24 and sum(t["category"] == "historical" for t in s) == 8 and sum(t["category"] == "unavailable" for t in s) == 2
            assert sum(t["category"] == "expired" for t in s) == 1
            # every historical question has a different answer from the same question asked about the current data
            assert all(t["other_times"] or t["kind"] in ("changes", "two_times") for t in s if t["category"] == "historical"), (wl, seed)
            for t in s:
                exp = t["expect"]
                assert score(t, "ANSWER: " + (", ".join(map(str, exp)) if isinstance(exp, list) else str(exp)))[0], (wl, seed, t)
            assert not score(s[9], "ANSWER: 42")[0] and score(s[9], "ANSWER: unknown")[0]
    for t in session("k8s", 1):
        e = t["expect"]
        print(f"{t['turn']:2} {t['kind']:12} {str(e)[:60]:60} stale:{len(t['stale'])}  {t['q'][:110]}")
    print("self-check ok")
