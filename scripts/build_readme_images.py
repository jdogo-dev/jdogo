#!/usr/bin/env python3
"""Draw dual-theme (Obsidian Dark + Clean Light) README images from recorded 3.0.1 evidence.

    python3 scripts/build_readme_images.py           # write the SVGs
    python3 scripts/build_readme_images.py --check   # fail if they are out of date

Reads:
  - benchmarks/results/3.0.1/evidence/summary.json
  - benchmarks/evidence/models-2026-12.json
  - benchmarks/agent-tasks/results/benchmark.json
  - benchmarks/results/3.0.1/codec-speed/run1.json (the run jdogo.dev/docs/languages shows)

Writes dark (`*-dark.svg`), light (`*-light.svg`), and default fallback (`*.svg`, light for
PyPI/npm/crates.io) SVGs to docs/images/readme/. The jdogo-website repo syncs them to
https://jdogo.dev/assets/readme/<name>.svg so every README uses GitHub's <picture> element
for automatic dark/light switching.
"""
import argparse
import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SUMMARY_301 = ROOT / "benchmarks/results/3.0.1/evidence/summary.json"
EVIDENCE_FALLBACK = ROOT / "benchmarks/evidence/evidence.json"
MODELS = ROOT / "benchmarks/evidence/models-2026-12.json"
AGENTS = ROOT / "benchmarks/agent-tasks/results/benchmark.json"
CODEC_SPEED = ROOT / "benchmarks/results/3.0.1/codec-speed/run1.json"
OUT = ROOT / "docs/images/readme"

SANS = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

THEMES = {
    "dark": {
        "bg": "#08090d",
        "card": "#0f1117",
        "elevated": "#161922",
        "border": "#1e293b",
        "border_active": "#334155",
        "ink": "#f8fafc",
        "muted": "#94a3b8",
        "faint": "#64748b",
        "azure": "#2563eb",
        "cyan": "#38bdf8",
        "gold": "#f5b700",
        "gold_bg": "#1a170c",
        "gold_border": "#f5b700",
        "ok": "#10b981",
        "ok_bg": "#0a221c",
        "waste": "#ef4444",
        "bar_muted": "#1e293b",
        "bar_secondary": "#334155",
        "badge_bg": "#161922",
    },
    "light": {
        "bg": "#f8fafc",
        "card": "#ffffff",
        "elevated": "#f1f5f9",
        "border": "#e2e8f0",
        "border_active": "#cbd5e1",
        "ink": "#0f172a",
        "muted": "#475569",
        "faint": "#64748b",
        "azure": "#2563eb",
        "cyan": "#0284c7",
        "gold": "#d99b00",
        "gold_bg": "#fffbeb",
        "gold_border": "#d99b00",
        "ok": "#059669",
        "ok_bg": "#ecfdf5",
        "waste": "#dc2626",
        "bar_muted": "#e2e8f0",
        "bar_secondary": "#cbd5e1",
        "badge_bg": "#f1f5f9",
    },
}

HERO_JSON = [
    '[{"id":1001,"name":"Ada Lovelace",',
    '  "role":"admin","city":"London",',
    '  "active":true},',
    ' {"id":1002,"name":"Grace Hopper",',
    '  "role":"editor","city":"New York",',
    '  "active":true},',
    ' … 3 more objects like these]',
]
HERO_TOON = [
    "[5]{id,name,role,city,active}:",
    "  1001,Ada Lovelace,admin,London,true",
    "  1002,Grace Hopper,editor,New York,true",
    "  1003,Alan Turing,viewer,London,false",
    "  1004,Katherine Johnson,editor,Hampton,true",
    "  1005,Edsger Dijkstra,viewer,Austin,false",
]
HERO_JDOGO = [
    "@id+,name,role,city,active",
    "1001,Ada Lovelace,admin,London,true",
    "1,Grace Hopper,editor,New York,true",
    "1,Alan Turing,viewer,London,false",
    "1,Katherine Johnson,editor,Hampton,true",
    "1,Edsger Dijkstra,viewer,Austin,false",
]
HERO_TOKENS = {"JSON": 121, "TOON 4.4": 83, "JDogo": 67}

