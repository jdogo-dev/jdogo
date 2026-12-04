import json
import math
import re
import unicodedata

def _norm(s: str) -> str:
    if s is None:
        return ""
    s = str(s)
    s = unicodedata.normalize("NFC", s).strip()
    s = re.sub(r"^```\w*\n?|```$", "", s).strip()          # code fences
    s = re.sub(r"^(answer|final answer)\s*[:=]\s*", "", s, flags=re.I)
    # Strip markdown bold/italic
    s = re.sub(r"[*`]", "", s)
    return s.strip().strip('"\'').rstrip(".").strip()

def _num(s: str):
    s = _norm(s).replace(",", "").replace("$", "").replace("€", "").replace("£", "")
    return float(s) if re.fullmatch(r"[-+]?\d+(\.\d+)?([eE][-+]?\d+)?", s) else None

def _extract_number(ans):
    if ans is None:
        return None
    t = re.sub(r"[*`$€£]", "", str(ans))
    # 1. the last Count: N line
    m = list(re.finditer(r"\bcount\s*[:=]\s*(-?[\d,]+(?:\.\d+)?)\b", t, re.I))
    if m:
        try:
            return float(m[-1].group(1).replace(",", ""))
        except ValueError:
            pass
    # 2. the whole answer, if it is a bare number (after _norm)
    v = _num(t)
    if v is not None:
        return v
    # 3. the last non-empty line, if it is a bare number, or a phrase like = 15, is 15. or Total: 15
    lines = [line.strip() for line in t.splitlines() if line.strip()]
    if lines:
        last = lines[-1]
        v_last = _num(last)
        if v_last is not None:
            return v_last
        m_last = re.search(r"(?:=|\bis|:)\s*[$€£]?\s*(-?[\d,]+(?:\.\d+)?)\.?\s*$", last, re.I)
        if m_last:
            try:
                return float(m_last.group(1).replace(",", ""))
            except ValueError:
                pass
    # 4. otherwise wrong
    return None

def int_exact(ans, exp):
    v = _extract_number(ans)
    if v is not None:
        try:
            return v == int(exp)
        except (ValueError, TypeError):
            return False
    return False

def number_tol(ans, exp, rel=1e-4, abs_=0.01):
    v = _extract_number(ans)
    if v is None:
        return False
    try:
        e = float(exp)
        return abs(v - e) <= abs_ or abs(v - e) <= rel * abs(e)
    except (ValueError, TypeError):
        return False

def _shape(s: str) -> str:
    return re.sub(r"[A-Za-z]", "A", re.sub(r"\d", "9", s))

def string_exact(ans, exp):
    if ans is None or exp is None:
        return False
    # 1. Exact match after normalising
    if _norm(ans).casefold() == str(exp).casefold():
        return True
    t = re.sub(r"[*`]", "", str(ans))
    lines = [line.strip() for line in t.splitlines() if line.strip()]
    if not lines:
        return False
    last = lines[-1]
    exp_s = str(exp)
    # 2. If expected value contains a digit (an ID such as ORD-5032)
    if any(c.isdigit() for c in exp_s):
        target_shape = _shape(exp_s)
        tokens = [re.sub(r"^[^\w]+|[^\w]+$", "", w) for w in last.split()]
        candidates = {tok for tok in tokens if _shape(tok) == target_shape}
        return candidates == {exp_s}
    # 3. Otherwise, check if last line matches \bis\s+"?(.+?)"?\.?\s*$
    else:
        m = re.search(r"\bis\s+\"?(.+?)\"?\.?\s*$", last, re.I)
        if m:
            return _norm(m.group(1)).casefold() == exp_s.casefold()
    return False

def yes_no(ans, exp):
    return _norm(ans).casefold() in ({"yes"} if str(exp).casefold() == "yes" else {"no", "none"})

def _json(ans):
    try:
        return json.loads(_norm(ans))
    except Exception:
        return None

def id_set(ans, exp):
    a = _json(ans)
    return isinstance(a, list) and {str(x) for x in a} == {str(x) for x in exp}

