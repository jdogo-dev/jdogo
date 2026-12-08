#!/usr/bin/env python3
"""Generate crisp, Obsidian Dark animated GIFs for JDogo READMEs.

    python3 scripts/build_readme_gifs.py

Renders vector SVG frames -> PNG via rsvg-convert -> optimized GIF via ffmpeg
(palettegen/paletteuse) for razor-sharp text and small file sizes (< 300 KB).
Outputs to docs/images/readme/:
  - demo-compress.gif   : JSON -> JDogo live compression & token counter
  - demo-mcp-proxy.gif  : @jdogo/mcp-proxy shrinking MCP tool results live
  - demo-ask.gif        : ask() schema card -> expression -> local exact compute
"""
import shutil
import subprocess
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/images/readme"

SANS = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# Obsidian Dark palette (zero gradients)
BG = "#08090d"
CARD = "#0f1117"
ELEV = "#161922"
BORDER = "#1e293b"
BORDER_HI = "#334155"
INK = "#f8fafc"
MUTED = "#94a3b8"
FAINT = "#64748b"
AZURE = "#2563eb"
CYAN = "#38bdf8"
GOLD = "#f5b700"
OK = "#10b981"
OK_BG = "#0a221c"
WASTE = "#ef4444"
WASTE_BG = "#260f14"

W, H = 960, 480


def svg_wrap(body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
        f'<rect width="{W}" height="{H}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>\n'
        f'{body}</svg>\n'
    )


def txt(x, y, s, size=14, fill=INK, weight=400, family=SANS, anchor="start", extra=""):
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}"{extra}>{escape(str(s))}</text>\n'
    )


def pill(x, y, label, bg, fg, border=None, w=None):
    pw = w or max(72, len(label) * 8 + 22)
    st = f' stroke="{border}" stroke-width="1"' if border else ""
    return (
        f'<rect x="{x}" y="{y}" width="{pw}" height="24" rx="6" fill="{bg}"{st}/>\n'
        + txt(x + pw / 2, y + 16, label, 11, fg, 700, MONO, anchor="middle", extra=' letter-spacing="0.05em"')
    )


def window_chrome(title, right_badge=None):
    b = f'<rect x="16" y="16" width="{W - 32}" height="{H - 32}" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="1"/>\n'
    b += f'<rect x="16" y="16" width="{W - 32}" height="40" rx="12" fill="{ELEV}"/>\n'
    b += f'<rect x="16" y="44" width="{W - 32}" height="12" fill="{ELEV}"/>\n'
    b += f'<line x1="16" y1="56" x2="{W - 16}" y2="56" stroke="{BORDER}" stroke-width="1"/>\n'
    for i, c in enumerate(["#ef4444", "#f5b700", "#10b981"]):
        b += f'<circle cx="{38 + i * 18}" cy="36" r="5" fill="{c}"/>\n'
    b += txt(104, 41, title, 13, MUTED, 600, MONO)
    if right_badge:
        lbl, bg, fg, bd = right_badge
        pw = max(90, len(lbl) * 8 + 22)
        b += pill(W - 32 - pw, 24, lbl, bg, fg, bd, w=pw)
    return b