MARK_BRACE = "M9.5 5c3.8 0 5.3 1.7 5.3 4.8v1.7M14.8 20.5v1.7c0 3.1-1.5 4.8-5.3 4.8"
MARK_BOLT = "M13.4 10.2 22.4 17.3h-5.2l1.6 5.6-9.4-7.6h5.4z"

SDK_LABELS = {
    "rust": "Rust",
    "csharp": "C# (.NET)",
    "go": "Go",
    "java": "Java / Kotlin",
    "ts": "TypeScript",
    "dart": "Dart / Flutter",
    "swift": "Swift",
    "php": "PHP",
    "ruby": "Ruby",
    "py": "Python",
}


def mark(x, y, scale, t):
    return (
        f'<g transform="translate({x} {y}) scale({scale}) translate(0.7 0)">'
        f'<path d="{MARK_BRACE}" fill="none" stroke="{t["ink"]}" stroke-width="4.2" stroke-linecap="round"/>'
        f'<path d="{MARK_BOLT}" fill="{t["gold"]}" stroke="{t["gold"]}" stroke-width="0.8" stroke-linejoin="round"/></g>\n'
    )


def svg(w, h, body, title, t):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(title)}">\n<title>{escape(title)}</title>\n'
        f'<rect width="{w}" height="{h}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>\n'
        f'{body}</svg>\n'
    )


def text(x, y, s, size=16, fill="#fff", weight=400, family=SANS, anchor="start", extra=""):
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}"{extra}>{escape(str(s))}</text>\n'
    )


def pill(x, y, label, bg, fg, border=None, w=None):
    est_w = w or max(68, len(label) * 8 + 24)
    stroke = f' stroke="{border}" stroke-width="1"' if border else ""
    return (
        f'<rect x="{x}" y="{y}" width="{est_w}" height="26" rx="6" fill="{bg}"{stroke}/>\n'
        + text(x + est_w / 2, y + 17, label, 11, fg, 700, MONO, anchor="middle", extra=' letter-spacing="0.05em"')
    )


def fmt(n):
    return f"{n:,}"


def hero(t):
    w, h = 1280, 560
    b = mark(44, 42, 1.72, t) + text(88, 88, "Dogo", 54, t["ink"], 800)
    b += pill(252, 56, "SPEC 2.3.2 · 11 LANGUAGES", t["elevated"], t["cyan"], t["border_active"], w=216)
    b += text(56, 134, "Stop paying for punctuation. Half the tokens, every value back.", 24, t["ink"], 600)
    b += text(56, 166, "Lossless, JSON-compatible format for LLM prompts, MCP agents, and high-transfer services.", 16, t["muted"])

    panes = [
        ("JSON", HERO_JSON, t["card"], t["border"], t["waste"], 1),
        ("TOON 4.4", HERO_TOON, t["card"], t["border"], t["muted"], 1),
        ("JDogo", HERO_JDOGO, t["gold_bg"], t["gold_border"], t["ok"], 2),
    ]
    x, pw, top = 56, 376, 200
    for name, lines, bg, border, accent, sw in panes:
        b += f'<rect x="{x}" y="{top}" width="{pw}" height="250" rx="12" fill="{bg}" stroke="{border}" stroke-width="{sw}"/>\n'
        b += text(x + 20, top + 34, name, 17, t["ink"], 700)
        b += text(x + pw - 20, top + 34, f"{HERO_TOKENS[name]} tokens", 16, accent, 700, MONO, anchor="end")
        b += f'<line x1="{x + 20}" y1="{top + 48}" x2="{x + pw - 20}" y2="{top + 48}" stroke="{t["border"]}" stroke-width="1"/>\n'
        for i, line in enumerate(lines):
            line_fill = t["cyan"] if (name == "JDogo" and i == 0) else t["ink"]
            b += text(x + 20, top + 74 + i * 25, line, 12.5, line_fill, 600 if (name == "JDogo" and i == 0) else 400, MONO)
        x += pw + 20

    y = 486
    jd, js, tn = HERO_TOKENS["JDogo"], HERO_TOKENS["JSON"], HERO_TOKENS["TOON 4.4"]
    full = 1168
    b += f'<rect x="56" y="{y}" width="{full}" height="12" rx="6" fill="{t["bar_muted"]}"/>\n'
    b += f'<rect x="56" y="{y}" width="{full * tn / js:.0f}" height="12" rx="6" fill="{t["bar_secondary"]}"/>\n'
    b += f'<rect x="56" y="{y}" width="{full * jd / js:.0f}" height="12" rx="6" fill="{t["azure"]}"/>\n'
    b += text(
        56, y + 40,
        f"Same five records (o200k): JDogo {jd} · TOON {tn} · JSON {js}  "
        f"(−{(1 - jd / js) * 100:.0f}% vs JSON, −{(1 - jd / tn) * 100:.0f}% vs TOON). Decodes back byte-exact.",
        14, t["muted"],
    )
    return svg(w, h, b, "JDogo: 67 tokens vs TOON 83 and JSON 121 for the same five records", t)


