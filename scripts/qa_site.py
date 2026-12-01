#!/usr/bin/env python3
"""Quality gates for the JDogo website and playground: accessibility, end-to-end, performance, visual.

    python3 scripts/qa_site.py all      --url http://localhost:8095
    python3 scripts/qa_site.py a11y     # axe-core on every page, light and dark: no serious or critical issues
    python3 scripts/qa_site.py e2e      # every playground tool runs on a sample and shows a result
    python3 scripts/qa_site.py perf     # bytes each page needs (gzipped) stay under budget
    python3 scripts/qa_site.py mobile   # every page fits a 375 px phone screen: nothing scrolls sideways
    python3 scripts/qa_site.py visual [--update]   # screenshots at 375/768/1440 px, light and dark, against baselines

How it works: pages refuse to be framed (frame-ancestors 'none'), so a local proxy forwards everything to the
playground server, removes that one restriction, and serves a small test harness from the same origin. Headless
Chrome opens the harness, which loads each page in a frame and runs axe-core (a11y) or clicks through the tools
(e2e), then writes its findings into the page for this script to read.

axe-core 4.10.2 (MPL-2.0) is downloaded once from cdnjs into review/qa/ and checked against a pinned SHA-256.
Visual baselines live in review/visual/baseline/ (rendering differs between machines, so they are not committed).
"""
import argparse
import gzip
import hashlib
import http.server
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QA = os.path.join(ROOT, "review", "qa")
AXE_URL = "https://cdnjs.cloudflare.com/ajax/libs/axe-core/4.10.2/axe.min.js"
AXE_SHA256 = "b511cd9dec01c76f4b2ad1723b66b6db37d4c2eb4ed199076e1829d9ee7b75e3"
PAGES = ["/", "/playground", "/benchmarks", "/docs/", "/docs/quickstart", "/docs/format", "/docs/ai", "/docs/mcp",
         "/docs/grounded-compute", "/docs/use-analytics", "/docs/api", "/nope-404",
         "/playground#encode&s=case:t_flat_100"]  # the Encode result, with its "Why this format" panel
# Gzipped bytes a first visit needs before the page is usable (HTML, CSS, scripts, the preloaded font, its data)
BUDGET = {"/": 150_000, "/docs/format": 150_000, "/playground": 200_000, "/benchmarks": 260_000}
RUNTIME_DATA = {"/": ["/studio/summary.json"], "/benchmarks": ["/studio/evidence.json"],
                "/playground": ["/api/compare/cases", "/studio/summary.json"]}
VISUAL = ["/", "/playground", "/benchmarks", "/docs/format"]
WIDTHS = [375, 768, 1440]