def render_gif(frames_svg, fps, out_path):
    """frames_svg: list of (svg_str, repeat_count). Uses Pillow with exact per-frame durations."""
    from PIL import Image

    frame_ms = int(round(1000 / fps))
    images = []
    durations = []
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        for i, (svg_str, reps) in enumerate(frames_svg):
            svg_file = td_path / f"f_{i:03d}.svg"
            png_file = td_path / f"f_{i:03d}.png"
            svg_file.write_text(svg_str)
            subprocess.run(
                ["rsvg-convert", "-w", str(W), "-h", str(H), str(svg_file), "-o", str(png_file)],
                check=True,
            )
            im = Image.open(png_file).convert("RGBA")
            # Flatten onto BG and quantize cleanly without noisy dithering
            bg = Image.new("RGBA", im.size, (8, 9, 13, 255))
            bg.paste(im, (0, 0), im)
            q = bg.convert("RGB").quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
            images.append(q)
            durations.append(reps * frame_ms)

    images[0].save(
        out_path,
        save_all=True,
        append_images=images[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )


def build_compress_gif():
    """Animated JSON -> JDogo transformation with live token meter."""
    json_lines = [
        '[',
        '  {"id": 1001, "name": "Ada Lovelace",      "role": "admin",  "city": "London",   "active": true},',
        '  {"id": 1002, "name": "Grace Hopper",      "role": "editor", "city": "New York", "active": true},',
        '  {"id": 1003, "name": "Alan Turing",       "role": "viewer", "city": "London",   "active": false},',
        '  {"id": 1004, "name": "Katherine Johnson", "role": "editor", "city": "Hampton",  "active": true},',
        '  {"id": 1005, "name": "Edsger Dijkstra",   "role": "viewer", "city": "Austin",   "active": false}',
        ']',
    ]
    jdogo_lines = [
        "@id+,name,role,city,active",
        "1001,Ada Lovelace,admin,London,true",
        "1,Grace Hopper,editor,New York,true",
        "1,Alan Turing,viewer,London,false",
        "1,Katherine Johnson,editor,Hampton,true",
        "1,Edsger Dijkstra,viewer,Austin,false",
    ]

    def frame(stage, tok, bar_frac, status_lbl, status_col, badge):
        b = window_chrome("jdogo.encode(rows)  —  live compression", badge)
        # Step indicators
        steps = [
            ("1. Raw JSON", stage == 0),
            ("2. Hoist keys & deltas", stage == 1),
            ("3. Compact JDogo", stage >= 2),
        ]
        sx = 40
        for s_lbl, active in steps:
            sw = len(s_lbl) * 7.5 + 24
            b += f'<rect x="{sx}" y="72" width="{sw:.0f}" height="26" rx="6" fill="{AZURE if active else ELEV}" stroke="{CYAN if active else BORDER}" stroke-width="1"/>\n'
            b += txt(sx + sw / 2, 89, s_lbl, 12, INK if active else FAINT, 700 if active else 500, anchor="middle")
            sx += sw + 12

        # Code box
        b += f'<rect x="40" y="114" width="{W - 80}" height="224" rx="10" fill="{BG}" stroke="{BORDER_HI if stage >= 2 else BORDER}" stroke-width="1"/>\n'
        if stage == 0:
            for i, ln in enumerate(json_lines):
                b += txt(58, 144 + i * 27, ln, 12.5, MUTED if i in (0, 6) else INK, 400, MONO)
            b += txt(58, 326, "Repeated keys, quotes, and braces on every object -> 121 tokens", 12, WASTE, 600, MONO)
        elif stage == 1:
            for i, ln in enumerate(json_lines):
                b += txt(58, 144 + i * 27, ln, 12.5, WASTE if i not in (0, 6) else FAINT, 400, MONO)
            b += f'<rect x="52" y="294" width="{W - 104}" height="32" rx="6" fill="{ELEV}" stroke="{CYAN}" stroke-width="1"/>\n'
            b += txt(66, 314, "-> Hoisting 5 repeated keys to @id+,name,role,city,active  &  delta-encoding sequential IDs", 12, CYAN, 600, MONO)
        else:
            for i, ln in enumerate(jdogo_lines):
                col = CYAN if i == 0 else INK
                wt = 700 if i == 0 else 400
                b += txt(58, 150 + i * 28, ln, 13.5, col, wt, MONO)
            if stage == 3:
                b += f'<rect x="52" y="302" width="{W - 104}" height="26" rx="6" fill="{OK_BG}" stroke="{OK}" stroke-width="1"/>\n'
                b += txt(66, 319, "assert jdogo.decode(text) == rows   ->   True  (100% lossless round-trip)", 12, OK, 700, MONO)

        # Token meter footer
        b += f'<rect x="40" y="356" width="{W - 80}" height="88" rx="10" fill="{ELEV}" stroke="{BORDER}" stroke-width="1"/>\n'
        b += txt(60, 384, "PROMPT TOKENS (o200k)", 11, FAINT, 700, MONO, extra=' letter-spacing="0.06em"')
        b += txt(W - 60, 386, f"{tok} tokens  ·  {status_lbl}", 16, status_col, 700, MONO, anchor="end")
        track_w = W - 120
        b += f'<rect x="60" y="402" width="{track_w}" height="16" rx="6" fill="{BG}" stroke="{BORDER}" stroke-width="1"/>\n'
        fill_col = WASTE if stage == 0 else (GOLD if stage == 1 else OK)
        b += f'<rect x="60" y="402" width="{max(10, track_w * bar_frac):.0f}" height="16" rx="6" fill="{fill_col}"/>\n'
        b += txt(60, 434, "JSON: 121 tok   ·   TOON 4.4: 83 tok   ·   JDogo: 67 tok (−45% vs JSON, −19% vs TOON)", 12, MUTED, 500, MONO)
        return svg_wrap(b)

    frames = []
    frames.append((frame(0, 121, 1.0, "baseline", WASTE, ("JSON · 121 TOK", WASTE_BG, WASTE, WASTE)), 18))
    frames.append((frame(1, 121, 1.0, "analyzing columns...", GOLD, ("ENCODING", ELEV, GOLD, GOLD)), 12))
    # Smooth counter animation 121 -> 67
    for step in range(1, 10):
        frac = step / 9.0
        cur_tok = round(121 - (121 - 67) * frac)
        cur_bar = 1.0 - (1.0 - 67 / 121) * frac
        frames.append((frame(2, cur_tok, cur_bar, f"−{round((1 - cur_tok / 121) * 100)}% tokens", OK, ("JDOGO · COMPACT", ELEV, CYAN, CYAN)), 2))
    frames.append((frame(3, 67, 67 / 121, "−45% saved", OK, ("LOSSLESS · −45%", OK_BG, OK, OK)), 28))
    render_gif(frames, fps=10, out_path=OUT / "demo-compress.gif")


def build_mcp_gif():
    """Animated @jdogo/mcp-proxy terminal walkthrough.

    Every figure is measured (o200k_base, all tool output): benchmarks/mcp-dogfood/README.md for memory,
    filesystem and git, and the lead example (the filesystem server reading the two orders JSON files,
    22,137 -> 8,984 tokens); SQLite, fetch and the 33.2% total are the @jdogo/mcp-proxy 3.1.0 run in the
    spec 2.4.1 changelog (jdogo-spec CHANGELOG.md).
    """
    def frame(step):
        b = window_chrome("npx -y @jdogo/mcp-proxy  —  zero-code MCP savings", ("SPEC 2.4 · ZERO CODE", ELEV, CYAN, BORDER_HI))
        b += txt(42, 86, "$ claude mcp add fs -- npx -y @jdogo/mcp-proxy -- npx -y @modelcontextprotocol/server-filesystem ./data", 12, CYAN, 600, MONO)

        # Architecture boxes
        boxes = [
            (42, 110, 230, "MCP Server (filesystem)", "read_file orders JSON x2", "22,137 tokens (JSON)", step >= 1, WASTE),
            (365, 110, 230, "@jdogo/mcp-proxy", "verify lossless & net-cheaper", "10 of 10 exact round trips", step >= 2, CYAN),
            (688, 110, 230, "Claude / Cursor / Codex", "reads exact JDogo table", "8,984 tokens (−59%)", step >= 3, OK),
        ]
        for bx, by, bw, t1, t2, t3, active, acc in boxes:
            bd = acc if active else BORDER
            b += f'<rect x="{bx}" y="{by}" width="{bw}" height="104" rx="10" fill="{BG}" stroke="{bd}" stroke-width="{2 if active else 1}"/>\n'
            b += txt(bx + 16, by + 30, t1, 13.5, INK if active else FAINT, 700)
            b += txt(bx + 16, by + 56, t2, 11.5, MUTED if active else FAINT, 400, MONO)
            b += txt(bx + 16, by + 84, t3, 12, acc if active else FAINT, 700, MONO)

        # Arrows
        for ax, active in [(278, step >= 2), (601, step >= 3)]:
            col = CYAN if active else BORDER_HI
            b += f'<line x1="{ax}" y1="162" x2="{ax + 78}" y2="162" stroke="{col}" stroke-width="2"/>\n'
            b += f'<polygon points="{ax + 82},162 {ax + 72},156 {ax + 72},168" fill="{col}"/>\n'

        # Report panel
        b += f'<rect x="42" y="236" width="{W - 84}" height="206" rx="10" fill="{BG}" stroke="{BORDER}" stroke-width="1"/>\n'
        b += txt(60, 264, "PROXY 3.1.0 ON 5 OFFICIAL MCP SERVERS  ·  ALL TOOL OUTPUT  ·  33.2% SAVED", 11.5, FAINT, 700, MONO, extra=' letter-spacing="0.05em"')
        rows = [
            ("Memory (knowledge graph)", 58.0, "JSON graph rewritten, lossless", OK),
            ("SQLite (row queries)", 53.5, "Python-style rows read exactly", OK),
            ("Filesystem (trees & JSON)", 51.0, "JSON shrunk; code files untouched", OK),
            ("Fetch (JSON downloads)", 28.9, "Leading text kept; JSON body shrunk", CYAN),
            ("Git (logs & diffs)", 0, "Plain text: passed through byte for byte", FAINT),
        ]
        visible = min(len(rows), max(0, step - 3))
        for i in range(visible):
            name, pct, note, col = rows[i]
            ry = 286 + i * 29
            b += txt(60, ry + 14, name, 12.5, INK, 600, MONO)
            b += f'<rect x="330" y="{ry + 4}" width="180" height="12" rx="4" fill="{ELEV}"/>\n'
            if pct > 0:
                b += f'<rect x="330" y="{ry + 4}" width="{180 * pct / 65:.0f}" height="12" rx="4" fill="{col}"/>\n'
            b += txt(525, ry + 14, f"−{pct:.1f}%" if pct else "0%", 12.5, col, 700, MONO)
            b += txt(585, ry + 14, note, 11.5, MUTED, 400, MONO)

        if step < 4:
            b += txt(60, 340, "Waiting for tool responses... (errors & plain text pass through untouched)", 12.5, FAINT, 400, MONO)
        return svg_wrap(b)

    frames = []
    for s, reps in [(1, 10), (2, 10), (3, 12), (4, 6), (5, 6), (6, 6), (7, 6), (8, 28)]:
        frames.append((frame(s), reps))
    render_gif(frames, fps=10, out_path=OUT / "demo-mcp-proxy.gif")


def build_ask_gif():
    """Animated comparison: reading rows (222/250) vs jdogo.ask() (250/250 exact, -94% tokens)."""
    def frame(step):
        b = window_chrome("jdogo.ask()  —  exact answers at 94% fewer tokens", ("250/250 EXACT", OK_BG, OK, OK))
        b += txt(42, 86, 'Question:  "How many orders are pending with total > 50?"   (2,000 rows)', 14, INK, 600)

        # Left pane: reading rows
        lx, lw = 42, 424
        b += f'<rect x="{lx}" y="106" width="{lw}" height="334" rx="10" fill="{BG}" stroke="{WASTE if step >= 2 else BORDER}" stroke-width="1"/>\n'
        b += txt(lx + 18, 134, "Model reads all 2,000 rows", 15, MUTED, 700)
        b += pill(lx + lw - 122, 116, "8,546 TOKENS", WASTE_BG, WASTE, WASTE, w=104)
        b += txt(lx + 18, 166, "Prompt: [all 2,000 rows in context...]", 12, FAINT, 400, MONO)
        if step >= 1:
            b += txt(lx + 18, 198, "LLM scans rows one by one...", 12, MUTED, 400, MONO)
        if step >= 2:
            b += f'<rect x="{lx + 18}" y="220" width="{lw - 36}" height="82" rx="8" fill="{WASTE_BG}" stroke="{WASTE}" stroke-width="1"/>\n'
            b += txt(lx + 32, 248, "Answer: 412   (off by 3!)", 14, WASTE, 700, MONO)
            b += txt(lx + 32, 274, "No row citations · no verification", 12, MUTED, 400, MONO)
            b += txt(lx + 18, 344, "Benchmark (5 models, 250 questions):", 12, FAINT, 600)
            b += f'<rect x="{lx + 18}" y="358" width="{lw - 36}" height="16" rx="5" fill="{ELEV}"/>\n'
            b += f'<rect x="{lx + 18}" y="358" width="{(lw - 36) * 222 / 250:.0f}" height="16" rx="5" fill="{WASTE}"/>\n'
            b += txt(lx + 18, 398, "222 / 250 right  (88.8%)  ·  8,546 tok/q", 13, WASTE, 700, MONO)

        # Right pane: jdogo.ask()
        rx, rw = 494, 424
        b += f'<rect x="{rx}" y="106" width="{rw}" height="334" rx="10" fill="{BG}" stroke="{OK if step >= 4 else AZURE}" stroke-width="1.5"/>\n'
        b += txt(rx + 18, 134, "jdogo.ask() local compute", 15, INK, 700)
        b += pill(rx + rw - 116, 116, "513 TOKENS", OK_BG, OK, OK, w=98)
        b += txt(rx + 18, 166, "1. Send tiny schema card (−94% tokens)", 12, CYAN, 600, MONO)
        if step >= 2:
            b += txt(rx + 18, 198, "2. Model writes query expression:", 12, MUTED, 500, MONO)
            b += f'<rect x="{rx + 18}" y="208" width="{rw - 36}" height="32" rx="6" fill="{ELEV}" stroke="{BORDER_HI}" stroke-width="1"/>\n'
            b += txt(rx + 30, 229, 'count where status = "pending" and total > 50', 11.5, CYAN, 700, MONO)
        if step >= 3:
            b += txt(rx + 18, 262, "3. JDogo evaluates & double-checks:", 12, MUTED, 500, MONO)
            b += f'<rect x="{rx + 18}" y="272" width="{rw - 36}" height="52" rx="8" fill="{OK_BG}" stroke="{OK}" stroke-width="1"/>\n'
            b += txt(rx + 30, 294, 'answer: 415   ·   check: "passed"', 13.5, OK, 700, MONO)
            b += txt(rx + 30, 314, "row_refs: [1002, 1009, 1014, ...]", 11.5, INK, 400, MONO)
        if step >= 4:
            b += txt(rx + 18, 344, "Benchmark (5 models, 250 questions):", 12, FAINT, 600)
            b += f'<rect x="{rx + 18}" y="358" width="{rw - 36}" height="16" rx="5" fill="{OK}"/>\n'
            b += txt(rx + 18, 398, "250 / 250 right (100.0%)  ·  −94% tokens", 13, OK, 700, MONO)

        return svg_wrap(b)

    frames = []
    for s, reps in [(0, 10), (1, 10), (2, 12), (3, 12), (4, 30)]:
        frames.append((frame(s), reps))
    render_gif(frames, fps=10, out_path=OUT / "demo-ask.gif")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    build_compress_gif()
    build_mcp_gif()
    build_ask_gif()
    for name in ("demo-compress.gif", "demo-mcp-proxy.gif", "demo-ask.gif"):
        p = OUT / name
        print(f"Wrote {p.relative_to(ROOT)} ({p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