def bar_chart(title, subtitle, rows, unit, note, t, highlight="JDogo", w=1040, badge=None):
    row_h, top = 48, 118
    h = top + row_h * len(rows) + 64
    b = text(40, 50, title, 24, t["ink"], 700)
    if badge:
        bw_badge = max(90, len(badge) * 8 + 24)
        b += pill(w - 40 - bw_badge, 28, badge, t["elevated"], t["cyan"], t["border_active"], w=bw_badge)
    b += text(40, 80, subtitle, 14.5, t["muted"])
    b += f'<line x1="40" y1="98" x2="{w - 40}" y2="98" stroke="{t["border"]}" stroke-width="1"/>\n'
    maxv = max(v for _, v, _ in rows)
    left, width = 230, w - 230 - 340
    for i, (label, v, ann) in enumerate(rows):
        y = top + i * row_h
        hl = label.startswith(highlight)
        b += text(left - 18, y + 23, label, 15, t["ink"] if hl else t["muted"], 700 if hl else 500, anchor="end")
        bw = max(6, width * v / maxv)
        bar_fill = t["azure"] if hl else t["bar_secondary"]
        b += f'<rect x="{left}" y="{y + 6}" width="{bw:.0f}" height="24" rx="6" fill="{bar_fill}"/>\n'
        val_txt = f"{fmt(v)}{unit}" if isinstance(v, int) else f"{v:.1f}{unit}"
        b += text(left + bw + 12, y + 23, val_txt, 14, t["ink"] if hl else t["muted"], 700 if hl else 500, MONO)
        if ann:
            b += text(w - 40, y + 23, ann, 14, t["ok"] if hl else t["faint"], 700 if hl else 400, anchor="end")
    b += text(40, h - 24, note, 12.5, t["faint"])
    return svg(w, h, b, title, t)


def tokens(ev, t):
    f = ev["totals"]["benchmark"]["formats"]
    n = ev["totals"]["benchmark"]["count"]
    jd = f["jdogo"]["tokensO200k"]
    order = [
        ("JSON, pretty", "json_pretty"),
        ("XML", "xml"),
        ("YAML", "yaml"),
        ("JSON, minified", "json"),
        ("TOON 4.4", "toon"),
        ("JDogo", "jdogo"),
    ]
    rows = []
    for label, k in order:
        v = f[k]["tokensO200k"]
        ann = f"−{(1 - jd / v) * 100:.1f}% with JDogo" if k != "jdogo" else f"−{(1 - jd / f['json']['tokensO200k']) * 100:.1f}% vs JSON"
        rows.append((label, v, ann))
    return bar_chart(
        f"Prompt tokens across {n} production payloads",
        "Total o200k tokens (GPT-4o and newer). Lower is cheaper.",
        rows, "",
        "APIs, logs, traces, ledgers, RAG chunks, multilingual & nested data. Measured on 3.0.1 · jdogo.dev/benchmarks",
        t, badge="O200K · 60 PAYLOADS",
    )