HARNESS = r"""<!doctype html><meta charset="utf-8"><title>qa</title>
<body style="margin:0"><pre id="result"></pre>
<script>
(async () => {
  const q = new URLSearchParams(location.search);
  const mode = q.get('mode');
  const pages = JSON.parse(q.get('pages') || '[]');
  const frame = document.createElement('iframe');
  frame.style.cssText = mode === 'mobile' ? 'width:375px;height:812px;border:0' : 'width:1280px;height:900px;border:0';
  document.body.appendChild(frame);
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const load = (url) => new Promise((res) => { frame.onload = () => res(); frame.src = url; });
  const until = async (fn, ms = 60000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { try { if (fn()) return true; } catch {} await sleep(150); } return false; };
  const out = {};
  try {
    if (mode === 'a11y') {
      for (const p of pages) {
        await load(p);
        await sleep(3200); // let one-time animations finish, or axe measures text mid-fade
        // and let running tools settle: results are dimmed on purpose while a newer one loads
        await until(() => !frame.contentDocument.querySelector('.tool.loading, .ed-loading:not([hidden])'), 30000);
        if (p.includes('#encode')) {
          await until(() => frame.contentDocument.querySelector('#encodeOut .stats'), 30000);
        }
        // a result that just arrived fades in from 30% opacity; wait until no finite animation is running
        // and until result/stats elements have completed fade-in (computed opacity is 1)
        await until(() => {
          const d = frame.contentDocument;
          const win = frame.contentWindow;
          const anims = d.getAnimations ? d.getAnimations() : [];
          for (const a of anims) {
            if (a.playState === 'running' && a.effect?.getComputedTiming().iterations !== Infinity) {
              try { a.finish(); } catch {}
            }
          }
          const els = d.querySelectorAll('.stats, .stats > *, .out, .out > *');
          for (const el of els) {
            if (win.getComputedStyle && parseFloat(win.getComputedStyle(el).opacity) < 0.99) return false;
          }
          return true;
        }, 30000);
        await sleep(300);
        const d = frame.contentDocument;
        await new Promise((res, rej) => { const s = d.createElement('script'); s.src = '/__qa/axe.min.js'; s.onload = res; s.onerror = rej; d.head.appendChild(s); });
        const r = await frame.contentWindow.axe.run(d, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] } });
        out[p] = r.violations.map((v) => ({ id: v.id, impact: v.impact, help: v.help, count: v.nodes.length,
          nodes: v.nodes.slice(0, 3).map((n) => n.target.join(' ')) }));
      }
    } else if (mode === 'mobile') {
      for (const p of pages) {
        await load(p);
        await sleep(1200);
        const d = frame.contentDocument, vw = d.documentElement.clientWidth;
        // Wide code, tables and tab strips scroll inside their own box; the page itself must not.
        const wide = [...d.querySelectorAll('body *')].filter((e) => {
          const r = e.getBoundingClientRect();
          if (!(r.width > 0 && r.right > vw + 1)) return false;
          for (let a = e.parentElement; a && a !== d.body; a = a.parentElement) {
            const ox = getComputedStyle(a).overflowX;
            if (ox === 'auto' || ox === 'scroll' || ox === 'hidden') return false;
          }
          return true;
        }).slice(0, 3).map((e) => e.tagName.toLowerCase() + (e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : '') + ' ' + Math.round(e.getBoundingClientRect().right) + 'px');
        out[p] = { width: vw, scrollWidth: d.documentElement.scrollWidth, wide };
      }
    } else if (mode === 'e2e') {
      await load('/playground#compare&s=case:t_flat_100');
      const d = () => frame.contentDocument;
      out.loaded = await until(() => d().querySelector('#compareOut .headline'));
      const tools = [...d().querySelectorAll('.tool-tabs [role=tab]')].map((b) => b.dataset.tool);
      out.tools = {};
      for (const t of tools) {
        d().querySelector(`.tool-tabs [data-tool="${t}"]`).click();
        await sleep(300);
        if (t === 'decode') d().querySelector('#decFromEnc').click();
        const pane = d().querySelector(`#t-${t}`);
        const run = pane.querySelector('.run');
        if (run && !run.hidden) run.click();
        await sleep(200);
        const outEl = pane.querySelector('.out');
        const done = await until(() => !pane.classList.contains('loading') && outEl && !outEl.querySelector('.skel'), t === 'tests' ? 90000 : 30000);
        const err = outEl?.querySelector('.err-box')?.innerText || null;
        out.tools[t] = { done, error: err, text: (outEl?.innerText || '').replace(/\s+/g, ' ').slice(0, 90),
          why: t === 'encode' ? (outEl?.querySelector('.why h3')?.innerText || null) : undefined };
      }
    }
  } catch (e) { out.harnessError = String(e && e.stack || e); }
  document.getElementById('result').textContent = JSON.stringify(out);
  document.title = 'done';
})();
</script>"""


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def ensure_axe():
    path = os.path.join(QA, "axe.min.js")
    if not os.path.exists(path):
        os.makedirs(QA, exist_ok=True)
        req = urllib.request.Request(AXE_URL, headers={"User-Agent": "jdogo-qa"})
        with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
            f.write(r.read())
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if digest != AXE_SHA256:
        raise SystemExit(f"axe.min.js checksum mismatch ({digest}); delete {path} and retry")
    return path


def start_proxy(upstream):
    axe = None

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body, ctype):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _forward(self):
            if self.path.startswith("/__qa/harness"):
                return self._send(200, HARNESS.encode(), "text/html; charset=utf-8")
            if self.path == "/__qa/axe.min.js":
                return self._send(200, open(axe, "rb").read(), "application/javascript")
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length) if length else None
            req = urllib.request.Request(upstream + self.path, data=body, method=self.command,
                                         headers={k: v for k, v in self.headers.items() if k.lower() not in ("host", "connection")})
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    status, headers, data = r.status, r.headers, r.read()
            except urllib.error.HTTPError as e:
                status, headers, data = e.code, e.headers, e.read()
            self.send_response(status)
            for k, v in headers.items():
                kl = k.lower()
                if kl in ("x-frame-options", "transfer-encoding", "connection", "content-length"):
                    continue
                if kl == "content-security-policy":
                    v = ";".join(p for p in v.split(";") if "frame-ancestors" not in p)
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        do_GET = do_POST = _forward

    axe = ensure_axe()
    port = free_port()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{port}"


