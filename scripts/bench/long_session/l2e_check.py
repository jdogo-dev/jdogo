#!/usr/bin/env python3
"""L2e temporal correctness (PREREGISTRATION_L2E.md section 7), no model. For every D4 session:

1. Substitutions. Every jdogo_ctx answer that came from a time-addressed snapshot (`at`, diff `from`/`to`, or a
   checkpoint label) is recomputed from the generator's rows at the turn whose data that snapshot holds, with an
   independent store of the frozen D0 build (l2d_ref.js). The turn is the one the answer's own `observed_at` names
   (minute m -> turn m + 1), or, for label and version selectors, the turn the proxy first sent that version. A
   mismatch, an `exact` answer whose observed_at differs from the asked time, a `last_observed_before` answer whose
   observation is after the asked time or has a later observation of the same tool before it, or an answer at a time
   the source was never observed, is an incorrect historical substitution (gate: zero).
2. Refusals. NOT_OBSERVED_AT and BEFORE_FIRST_OBSERVATION must be true of the tool log: no observation of that tool at
   that instant (resp. before it). A false one is a false refusal (reported; not a substitution).
3. Storage. Every op=history answer lists at most 8 retained versions, and the proxy's bytesInUse stays within its
   byte limit (64 MiB default) (gate: zero violations).
4. Clock. The proxy's observation times are the benchmark's turn times (T0 + (turn - 1) min).

    python3 l2e_check.py l2e          # writes results/l2/<phase>/l2e_check.json
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

os.environ.setdefault("LS_SCALE", "0.27")
import ls_workloads as W  # noqa: E402
from l2_proxy_check import TABLE  # noqa: E402
from l2c_check import VERSION_SEEN, norm_answer, reference  # noqa: E402

HERE = Path(__file__).resolve().parent
T0 = datetime(2026, 12, 28, 10, 0, tzinfo=timezone.utc).timestamp()
MAX_VERSIONS = 8
MAX_BYTES = 64 * 1024 * 1024
REFUSAL = re.compile(r"^(?:(from|to): )?(NOT_OBSERVED_AT|NOT_RETAINED|BEFORE_FIRST_OBSERVATION|IN_THE_FUTURE|UNKNOWN_LABEL|"
                     r"UNKNOWN_VERSION|BAD_TIME|BAD_SELECTOR|BAD_LABEL|CONFLICTING_FRESHNESS_REQUEST)")
SELECTORS = ("at", "from", "to")


def secs(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()


def turn_at(iso):
    """The turn whose clock is this instant, or None when it is not a turn time."""
    d = secs(iso) - T0
    return int(d // 60) + 1 if d >= 0 and d % 60 == 0 else None


def source_of(e, cards):
    """The source tool behind a jdogo_ctx call: from its answer, else from the handle's card."""
    m = re.search(r'"source":"(\w+)"', e.get("text") or "") or re.search(r"\((\w+)\)", e.get("text") or "")
    if m and m.group(1) in TABLE:
        return m.group(1)
    return cards.get((e.get("args") or {}).get("handle"))


def store_evidence(rec):
    """{(tool, version): turn} for versions the proxy's own store proves were fetched at a turn: a retained version whose
    createdAt is that turn's time and whose rows equal the reference at that turn, or an evicted one whose eviction
    record lists that turn's time (L2e Amendment 2)."""
    from l1_replay import canon
    run_dir = Path(rec["run_dir"].replace("~", os.environ["HOME"], 1))
    ev = {}
    for f in (run_dir / "jdogo-context").glob("*.json"):
        d = json.loads(f.read_text())
        tool = d.get("tool")
        if tool not in TABLE:
            continue
        wl, table = TABLE[tool]
        for v, body in d.get("versions", []):
            k = round((body.get("createdAt", 0) / 1000 - T0) / 60) + 1
            if 1 <= k <= 24 and body.get("createdAt") == int((T0 + (k - 1) * 60) * 1000) and \
                    canon(body.get("rows") or []) == canon(W.state(wl, rec["seed"], k, rec.get("schedule", "l2e"))[table]):
                ev[(tool, v)] = k
        for x in d.get("evicted", []):
            for ms in x.get("observations") or []:
                k = round((ms / 1000 - T0) / 60) + 1
                if ms == int((T0 + (k - 1) * 60) * 1000):
                    ev.setdefault((tool, x.get("version")), k)
    return ev