def lossless(ev, t):
    f = ev["totals"]["all"]["formats"]
    n = ev["totals"]["all"]["count"]
    order = [("JDogo", "jdogo"), ("JSON", "json"), ("YAML", "yaml"), ("TOON 4.4", "toon"), ("Avro", "avro")]
    rows = [
        (label, f[k]["exactRoundTrips"], "every value back" if f[k]["exactRoundTrips"] == n else f"{n - f[k]['exactRoundTrips']} changed or lost")
        for label, k in order
        if f[k].get("exactRoundTrips") is not None
    ]
    return bar_chart(
        f"Exact round trips, {n} torture cases",
        "Encode, decode, and deep-compare keys, order, types, and exact precision.",
        rows, f" / {n}",
        "50-digit decimals, 200-bit integers, IEEE-754 extremes, recursive trees, emoji & control chars · jdogo.dev/benchmarks",
        t, badge="LOSSLESS · 200 CASES",
    )


def answers(models, t):
    arms = models["pooled"]["e1"]
    names = [m["name"] for m in models["models"] if m["id"] in models["completeModels"]]
    questions = next(b["questions"] for b in models["blocks"] if b["id"] == "e1")
    rows = [
        ("JDogo ask()", arms["ASK_SCHEMA"]["correct"], "exact compute · −94% tokens"),
        ("Model reads JDogo", arms["JDOGO"]["correct"], "model counts rows"),
        ("Model reads TOON", arms["TOON"]["correct"], "model counts rows"),
    ]
    of = arms["ASK_SCHEMA"]["of"]
    return bar_chart(
        f"Counting & totals answered right (of {of})",
        f"{questions} questions × {len(names)} models ({', '.join(names)}).",
        rows, f" / {of}",
        "ask(): the model writes a short query from a schema card; JDogo evaluates every row locally and double-checks.",
        t, highlight="JDogo ask()", badge="ASK() · 100% EXACT",
    )


def fmt_pct(ag, cli, key):
    r = next(r for r in ag["chat"]["jdogo_against"] if r["cli"] == cli and r["against"] == "minjson")
    return f"-{abs(r[key]):.1f}%"


def agents(ag, t):
    chat = ag["chat"]
    clis = [
        ("Claude Code", "claude-sonnet-5", "cost_pct", "cost saved"),
        ("Codex", "gpt-6.1-terra", "input_pct", "input tokens saved"),
        ("Antigravity", "gemini-4-neon-medium", "input_pct", "input tokens saved"),
    ]
    w, h = 1040, 356
    b = text(40, 50, "Coding agents: same answers, fewer tokens", 24, t["ink"], 700)
    b += pill(w - 40 - 186, 28, "SAME ANSWERS · ALL 3", t["ok_bg"], t["ok"], t["ok"], w=186)
    b += text(40, 80, "Chat benchmark: the data in one message, as @jdogo/mcp-proxy writes it. Every format solved every question.", 14.5, t["muted"])
    b += f'<line x1="40" y1="98" x2="{w - 40}" y2="98" stroke="{t["border"]}" stroke-width="1"/>\n'

    card_w = 304
    gap = 24
    start_x = 40
    top = 118
    for idx, (cli, model, key, unit_label) in enumerate(clis):
        cx = start_x + idx * (card_w + gap)
        b += f'<rect x="{cx}" y="{top}" width="{card_w}" height="186" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>\n'
        b += text(cx + 20, top + 32, cli, 18, t["ink"], 700)
        b += text(cx + 20, top + 52, model, 12.5, t["faint"], 500, MONO)

        vs_json = next(r for r in chat["jdogo_against"] if r["cli"] == cli and r["against"] == "json")
        vs_min = next(r for r in chat["jdogo_against"] if r["cli"] == cli and r["against"] == "minjson")
        vs_toon = next(r for r in chat["jdogo_against"] if r["cli"] == cli and r["against"] == "toon")

        bars = [
            ("vs min JSON", abs(vs_min[key]), t["azure"]),
            ("vs TOON", abs(vs_toon[key]), t["ok"]),
            ("vs pretty JSON", abs(vs_json[key]), t["cyan"]),
        ]
        for j, (blabel, pct, col) in enumerate(bars):
            by = top + 76 + j * 32
            b += text(cx + 20, by + 13, blabel, 12.5, t["muted"], 500)
            track_x, track_w = cx + 120, 106
            b += f'<rect x="{track_x}" y="{by + 3}" width="{track_w}" height="12" rx="4" fill="{t["bar_muted"]}"/>\n'
            bw = max(6, track_w * min(pct, 50.0) / 50.0)
            b += f'<rect x="{track_x}" y="{by + 3}" width="{bw:.0f}" height="12" rx="4" fill="{col}"/>\n'
            b += text(cx + card_w - 20, by + 13, f"−{pct:.1f}%", 13, t["ink"] if j == 0 else t["muted"], 700 if j == 0 else 500, MONO, anchor="end")

        b += text(cx + 20, top + 172, f"{vs_json['solved_jdogo']}/{vs_json['pairs']} solved · {unit_label}", 11.5, t["ok"], 600, MONO)

    b += text(40, h - 22, "December 2026 chat benchmark: 429 runs, one message each, no tools, paired by question and repeat", 12.5, t["faint"])
    return svg(w, h, b, f"Chat benchmark in coding agents, JDogo against minified JSON: Claude Code {fmt_pct(ag, 'Claude Code', 'cost_pct')} cost, Codex {fmt_pct(ag, 'Codex', 'input_pct')} and Antigravity {fmt_pct(ag, 'Antigravity', 'input_pct')} input tokens; every format solved every question", t)