def chrome():
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        if shutil.which(name):
            return shutil.which(name)
    raise SystemExit("SKIP: no Chrome or Chromium on PATH")


def dump(url, budget_ms, dark=False, size="1280,900"):
    with tempfile.TemporaryDirectory(prefix="jdogo-qa-") as prof:
        cmd = [chrome(), "--headless=new", "--no-sandbox", "--disable-gpu", f"--user-data-dir={prof}",
               f"--window-size={size}", f"--virtual-time-budget={budget_ms}", "--dump-dom", url]
        if dark:
            cmd.insert(2, "--force-dark-mode")
        html = subprocess.run(cmd, capture_output=True, text=True, timeout=budget_ms / 1000 + 120).stdout
    m = re.search(r'<pre id="result">(.*?)</pre>', html, re.S)
    if not m or not m.group(1).strip():
        raise SystemExit("The harness did not finish; is the playground running?")
    import html as h
    return json.loads(h.unescape(m.group(1)))


def a11y(base):
    srv, proxy = start_proxy(base)
    failures = 0
    try:
        for dark in (False, True):
            q = urllib.parse.urlencode({"mode": "a11y", "pages": json.dumps(PAGES)})
            res = dump(f"{proxy}/__qa/harness.html?{q}", 120000, dark=dark)
            if "harnessError" in res:
                print("harness error:", res["harnessError"][:300])
                return 1
            theme = "dark" if dark else "light"
            for page, issues in res.items():
                bad = [i for i in issues if i["impact"] in ("serious", "critical")]
                failures += len(bad)
                status = "FAIL" if bad else "PASS"
                print(f"{status}  a11y {theme:5} {page}: {len(issues)} issue(s), {len(bad)} serious or critical")
                for i in issues:
                    print(f"        {i['impact']:9} {i['id']}: {i['help']} ({i['count']}) e.g. {i['nodes'][:1]}")
    finally:
        srv.shutdown()
    return 1 if failures else 0


def e2e(base):
    srv, proxy = start_proxy(base)
    try:
        res = dump(f"{proxy}/__qa/harness.html?mode=e2e", 400000)
    finally:
        srv.shutdown()
    if "harnessError" in res:
        print("harness error:", res["harnessError"][:300])
        return 1
    fails = 0
    print(f"{'PASS' if res.get('loaded') else 'FAIL'}  e2e playground loads a sample and compares it")
    fails += not res.get("loaded")
    # Diff needs an object, so on a table it must answer with its explanation, not a crash
    expected_error = {"diff": "compares JSON objects"}
    for tool, r in res.get("tools", {}).items():
        ok = r["done"] and (r["error"] is None or (tool in expected_error and expected_error[tool] in r["error"]))
        fails += not ok
        print(f"{'PASS' if ok else 'FAIL'}  e2e {tool:8} {r['error'] or r['text']}")
        if tool == "encode":
            # The "Why this format" panel must explain the cost of the text shown
            ok = bool(r.get("why"))
            fails += not ok
            print(f"{'PASS' if ok else 'FAIL'}  e2e encode panel: {r.get('why') or 'missing'}")
    return 1 if fails else 0


def mobile(base):
    """Every page fits a 375 px phone screen: the page itself never scrolls sideways."""
    srv, proxy = start_proxy(base)
    try:
        pages = ["/", "/playground", "/benchmarks"] + docs_pages()
        q = urllib.parse.urlencode({"mode": "mobile", "pages": json.dumps(pages)})
        res = dump(f"{proxy}/__qa/harness.html?{q}", 240000, size="375,812")
    finally:
        srv.shutdown()
    if "harnessError" in res:
        print("harness error:", res["harnessError"][:300])
        return 1
    fails = 0
    for page, r in res.items():
        ok = r["scrollWidth"] <= r["width"] and not r["wide"]
        fails += not ok
        detail = "" if ok else f": page is {r['scrollWidth']} px wide; " + ", ".join(r["wide"])
        print(f"{'PASS' if ok else 'FAIL'}  mobile {page}{detail}")
    return 1 if fails else 0


