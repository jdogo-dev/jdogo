#!/usr/bin/env python3
"""Draw the README images from the recorded benchmark evidence.

    python3 scripts/build_readme_images.py           # write the SVGs
    python3 scripts/build_readme_images.py --check   # fail if they are out of date

Reads benchmarks/evidence/evidence.json (built by
scripts/build_studio_evidence.py) and, for the model answers, the newest model run
(benchmarks/evidence/models-2026-12.json), and writes SVGs to
docs/images/readme/. The jdogo-website repo syncs them, so they are served at
https://jdogo.dev/assets/readme/<name>.svg and every README (GitHub, PyPI, npm) can show them.
Every number in the images comes from the evidence file, except the hero example, whose
token counts are fixed below and were measured with tiktoken (o200k_base) and
@toon-format/toon@4.4.0.
"""
import argparse
import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "benchmarks/evidence/evidence.json"
MODELS = ROOT / "benchmarks/evidence/models-2026-12.json"
OUT = ROOT / "docs/images/readme"

# Brand palette (site.css)
PAPER, SURFACE, SUNK, INK, MUTED, LINE = "#f4f6f9", "#ffffff", "#eaeef4", "#151a28", "#5b6478", "#dce1ea"
MARK, MARK_SOFT, MARK_INK, COBALT, COBALT_SOFT, WASTE, OK = "#f5b700", "#ffe48a", "#3d2c00", "#2e44d6", "#dfe4ff", "#a8302b", "#136a45"
SANS = "'Bricolage Grotesque', -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'Fragment Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# The landing page example: five users. Token counts measured with o200k_base.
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
# The JDogo mark on a 32 x 32 grid: a closing brace whose point is a lightning bolt. Where the name is the logo, the
# mark stands in for its J ("[mark]Dogo"), with the brace drawn heavier so it weighs like a letter. The website's
# scripts/brand.py holds the same geometry and draws every other logo file.
MARK_BRACE = "M9.5 5c3.8 0 5.3 1.7 5.3 4.8v1.7M14.8 20.5v1.7c0 3.1-1.5 4.8-5.3 4.8"
MARK_BOLT = "M13.4 10.2 22.4 17.3h-5.2l1.6 5.6-9.4-7.6h5.4z"


def mark(x, y, scale):
    return (f'<g transform="translate({x} {y}) scale({scale}) translate(0.7 0)">'
            f'<path d="{MARK_BRACE}" fill="none" stroke="{INK}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<path d="{MARK_BOLT}" fill="{MARK}" stroke="{MARK}" stroke-width="0.8" stroke-linejoin="round"/></g>\n')


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}">\n<title>{escape(title)}</title>\n'
            f'<rect width="{w}" height="{h}" rx="16" fill="{PAPER}"/>\n{body}</svg>\n')