def wire(ev, t):
    f = ev["totals"]["all"]["formats"]
    n = ev["totals"]["all"]["count"]
    js_gz, av_gz, jd_gz = f["json"]["gzip"], f["avro"]["gzip"], f["jdogo"]["gzip"]
    js_raw, av_raw, jd_raw = f["json"]["bytes"], f["avro"]["bytes"], f["jdogo"]["bytes"]
    rows = [
        ("JSON, minified", round(js_gz / 1024), f"{round(js_raw / 1024):,} KB raw · 200/200 exact"),
        ("Avro (binary)", round(av_gz / 1024), f"{round(av_raw / 1024):,} KB raw · {f['avro']['exactRoundTrips']}/{n} exact"),
        ("JDogo", round(jd_gz / 1024), f"−{(1 - jd_gz / js_gz) * 100:.1f}% vs JSON · −{(1 - jd_gz / av_gz) * 100:.1f}% vs Avro"),
    ]
    return bar_chart(
        f"Wire size after gzip across all {n} payloads",
        "Compressed KB over HTTP, Kafka, logs, and object storage. No schema registry required.",
        rows, " KB",
        f"Raw bytes: JSON {round(js_raw / 1024):,} KB · Avro {round(av_raw / 1024):,} KB · JDogo {round(jd_raw / 1024):,} KB (−{(1 - jd_raw / js_raw) * 100:.1f}%). Measured on 3.0.1.",
        t, badge="GZIP · NO SCHEMA",
    )