def observations(rec, log):
    """{tool: set(turns)}: turns at which the source was read (a whole-table call, a labelled refresh, or a refresh
    under an error reply that the proxy's store corroborates)."""
    seen = {}
    evidence = None
    for t in rec["turns"]:
        for e in log[t["log_from"]:t["log_to"]]:
            tool = e.get("tool")
            em = re.match(r"jdogo_\w+ error on ctx_[0-9a-f]{16} \(v(\d+)\)", e.get("text") or "") if tool == "jdogo_ctx" else None
            if em:
                evidence = store_evidence(rec) if evidence is None else evidence
                for (src, v), k in evidence.items():
                    if v == int(em.group(1)) and k == t["turn"]:
                        seen.setdefault(src, set()).add(t["turn"])
                continue
            if tool in TABLE and not e.get("virtual"):
                seen.setdefault(tool, set()).add(t["turn"])
            elif tool == "jdogo_ctx":
                m = re.search(r'"status":"refreshed",(?:"version":\d+,)?"source":"(\w+)"', e.get("text") or "") or \
                    re.match(r"\s*Freshness: refreshed, v\d+ of (\w+)", e.get("text") or "")
                if m:
                    seen.setdefault(m.group(1), set()).add(t["turn"])
    return seen


def notes_of(text):
    """The proxy's temporal resolution note(s) from an answer: {"": note} or {"from": note, "to": note}. JSON answers
    carry it as a field; text answers (slice, diff, snapshot) at the end of their first, "Freshness:", line."""
    t = text.lstrip()
    note = None
    try:
        if t.startswith("{"):
            note = json.loads(t).get("temporal")
        elif t.startswith("Freshness:"):
            first = t.split("\n", 1)[0]
            k = first.find(' {"temporal":')
            note = json.loads(first[k + 1:]).get("temporal") if k >= 0 else None
    except json.JSONDecodeError:
        note = None
    if not note:
        return {}
    return {k: note[k] for k in ("from", "to") if k in note} or {"": note}