def text(x, y, s, size=16, fill=INK, weight=400, family=SANS, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{extra}>{escape(str(s))}</text>\n')


def fmt(n):
    return f"{n:,}"


def hero():
    w, h = 1280, 560
    b = mark(42.1, 46, 1.718) + text(85, 92, "Dogo", 56, INK, 800)  # the mark is the J
    b += text(56, 134, "Half the tokens. Every value back.", 26, INK, 600)
    b += text(56, 166, "A compact, lossless text format for structured data, built for language models.", 17, MUTED)
    panes = [("JSON", HERO_JSON, SURFACE, LINE, WASTE), ("TOON 4.4", HERO_TOON, SURFACE, LINE, MUTED),
             ("JDogo", HERO_JDOGO, "#fffbea", MARK, OK)]
    x, pw, top = 56, 376, 204
    for name, lines, bg, border, accent in panes:
        b += f'<rect x="{x}" y="{top}" width="{pw}" height="246" rx="12" fill="{bg}" stroke="{border}" stroke-width="{2 if name == "JDogo" else 1}"/>\n'
        b += text(x + 20, top + 34, name, 18, INK, 700)
        b += text(x + pw - 20, top + 34, f"{HERO_TOKENS[name]} tokens", 18, accent, 700, anchor="end")
        for i, line in enumerate(lines):
            b += text(x + 20, top + 70 + i * 26, line, 13, INK, 400, MONO)
        x += pw + 20
    # token bar
    y = 486
    jd, js, tn = HERO_TOKENS["JDogo"], HERO_TOKENS["JSON"], HERO_TOKENS["TOON 4.4"]
    full = 1168
    b += f'<rect x="56" y="{y}" width="{full}" height="14" rx="7" fill="{SUNK}"/>\n'
    b += f'<rect x="56" y="{y}" width="{full * tn / js:.0f}" height="14" rx="7" fill="{LINE}"/>\n'
    b += f'<rect x="56" y="{y}" width="{full * jd / js:.0f}" height="14" rx="7" fill="{MARK}"/>\n'
    b += text(56, y + 44, f"Same five records, o200k tokens: JDogo {jd}, TOON {tn}, JSON {js}  "
              f"(−{(1 - jd / js) * 100:.0f}% vs JSON, −{(1 - jd / tn) * 100:.0f}% vs TOON). Decodes back exactly.", 15, MUTED)
    return svg(w, h, b, "JSON 121 tokens, TOON 83 tokens, JDogo 67 tokens for the same five records")


def bar_chart(title, subtitle, rows, unit, note, highlight="JDogo", best_low=True, w=1000):
    """rows: [(label, value, annotation)] drawn top to bottom."""
    row_h, top = 46, 112
    h = top + row_h * len(rows) + 70
    b = text(40, 52, title, 26, INK, 700)
    b += text(40, 82, subtitle, 15, MUTED)
    maxv = max(v for _, v, _ in rows)
    left, width = 230, w - 230 - 330
    for i, (label, v, ann) in enumerate(rows):
        y = top + i * row_h
        hl = label.startswith(highlight)
        b += text(left - 16, y + 22, label, 16, INK, 700 if hl else 400, anchor="end")
        bw = max(4, width * v / maxv)
        b += f'<rect x="{left}" y="{y + 6}" width="{bw:.0f}" height="24" rx="6" fill="{MARK if hl else COBALT_SOFT}"/>\n'
        b += text(left + bw + 12, y + 23, f"{fmt(v)}{unit}", 15, INK, 700 if hl else 400, MONO)
        if ann:
            b += text(w - 40, y + 23, ann, 15, OK if hl else MUTED, 700 if hl else 400, anchor="end")
    b += text(40, h - 28, note, 13, MUTED)
    return svg(w, h, b, title)


def tokens(ev):
    f = ev["totals"]["benchmark"]["formats"]
    n = ev["totals"]["benchmark"]["count"]
    jd = f["jdogo"]["tokensO200k"]
    order = [("JSON, pretty", "json_pretty"), ("XML", "xml"), ("YAML", "yaml"),
             ("JSON, minified", "json"), ("TOON 4.4", "toon"), ("JDogo", "jdogo")]
    rows = []
    for label, k in order:
        v = f[k]["tokensO200k"]
        ann = f"−{(1 - jd / v) * 100:.1f}% with JDogo" if k != "jdogo" else f"−{(1 - jd / f['json']['tokensO200k']) * 100:.1f}% vs JSON"
        rows.append((label, v, ann))
    return bar_chart(f"Prompt tokens for {n} production payloads",
                     "Total o200k tokens (GPT-4o and newer). Lower is cheaper.", rows, "",
                     "Nested, enterprise, tabular, AI-agent, multilingual and irregular payloads. Every case and the cl100k counts: jdogo.dev/benchmarks")


def lossless(ev):
    f = ev["totals"]["all"]["formats"]
    n = ev["totals"]["all"]["count"]
    order = [("JDogo", "jdogo"), ("JSON", "json"), ("YAML", "yaml"), ("TOON 4.4", "toon"), ("Avro", "avro")]
    rows = [(label, f[k]["exactRoundTrips"], "every value back" if f[k]["exactRoundTrips"] == n else f"{n - f[k]['exactRoundTrips']} changed or lost")
            for label, k in order if f[k].get("exactRoundTrips") is not None]
    return bar_chart(f"Exact round trips, {n} cases",
                     "Encode, decode, compare with the input: same types, numbers and keys. Includes the torture cases.",
                     rows, f" / {n}", "Includes 50-digit decimals, 200-bit integers, IEEE-754 extremes, recursive trees, emoji and control characters. jdogo.dev/benchmarks")


def answers(models):
    """Counting and totals block of the newest model run (benchmarks/evidence/models-2026-12.json)."""
    arms = models["pooled"]["e1"]
    names = [m["name"] for m in models["models"] if m["id"] in models["completeModels"]]
    questions = next(b["questions"] for b in models["blocks"] if b["id"] == "e1")
    rows = [("JDogo ask()", arms["ASK_SCHEMA"]["correct"], "JDogo computes"),
            ("Model reads JDogo", arms["JDOGO"]["correct"], "model counts"),
            ("Model reads TOON", arms["TOON"]["correct"], "model counts")]
    of = arms["ASK_SCHEMA"]["of"]
    return bar_chart(f"Counting and totals questions answered right, of {of}",
                     f"{questions} questions × {len(names)} models ({', '.join(names)}).",
                     rows, f" / {of}", "ask(): the model writes a short expression from a schema card; JDogo runs it over every row and checks it twice.",
                     highlight="JDogo ask()")


def build():
    ev = json.loads(EVIDENCE.read_text())
    models = json.loads(MODELS.read_text())
    return {"hero.svg": hero(), "tokens.svg": tokens(ev), "lossless.svg": lossless(ev), "answers.svg": answers(models)}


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
