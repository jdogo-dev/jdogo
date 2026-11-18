"""
JDogo 2.0 - Zero-Dependency Python SDK
High-throughput parser and serializer for JDogo tabular documents and AI prompt contexts.
Supports direct ingestion into Pandas DataFrames and Polars.
"""

import re
import json

_ESCAPE_UNQUOTED = re.compile(r"^[a-zA-Z0-9_\-\.]+$")

def _parse_value(val):
    if val == "" or val is None:
        return None
    if val == "~":
        return None
    if val == "true":
        return True
    if val == "false":
        return False
    # Numbers
    try:
        if "." in val or "e" in val or "E" in val:
            return float(val)
        return int(val)
    except ValueError:
        pass
    # Quoted string
    if len(val) >= 2 and val.startswith("\"") and val.endswith("\""):
        return json.loads(val)
    return val

def _split_cells(line):
    cells = []
    curr = []
    in_quote = False
    escape = False
    for ch in line:
        if escape:
            curr.append(ch)
            escape = False
        elif ch == '\\':
            curr.append(ch)
            escape = True
        elif ch == '"':
            in_quote = not in_quote
            curr.append(ch)
        elif ch == ',' and not in_quote:
            cells.append("".join(curr))
            curr = []
        else:
            curr.append(ch)
    cells.append("".join(curr))
    return cells

def loads(text):
    """Parses a JDogo document string into Python objects (list[dict], dict, or list[list])."""
    if not text:
        return None
    text = text.strip()
    if not text.startswith("@"):
        # Fallback to standard JSON or scalar
        if text.startswith("[") or text.startswith("{"):
            return json.loads(text)
        return _parse_value(text)

    lines = text.splitlines()
    header_line = lines[0]
    data_lines = lines[1:]

    # Matrix: @[]
    if header_line.startswith("@[]"):
        rows = []
        for line in data_lines:
            line = line.strip()
            if not line:
                continue
            cells = [_parse_value(c) for c in _split_cells(line)]
            rows.append(cells)
        return rows

    mode = 0  # 0: list of dicts, 1: single dict (@=), 2: keyed dict (@{})
    spec_str = header_line[1:]
    if spec_str.startswith("="):
        mode = 1
        spec_str = spec_str[1:]
    elif spec_str.startswith("{}"):
        mode = 2
        spec_str = spec_str[2:]

    # Parse column specs
    # Format: col1,col2^pfx+,col3@optA;optB,col4+
    cols = []
    for raw_spec in _split_cells(spec_str):
        name = raw_spec
        kind = "ANY"
        prefix = ""
        delta = False
        dict_items = None
        const_val = None

        if "=" in raw_spec:
            parts = raw_spec.split("=", 1)
            name = parts[0]
            kind = "CONST"
            const_val = _parse_value(parts[1])
        elif "@" in raw_spec:
            parts = raw_spec.split("@", 1)
            name = parts[0]
            kind = "DICT"
            dict_items = parts[1].split(";")
        elif "^" in raw_spec:
            parts = raw_spec.split("^", 1)
            name = parts[0]
            kind = "PREFIX"
            pfx_spec = parts[1]
            if pfx_spec.endswith("+"):
                delta = True
                prefix = pfx_spec[:-1]
            else:
                prefix = pfx_spec
        elif raw_spec.endswith("+"):
            name = raw_spec[:-1]
            kind = "DELTA"

        cols.append({
            "name": name,
            "kind": kind,
            "prefix": prefix,
            "delta": delta,
            "dict": dict_items,
            "const": const_val,
            "prev": 0,
            "prevVal": None
        })

    def parse_row(line):
        cells = _split_cells(line)
        row = {}
        cell_idx = 0
        for col in cols:
            k = col["kind"]
            if k == "CONST":
                row[col["name"]] = col["const"]
                continue
            if cell_idx >= len(cells):
                break
            raw_cell = cells[cell_idx]
            cell_idx += 1

            if raw_cell == "":
                # absent / skipped
                continue
            if raw_cell == "^":
                # RLE repeat
                row[col["name"]] = col["prevVal"]
                continue

            val = None
            if k == "DICT":
                idx = int(raw_cell)
                val = col["dict"][idx]
            elif k == "DELTA":
                d = int(raw_cell)
                col["prev"] += d
                val = col["prev"]
            elif k == "PREFIX":
                if col["delta"]:
                    d = int(raw_cell)
                    col["prev"] += d
                    val = col["prefix"] + str(col["prev"])
                else:
                    val = col["prefix"] + raw_cell
            else:
                val = _parse_value(raw_cell)

            col["prevVal"] = val
            row[col["name"]] = val
        return row

    if mode == 1:
        return parse_row(data_lines[0]) if data_lines else {}

    if mode == 2:
        res = {}
        for line in data_lines:
            line = line.strip()
            if not line:
                continue
            first_comma = line.find(",")
            if first_comma < 0:
                k, rest = line, ""
            else:
                k, rest = line[:first_comma], line[first_comma+1:]
            res[k] = parse_row(rest)
        return res

    rows = []
    for line in data_lines:
        line = line.strip()
        if not line:
            continue
        rows.append(parse_row(line))
    return rows

def to_columnar_dict(text):
    """Parses directly into a columnar dictionary {col_name: [values]}, ready for pd.DataFrame() or Polars."""
    rows = loads(text)
    if not rows or not isinstance(rows, list) or not isinstance(rows[0], dict):
        return {}
    cols = list(rows[0].keys())
    res = {c: [] for c in cols}
    for r in rows:
        for c in cols:
            res[c].append(r.get(c))
    return res

def to_pandas(text):
    """Converts JDogo text directly into a Pandas DataFrame if pandas is installed."""
    import pandas as pd
    return pd.DataFrame(to_columnar_dict(text))

def dumps(obj):
    """Serializes Python objects (list[dict] or dict) into JDogo format."""
    if obj is None:
        return "~"
    if isinstance(obj, list) and obj and isinstance(obj[0], dict):
        keys = list(obj[0].keys())
        lines = ["@" + ",".join(keys)]
        for r in obj:
            cells = []
            for k in keys:
                v = r.get(k)
                if v is None:
                    cells.append("~" if k in r else "")
                elif isinstance(v, bool):
                    cells.append("true" if v else "false")
                elif isinstance(v, (int, float)):
                    cells.append(str(v))
                elif isinstance(v, str):
                    if _ESCAPE_UNQUOTED.match(v) and v not in ("true", "false", "null", "~"):
                        cells.append(v)
                    else:
                        cells.append(json.dumps(v))
                else:
                    cells.append(json.dumps(v))
            lines.append(",".join(cells))
        return "\n".join(lines)
    return json.dumps(obj)

if __name__ == "__main__":
    # Self-test
    sample = """@id+,name,score,active,status
10000,Farid Okafor,40.74,false,Berlin
1,Iris Smith,96.37,true,Cairo
1,Gina Smith,91.4,^,Berlin"""
    parsed = loads(sample)
    assert len(parsed) == 3, f"Expected 3 rows, got {len(parsed)}"
    assert parsed[0]["id"] == 10000
    assert parsed[1]["id"] == 10001
    assert parsed[2]["id"] == 10002
    assert parsed[2]["active"] is True  # RLE repeat of ^
    
    col_dict = to_columnar_dict(sample)
    assert col_dict["id"] == [10000, 10001, 10002]
    
    dumped = dumps(parsed)
    reloaded = loads(dumped)
    assert reloaded[0]["name"] == "Farid Okafor"
    print("Python JDogo SDK self-tests PASSED successfully!")