def main(phase):
    out = []
    base = HERE / "results" / "l2" / phase
    exf = base / "excluded.json"
    excluded = {(x["arm"], x["workload"], x["seed"], x["started"]) for x in json.loads(exf.read_text())} if exf.exists() else set()
    for line in (base / "sessions.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if rec["arm"] != "D4" or (rec["arm"], rec["workload"], rec["seed"], rec.get("started")) in excluded:
            continue
        run_dir = Path(rec["run_dir"].replace("~", str(Path.home()), 1))
        log = [json.loads(x) for x in (run_dir / "tool_log.jsonl").read_text().splitlines() if x.strip()]
        sched = rec.get("schedule", "l2e")
        obs = observations(rec, log)
        cards, turn_of = {}, {}
        res = {"model": rec["model"], "workload": rec["workload"], "seed": rec["seed"], "temporal_calls": 0, "answered": 0,
               "checked": 0, "substitutions": [], "refusals": {}, "false_refusals": [], "history_calls": 0, "checkpoints": 0,
               "storage_violations": [], "by_class": {}}
        jobs = []
        for t in rec["turns"]:
            for e in log[t["log_from"]:t["log_to"]]:
                text = e.get("text") or ""
                for rx in VERSION_SEEN:
                    m = rx.search(text)
                    if m:
                        turn_of.setdefault((m.group(2), int(m.group(1))), t["turn"])
                        h = re.search(r"ctx_[0-9a-f]{16}", text)
                        if h:
                            cards[h.group(0)] = m.group(2)
                if e.get("tool") != "jdogo_ctx":
                    continue
                a = e.get("args") or {}
                op = a.get("op")
                if op == "history":
                    res["history_calls"] += 1
                    kept = [ln for ln in text.splitlines() if re.match(r"\s*v\d+: observed", ln) and "evicted" not in ln]
                    if len(kept) > MAX_VERSIONS:
                        res["storage_violations"].append({"turn": t["turn"], "retained": len(kept)})
                    continue
                if op == "checkpoint":
                    res["checkpoints"] += 1
                    continue
                if not any(a.get(x) is not None for x in SELECTORS):
                    continue
                res["temporal_calls"] += 1
                tool = source_of(e, cards)
                ref = REFUSAL.match(text)
                if ref:
                    code = ref.group(2)
                    res["refusals"][code] = res["refusals"].get(code, 0) + 1
                    side = ref.group(1) or "at"
                    sel = a.get(side) or {}
                    when = sel.get("as_of") if isinstance(sel, dict) else None
                    if code == "NOT_OBSERVED_AT" and when and tool:
                        k = turn_at(when)
                        if k is not None and k in obs.get(tool, set()):
                            res["false_refusals"].append({"turn": t["turn"], "code": code, "as_of": when})
                    if code == "BEFORE_FIRST_OBSERVATION" and when and tool and obs.get(tool):
                        if secs(when) >= T0 + (min(obs[tool]) - 1) * 60:
                            res["false_refusals"].append({"turn": t["turn"], "code": code, "as_of": when})
                    continue
                if text.startswith("{") and '"isError"' in text or not tool:
                    continue
                res["answered"] += 1
                notes = notes_of(text)
                table = TABLE[tool]
                versions = []
                for side, note in (notes.items() if op != "diff" else [(s, notes.get(s)) for s in ("from", "to")]):
                    if op == "diff" and note is None:  # this side was not time-addressed: the current version at this turn
                        versions.append(W.state(table[0], rec["seed"], t["turn"], sched)[table[1]])
                        continue
                    cls = note.get("class")
                    res["by_class"][cls or "label_or_version"] = res["by_class"].get(cls or "label_or_version", 0) + 1
                    sel = note.get("selector") or {}
                    if note.get("observed_at"):
                        k = turn_at(note["observed_at"])
                        bad = None
                        if k is None or k not in obs.get(tool, set()):
                            bad = "observed_at is not an observation of this source"
                        elif cls == "exact" and sel.get("as_of") and abs(secs(sel["as_of"]) - secs(note["observed_at"])) > int((a.get(side if side else "at") or {}).get("tolerance_seconds") or 0):
                            bad = "exact answer from another time"
                        elif cls == "last_observed_before" and sel.get("as_of"):
                            later = [j for j in obs.get(tool, set()) if k < j and T0 + (j - 1) * 60 <= secs(sel["as_of"])]
                            if secs(note["observed_at"]) > secs(sel["as_of"]) or later:
                                bad = "not the last observation before the asked time"
                        if bad:
                            res["substitutions"].append({"turn": t["turn"], "why": bad, "note": note})
                            continue
                    else:
                        mv = re.match(r"v(\d+)", note.get("resolved") or "")
                        k = turn_of.get((tool, int(mv.group(1)))) if mv else None
                    if k is None:
                        continue
                    versions.append(W.state(table[0], rec["seed"], k, sched)[table[1]])
                if versions and (op != "diff" or len(versions) == 2):
                    args = {x: v for x, v in a.items() if x not in SELECTORS + ("freshness", "max_age_seconds", "version", "label")}
                    jobs.append(((tool, versions, args), text, op, t["turn"]))
        for (_, text, op, turn), want in zip(jobs, reference([j for j, *_ in jobs])):
            res["checked"] += 1
            if want["isError"] or norm_answer(text, op) != norm_answer(want["text"], op):
                res["substitutions"].append({"turn": turn, "why": "data differs from the snapshot's turn", "op": op,
                                             "got": norm_answer(text, op)[:200], "want": norm_answer(want["text"], op)[:200]})
        fresh = rec.get("proxy_freshness") or {}
        biu = (fresh.get("temporal") or {}).get("bytesInUse")
        res["bytes_in_use"] = biu
        if biu is not None and biu > MAX_BYTES:
            res["storage_violations"].append({"bytes_in_use": biu})
        out.append(res)
        print(rec["workload"], rec["seed"], "temporal calls", res["temporal_calls"], "answered", res["answered"], "checked", res["checked"],
              "substitutions", len(res["substitutions"]), "refusals", res["refusals"], "false refusals", len(res["false_refusals"]),
              "history", res["history_calls"], "checkpoints", res["checkpoints"], "storage violations", len(res["storage_violations"]),
              "bytesInUse", biu)
    (base / "l2e_check.json").write_text(json.dumps(out, indent=1))
    subs = sum(len(r["substitutions"]) for r in out)
    stor = sum(len(r["storage_violations"]) for r in out)
    print(f"{len(out)} D4 sessions; incorrect historical substitutions: {subs}; storage violations: {stor}; "
          f"false refusals: {sum(len(r['false_refusals']) for r in out)}")
    return 1 if subs or stor else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