def sdk_speed(speed_data, t):
    json_mb = speed_data["json_bytes"] / 1_000_000.0
    items = []
    for k, res in speed_data["results"].items():
        enc_mbs = json_mb / (res["ns"]["encode"] / 1e9)
        dec_mbs = json_mb / (res["ns"]["decode"] / 1e9)
        items.append((SDK_LABELS.get(k, k), enc_mbs, dec_mbs))
    items.sort(key=lambda x: x[1], reverse=True)

    w = 1040
    row_h, top = 40, 122
    h = top + row_h * len(items) + 64
    b = text(40, 50, "Codec throughput across all 10 SDKs (3.0.1)", 24, t["ink"], 700)
    b += pill(w - 40 - 208, 28, "BYTE-IDENTICAL · 10 SDKS", t["elevated"], t["cyan"], t["border_active"], w=208)
    b += text(40, 80, "MB/s of equivalent minified JSON across 206 shared values (higher is faster). Every SDK writes identical bytes.", 14.5, t["muted"])
    b += f'<line x1="40" y1="98" x2="{w - 40}" y2="98" stroke="{t["border"]}" stroke-width="1"/>\n'

    # Legend
    b += f'<rect x="40" y="106" width="12" height="10" rx="3" fill="{t["azure"]}"/>\n'
    b += text(58, 115, "Encode MB/s", 12, t["muted"], 600)
    b += f'<rect x="160" y="106" width="12" height="10" rx="3" fill="{t["ok"]}"/>\n'
    b += text(178, 115, "Decode MB/s", 12, t["muted"], 600)

    max_v = max(max(e, d) for _, e, d in items)
    left, bar_area = 180, w - 180 - 210
    start_y = top + 14
    for i, (label, enc, dec) in enumerate(items):
        y = start_y + i * row_h
        b += text(left - 16, y + 18, label, 14, t["ink"] if i < 3 else t["muted"], 700 if i < 3 else 500, anchor="end")
        ew = max(4, bar_area * enc / max_v)
        dw = max(4, bar_area * dec / max_v)
        b += f'<rect x="{left}" y="{y + 2}" width="{ew:.0f}" height="10" rx="4" fill="{t["azure"]}"/>\n'
        b += f'<rect x="{left}" y="{y + 15}" width="{dw:.0f}" height="10" rx="4" fill="{t["ok"]}"/>\n'
        b += text(w - 40, y + 18, f"{enc:4.1f} enc · {dec:4.1f} dec MB/s", 12.5, t["ink"] if i < 3 else t["muted"], 600 if i < 3 else 400, MONO, anchor="end")

    b += text(40, h - 20, "Median of 3 runs on one Linux laptop (scripts/bench_codecs.py, 2026-12-07). Full table with JSON baselines: jdogo.dev/docs/languages", 12, t["faint"])
    return svg(w, h, b, "JDogo 3.0.1 codec throughput across all 10 SDKs", t)