def id_list_ordered(ans, exp):
    a = _json(ans)
    return isinstance(a, list) and [str(x) for x in a] == [str(x) for x in exp]

def tuple_exact(ans, exp, tol=1e-6):
    p = [x.strip() for x in _norm(ans).split(",")]
    return len(p) == len(exp) and all(_num(a) is not None and abs(_num(a) - e) <= tol for a, e in zip(p, exp))

def _canon(v):
    if isinstance(v, float) and v.is_integer():
        return int(v)
    if isinstance(v, dict):
        return {k: _canon(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_canon(x) for x in v]
    return v

def json_rows(ans, exp_rows, key="id"):
    text = _norm(ans)
    rows = _json(text)
    if rows is None:  # JSON lines
        try:
            rows = [json.loads(l) for l in text.splitlines() if l.strip()]
        except Exception:
            return False
    if isinstance(rows, dict):
        rows = [rows]
    if not isinstance(rows, list):
        return False
    a = sorted((_canon(r) for r in rows), key=lambda r: str(r.get(key) if isinstance(r, dict) else r))
    e = sorted((_canon(r) for r in exp_rows), key=lambda r: str(r.get(key) if isinstance(r, dict) else r))
    return a == e

def score_list_answer(actual_text, expected):
    """
    Scores list answers as unordered sets (R3).
    Whitespace-trimmed, case-insensitive, quotes/markdown-stripped.
    Every required item present, zero extra items.
    """
    if actual_text is None or expected is None:
        return False
    exp_items = {s.strip().strip('"\'').casefold() for s in re.split(r"[\n,]+", str(expected)) if s.strip()}
    
    t = str(actual_text).strip()
    t = re.sub(r"^```\w*\n?|```$", "", t).strip()
    
    tokens = []
    for line in t.splitlines():
        line = line.strip()
        if not line:
            continue
        line = re.sub(r"^[-*•]\s+", "", line)
        line = re.sub(r"^\d+\.\s*", "", line)
        for part in line.split(","):
            p = re.sub(r"[*`]", "", part).strip().strip('"\'').rstrip(".").strip()
            if p:
                tokens.append(p.casefold())
    act_items = set(tokens)
    return act_items == exp_items

def score_e7_numeric(actual_text, expected, item_id=None):
    """
    Numeric scoring rules per E7 review condition 3:
    - Accept when answer equals expected value rounded to answer's own decimals (>= 1 decimal),
      or within 0.5% relative error, or within 0.01 absolute error.
    - e7_hrd_02: accept 60, 60% or 0.6.
    - e7_hrd_07: accept 2.94 (±0.015), 373:127, 373/127, or 373 to 127.
    """
    if actual_text is None or expected is None:
        return False

    # Special case: e7_hrd_02
    if item_id == "e7_hrd_02":
        t = str(actual_text).strip().lower()
        if re.search(r"\b(60(?:\.0+)?%?|0\.6(?:0+)?)\b", t):
            return True
        v = _extract_number(t)
        if v is not None:
            if abs(v - 60.0) <= 0.1 or abs(v - 0.6) <= 0.01:
                return True
        return False

    # Special case: e7_hrd_07
    if item_id == "e7_hrd_07":
        t = str(actual_text).strip().lower()
        if re.search(r"\b(2\.9[345]|373\s*[:/]\s*127|373\s+to\s+127)\b", t):
            return True
        v = _extract_number(t)
        if v is not None:
            if abs(v - 2.94) <= 0.015 or abs(v - (373.0 / 127.0)) <= 0.015:
                return True
        return False

    v = _extract_number(actual_text)
    if v is None:
        return False

    try:
        e = float(str(expected).replace("%", "").strip())
    except (ValueError, TypeError):
        return False

    # Exact integer match
    exp_s = str(expected).strip()
    if "." not in exp_s and ("e" not in exp_s.lower()):
        try:
            if v == int(e):
                return True
        except (ValueError, TypeError):
            pass

    # Exact or 0.01 absolute match
    if abs(v - e) <= 0.01:
        return True

    # Derived values check: avg, median, percentage, ratio
    is_derived = (
        (item_id and (item_id.startswith("e7_avg_") or "avg" in item_id))
        or item_id in ("e7_hrd_04", "e7_hrd_02", "e7_hrd_07")
    )
    if is_derived and e != 0 and abs(v - e) <= 0.005 * abs(e):
        return True

    # Answer equals expected rounded to answer's own decimals (>= 1 decimal)
    m = re.search(r"[-+]?\d+\.(\d+)", str(actual_text))
    if m:
        k = len(m.group(1))
        if k >= 1:
            if abs(round(e, k) - v) < 1e-6:
                return True

    return False

def score_e7_answer(actual_text, expected, is_list=False, item_id=None):
    """
    Unified E7 scorer for all item types.
    """
    if actual_text is None or expected is None:
        return False
    if is_list:
        return score_list_answer(actual_text, expected)
    if item_id in ("e7_hrd_02", "e7_hrd_07"):
        return score_e7_numeric(actual_text, expected, item_id=item_id)
    try:
        float(str(expected).replace("%", "").strip())
        is_num = True
    except ValueError:
        is_num = False

    if is_num:
        return score_e7_numeric(actual_text, expected, item_id=item_id)
    return string_exact(actual_text, expected)

SCORERS = {
    "int_exact": int_exact,
    "number_tol": number_tol,
    "string_exact": string_exact,
    "yes_no": yes_no,
    "id_set": id_set,
    "id_list_ordered": id_list_ordered,
    "tuple_exact": tuple_exact,
    "json_rows": json_rows,
    "score_list_answer": score_list_answer,
    "score_e7_numeric": score_e7_numeric,
    "score_e7_answer": score_e7_answer,
}

def strict_score(actual_text, expected, answer_type="string", is_list=False, item_id=None):
    if actual_text is None or expected is None:
        return False
    if is_list or item_id is not None:
        return score_e7_answer(actual_text, expected, is_list=is_list, item_id=item_id)
    if answer_type in ("number", "numeric"):
        exp_s = str(expected).strip()
        if "." in exp_s or "e" in exp_s.lower():
            return number_tol(actual_text, expected)
        return int_exact(actual_text, expected)
    return string_exact(actual_text, expected)

if __name__ == "__main__":
    tests = [
        # Fix 4 test table:
        ("The order_id for the customer named Customer V18 is ORD-5032.", "ORD-5032", "string", True),
        ("ORD-5031 or ORD-5032", "ORD-5032", "string", False),
        ("Sum = 3 + 4 + 5 + 3 = 15\n\n15", 15, "number", True),
        ("The total is 15.", 15, "number", True),
        ("7 of 60", 60, "number", False),
        ("There are 60 rows, 7 match", 60, "number", False),
        ("Engineering or Sales", "Sales", "string", False),
        ("The department is Sales.", "Sales", "string", True),
        ("-5", 5, "number", False),
        ("ids…\nCount: 3", 2, "number", False),
        ("**Count: 7**", 7, "number", True),
        # Existing baseline tests:
        ("5.", 5, "number", True),
        ("5", 5, "number", True),
        ("Sales", "Sales", "string", True),
        ("sales", "Sales", "string", True),
        ("977.81", "977.81", "number", True),
        ("977.81.", "977.81", "number", True),
        ("TX_796583", "TX_796583", "string", True),
        ("`TX_796583`", "TX_796583", "string", True),
        ("Answer: 42", 42, "number", True),
        ("```\n42\n```", 42, "number", True),
        ("TX_1, TX_2. Count: 2", 2, "number", True),
        ("TX_1, TX_2. Count: 3", 2, "number", False),
    ]
    all_ok = True
    for act, exp, atype, expected_bool in tests:
        res = strict_score(act, exp, atype)
        if res != expected_bool:
            print(f"FAILED: strict_score({act!r}, {exp!r}, {atype!r}) -> {res}, expected {expected_bool}")
            all_ok = False
        else:
            print(f"PASS: {act!r} vs {exp!r} ({atype}) -> {res}")
    print("ALL TESTS PASSED!" if all_ok else "SOME TESTS FAILED!")
