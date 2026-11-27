/* JDogo site: theme, menu, tabs, copy buttons, the hero demo, and figures read from the evidence file. */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch { /* private mode */ } },
  };
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---------- theme ----------
  const root = document.documentElement;
  const saved = store.get('jdogo-theme');
  if (saved) root.dataset.theme = saved;
  $$('[data-theme-toggle]').forEach((b) => b.addEventListener('click', () => {
    const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
    root.dataset.theme = dark ? 'light' : 'dark';
    store.set('jdogo-theme', root.dataset.theme);
  }));

  // ---------- mobile menu ----------
  $$('[data-menu]').forEach((b) => b.addEventListener('click', () => {
    const nav = document.getElementById(b.getAttribute('aria-controls'));
    const open = nav.classList.toggle('open');
    b.setAttribute('aria-expanded', String(open));
  }));

  // ---------- current page in the nav ----------
  const here = location.pathname.replace(/\.html$/, '').replace(/\/index$/, '/');
  $$('.nav a').forEach((a) => {
    const p = a.getAttribute('href');
    if (p && p !== '/' && (here === p || (p.endsWith('/') && here.startsWith(p)))) a.setAttribute('aria-current', 'page');
  });

  // ---------- copy ----------
  async function copy(text, btn) {
    try {
      await navigator.clipboard.writeText(text);
      const old = btn.textContent;
      btn.textContent = 'Copied';
      setTimeout(() => { btn.textContent = old; }, 1400);
    } catch {
      btn.textContent = 'Press Ctrl+C';
    }
  }
  window.jdogoCopy = copy;

  $$('.code').forEach((box) => {
    if (box.querySelector('.code-copy')) return;
    const pre = box.querySelector('pre');
    if (!pre) return;
    const b = document.createElement('button');
    b.className = 'code-copy';
    b.type = 'button';
    b.textContent = 'Copy';
    b.addEventListener('click', () => copy(pre.innerText.replace(/\n$/, ''), b));
    box.appendChild(b);
  });

  // ---------- install strip ----------
  $$('[data-install]').forEach((box) => {
    const code = $('[data-install-cmd]', box);
    $$('[role="tab"]', box).forEach((t) => t.addEventListener('click', () => {
      $$('[role="tab"]', box).forEach((x) => x.setAttribute('aria-selected', String(x === t)));
      code.textContent = t.dataset.cmd;
    }));
    $('[data-copy-install]', box).addEventListener('click', (e) => copy(code.textContent, e.currentTarget));
  });

  // ---------- tabs (language choice is remembered across pages) ----------
  function selectTab(group, tab) {
    $$('[role="tab"]', group).forEach((t) => {
      const on = t === tab;
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
      const panel = document.getElementById(t.getAttribute('aria-controls'));
      if (panel) panel.hidden = !on;
    });
  }
  const savedLang = store.get('jdogo-lang');
  $$('[data-tabs]').forEach((group) => {
    const tabs = $$('[role="tab"]', group);
    tabs.forEach((t, i) => {
      t.addEventListener('click', () => {
        selectTab(group, t);
        store.set('jdogo-lang', t.textContent.trim());
        // keep every other tab group on the same language
        $$('[data-tabs]').forEach((g) => {
          if (g === group) return;
          const m = $$('[role="tab"]', g).find((x) => x.textContent.trim() === t.textContent.trim());
          if (m) selectTab(g, m);
        });
      });
      t.addEventListener('keydown', (e) => {
        const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (!d) return;
        const n = tabs[(i + d + tabs.length) % tabs.length];
        n.focus();
        n.click();
      });
    });
    const pick = tabs.find((t) => t.textContent.trim() === savedLang);
    if (pick) selectTab(group, pick);
  });

  // ---------- hero demo: keys get struck out, the header and rows arrive ----------
  const hoist = $('#hoist');
  function play() {
    if (!hoist) return;
    const lines = $$('#hoistJd .hl', hoist);
    const count = $('[data-hoist-count]', hoist);
    if (reduced) { hoist.classList.add('struck'); return; }
    hoist.classList.remove('struck');
    hoist.classList.add('armed');
    if (count) count.textContent = '121';
    void hoist.offsetWidth;
    setTimeout(() => hoist.classList.add('struck'), 500);
    lines.forEach((l, i) => {
      l.style.transitionDelay = `${1100 + i * 140}ms`;
    });
    setTimeout(() => {
      hoist.classList.remove('armed');
      if (count) {
        let v = 121;
        const tick = setInterval(() => {
          v -= 4;
          if (v <= 69) { v = 69; clearInterval(tick); }
          count.textContent = String(v);
        }, 28);
      }
    }, 1000);
    setTimeout(() => lines.forEach((l) => { l.style.transitionDelay = ''; }), 2400);
  }
  if (hoist) {
    if ('IntersectionObserver' in window && !reduced) {
      const io = new IntersectionObserver((es) => {
        if (es.some((e) => e.isIntersecting)) { io.disconnect(); play(); }
      }, { threshold: 0.4 });
      io.observe(hoist);
    } else {
      play();
    }
    const r = $('[data-replay]', hoist);
    if (r) r.addEventListener('click', play);
  }

  // ---------- hero demo: edit the JSON, watch JDogo and the token counts follow ----------
  const editBtn = $('[data-edit]');
  if (hoist && editBtn) {
    const pre = $('#hoistJson'), area = $('#hoistEdit'), jd = $('#hoistJd');
    const jsonCount = $('[data-json-count]'), jdCount = $('[data-hoist-count]');
    const jsonLabel = $('[data-json-label]'), jdLabel = $('[data-jd-label]');
    const replayBtn = $('[data-replay]', hoist);
    const cap = $('figcaption > span', hoist);
    const nf = new Intl.NumberFormat('en-US');
    let timer, seq = 0;
    async function update() {
      const my = ++seq;
      let data;
      try { data = JSON.parse(area.value); } catch (e) {
        jdLabel.textContent = 'Waiting for valid JSON…';
        return;
      }
      if (area.value.length > 20000) { jdLabel.textContent = 'Over 20 KB: open it in the playground'; return; }
      jdLabel.textContent = 'Encoding…';
      try {
        const res = await fetch('/api/encode', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ data, mode: 'compact' }) });
        const r = await res.json();
        if (my !== seq) return;
        if (!res.ok) { jdLabel.textContent = res.status === 429 ? 'Typing fast: pausing a moment…' : (r.error || 'Could not encode this'); if (res.status === 429) { clearTimeout(timer); timer = setTimeout(update, 2000); } return; }
        jd.innerHTML = window.JDogoHL ? window.JDogoHL.jdogo(r.text) : r.text.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
        const j = r.jsonTokensCl100k, d = r.tokensCl100k;
        jsonCount.textContent = nf.format(j);
        jdCount.textContent = nf.format(d);
        jsonLabel.textContent = `${nf.format(j)} tokens`;
        const saved = j ? Math.round((1 - d / j) * 100) : 0;
        jdLabel.textContent = `${nf.format(d)} tokens, ${saved >= 0 ? `${saved}% fewer` : `${-saved}% more`}`;
        $('.meter.jd', hoist).style.setProperty('--w', `${Math.min(100, (d / Math.max(j, 1)) * 100).toFixed(1)}%`);
      } catch {
        if (my === seq) jdLabel.textContent = 'The server is not reachable';
      }
    }
    editBtn.addEventListener('click', () => {
      const on = editBtn.getAttribute('aria-pressed') !== 'true';
      editBtn.setAttribute('aria-pressed', String(on));
      editBtn.textContent = on ? 'Done editing' : 'Edit the data';
      if (on && !area.value) area.value = pre.textContent;
      pre.hidden = on;
      area.hidden = !on;
      replayBtn.hidden = on;
      hoist.classList.remove('armed');
      hoist.classList.add('struck');
      cap.textContent = on ? 'Change any value, add a row or a key. Counts use the GPT-4 tokenizer (cl100k).' : 'Counted with the GPT-4 tokenizer (cl100k).';
      if (on) { area.focus(); update(); }
    });
    area.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(update, 450); });
  }

  // ---------- savings calculator ----------
  const calc = $('#calc');
  function runCalc() {
    const num = (id) => Math.max(0, Number($(id).value) || 0);
    const tok = num('#cTok'), req = num('#cReq'), price = num('#cPrice'), cut = Math.min(95, num('#cCut'));
    const json = tok * req * price / 1e6;
    const jd = json * (1 - cut / 100);
    const usd = (v) => new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: v < 100 ? 2 : 0 }).format(v);
    $('#cSave').textContent = usd(json - jd);
    $('#cDetail').textContent = `${usd(json)} with JSON, ${usd(jd)} with JDogo. ${usd((json - jd) * 12)} a year.`;
  }
  if (calc) {
    calc.addEventListener('input', runCalc);
    calc.addEventListener('submit', (e) => e.preventDefault());
    runCalc();
  }

  // ---------- figures from the evidence file ----------
  const evEls = $$('[data-ev]');
  const bars = $('#proofBars');
  if (evEls.length || bars) {
    const base = document.querySelector('meta[name="jdogo-root"]')?.content || '/';
    fetch(`${base}studio/summary.json`).then((r) => (r.ok ? r.json() : null)).then((ev) => {
      if (!ev) return;
      const nf = new Intl.NumberFormat('en-US');
      const b = ev.totals?.benchmark || {};
      const all = ev.totals?.all || {};
      const e1 = ev.experiments?.E1?.arms || [];
      const arm = (id) => e1.find((a) => a.id === id);
      const val = {
        tokVsJson: b.vsJsonTokensPct != null && `−${b.vsJsonTokensPct.toFixed(1)}%`,
        tokVsToon: b.vsToonTokensPct != null && `−${b.vsToonTokensPct.toFixed(1)}%`,
        gzVsJson: b.vsJsonGzipPct != null && `−${b.vsJsonGzipPct.toFixed(1)}%`,
        trips: all.formats?.jdogo && `${all.formats.jdogo.exactRoundTrips}/${all.count}`,
        toonTrips: all.formats?.toon && String(all.formats.toon.exactRoundTrips),
        avroTrips: all.formats?.avro && String(all.formats.avro.exactRoundTrips),
        e1Compute: arm('JDOGO_COMPUTE_SCHEMA') && `${arm('JDOGO_COMPUTE_SCHEMA').correct}/${arm('JDOGO_COMPUTE_SCHEMA').of}`,
        e1Rows: arm('JDOGO_AUTO') && `${arm('JDOGO_AUTO').correct}/${arm('JDOGO_AUTO').of}`,
        built: ev.builtAt && ev.builtAt.slice(0, 10),
      };
      // Only touch what differs from the figures already in the page, so nothing flickers
      evEls.forEach((el) => { const v = val[el.dataset.ev]; if (v && el.textContent !== v) el.textContent = v; });
      if (calc && b.vsJsonTokensPct != null && document.activeElement?.id !== 'cCut') {
        $('#cCut').value = b.vsJsonTokensPct.toFixed(1);
        runCalc();
      }
      if (bars && b.formats) {
        const order = [['json_pretty', 'JSON, pretty'], ['xml', 'XML'], ['yaml', 'YAML'], ['json', 'JSON'], ['toon', 'TOON'], ['jdogo', 'JDogo']];
        const max = Math.max(...order.map(([k]) => b.formats[k]?.tokensCl100k || 0));
        const html = order.filter(([k]) => b.formats[k]).map(([k, l]) => {
          const v = b.formats[k].tokensCl100k;
          return `<div class="bar${k === 'jdogo' ? ' jd' : ''}"><span>${l}</span><i style="--w:${(v / max * 100).toFixed(1)}%"></i><b>${nf.format(v)}</b></div>`;
        }).join('');
        const now = [...bars.querySelectorAll('b')].map((x) => x.textContent).join('|');
        const next = order.filter(([k]) => b.formats[k]).map(([k]) => nf.format(b.formats[k].tokensCl100k)).join('|');
        if (now !== next) bars.innerHTML = html;
      }
    }).catch(() => { /* the static figures in the page stay */ });
  }
})();