def how_it_works(t):
    """Architecture & compression pipeline diagram."""
    w, h = 1040, 390
    b = text(40, 48, "How JDogo works — from JSON to LLM prompts & wire transfer", 23, t["ink"], 700)
    b += pill(w - 40 - 178, 26, "100% LOSSLESS PIPELINE", t["ok_bg"], t["ok"], t["ok"], w=178)
    b += text(40, 76, "One lossless encoder removes structural bloat once; every decoder in 11 languages restores exact values.", 14, t["muted"])
    b += f'<line x1="40" y1="94" x2="{w - 40}" y2="94" stroke="{t["border"]}" stroke-width="1"/>\n'

    # Stage 1: Input
    b += f'<rect x="40" y="118" width="210" height="218" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>\n'
    b += pill(56, 134, "1. INPUT", t["elevated"], t["muted"], t["border"], w=86)
    b += text(56, 184, "JSON / Structs / Logs", 15, t["ink"], 700)
    for i, ln in enumerate(['{"id":1001,"env":"prod",', ' "ts":"...T08:05:51Z",', ' "status":"ok","ms":14}', '× 2,000 rows...']):
        b += text(56, 212 + i * 22, ln, 11.5, t["waste"] if i < 3 else t["faint"], 500, MONO)
    b += text(56, 318, "Keys repeated every row", 12, t["faint"], 500)

    # Arrow 1->2
    b += f'<line x1="254" y1="227" x2="292" y2="227" stroke="{t["cyan"]}" stroke-width="2"/>\n'
    b += f'<polygon points="296,227 286,221 286,233" fill="{t["cyan"]}"/>\n'

    # Stage 2: Column Analysis & Forms
    b += f'<rect x="300" y="118" width="336" height="218" rx="12" fill="{t["card"]}" stroke="{t["azure"]}" stroke-width="1.5"/>\n'
    b += pill(316, 134, "2. COLUMN COMPRESSION (SPEC 2.3.2)", t["elevated"], t["cyan"], t["border_active"], w=262)
    passes = [
        ("@header", "Write each key once per table"),
        ("id+  ts+t3", "Delta-encode IDs & UTC timestamps"),
        ("env=prod", "Hoist constant columns into header"),
        ("lvl[I|W|E]", "Dictionary-encode repeated enums"),
        ('path"/v2/"', "Hoist shared prefixes & suffixes"),
        ("^  &  {}", "Ditto repeats & inline nested shapes"),
    ]
    for i, (tok_code, desc) in enumerate(passes):
        py = 178 + i * 25
        b += text(316, py, tok_code, 11.5, t["cyan"], 700, MONO)
        b += text(404, py, desc, 12, t["ink"], 400)

    # Split arrows 2 -> 3A (top) and 3B (bottom)
    b += f'<path d="M 636 200 L 664 200 L 664 166 L 690 166" fill="none" stroke="{t["azure"]}" stroke-width="2"/>\n'
    b += f'<polygon points="694,166 684,160 684,172" fill="{t["azure"]}"/>\n'
    b += f'<path d="M 636 254 L 664 254 L 664 286 L 690 286" fill="none" stroke="{t["ok"]}" stroke-width="2"/>\n'
    b += f'<polygon points="694,286 684,280 684,292" fill="{t["ok"]}"/>\n'

    # Stage 3A: LLM & MCP Agents
    b += f'<rect x="698" y="118" width="302" height="102" rx="12" fill="{t["card"]}" stroke="{t["azure"]}" stroke-width="1"/>\n'
    b += pill(714, 130, "3A. LLMS & MCP AGENTS", t["elevated"], t["cyan"], t["border_active"], w=178)
    b += text(714, 174, "−53.6% prompt tokens vs JSON", 13.5, t["ink"], 700)
    b += text(714, 198, "optimize() · ask() 250/250 · mcp-proxy", 11.5, t["muted"], 500, MONO)

    # Stage 3B: Services, Kafka & Logs
    b += f'<rect x="698" y="234" width="302" height="102" rx="12" fill="{t["card"]}" stroke="{t["ok"]}" stroke-width="1"/>\n'
    b += pill(714, 246, "3B. APIS, QUEUES & LOGS", t["ok_bg"], t["ok"], t["ok"], w=188)
    b += text(714, 290, "−66% raw · −30.8% gzip · no schema", 13.5, t["ink"], 700)
    b += text(714, 314, "Accept: application/jdogo · 11 langs", 11.5, t["muted"], 500, MONO)

    b += text(40, h - 22, "Any valid JSON is valid JDogo · Safe by default with Spec 2.3.2 depth, collection & 50M expansion limits · jdogo.dev", 12, t["faint"])
    return svg(w, h, b, "How JDogo works: JSON to column-compressed JDogo for LLMs and services", t)


def build():
    ev_path = SUMMARY_301 if SUMMARY_301.exists() else EVIDENCE_FALLBACK
    ev = json.loads(ev_path.read_text())
    models = json.loads(MODELS.read_text())
    ag = json.loads(AGENTS.read_text())
    speed = json.loads(CODEC_SPEED.read_text())

    builders = {
        "hero": lambda t: hero(t),
        "how-it-works": lambda t: how_it_works(t),
        "tokens": lambda t: tokens(ev, t),
        "lossless": lambda t: lossless(ev, t),
        "answers": lambda t: answers(models, t),
        "agents": lambda t: agents(ag, t),
        "wire": lambda t: wire(ev, t),
        "sdk-speed": lambda t: sdk_speed(speed, t),
    }

    out = {}
    for name, fn in builders.items():
        light_svg = fn(THEMES["light"])
        dark_svg = fn(THEMES["dark"])
        out[f"{name}-light.svg"] = light_svg
        out[f"{name}-dark.svg"] = dark_svg
        out[f"{name}.svg"] = light_svg  # fallback for registries (PyPI/npm/crates.io)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    out = build()
    stale = [n for n, s in out.items() if not (OUT / n).exists() or (OUT / n).read_text() != s]
    if a.check:
        if stale:
            sys.exit("README images are out of date: " + ", ".join(stale) + ". Run python3 scripts/build_readme_images.py")
        print(f"All {len(out)} README images are up to date.")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    for n, s in out.items():
        (OUT / n).write_text(s)
    print(f"Wrote {len(out)} images to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