def docs_pages():
    """Every docs page, from the docs builder's navigation."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    from build_docs_site import NAV
    return ["/docs/" if k == "index" else f"/docs/{k}" for _, items in NAV for k, _ in items]


def perf(base):
    fails = 0
    for page, limit in BUDGET.items():
        html = urllib.request.urlopen(base + page, timeout=30).read()
        refs = set(re.findall(rb'(?:href|src)="(/(?:site|studio)/[^"?]+)', html))
        total, parts = len(gzip.compress(html)), [("html", len(gzip.compress(html)))]
        for ref in sorted(refs | {r.encode() for r in RUNTIME_DATA.get(page, [])}):
            ref = ref.decode()
            if ref.endswith(".png") or ref.endswith(".svg"):
                continue
            body = urllib.request.urlopen(base + ref, timeout=30).read()
            size = len(body) if ref.endswith(".woff2") else len(gzip.compress(body))
            total += size
            parts.append((ref, size))
        ok = total <= limit
        fails += not ok
        print(f"{'PASS' if ok else 'FAIL'}  perf {page:14} {total / 1024:6.1f} KB gzipped (budget {limit / 1024:.0f} KB)")
        for name, size in sorted(parts, key=lambda x: -x[1])[:4]:
            print(f"        {size / 1024:6.1f} KB  {name}")
    return 1 if fails else 0


def visual(base, update):
    try:
        from PIL import Image, ImageChops
    except ImportError:
        raise SystemExit("SKIP: visual checks need Pillow")
    shots = os.path.join(ROOT, "review", "visual", "current")
    baseline = os.path.join(ROOT, "review", "visual", "baseline")
    os.makedirs(shots, exist_ok=True)
    fails = 0
    for page in VISUAL:
        for w in WIDTHS:
            for dark in (False, True):
                name = f"{page.strip('/').replace('/', '_') or 'home'}-{w}-{'dark' if dark else 'light'}.png"
                path = os.path.join(shots, name)
                with tempfile.TemporaryDirectory(prefix="jdogo-shot-") as prof:
                    # reduced motion: one-time animations render their final state, so shots are repeatable
                    cmd = [chrome(), "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                           "--force-prefers-reduced-motion",
                           f"--user-data-dir={prof}", f"--window-size={w},900", "--virtual-time-budget=6000",
                           f"--screenshot={path}", base + page]
                    if dark:
                        cmd.insert(2, "--force-dark-mode")
                    subprocess.run(cmd, capture_output=True, timeout=120)
                ref = os.path.join(baseline, name)
                if update or not os.path.exists(ref):
                    os.makedirs(baseline, exist_ok=True)
                    shutil.copy(path, ref)
                    print(f"BASE  visual {name}")
                    continue
                a, b = Image.open(ref).convert("RGB"), Image.open(path).convert("RGB")
                if a.size != b.size:
                    fails += 1
                    print(f"FAIL  visual {name}: size {a.size} -> {b.size}")
                    continue
                diff = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 24 else 0)
                changed = sum(1 for v in diff.getdata() if v) / (a.size[0] * a.size[1])
                ok = changed <= 0.003
                fails += not ok
                if not ok:
                    diff.save(os.path.join(shots, "diff-" + name))
                print(f"{'PASS' if ok else 'FAIL'}  visual {name}: {changed * 100:.2f}% of pixels changed")
    return 1 if fails else 0


def main():
    import urllib.parse  # noqa: F401  (used by a11y)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("check", choices=["all", "a11y", "e2e", "perf", "mobile", "visual"])
    ap.add_argument("--url", default="http://localhost:8095")
    ap.add_argument("--update", action="store_true", help="visual: replace the baselines with new screenshots")
    args = ap.parse_args()
    base = args.url.rstrip("/")
    try:
        urllib.request.urlopen(base + "/api/health", timeout=10)
    except OSError as e:
        print(f"SKIP: playground not reachable at {base} ({e})")
        return 2
    runs = {"a11y": lambda: a11y(base), "e2e": lambda: e2e(base), "perf": lambda: perf(base), "mobile": lambda: mobile(base),
            "visual": lambda: visual(base, args.update)}
    selected = ["a11y", "e2e", "perf", "mobile"] if args.check == "all" else [args.check]
    codes = [runs[c]() for c in selected]
    return 1 if any(codes) else 0


if __name__ == "__main__":
    import urllib.parse
    sys.exit(main())
