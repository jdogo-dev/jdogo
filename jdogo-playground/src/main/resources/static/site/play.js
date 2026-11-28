/* JDogo playground: one input, eleven tools. Every number comes from the server's real codecs.
   Each run is a job: a newer run of the same tool cancels the older request, and a late answer is dropped. */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const HL = window.JDogoHL;
  const nf = new Intl.NumberFormat('en-US');
  const n = (v) => (v == null || Number.isNaN(v) ? '—' : nf.format(Math.round(v)));
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const size = (b) => (b == null ? '—' : b < 1024 ? `${n(b)} B` : b < 1024 * 1024 ? `${(b / 1024).toFixed(1)} KB` : `${(b / 1048576).toFixed(2)} MB`);
  const pct = (a, b) => (b ? (a / b - 1) * 100 : null);
  const signed = (v) => (v == null ? '—' : `${v <= 0 ? '−' : '+'}${Math.abs(v).toFixed(1)}%`);
  const usd = (v) => new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: v < 100 ? 2 : 0 }).format(v);
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch { /* full or blocked */ } },
  };
  const MAX_INPUT = 1024 * 1024;
  const HL_LIMIT = 200 * 1024; // above this the editor stays plain text so typing stays fast
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---------- server calls ----------
  class ServerError extends Error {
    constructor(message, status, retryAfter) { super(message); this.status = status; this.retryAfter = retryAfter; }
  }
  async function call(path, { json, raw, signal } = {}) {
    const opts = json !== undefined
      ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(json), signal }
      : raw !== undefined ? { method: 'POST', headers: { 'Content-Type': 'text/plain' }, body: raw, signal } : { signal };
    let res;
    try { res = await fetch(path, opts); } catch (e) {
      if (e.name === 'AbortError') throw e;
      throw new ServerError('The playground server is not reachable. Check your connection, then try again.', 0, null);
    }
    const text = await res.text();
    let data = null;
    try { data = JSON.parse(text); } catch { /* not JSON */ }
    const retry = Number(res.headers.get('Retry-After')) || 3;
    if (res.status === 429) throw new ServerError('Too many requests in a short time.', 429, retry);
    if (res.status === 503) throw new ServerError('The server is busy with other comparisons.', 503, retry);
    if (res.status === 413) throw new ServerError('This input is larger than the server accepts. Trim it below 1 MB and run again.', 413, null);
    if (!res.ok || data == null) throw new ServerError((data && data.error) || `The server answered ${res.status}: ${text.slice(0, 160)}`, res.status, null);
    if (data.ok === false && data.error) throw new ServerError(data.error, 200, null);
    return data;
  }

  const toast = (msg) => {
    const t = $('#toast');
    t.textContent = msg;
    t.hidden = false;
    clearTimeout(toast.h);
    toast.h = setTimeout(() => { t.hidden = true; }, 2200);
  };
  const announce = (msg) => { $('#announce').textContent = ''; setTimeout(() => { $('#announce').textContent = msg; }, 30); };
  const copyText = async (text, label = 'Copied') => {
    try { await navigator.clipboard.writeText(text); toast(label); } catch { toast('The browser blocked copying. Select the text and press Ctrl+C.'); }
  };
  const download = (text, name) => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([text], { type: 'text/plain;charset=utf-8' }));
    a.download = name;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    toast(`Downloaded ${name}`);
  };
  const codeBlock = (text, lang, extra = '') => `<pre class="code-out ${extra}" tabindex="0">${lang === 'json' ? HL.json(text) : lang === 'jdogo' ? HL.jdogo(text) : esc(text)}</pre>`;

  // ---------- tokenizer ----------
  let tok = store.get('jdogo-pg-tok') || 'cl100k';
  const tokKey = () => (tok === 'cl100k' ? 'tokensCl100k' : 'tokensO200k');
  const tokName = () => (tok === 'cl100k' ? 'GPT-4 tokens' : 'GPT-4o tokens');
  function setTok(t) {
    tok = t === 'o200k' ? 'o200k' : 'cl100k';
    store.set('jdogo-pg-tok', tok);
    $$('.tok-seg button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.tok === tok)));
    if (last.compare) renderCompare(last.compare);
    if (last.encode) renderEncode(last.encode);
    if (current === 'cost' && last.compare) renderCost();
  }
  $$('.tok-seg button').forEach((b) => b.addEventListener('click', () => setTok(b.dataset.tok)));

  // ---------- editor: highlighting and line numbers ----------
  const input = $('#input');
  const status = $('#inStatus');
  const hlCode = $('#edHl');
  const gutter = $('#gutter');
  const hlPre = $('.ed-hl');
  const last = {};
  let parsed = { text: null, data: undefined };
  let sampleName = null;

  function paintEditor() {
    const text = input.value;
    const big = text.length > HL_LIMIT;
    $('#editor').classList.toggle('plain', big);
    hlCode.innerHTML = big ? '' : `${HL.auto(text)}\n`;
    const lines = text.split('\n').length;
    if (gutter.childElementCount !== lines) {
      gutter.textContent = Array.from({ length: Math.min(lines, 100000) }, (_, i) => i + 1).join('\n');
    }
    syncScroll();
  }
  function syncScroll() {
    hlPre.style.transform = `translate(${-input.scrollLeft}px, ${-input.scrollTop}px)`;
    gutter.style.transform = `translateY(${-input.scrollTop}px)`;
  }
  input.addEventListener('scroll', syncScroll);

  function describe(v) {
    if (Array.isArray(v)) return `list of ${n(v.length)} ${v.length === 1 ? 'item' : 'items'}`;
    if (v && typeof v === 'object') return `object with ${n(Object.keys(v).length)} keys`;
    return typeof v;
  }
  function setStatus(kind, msg) {
    status.className = `status ${kind}`;
    status.innerHTML = `<span class="dot"></span><span>${esc(msg)}</span>`;
  }
  function checkInput() {
    const text = input.value;
    const bytes = new Blob([text]).size;
    const from = sampleName ? `${sampleName}: ` : '';
    if (!text.trim()) { setStatus('', 'Empty. Paste JSON or JDogo, open a file, or load a sample.'); return; }
    if (bytes > MAX_INPUT) { setStatus('err', `${size(bytes)}: over the 1 MB limit. Trim the input.`); return; }
    try {
      const v = JSON.parse(text);
      setStatus('ok', `${from}JSON, ${describe(v)}, ${size(bytes)}`);
    } catch {
      const other = bytes < 300000 ? parseTabular(text) : null;
      if (other) setStatus('ok', `${from}${other.kind}, ${describe(other.rows)}, ${size(bytes)}`);
      else setStatus('', `${from}not JSON, CSV or NDJSON, so it will be read as JDogo. ${size(bytes)}`);
    }
  }
  let saveT, paintT;
  input.addEventListener('input', () => {
    sampleName = null;
    if (sample.value) sample.value = '';
    clearTimeout(paintT);
    paintT = setTimeout(paintEditor, input.value.length > 50000 ? 120 : 0);
    checkInput();
    clearTimeout(saveT);
    saveT = setTimeout(() => { if (input.value.length < 300000) store.set('jdogo-pg-input', input.value); }, 400);
  });
  // Tab indents; Esc then Tab leaves the editor, so keyboard users are never trapped
  let escaped = false;
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { escaped = true; return; }
    if (e.key === 'Tab' && !e.shiftKey && !e.ctrlKey && !e.metaKey && !escaped) {
      e.preventDefault();
      document.execCommand('insertText', false, '  ');
    }
    escaped = false;
  });

  function editorLoading(msg) {
    const el = $('#edLoading');
    if (msg) { el.querySelector('span').textContent = msg; el.hidden = false; } else el.hidden = true;
  }

  async function getData(signal) {
    const text = input.value;
    if (parsed.text === text && parsed.data !== undefined) return parsed.data;
    if (!text.trim()) throw new ServerError('Add some data first: paste JSON, open a file, or load a sample.', 0, null);
    if (new Blob([text]).size > MAX_INPUT) throw new ServerError('The input is over 1 MB. Trim it and run again.', 0, null);
    let data;
    try {
      data = JSON.parse(text);
    } catch (jsonErr) {
      const other = parseTabular(text);
      if (other) {
        parsed = { text, data: other.rows };
        setStatus('ok', `${sampleName ? `${sampleName}: ` : ''}${other.kind}, ${describe(other.rows)}`);
        return other.rows;
      }
      try {
        data = await call('/api/decode', { raw: text, signal });
        setStatus('ok', `${sampleName ? `${sampleName}: ` : ''}JDogo, decoded to ${describe(data)}`);
      } catch (e) {
        if (e.name === 'AbortError') throw e;
        setStatus('err', 'Neither valid JSON nor valid JDogo.');
        throw new ServerError(`This is neither valid JSON (${jsonErr.message}) nor valid JDogo (${e.message}).`, 0, null);
      }
    }
    parsed = { text, data };
    return data;
  }
  /** NDJSON, CSV or TSV (as pasted from a spreadsheet) as a list of rows, or null. JDogo starts with '@' or '!'. */
  function parseTabular(text) {
    const lines = text.replace(/\r\n?/g, '\n').split('\n').filter((l) => l.trim());
    if (lines.length < 2 || /^[@!]/.test(lines[0])) return null;
    if (lines.every((l) => /^\s*\{/.test(l))) {
      try { return { kind: 'NDJSON', rows: lines.map((l) => JSON.parse(l)) }; } catch { return null; }
    }
    const tabs = (lines[0].match(/\t/g) || []).length, commas = (lines[0].match(/,/g) || []).length;
    const sep = tabs > 0 && tabs >= commas ? '\t' : commas > 0 ? ',' : null;
    if (!sep) return null;
    const split = (line) => {
      const out = [];
      let cur = '', q = false;
      for (let i = 0; i < line.length; i++) {
        const c = line[i];
        if (q) {
          if (c === '"' && line[i + 1] === '"') { cur += '"'; i++; } else if (c === '"') q = false; else cur += c;
        } else if (c === '"' && cur === '') q = true;
        else if (c === sep) { out.push(cur); cur = ''; } else cur += c;
      }
      out.push(cur);
      return out;
    };
    const head = split(lines[0]).map((h) => h.trim());
    if (head.some((h) => !h) || new Set(head).size !== head.length) return null;
    const NUM = /^-?(0|[1-9]\d*)(\.\d+)?([eE][+-]?\d+)?$/;
    const cell = (v) => (v === '' ? null : v === 'true' ? true : v === 'false' ? false : NUM.test(v) && Number.isSafeInteger(Math.trunc(Number(v))) ? Number(v) : v);
    const rows = [];
    for (const line of lines.slice(1)) {
      const cells = split(line);
      if (cells.length !== head.length) return null;
      rows.push(Object.fromEntries(head.map((h, i) => [h, cell(cells[i])])));
    }
    return { kind: sep === '\t' ? 'TSV' : 'CSV', rows };
  }

  // ---------- recent inputs (kept in this browser only) ----------
  const recentSel = $('#recent');
  const readRecent = () => { try { return JSON.parse(store.get('jdogo-pg-recent') || '[]'); } catch { return []; } };
  function fillRecent() {
    const list = readRecent();
    recentSel.hidden = !list.length;
    const when = (t) => new Date(t).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    recentSel.innerHTML = '<option value="">Recent…</option>' + list.map((r, i) => `<option value="${i}">${esc(r.name)} (${size(r.size)}, ${when(r.at)})</option>`).join('');
  }
  function rememberInput() {
    const text = input.value;
    if (!text.trim() || text.length > 100000) return;
    const list = readRecent().filter((r) => r.text !== text);
    list.unshift({ name: sampleName || 'Your data', text, size: new Blob([text]).size, at: Date.now() });
    store.set('jdogo-pg-recent', JSON.stringify(list.slice(0, 10)));
    fillRecent();
  }
  recentSel.addEventListener('change', () => {
    const r = readRecent()[Number(recentSel.value)];
    recentSel.value = '';
    if (r) { setInput(r.text, r.name); toast(`Loaded ${r.name}`); runTool(); }
  });

  function setInput(text, name = null) {
    input.value = text;
    sampleName = name;
    parsed = { text: null };
    input.scrollTop = 0;
    input.scrollLeft = 0;
    paintEditor();
    checkInput();
    if (text.length < 300000) store.set('jdogo-pg-input', text);
  }

  $('#prettify').addEventListener('click', async () => {
    try { setInput(JSON.stringify(await getData(), null, 2), sampleName); toast('Formatted'); } catch (e) { toast(e.message); }
  });
  $('#clear').addEventListener('click', () => { setInput(''); sample.value = ''; input.focus(); });
  $('#openFile').addEventListener('click', () => $('#fileInput').click());
  const readFile = (file) => {
    if (!file) return;
    if (file.size > MAX_INPUT) { setStatus('err', `${file.name} is ${size(file.size)}. The limit is 1 MB.`); return; }
    editorLoading(`Reading ${file.name}…`);
    file.text().then((t) => {
      setInput(t, file.name);
      announce(`Loaded ${file.name}`);
      runTool();
    }).catch(() => setStatus('err', `Could not read ${file.name}.`)).finally(() => editorLoading(null));
  };
  $('#fileInput').addEventListener('change', (e) => { readFile(e.target.files[0]); e.target.value = ''; });
  const ed = $('#editor');
  ed.addEventListener('dragover', (e) => { e.preventDefault(); ed.classList.add('drag'); });
  ed.addEventListener('dragleave', () => ed.classList.remove('drag'));
  ed.addEventListener('drop', (e) => { e.preventDefault(); ed.classList.remove('drag'); readFile(e.dataTransfer.files[0]); });

  // ---------- resizable panes ----------
  const pg = $('.pg');
  const resizer = $('#resizer');
  function setSplit(p) {
    const v = Math.max(20, Math.min(70, p));
    pg.style.setProperty('--in-w', `${v}%`);
    resizer.setAttribute('aria-valuenow', String(Math.round(v)));
    store.set('jdogo-pg-split', String(v));
  }
  const savedSplit = Number(store.get('jdogo-pg-split'));
  if (savedSplit) setSplit(savedSplit);
  resizer.addEventListener('pointerdown', (e) => {
    resizer.setPointerCapture(e.pointerId);
    pg.classList.add('resizing');
    const move = (ev) => setSplit(((ev.clientX - pg.getBoundingClientRect().left) / pg.clientWidth) * 100);
    const up = () => { pg.classList.remove('resizing'); resizer.removeEventListener('pointermove', move); };
    resizer.addEventListener('pointermove', move);
    resizer.addEventListener('pointerup', up, { once: true });
  });
  resizer.addEventListener('keydown', (e) => {
    const cur = Number(resizer.getAttribute('aria-valuenow'));
    if (e.key === 'ArrowLeft') { e.preventDefault(); setSplit(cur - 2); }
    if (e.key === 'ArrowRight') { e.preventDefault(); setSplit(cur + 2); }
  });
  resizer.addEventListener('dblclick', () => setSplit(38));

  // ---------- samples ----------
  let evidenceP = null;
  const evidence = () => (evidenceP ||= fetch('/studio/evidence.json').then((r) => r.json()));
  const sample = $('#sample');
  let sampleTitles = {};
  async function loadSamples() {
    sample.innerHTML = '<option value="">Loading samples…</option>';
    sample.disabled = true;
    try {
      const cases = await call('/api/compare/cases');
      const ev = await evidence().catch(() => null);
      const bench = cases.filter((c) => (c.set || 'benchmark') === 'benchmark');
      const groups = [...new Set(bench.map((c) => c.group))];
      bench.forEach((c) => { sampleTitles[`case:${c.id}`] = c.title; });
      let html = '<option value="">Load a sample…</option>';
      if (ev?.datasets) {
        html += `<optgroup label="Question datasets">${Object.keys(ev.datasets).map((k) => { sampleTitles[`ds:${k}`] = k; return `<option value="ds:${esc(k)}">${esc(k)} (${ev.datasets[k].length} rows)</option>`; }).join('')}</optgroup>`;
      }
      html += groups.map((g) => `<optgroup label="${esc(g)}">${bench.filter((c) => c.group === g).map((c) => `<option value="case:${esc(c.id)}">${esc(c.title)}</option>`).join('')}</optgroup>`).join('');
      sample.innerHTML = html;
      return bench;
    } catch (e) {
      sample.innerHTML = '<option value="">Samples unavailable</option>';
      return [];
    } finally { sample.disabled = false; }
  }
  let sampleJob = 0;
  async function loadSample(v) {
    if (!v) return;
    const my = ++sampleJob;
    const title = sampleTitles[v] || v;
    editorLoading(`Loading ${title}…`);
    try {
      let text;
      if (v.startsWith('ds:')) {
        const ev = await evidence();
        text = JSON.stringify(ev.datasets[v.slice(3)], null, 2);
      } else {
        const r = await call('/api/compare', { json: { caseId: v.slice(5) } });
        text = r.dataJson || '';
        try { text = JSON.stringify(JSON.parse(text), null, 2); } catch { /* keep */ }
        if (my === sampleJob) { last.compare = r; last.compareText = text; }
      }
      if (my !== sampleJob) return; // a newer sample was picked meanwhile
      setInput(text, title);
      sample.value = v;
      announce(`Loaded ${title}`);
      if (current === 'compare' && last.compareText === text) { renderCompare(last.compare); markDone('compare'); } else runTool();
    } catch (e) {
      if (my === sampleJob) setStatus('err', `Could not load ${title}: ${e.message}`);
    } finally { if (my === sampleJob) editorLoading(null); }
  }
  sample.addEventListener('change', () => loadSample(sample.value));

  // ---------- tools: switching ----------
  const TOOLS = $$('.tool-tabs [role="tab"]').map((b) => b.dataset.tool);
  const OUT = { compare: '#compareOut', encode: '#encodeOut', decode: '#decodeOut', ask: '#askOut', query: '#queryOut', prompt: '#promptOut', diff: '#diffOut', cost: '#costOut', grammar: '#grammarOut', columns: '#columnsOut', tests: '#testsOut' };
  const VERB = { compare: 'Comparing', encode: 'Encoding', decode: 'Decoding', ask: 'Routing', query: 'Running', prompt: 'Building', diff: 'Comparing', cost: 'Counting', grammar: 'Generating', columns: 'Reading', tests: 'Running suites' };
  const DONE = { compare: 'Comparison ready', encode: 'Encoded', decode: 'Decoded', ask: 'Routed', query: 'Result ready', prompt: 'Prompt ready', diff: 'Diff ready', cost: 'Cost ready', grammar: 'Grammar ready', columns: 'Columns ready', tests: 'Suites finished' };
  let current = 'compare';
  function showTool(t, fromHash) {
    if (!TOOLS.includes(t)) t = 'compare';
    current = t;
    $$('.tool-tabs [role="tab"]').forEach((b) => {
      const on = b.dataset.tool === t;
      b.setAttribute('aria-selected', String(on));
      b.tabIndex = on ? 0 : -1;
    });
    $$('.tool').forEach((p) => { const on = p.id === `t-${t}`; p.hidden = !on; p.classList.toggle('on', on); });
    if (!fromHash) history.replaceState(null, '', `#${t}`);
    $('#progress').classList.toggle('on', !!jobs[t]?.running);
    onShow[t]?.();
  }
  $$('.tool-tabs [role="tab"]').forEach((b, i, all) => {
    b.addEventListener('click', () => showTool(b.dataset.tool));
    b.addEventListener('keydown', (e) => {
      const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!d) return;
      const nb = all[(i + d + all.length) % all.length];
      nb.focus();
      showTool(nb.dataset.tool);
    });
  });
  // A link changed in place (pasted into this tab, or Back) carries its data too, not only the tool
  addEventListener('hashchange', async () => {
    const { tool, sampleId, hasData } = await applyHash();
    showTool(tool, true);
    if (sampleId && sample.value !== sampleId) { sample.value = sampleId; loadSample(sampleId); }
    else if (hasData) runTool();
  });

  // ---------- jobs: loading state, cancellation, retry ----------
  const runners = {};
  const onShow = {};
  const jobs = {};
  const hasResult = (el) => el && !el.querySelector('.empty, .err-box, .skel') && el.textContent.trim().length > 0;
  function skeleton(el) {
    el.innerHTML = `<div class="skel" aria-hidden="true"><div class="skel-row">${'<i></i>'.repeat(4)}</div>${'<b></b>'.repeat(6)}</div>`;
  }
  function startLoading(tool, job) {
    const pane = $(`#t-${tool}`);
    const out = $(OUT[tool]);
    pane.classList.add('loading');
    if (out && !hasResult(out)) skeleton(out);
    if (tool === current) $('#progress').classList.add('on');
    const btn = $(`#t-${tool} .run`);
    if (btn) {
      if (!btn.dataset.html) btn.dataset.html = btn.innerHTML;
      btn.disabled = true;
      const tick = () => { btn.textContent = `${VERB[tool]}… ${((performance.now() - job.t0) / 1000).toFixed(1)} s`; };
      tick();
      job.timer = setInterval(tick, 100);
    }
  }
  function stopLoading(tool, job) {
    clearInterval(job.timer);
    $(`#t-${tool}`).classList.remove('loading');
    if (tool === current) $('#progress').classList.remove('on');
    const btn = $(`#t-${tool} .run`);
    if (btn && btn.dataset.html) { btn.innerHTML = btn.dataset.html; btn.disabled = false; }
  }
  function markDone(tool, ms) {
    const out = $(OUT[tool]);
    if (out && !reduced) { out.classList.remove('fresh'); void out.offsetWidth; out.classList.add('fresh'); }
    announce(ms != null ? `${DONE[tool]} in ${(ms / 1000).toFixed(1)} seconds` : DONE[tool]);
  }
  function showError(tool, e, retry) {
    const out = $(OUT[tool]);
    if (!out) return;
    const auto = (e.status === 429 || e.status === 503) && e.retryAfter && !retry.auto;
    out.innerHTML = `<div class="err-box" role="alert"><p>${esc(e.message)}</p>
      <p class="err-act">${auto ? `<span class="muted" data-count>Trying again in ${e.retryAfter} s…</span>` : ''}<button class="btn-q" data-retry>Try again${auto ? ' now' : ''}</button></p></div>`;
    let timer;
    $('[data-retry]', out).addEventListener('click', () => { clearInterval(timer); runTool(tool); });
    if (auto) {
      let left = e.retryAfter;
      timer = setInterval(() => {
        left -= 1;
        const c = $('[data-count]', out);
        if (!c || jobs[tool] !== retry.job) { clearInterval(timer); return; }
        if (left <= 0) { clearInterval(timer); runTool(tool, { auto: true }); } else c.textContent = `Trying again in ${left} s…`;
      }, 1000);
    }
  }
  async function runTool(tool = current, opts = {}) {
    const r = runners[tool];
    if (!r) return;
    const prev = jobs[tool];
    if (prev?.running) { prev.ctrl.abort(); stopLoading(tool, prev); }
    const job = { ctrl: new AbortController(), t0: performance.now(), running: true };
    job.signal = job.ctrl.signal;
    job.live = () => jobs[tool] === job;
    jobs[tool] = job;
    startLoading(tool, job);
    try {
      await r(job);
      if (job.live()) {
        markDone(tool, performance.now() - job.t0);
        if (tool !== 'decode' && tool !== 'tests') rememberInput();
      }
    } catch (e) {
      if (e.name !== 'AbortError' && job.live()) showError(tool, e, { auto: opts.auto, job });
    } finally {
      job.running = false;
      if (job.live()) stopLoading(tool, job);
    }
  }
  $$('[data-run]').forEach((b) => b.addEventListener('click', () => runTool(b.dataset.run)));
  const focusBtn = $('#focusBtn');
  const setFocus = (on) => {
    document.body.classList.toggle('focus', on);
    focusBtn.setAttribute('aria-pressed', String(on));
    store.set('jdogo-pg-focus', on ? '1' : '');
  };
  focusBtn.addEventListener('click', () => setFocus(!document.body.classList.contains('focus')));
  if (store.get('jdogo-pg-focus')) setFocus(true);
  $('#keysBtn').addEventListener('click', () => $('#keysDlg').showModal());
  addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') { e.preventDefault(); runTool(); return; }
    if (e.altKey && /^[1-9]$/.test(e.key) && TOOLS[Number(e.key) - 1]) { e.preventDefault(); showTool(TOOLS[Number(e.key) - 1]); return; }
    const typing = /INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName || '') || document.activeElement?.isContentEditable;
    if (typing || e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === '?') { e.preventDefault(); $('#keysDlg').showModal(); }
    if (e.key === 'f' || e.key === 'F') { e.preventDefault(); setFocus(!document.body.classList.contains('focus')); }
  });

  // ---------- Compare ----------
  const LABEL = { jdogo: 'JDogo', jdogo_readable: 'JDogo readable', jdogo_typed: 'JDogo typed', jdogo_compiled: 'JDogo compiled schema', toon: 'TOON', json: 'JSON', json_pretty: 'JSON, pretty', yaml: 'YAML', xml: 'XML', avro: 'Avro (binary)' };
  let selectedFormat = store.get('jdogo-pg-format') || 'jdogo';
  runners.compare = async (job) => {
    const data = await getData(job.signal);
    const r = await call('/api/compare', { json: { data, title: 'Your data' }, signal: job.signal });
    if (!job.live()) return;
    last.compare = r;
    last.compareText = input.value;
    renderCompare(r);
  };
  function trip(f) {
    if (f.decodeMeasured === false) return '<span class="muted">not measured</span>';
    return f.lossless && f.orderKept ? '<span class="good">Exact</span>' : '<span class="bad">Changed</span>';
  }
  function renderCompare(r) {
    const k = tokKey();
    const by = Object.fromEntries(r.formats.map((f) => [f.id, f]));
    const jd = by.jdogo, js = by.json, tn = by.toon;
    const max = Math.max(...r.formats.map((f) => f[k] || 0));
    const rows = [...r.formats].sort((a, b) => (a[k] || 0) - (b[k] || 0));
    $('#compareOut').innerHTML = `
      <div class="headline">
        <div class="jd"><b>${n(jd?.[k])}</b><span>JDogo ${tokName()}</span></div>
        <div><b class="${pct(jd?.[k], js?.[k]) <= 0 ? 'good' : 'bad'}">${signed(pct(jd?.[k], js?.[k]))}</b><span>vs JSON (${n(js?.[k])})</span></div>
        <div><b class="${pct(jd?.[k], tn?.[k]) <= 0 ? 'good' : 'bad'}">${signed(pct(jd?.[k], tn?.[k]))}</b><span>vs TOON (${n(tn?.[k])})</span></div>
        <div><b>${jd?.lossless && jd?.orderKept ? 'Exact' : 'Changed'}</b><span>JDogo round trip</span></div>
      </div>
      <div class="table-scroll" tabindex="0"><table class="ftable" aria-label="All formats">
        <thead><tr><th>Format</th><th>${tokName()}</th><th>vs JSON</th><th>Bytes</th><th>Gzipped</th><th>Round trip</th><th>Encode</th><th>Decode</th></tr></thead>
        <tbody>${rows.map((f) => `<tr class="${f.id === 'jdogo' ? 'jd' : ''}" data-f="${esc(f.id)}" tabindex="0" aria-selected="${f.id === selectedFormat}">
          <td>${esc(LABEL[f.id] || f.label)}</td>
          <td><span class="tbar"><i style="width:${max ? ((f[k] || 0) / max * 100).toFixed(1) : 0}%"></i></span>${n(f[k])}</td>
          <td class="${f.id === 'json' ? 'muted' : pct(f[k], js?.[k]) <= 0 ? 'good' : 'bad'}">${f.id === 'json' ? 'baseline' : signed(pct(f[k], js?.[k]))}</td>
          <td>${size(f.bytes)}</td><td>${size(f.gzipBytes)}</td><td>${trip(f)}</td>
          <td>${f.encodeUs != null ? `${f.encodeUs.toFixed(0)} µs` : '—'}</td>
          <td>${f.decodeMeasured === false ? '—' : f.decodeUs != null ? `${f.decodeUs.toFixed(0)} µs` : '—'}</td></tr>`).join('')}</tbody>
      </table></div>
      <p class="note">Timings are short single-request runs on a shared server: a rough guide, not a benchmark. Select a row to put that format next to JSON.</p>
      <p class="export-row"><button class="btn-q" data-md>Copy as Markdown</button><button class="btn-q" data-png>Download PNG</button></p>
      <div class="preview" id="preview"></div>`;
    $('#compareOut [data-md]').addEventListener('click', () => copyText(compareMarkdown(r, rows), 'Markdown copied'));
    $('#compareOut [data-png]').addEventListener('click', () => comparePng(r, rows));
    $$('#compareOut tbody tr').forEach((tr) => {
      const pick = () => {
        selectedFormat = tr.dataset.f;
        store.set('jdogo-pg-format', selectedFormat);
        $$('#compareOut tbody tr').forEach((x) => x.setAttribute('aria-selected', String(x === tr)));
        showPreview(r);
      };
      tr.addEventListener('click', pick);
      tr.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); } });
    });
    showPreview(r);
  }
  function compareRows(r, rows) {
    const k = tokKey();
    const js = r.formats.find((f) => f.id === 'json');
    return rows.map((f) => [LABEL[f.id] || f.label, n(f[k]), f.id === 'json' ? 'baseline' : signed(pct(f[k], js?.[k])), size(f.bytes), size(f.gzipBytes),
      f.decodeMeasured === false ? 'not measured' : f.lossless && f.orderKept ? 'exact' : 'changed']);
  }
  function compareMarkdown(r, rows) {
    const head = ['Format', tokName(), 'vs JSON', 'Bytes', 'Gzipped', 'Round trip'];
    const name = sampleName || 'Your data';
    return `### JDogo comparison: ${name}\n\n| ${head.join(' | ')} |\n|${head.map(() => '---').join('|')}|\n`
      + compareRows(r, rows).map((c) => `| ${c.join(' | ')} |`).join('\n')
      + `\n\nMeasured ${new Date().toISOString().slice(0, 10)} in the JDogo playground.\n`;
  }
  function comparePng(r, rows) {
    const css = getComputedStyle(document.documentElement);
    const v = (name) => css.getPropertyValue(name).trim();
    const data = compareRows(r, rows);
    const W = 1200, rowH = 44, top = 150, H = top + rowH * (data.length + 1) + 70;
    const cv = document.createElement('canvas');
    const dpr = 2;
    cv.width = W * dpr; cv.height = H * dpr;
    const g = cv.getContext('2d');
    g.scale(dpr, dpr);
    g.fillStyle = v('--paper'); g.fillRect(0, 0, W, H);
    g.fillStyle = v('--ink'); g.font = '700 34px "Bricolage Grotesque", sans-serif';
    g.fillText(`JDogo comparison: ${sampleName || 'Your data'}`.slice(0, 60), 48, 72);
    g.fillStyle = v('--ink-3'); g.font = '400 18px "Bricolage Grotesque", sans-serif';
    g.fillText(`${tokName()}, measured ${new Date().toISOString().slice(0, 10)} in the JDogo playground`, 48, 108);
    const cols = [48, 330, 520, 690, 850, 1010];
    const head = ['Format', tokName(), 'vs JSON', 'Bytes', 'Gzipped', 'Round trip'];
    g.font = '600 16px "Bricolage Grotesque", sans-serif';
    g.fillStyle = v('--ink-3');
    head.forEach((h, i) => g.fillText(h, cols[i], top));
    data.forEach((c, ri) => {
      const y = top + rowH * (ri + 1);
      if (rows[ri].id === 'jdogo') { g.fillStyle = v('--mark-soft'); g.fillRect(36, y - 28, W - 72, rowH - 4); }
      g.font = `${rows[ri].id === 'jdogo' ? 700 : 400} 18px "Bricolage Grotesque", sans-serif`;
      c.forEach((t, i) => {
        g.fillStyle = i === 2 && t.startsWith('−') ? v('--ok') : i === 2 && t.startsWith('+') ? v('--waste') : v('--ink');
        g.fillText(t, cols[i], y);
      });
    });
    cv.toBlob((b) => {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(b);
      a.download = 'jdogo-comparison.png';
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 1000);
      toast('Downloaded jdogo-comparison.png');
    });
  }

  function showPreview(r) {
    const by = Object.fromEntries(r.formats.map((f) => [f.id, f]));
    const f = by[selectedFormat] || by.jdogo;
    const js = by.json;
    if (!f) return;
    const lang = (x) => (x.id === 'json' || x.id === 'json_pretty' ? 'json' : x.id.startsWith('jdogo') ? 'jdogo' : 'text');
    const pane = (x) => {
      const cut = (x.sample || '').endsWith('\n...');
      return `<div class="pv"><div class="preview-head"><h3>${esc(LABEL[x.id] || x.label)}</h3><span class="muted">${n(x[tokKey()])} tokens</span>
        <button class="btn-q" data-copy="${esc(x.id)}">Copy</button>${x.id.startsWith('jdogo') ? '<button class="btn-q" data-goto="encode">Full text</button>' : ''}</div>
        ${codeBlock(x.sample || '(no output)', lang(x))}
        ${cut ? '<p class="note">First 1,600 characters.</p>' : ''}${x.note ? `<p class="note">${esc(x.note)}</p>` : ''}</div>`;
    };
    $('#preview').innerHTML = `<div class="pv-grid">${f.id === 'json' || !js ? pane(f) : pane(js) + pane(f)}</div>`;
    $$('#preview [data-copy]').forEach((b) => b.addEventListener('click', () => copyText(by[b.dataset.copy]?.sample || '')));
    $('#preview [data-goto]')?.addEventListener('click', () => {
      const mode = f.id === 'jdogo_readable' ? 'readable' : f.id === 'jdogo_typed' ? 'typed' : 'compact';
      setSeg('#encMode', 'mode', mode);
      showTool('encode');
      runTool('encode');
    });
  }

  // ---------- Explain: a linked JSON <-> JDogo view and what each column costs ----------
  OUT.explain = '#explainOut';
  VERB.explain = 'Explaining';
  DONE.explain = 'Explanation ready';
  const SHOW_ROWS = 40;
  let explainOff = [];

  /** Split on a separator at depth 0, outside quotes: header fields, row cells. */
  function splitTop(line, sep) {
    const out = [];
    let cur = '', depth = 0, q = false;
    for (let i = 0; i < line.length; i++) {
      const c = line[i];
      if (q) {
        cur += c;
        if (c === '\\') { cur += line[++i] ?? ''; continue; }
        if (c === '"') q = false;
        continue;
      }
      if (c === '"') { q = true; cur += c; continue; }
      if (c === '[' || c === '{' || c === '(') depth++;
      if (c === ']' || c === '}' || c === ')') depth--;
      if (c === sep && depth === 0) { out.push(cur); cur = ''; continue; }
      cur += c;
    }
    out.push(cur);
    return out;
  }
  /** One header field: its name and what its form means. */
  function parseField(spec) {
    let name, i;
    if (spec[0] === '"') {
      let j = 1;
      while (j < spec.length && spec[j] !== '"') j += spec[j] === '\\' ? 2 : 1;
      name = JSON.parse(spec.slice(0, j + 1));
      i = j + 1;
    } else {
      i = spec.search(/[+^$=@?{[]/);
      if (i < 0) i = spec.length;
      name = spec.slice(0, i);
    }
    const form = spec.slice(i);
    const f = { name, spec, form, kind: 'plain' };
    if (!form) return f;
    if (form[0] === '{' || form[0] === '[' || form[0] === '?') f.kind = 'nested';
    else if (form[0] === '=') { f.kind = 'const'; f.constText = form.slice(1); }
    else if (form[0] === '@') { f.kind = 'dict'; f.dict = splitTop(form.slice(1), ';'); }
    else if (form === '+') f.kind = 'delta';
    else {
      f.kind = 'affix';
      const read = (t) => (t[0] === '"' ? JSON.parse(t.match(/^"(?:[^"\\]|\\.)*"/)[0]) : t.split(/[$^+]/)[0]);
      const pm = form.match(/\^("(?:[^"\\]|\\.)*"|[^$+]*)/);
      const sm = form.match(/\$("(?:[^"\\]|\\.)*"|[^^+]*)/);
      if (pm) f.prefix = read(pm[1]);
      if (sm) f.suffix = read(sm[1]);
      f.step = form.endsWith('+');
    }
    return f;
  }
  const FORM_TEXT = {
    plain: () => 'written as is',
    delta: () => 'whole numbers stored as the step from the row above',
    const: (f) => `the same value in every row, written once: ${f.constText}`,
    dict: (f) => `a dictionary of ${f.dict.length} values; each cell is an index`,
    affix: (f) => [f.prefix != null && `shared prefix "${f.prefix}"`, f.suffix != null && `shared suffix "${f.suffix}"`, f.step && 'the rest stored as a step'].filter(Boolean).join(', '),
  };
  function cellMeaning(f, cell, r) {
    if (cell === '') return 'empty: the field is missing from this row';
    if (cell === '~') return '~ means null';
    if (cell === '^') return '^ means the same value as the row above';
    if (f.kind === 'delta') return r === 0 ? 'the first value' : `the step from the row above (+${cell})`;
    if (f.kind === 'dict') return `entry ${cell} of the dictionary`;
    if (f.kind === 'affix') return `${f.prefix != null ? `"${f.prefix}" + ` : ''}${f.step && r > 0 ? `step ${cell}` : cell}${f.suffix != null ? ` + "${f.suffix}"` : ''}`;
    return 'written as is';
  }

  runners.explain = async (job) => {
    const out = $('#explainOut');
    const data = await getData(job.signal);
    if (!Array.isArray(data) || !data.length || !data.every((x) => x && typeof x === 'object' && !Array.isArray(x))) {
      throw new ServerError('Explain works on tables: a JSON list of objects. Load a table sample, or use Compare for other data.', 0, null);
    }
    const enc = await call('/api/encode', { json: { data, mode: 'compact' }, signal: job.signal });
    const lines = enc.text.split('\n');
    if (!lines[0].startsWith('@') || /^@(=|\{\}|\[\]|:)/.test(lines[0])) {
      throw new ServerError('This data is not written as a table, so there are no columns to explain. Compare shows how it is written.', 0, null);
    }
    const fields = splitTop(lines[0].slice(1), ',').map(parseField);
    if (fields.some((f) => f.kind === 'nested')) {
      throw new ServerError('This table has nested columns (objects or lists inside rows). Explain covers flat tables; Compare and Encode show nested ones.', 0, null);
    }
    const cellFields = fields.filter((f) => f.kind !== 'const');
    const rows = lines.slice(1).map((l) => splitTop(l, ','));
    // What each column costs: its keys and values in JSON, against its header entry and cells in JDogo
    const texts = [];
    fields.forEach((f) => {
      texts.push(data.filter((row) => f.name in row).map((row) => `${JSON.stringify(f.name)}:${JSON.stringify(row[f.name])}`).join(','));
      const ci = cellFields.indexOf(f);
      texts.push(ci < 0 ? f.spec : [f.spec, ...rows.map((cells) => cells[ci] ?? '')].join(','));
    });
    const { tokens: counts } = await call('/api/tokens/batch', { json: { texts, encoding: tok }, signal: job.signal });
    if (!job.live()) return;
    const cost = fields.map((f, i) => ({ f, json: counts[2 * i], jd: counts[2 * i + 1] }));
    const shown = Math.min(SHOW_ROWS, data.length);

    const jsonHtml = data.slice(0, shown).map((row, r) => '{' + Object.keys(row).map((k) => {
      const c = fields.findIndex((f) => f.name === k);
      return `<span class="xk" data-c="${c}">${esc(JSON.stringify(k))}</span>:<span class="xv" data-r="${r}" data-c="${c}">${esc(JSON.stringify(row[k]))}</span>`;
    }).join(',') + '}').join(',\n');
    const head = '@' + fields.map((f, c) => `<span class="xf" data-c="${c}" tabindex="0">${esc(f.spec)}</span>`).join(',');
    const body = rows.slice(0, shown).map((cells, r) => cells.map((cell, ci) => {
      const c = fields.indexOf(cellFields[ci]);
      return `<span class="xc" data-r="${r}" data-c="${c}" tabindex="${r === 0 && ci === 0 ? 0 : -1}">${esc(cell) || '&#8203;'}</span>`;
    }).join(',')).join('\n');
    const maxJ = Math.max(...cost.map((x) => x.json), 1);
    const sorted = [...cost].sort((a, b) => (b.json - b.jd) - (a.json - a.jd));
    out.innerHTML = `
      <p class="x-caption" id="xCaption" aria-live="polite">Point at a cell or a column name.</p>
      <div class="pv-grid x-grid">
        <div class="pv"><div class="preview-head"><h3>JSON</h3><span class="muted">${n(enc[tok === 'cl100k' ? 'jsonTokensCl100k' : 'jsonTokensO200k'])} tokens</span></div><pre class="code-out" id="xJson" tabindex="0">${jsonHtml}${data.length > shown ? '\n…' : ''}</pre></div>
        <div class="pv"><div class="preview-head"><h3>JDogo</h3><span class="muted">${n(enc[tokKey()])} tokens</span></div><pre class="code-out" id="xJd" tabindex="0">${head}\n${body}${rows.length > shown ? '\n…' : ''}</pre></div>
      </div>
      ${data.length > shown ? `<p class="note">Showing the first ${shown} of ${n(data.length)} rows. Column costs below cover all of them.</p>` : ''}
      <h3 class="x-h">Where the tokens go, by column</h3>
      <div class="x-costs" role="list">${sorted.map(({ f, json, jd }) => `
        <div class="x-cost" role="listitem" data-c="${fields.indexOf(f)}">
          <span class="x-name">${esc(f.name)}<small>${esc(FORM_TEXT[f.kind](f))}</small></span>
          <span class="x-bars"><i class="j" style="width:${(json / maxJ * 100).toFixed(1)}%"></i><i class="d" style="width:${(jd / maxJ * 100).toFixed(1)}%"></i></span>
          <span class="x-num">${n(json)} → <b>${n(jd)}</b><small class="${jd <= json ? 'good' : 'bad'}">${signed(pct(jd, json))}</small></span>
        </div>`).join('')}</div>
      <p class="note">Grey: the column in JSON (its key repeated in every row, plus values). Yellow: the same column in JDogo (named once, plus cells). ${tokName()}.</p>`;

    const cap = $('#xCaption');
    const mark = (sel) => {
      $$('#explainOut .on').forEach((e) => e.classList.remove('on'));
      $$(sel, out).forEach((e) => e.classList.add('on'));
    };
    const showCell = (el) => {
      const r = +el.dataset.r, c = +el.dataset.c, f = fields[c];
      mark(`[data-r="${r}"][data-c="${c}"], .xf[data-c="${c}"]`);
      const v = data[r]?.[f.name];
      cap.innerHTML = `<b>${esc(f.name)}</b>, row ${r + 1}: <code>${esc(el.textContent.replace(/​/g, ''))}</code> is ${esc(cellMeaning(f, el.textContent.replace(/​/g, ''), r))}, so the value is <code>${esc(f.name in (data[r] || {}) ? JSON.stringify(v) : '(missing)')}</code>.`;
    };
    const showField = (el) => {
      const c = +el.dataset.c, f = fields[c], x = cost[c];
      mark(`.xk[data-c="${c}"], .xv[data-c="${c}"], .xc[data-c="${c}"], .xf[data-c="${c}"], .x-cost[data-c="${c}"]`);
      const count = data.filter((row) => f.name in row).length;
      cap.innerHTML = `<b>${esc(f.name)}</b>: named once instead of ${n(count)} times; ${esc(FORM_TEXT[f.kind](f))}. ${n(x.json)} tokens in JSON, ${n(x.jd)} in JDogo.`;
    };
    // One set of listeners per run: remove the previous run's, or they would pile up on the same element
    explainOff.forEach(([t, h]) => out.removeEventListener(t, h));
    explainOff = [];
    const on = (t, h) => { out.addEventListener(t, h); explainOff.push([t, h]); };
    on('mouseover', (e) => {
      const el = e.target.closest('.xc, .xv, .xf, .xk, .x-cost');
      if (!el) return;
      if (el.matches('.xc, .xv')) showCell($(`.xc[data-r="${el.dataset.r}"][data-c="${el.dataset.c}"]`, out) || el);
      else showField(el);
    });
    on('focusin', (e) => {
      if (e.target.matches('.xc')) showCell(e.target);
      else if (e.target.matches('.xf')) showField(e.target);
    });
    on('keydown', (e) => {
      const el = e.target;
      if (!el.matches('.xc')) return;
      const r = +el.dataset.r, c = +el.dataset.c;
      const ci = cellFields.indexOf(fields[c]);
      const go = { ArrowRight: [r, ci + 1], ArrowLeft: [r, ci - 1], ArrowDown: [r + 1, ci], ArrowUp: [r - 1, ci] }[e.key];
      if (!go) return;
      const t = cellFields[go[1]] && $(`.xc[data-r="${go[0]}"][data-c="${fields.indexOf(cellFields[go[1]])}"]`, out);
      if (t) { e.preventDefault(); el.tabIndex = -1; t.tabIndex = 0; t.focus(); }
    });
  };

  // ---------- Encode ----------
  const setSeg = (sel, key, val) => $$(`${sel} button`).forEach((b) => b.setAttribute('aria-pressed', String(b.dataset[key] === val)));
  const segVal = (sel, key) => $(`${sel} button[aria-pressed="true"]`)?.dataset[key];
  $$('#encMode button').forEach((b) => b.addEventListener('click', () => { setSeg('#encMode', 'mode', b.dataset.mode); runTool('encode'); }));
  $$('#encView button').forEach((b) => b.addEventListener('click', () => { setSeg('#encView', 'view', b.dataset.view); if (last.encode) renderEncode(last.encode); }));
  runners.encode = async (job) => {
    const data = await getData(job.signal);
    const r = await call('/api/encode', { json: { data, mode: segVal('#encMode', 'mode') }, signal: job.signal });
    if (!job.live()) return;
    last.encode = r;
    renderEncode(r);
  };
  async function renderEncode(r) {
    const k = tokKey();
    const jk = tok === 'cl100k' ? 'jsonTokensCl100k' : 'jsonTokensO200k';
    const view = segVal('#encView', 'view');
    const out = $('#encodeOut');

    let receiptHtml = '';
    if (r.receipt) {
      const rec = r.receipt;
      const chosen = (rec.chosen || 'jdogo').toUpperCase();
      const badgeColor = chosen === 'JDOGO' ? '#10b981' : (chosen === 'TOON' ? '#38bdf8' : '#94a3b8');
      const badgeBg = chosen === 'JDOGO' ? '#064e3b' : (chosen === 'TOON' ? '#0c4a6e' : '#1e293b');

      const candidateRows = (rec.candidates || []).map(c => {
        const isWinner = c.format.toLowerCase() === rec.chosen.toLowerCase();
        const diff = c.format.toLowerCase() === 'json' ? 'baseline' : (rec.savedPercent > 0 && isWinner ? `-${rec.savedPercent}%` : '');
        return `
          <tr class="${isWinner ? 'why-winner' : ''}">
            <td class="why-cand-name">
              ${isWinner ? '<span class="why-dot"></span>' : ''}
              <b>${esc(c.format.toUpperCase())}</b>
              ${isWinner ? '<span class="why-win-tag">CHOSEN</span>' : ''}
            </td>
            <td class="why-cand-tokens">${n(c.tokens)}</td>
            <td class="why-cand-diff ${isWinner ? 'good' : ''}">${diff}</td>
          </tr>
        `;
      }).join('');

      receiptHtml = `
        <div class="why-card">
          <div class="why-head">
            <div class="why-title-wrap">
              <span class="why-label">WHY THIS FORMAT</span>
              <span class="why-badge" style="background:${badgeBg}; color:${badgeColor}; border-color:${badgeColor};">${esc(chosen)}</span>
              <span class="why-reason">${esc(rec.reason)}</span>
            </div>
            <div class="why-meta">
              <span class="why-metric"><b>${rec.savedPercent > 0 ? `${rec.savedPercent}% net savings` : 'Baseline'}</b> vs JSON</span>
              <span class="why-metric">Overhead: <b>+${rec.instructionTokens} tokens</b></span>
              <span class="why-metric">Tokenizer: <code>${esc(rec.tokenizer)}</code></span>
              <span class="why-metric">Latency: <b>${rec.encodeMs} ms</b></span>
            </div>
          </div>
          <div class="why-body">
            <table class="why-table">
              <thead>
                <tr>
                  <th>Candidate Format</th>
                  <th>Tokens</th>
                  <th>Net vs JSON</th>
                </tr>
              </thead>
              <tbody>
                ${candidateRows}
              </tbody>
            </table>
          </div>
        </div>
      `;
    }

    out.innerHTML = `<div class="stats">
        <span><b class="big">${n(r[k])}</b> ${tokName()}</span>
        <span><b class="${pct(r[k], r[jk]) <= 0 ? 'good' : 'bad'}">${signed(pct(r[k], r[jk]))}</b> vs JSON's ${n(r[jk])}</span>
        <span><b>${size(r.bytes)}</b>, ${size(r.gzipBytes)} gzipped</span>
        <span class="act"><button class="btn-q" data-c>Copy</button><button class="btn-q" data-d>Download</button><button class="btn-q" data-dec>Decode it</button></span>
      </div>${receiptHtml}${codeBlock(r.text, 'jdogo')}<p class="note" id="encNote"></p>`;
    $('[data-c]', out).addEventListener('click', () => copyText(r.text));
    $('[data-d]', out).addEventListener('click', () => download(r.text, `data${r.mode === 'typed' ? '.typed' : ''}.jdogo`));
    $('[data-dec]', out).addEventListener('click', () => { $('#decIn').value = r.text; showTool('decode'); runTool('decode'); });
    if (view === 'tokens') {
      const LIMIT = 20000;
      $('#encNote').textContent = 'Splitting into tokens…';
      try {
        const sp = await call('/api/tokens/spans', { json: { text: r.text.slice(0, LIMIT), encoding: tok } });
        if (last.encode !== r || segVal('#encView', 'view') !== 'tokens') return;
        $('#encodeOut .code-out').innerHTML = sp.pieces.map((p, i) => `<span class="t${i % 2}">${esc(p)}</span>`).join('');
        $('#encNote').textContent = `Each shaded block is one token: ${n(sp.tokens)} in total.${r.text.length > LIMIT ? ` Showing the first ${n(LIMIT)} characters.` : ''}`;
      } catch (e) { $('#encNote').textContent = `Could not split into tokens: ${e.message}`; }
    }
  }

  // ---------- Decode ----------
  $('#decFromEnc').addEventListener('click', () => {
    if (last.encode) { $('#decIn').value = last.encode.text; toast('Encoded output pasted'); } else toast('Run Encode first.');
  });
  runners.decode = async (job) => {
    const text = $('#decIn').value;
    if (!text.trim()) throw new ServerError('Paste a JDogo document on the left, or use the encoded output.', 0, null);
    const v = await call('/api/decode', { raw: text, signal: job.signal });
    if (!job.live()) return;
    const json = JSON.stringify(v, null, 2);
    const out = $('#decodeOut');
    out.innerHTML = `<div class="stats"><span><b>${esc(describe(v))}</b></span><span class="act"><button class="btn-q" data-load>Load into editor</button><button class="btn-q" data-c>Copy JSON</button></span></div>${codeBlock(json, 'json')}`;
    $('[data-load]', out).addEventListener('click', () => { setInput(json, 'Decoded JDogo'); toast('Loaded into the editor'); });
    $('[data-c]', out).addEventListener('click', () => copyText(json));
  };

  // ---------- Ask ----------
  $$('#askMode button').forEach((b) => b.addEventListener('click', () => {
    setSeg('#askMode', 'mode', b.dataset.mode);
    $('#askSim').hidden = b.dataset.mode !== 'sim';
    $('#askRec').hidden = b.dataset.mode !== 'rec';
    $('#t-ask .run').hidden = b.dataset.mode !== 'sim';
    if (b.dataset.mode === 'rec') initRecorded();
  }));
  function columns(data) {
    const rows = Array.isArray(data) ? data.filter((r) => r && typeof r === 'object' && !Array.isArray(r)).slice(0, 50) : [];
    const cols = {};
    rows.forEach((r) => Object.entries(r).forEach(([key, v]) => {
      if (cols[key]) return;
      if (typeof v === 'number') cols[key] = 'number';
      else if (typeof v === 'boolean') cols[key] = 'boolean';
      else if (typeof v === 'string') cols[key] = 'string';
    }));
    return cols;
  }
  function exampleReplies(data) {
    const cols = columns(data);
    const keys = Object.keys(cols);
    const num = keys.find((c) => cols[c] === 'number' && !/^id$|_id$/i.test(c)) || keys.find((c) => cols[c] === 'number');
    const str = keys.find((c) => cols[c] === 'string' && !/name|email|id/i.test(c)) || keys.find((c) => cols[c] === 'string');
    const bool = keys.find((c) => cols[c] === 'boolean');
    const ex = ['count'];
    if (str) ex.push(`count distinct(${str})`);
    if (num) ex.push(`sum(${num})`);
    if (num && bool) ex.push(`avg(${num}) where ${bool} = true`);
    if (str) ex.push(`group by ${str} with count`);
    ex.push('NEED_ROWS');
    return ex;
  }
  let chipsFor = null;
  async function refreshChips() {
    if (chipsFor === input.value) return;
    let data;
    try { data = await getData(); } catch { return; }
    chipsFor = input.value;
    $('#replyChips').innerHTML = exampleReplies(data).map((x) => `<button type="button">${esc(x)}</button>`).join('');
    $$('#replyChips button').forEach((b) => b.addEventListener('click', () => { $('#askReply').value = b.textContent; runTool('ask'); }));
    const cols = Object.keys(columns(data));
    const parts = ['count', 'count distinct()', 'sum()', 'avg()', 'min()', 'max()', 'median()', 'where', 'and', 'or', 'not', '= ""', 'in []', 'is null', 'group by  with count', 'top 3 group by  with count', 'percent(count where )'];
    $('#exprChips').innerHTML = parts.map((p) => `<button type="button" data-ins="${esc(p)}">${esc(p)}</button>`).join('')
      + cols.slice(0, 24).map((c) => `<button type="button" class="col" data-ins="${esc(c)}" title="Column">${esc(c)}</button>`).join('');
    $$('#exprChips button').forEach((b) => b.addEventListener('click', () => insertExpr(b.dataset.ins)));
  }
  function insertExpr(text) {
    const el = $('#expr');
    const s = el.selectionStart ?? el.value.length, e = el.selectionEnd ?? el.value.length;
    const before = el.value.slice(0, s), after = el.value.slice(e);
    const pad = before && !/\s$|\($/.test(before) ? ' ' : '';
    el.value = before + pad + text + after;
    const hole = text.search(/\(\)|""|\[\]|by {2}|where \)/);
    const pos = before.length + pad.length + (hole >= 0 ? hole + (text.slice(hole).startsWith('by') ? 3 : text.slice(hole).startsWith('where') ? 6 : 1) : text.length);
    el.focus();
    el.setSelectionRange(pos, pos);
  }
  onShow.ask = refreshChips;
  onShow.query = refreshChips;
  const fmtVal = (v) => {
    if (v == null) return '—';
    if (typeof v === 'number') return Number.isInteger(v) ? n(v) : String(Math.round(v * 1e6) / 1e6);
    return Array.isArray(v) ? v.join(', ') : String(v);
  };
  runners.ask = async (job) => {
    if (segVal('#askMode', 'mode') !== 'sim') return;
    const data = await getData(job.signal);
    const r = await call('/api/compute/ask', { json: { question: $('#askQ').value, data, mockResponse: $('#askReply').value, allowGroupBy: $('#askGroup').checked }, signal: job.signal });
    if (!job.live()) return;
    const compute = r.routeChosen === 'compute';
    const reasons = { need_rows: 'The model asked for the rows', unparseable: 'The reply is not a valid query', execution_error: 'The query failed on this data', group_by_disabled: 'Group-by is off unless allowed' };
    const refsCount = r.matchedRows != null ? r.matchedRows : (r.rowRefs?.length || 0);
    const rowRefsList = Array.isArray(r.rowRefs) ? r.rowRefs : [];
    const checkKind = !r.check ? '' : r.check === 'passed' ? 'ok' : r.check.startsWith('not checked') ? 'neutral' : 'no';
    const checkBadge = r.check ? `<span class="pill ${checkKind}" title="Recomputed with a separate, simpler evaluator">check: ${esc(r.check)}</span>` : '';
    const refsDetails = rowRefsList.length > 0 ? `
      <div class="route-row">
        <span>Grounded rows</span>
        <span>
          <b>${n(refsCount)}</b> row${refsCount === 1 ? '' : 's'} evaluated ${checkBadge}
          <details class="more refs"><summary>Show the ${n(rowRefsList.length)} row reference${rowRefsList.length === 1 ? '' : 's'}${refsCount > rowRefsList.length ? ` (first ${n(rowRefsList.length)} of ${n(refsCount)})` : ''}</summary>
            <div class="refs-list">${esc(rowRefsList.join(', '))}</div>
          </details>
        </span>
      </div>` : (compute && refsCount === 0 ? `<div class="route-row"><span>Grounded rows</span><span>0 matching rows ${checkBadge}</span></div>` : '');

    $('#askOut').innerHTML = `<div class="route">
      <div class="route-row ${compute ? 'win' : ''}"><span>Route</span><span>${compute ? '<span class="pill ok">compute</span> Answered locally from the query' : `<span class="pill neutral">rows</span> ${esc(reasons[r.fallbackReason] || r.fallbackReason || 'Sends the rows')}`}</span></div>
      ${compute ? `<div class="route-row win"><span>Answer</span><span class="answer">${esc(fmtVal(r.result))}</span></div>` : ''}
      ${r.expression ? `<div class="route-row"><span>Query</span><code>${esc(r.expression)}</code></div>` : ''}
      ${compute ? refsDetails : ''}
      <div class="route-row"><span>Prompt size</span><span><b>${n(r.routingPromptTokens)}</b> tokens with the schema card, <b>${n(r.fullDataTokens)}</b> with every row${r.routingPromptTokens > r.fullDataTokens ? '. On a table this small the rows are cheaper; the card wins on big tables.' : ''}</span></div>
    </div>
    <details class="more"><summary>What the model reads</summary>${codeBlock(r.routingPrompt || '', 'text', 'wrap-text')}</details>`;
  };

  // recorded runs
  let recReady = false;
  async function initRecorded() {
    if (recReady) return;
    recReady = true;
    const out = $('#recOut');
    skeleton(out);
    const ev = await evidence().catch(() => null);
    const replays = ev?.replays || [];
    if (!replays.length) { out.innerHTML = '<div class="empty">No recorded runs in this build.</div>'; return; }
    const sets = [...new Set(replays.map((r) => r.dataset))].filter((k) => ev.datasets[k]);
    $('#recSet').innerHTML = sets.map((k) => `<option>${esc(k)}</option>`).join('');
    let showJob = 0;
    const fillQ = () => {
      const qs = [...new Set(replays.filter((r) => r.dataset === $('#recSet').value).map((r) => r.question))];
      $('#recQ').innerHTML = qs.map((q) => `<option>${esc(q)}</option>`).join('');
      fillM();
    };
    const fillM = () => {
      const ms = replays.filter((r) => r.dataset === $('#recSet').value && r.question === $('#recQ').value).map((r) => r.model);
      const prev = $('#recModel').value;
      $('#recModel').innerHTML = ms.map((m) => `<option>${esc(m)}</option>`).join('');
      if (ms.includes(prev)) $('#recModel').value = prev;
      show();
    };
    const show = async () => {
      const my = ++showJob;
      const r = replays.find((x) => x.dataset === $('#recSet').value && x.question === $('#recQ').value && x.model === $('#recModel').value);
      if (!r) return;
      const rows = ev.datasets[r.dataset];
      const rec = r.recorded || {};
      let computed = '';
      out.classList.add('dim');
      if (rec.route === 'EXPR') {
        try { const res = await call('/api/compute/eval', { json: { expression: r.routingReply, data: rows } }); computed = res.result?.ok ? fmtVal(res.result.value) : `error: ${res.result?.error}`; } catch (e) { computed = `error: ${e.message}`; }
      }
      if (my !== showJob) return;
      out.classList.remove('dim');
      const verdict = (ok) => (ok == null ? '' : ok ? '<span class="pill ok">correct</span>' : '<span class="pill no">wrong</span>');
      out.innerHTML = `<div class="route">
        <div class="route-row"><span>The model wrote</span><span>${rec.route === 'EXPR' ? `<code>${esc(r.routingReply)}</code>` : rec.route === 'NEED_ROWS' ? '<code>NEED_ROWS</code>, so ask() sends the rows' : `<code>${esc(r.routingReply)}</code>, unreadable, so ask() sends the rows`}</span></div>
        ${rec.route === 'EXPR' ? `<div class="route-row win"><span>SDK computes now</span><span><span class="answer">${esc(computed)}</span> ${verdict(rec.correct)}</span></div>` : ''}
        <div class="route-row"><span>Correct answer</span><span>${esc(fmtVal(r.expected))}</span></div>
        <div class="route-row"><span>Same model, reading rows</span><span>${esc(String(r.plainReply ?? '—').slice(0, 200))} ${verdict(r.plainCorrect)}</span></div>
        <div class="route-row"><span>Prompt size</span><span><b>${n(r.routingPromptTokens)}</b> tokens with the schema card, <b>${n(r.plainPromptTokens)}</b> with the rows</span></div>
      </div><p class="note"><button class="btn-q" id="recLoad">Load this dataset into the editor</button></p>`;
      $('#recLoad').addEventListener('click', () => { setInput(JSON.stringify(rows, null, 2), r.dataset); toast('Dataset loaded'); });
    };
    $('#recSet').addEventListener('change', fillQ);
    $('#recQ').addEventListener('change', fillM);
    $('#recModel').addEventListener('change', show);
    fillQ();
  }

  // ---------- Query ----------
  $('#expr').addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.ctrlKey && !e.metaKey) { e.preventDefault(); runTool('query'); } });
  runners.query = async (job) => {
    const data = await getData(job.signal);
    const [res, card] = await Promise.all([
      call('/api/compute/eval', { json: { expression: $('#expr').value, data }, signal: job.signal }),
      call('/api/compute/schemacard', { json: { data }, signal: job.signal }).catch((e) => { if (e.name === 'AbortError') throw e; return null; }),
    ]);
    if (!job.live()) return;
    const v = res.result || {};
    $('#queryOut').innerHTML = v.ok
      ? `<div class="route"><div class="route-row win"><span>Result</span><span class="answer">${esc(fmtVal(v.value))}</span></div><div class="route-row"><span>Query</span><code>${esc(res.expression)}</code></div></div>`
      : `<div class="err-box" role="alert"><p>${esc(v.error || 'The expression could not be evaluated.')}</p><p class="note">See <a href="/docs/compute">Compute expressions</a> for the full language.</p></div>`;
    if (card) $('#card').textContent = `${card.schemaCard}\n\n(${n(card.tokens)} tokens)`;
  };

  // ---------- Prompt ----------
  runners.prompt = async (job) => {
    const data = await getData(job.signal);
    const [r, j] = await Promise.all([
      call('/api/studio/prompt', { json: { question: $('#pQ').value, data }, signal: job.signal }),
      call('/api/tokens', { raw: JSON.stringify(data), signal: job.signal }).catch((e) => { if (e.name === 'AbortError') throw e; return null; }),
    ]);
    if (!job.live()) return;
    const jt = j ? j[tok] : null;
    const out = $('#promptOut');
    out.innerHTML = `<div class="stats"><span><b class="big">${n(r.tokens)}</b> tokens for the whole prompt</span>${jt ? `<span>the data alone as JSON: <b>${n(jt)}</b></span>` : ''}<span class="act"><button class="btn-q" data-c>Copy prompt</button></span></div>${codeBlock(r.prompt, 'text', 'wrap-text')}<p class="note">Byte-identical to what the Python, TypeScript and Java prompt builders produce.</p>`;
    $('[data-c]', out).addEventListener('click', () => copyText(r.prompt));
  };

  // ---------- Diff ----------
  const isObj = (v) => v && typeof v === 'object' && !Array.isArray(v);
  async function resetDiff() {
    try { $('#diffTarget').value = JSON.stringify(await getData(), null, 2); } catch (e) { toast(e.message); }
  }
  $('#diffReset').addEventListener('click', resetDiff);
  onShow.diff = () => { if (!$('#diffTarget').value.trim()) resetDiff(); };
  runners.diff = async (job) => {
    const base = await getData(job.signal);
    let target;
    try { target = JSON.parse($('#diffTarget').value); } catch (e) { throw new ServerError(`The changed copy is not valid JSON: ${e.message}`, 0, null); }
    if (!isObj(base) || !isObj(target)) throw new ServerError('Diff compares JSON objects key by key. Wrap a list in an object, for example {"rows": [...]}.', 0, null);
    const r = await call('/api/diff', { json: { base, target }, signal: job.signal });
    if (!job.live()) return;
    const changes = r.delta.split('\n').filter((l) => /^[~+-]/.test(l)).length;
    const out = $('#diffOut');
    out.innerHTML = `<div class="stats"><span><b class="big">${n(changes)}</b> ${changes === 1 ? 'change' : 'changes'}</span><span class="act"><button class="btn-q" data-c>Copy</button></span></div>${codeBlock(r.delta, 'text')}<p class="note"><code>~</code> changed, <code>+</code> added, <code>-</code> removed. Send only this instead of the whole state.</p>`;
    $('[data-c]', out).addEventListener('click', () => copyText(r.delta));
  };

  // ---------- Cost ----------
  function renderCost() {
    const r = last.compare;
    const k = tokKey();
    const price = Math.max(0, Number($('#cPrice').value) || 0);
    const calls = Math.max(0, Number($('#cCalls').value) || 0);
    const ids = ['json_pretty', 'json', 'yaml', 'toon', 'jdogo_readable', 'jdogo'];
    const by = Object.fromEntries(r.formats.map((f) => [f.id, f]));
    const cost = (id) => (by[id]?.[k] || 0) * calls * price / 1e6;
    const base = cost('json');
    const best = cost('jdogo');
    $('#costOut').innerHTML = `<div class="headline">
        <div class="jd"><b>${usd(base - best)}</b><span>saved per month with JDogo</span></div>
        <div><b>${usd((base - best) * 12)}</b><span>per year</span></div>
        <div><b>${usd(base)}</b><span>JSON, per month</span></div>
        <div><b>${usd(best)}</b><span>JDogo, per month</span></div>
      </div>
      <table class="ftable"><thead><tr><th>Format</th><th>${tokName()} per request</th><th>Per month</th><th>vs JSON</th></tr></thead><tbody>
      ${ids.filter((id) => by[id]).map((id) => `<tr class="${id === 'jdogo' ? 'jd' : ''}"><td>${LABEL[id]}</td><td>${n(by[id][k])}</td><td>${usd(cost(id))}</td><td class="${cost(id) - base <= 0 ? 'good' : 'bad'}">${id === 'json' ? 'baseline' : `${cost(id) - base <= 0 ? '−' : '+'}${usd(Math.abs(cost(id) - base))}`}</td></tr>`).join('')}
      </tbody></table><p class="note">Input tokens only, for this exact payload, at your price. Output tokens and prompt caching are not included.${priceNote}</p>`;
  }
  runners.cost = async (job) => {
    if (!last.compare || last.compareText !== input.value) {
      const data = await getData(job.signal);
      const r = await call('/api/compare', { json: { data, title: 'Your data' }, signal: job.signal });
      if (!job.live()) return;
      last.compare = r;
      last.compareText = input.value;
    }
    renderCost();
  };
  ['#cPrice', '#cCalls'].forEach((s) => $(s).addEventListener('input', () => { if (s === '#cPrice') $('#cModel').value = ''; if (last.compare) renderCost(); }));
  let priceNote = '';
  fetch('/studio/summary.json').then((x) => x.json()).then((sm) => {
    const prices = Object.entries(sm.prices || {}).sort((a, b) => a[1].inputPer1M - b[1].inputPer1M);
    if (!prices.length) return;
    $('#cModel').innerHTML = '<option value="">Custom price</option>' + prices.map(([id, p]) => `<option value="${esc(String(p.inputPer1M))}">${esc(p.name)}: $${p.inputPer1M}</option>`).join('');
    const d = sm.runDates?.reading;
    priceNote = d ? ` Model prices: list prices recorded for our model runs, ${d.from} to ${sm.runDates?.E8?.to || d.to}.` : '';
  }).catch(() => { /* custom price still works */ });
  $('#cModel').addEventListener('change', () => {
    if ($('#cModel').value) $('#cPrice').value = $('#cModel').value;
    if (last.compare) renderCost();
  });
  onShow.cost = () => { if (last.compare && last.compareText === input.value) renderCost(); };

  // ---------- Grammar ----------
  runners.grammar = async (job) => {
    const data = await getData(job.signal);
    const r = await call('/api/gbnf', { raw: JSON.stringify(data), signal: job.signal });
    if (!job.live()) return;
    const table = r.kind === 'table';
    const out = $('#grammarOut');
    out.innerHTML = `<div class="stats"><span>${table ? `Rows for <b>${esc((r.jdogo || '').split('\n')[0].slice(0, 120))}</b>` : '<b>General JDogo rows</b>'}</span><span class="act"><button class="btn-q" data-c>Copy</button><button class="btn-q" data-d>Download .gbnf</button></span></div>${codeBlock(r.gbnf, 'text')}
      <p class="note">${table ? 'The model can only write this header and rows with exactly these columns.' : 'Your data has nested objects or lists, so a column-exact grammar is not possible. This grammar allows any flat JDogo table. Flatten the rows for a column-exact one.'} llama.cpp: <code>--grammar-file rows.gbnf</code>.</p>`;
    $('[data-c]', out).addEventListener('click', () => copyText(r.gbnf));
    $('[data-d]', out).addEventListener('click', () => download(r.gbnf, 'rows.gbnf'));
  };

  // ---------- Columns ----------
  runners.columns = async (job) => {
    const data = await getData(job.signal);
    const r = await call('/api/columnar', { raw: JSON.stringify(data), signal: job.signal });
    if (!job.live()) return;
    const names = Object.keys(r.columns || {});
    const out = $('#columnsOut');
    out.innerHTML = `<div class="stats"><span><b class="big">${n(r.rowCount)}</b> rows</span><span><b>${n(r.columnCount)}</b> columns</span><span class="act"><button class="btn-q" data-c>Copy as JSON</button></span></div>
      <div class="table-scroll" tabindex="0"><table class="cols"><thead><tr><th>Column</th><th>Type</th><th>First values</th></tr></thead><tbody>
      ${names.map((c) => `<tr><td><b>${esc(c)}</b></td><td>${esc(r.types?.[c] || '')}</td><td class="vals">${esc(r.columns[c].slice(0, 8).map((v) => (v === null ? 'null' : typeof v === 'object' ? JSON.stringify(v) : String(v))).join(', '))}</td></tr>`).join('')}
      </tbody></table></div><p class="note">Read with <code>JDogoColumnarReader</code>: one array per column, ready for analytics.</p>`;
    $('[data-c]', out).addEventListener('click', () => copyText(JSON.stringify(r.columns, null, 2)));
  };

  // ---------- Tests ----------
  runners.tests = async (job) => {
    const r = await call('/api/test/suite', { signal: job.signal });
    if (!job.live()) return;
    $('#testsOut').innerHTML = `<div class="headline">
        <div class="${r.allPassed ? 'jd' : ''}"><b>${n(r.totalPassed)}/${n(r.totalTests)}</b><span>checks passed</span></div>
        <div><b>${n(r.totalSuites)}</b><span>suites</span></div>
        <div><b>${n(r.durationMs)} ms</b><span>total time</span></div>
        <div><b class="${r.allPassed ? 'good' : 'bad'}">${r.allPassed ? 'All green' : `${n(r.totalFailed)} failed`}</b><span>result</span></div>
      </div>
      ${(r.suites || []).map((s) => `<div class="suite"><span class="pill ${s.status === 'PASSED' ? 'ok' : 'no'}">${s.status === 'PASSED' ? 'passed' : 'failed'}</span><b>${esc(s.name)}</b><span>${n(s.passed)}/${n(s.total)}, ${n(s.durationMs)} ms</span><small>${esc((s.logs || [])[0] || '')}</small></div>`).join('')}`;
  };

  // ---------- share links: #tool&s=sample | &d=JDogo text, plus settings ----------
  const b64u = {
    enc: (s) => btoa(String.fromCharCode(...new TextEncoder().encode(s))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''),
    dec: (s) => new TextDecoder().decode(Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), (c) => c.charCodeAt(0))),
  };
  $('#share').addEventListener('click', async () => {
    const p = new URLSearchParams();
    if (sample.value && sampleName) {
      p.set('s', sample.value);
    } else {
      try {
        const data = await getData();
        const r = await call('/api/encode', { json: { data, mode: 'compact' } });
        if (r.text.length > 6000) { toast('Too large to share as a link. Share a sample, or send the file.'); return; }
        p.set('d', b64u.enc(r.text)); // JDogo keeps the link short
      } catch (e) { toast(e.message); return; }
    }
    if (tok !== 'cl100k') p.set('tok', tok);
    if (current === 'encode') p.set('mode', segVal('#encMode', 'mode'));
    if (current === 'query') p.set('e', $('#expr').value);
    if (current === 'prompt') p.set('q', $('#pQ').value);
    if (current === 'ask') { p.set('q', $('#askQ').value); p.set('r', $('#askReply').value); }
    const url = `${location.origin}${location.pathname}#${current}&${p.toString()}`;
    copyText(url, 'Link copied');
  });
  async function applyHash() {
    const [tool, ...rest] = location.hash.slice(1).split('&');
    const p = new URLSearchParams(rest.join('&'));
    if (p.get('tok')) setTok(p.get('tok'));
    if (p.get('mode')) setSeg('#encMode', 'mode', p.get('mode'));
    if (p.get('e')) $('#expr').value = p.get('e');
    if (p.get('q')) { $('#pQ').value = p.get('q'); $('#askQ').value = p.get('q'); }
    if (p.get('r')) $('#askReply').value = p.get('r');
    if (p.get('d')) {
      try { setInput(b64u.dec(p.get('d')), 'Shared data'); } catch { toast('The shared data in this link is damaged.'); }
    }
    return { tool, sampleId: p.get('s'), hasData: !!p.get('d') };
  }

  // ---------- first-visit guide ----------
  function maybeTour() {
    if (store.get('jdogo-pg-tour')) return;
    const t = $('#tour');
    t.hidden = false;
    setTimeout(() => $('#tourDone').focus({ preventScroll: true }), 50);
    $('#tourDone').addEventListener('click', () => { t.hidden = true; store.set('jdogo-pg-tour', '1'); input.focus(); }, { once: true });
  }

  // ---------- start ----------
  setTok(tok);
  fillRecent();
  paintEditor();
  checkInput();
  applyHash().then(async ({ tool, sampleId, hasData }) => {
    showTool(tool || 'compare', true);
    const bench = await loadSamples();
    maybeTour();
    if (sampleId) { sample.value = sampleId; loadSample(sampleId); return; }
    if (hasData) { runTool(); return; }
    const saved = store.get('jdogo-pg-input');
    if (saved && saved.trim()) {
      setInput(saved);
      if (current !== 'tests' && current !== 'decode') runTool();
    } else {
      const first = bench.find((c) => c.id === 'nested_orders') || bench.find((c) => /users|orders|inventory/i.test(c.title)) || bench[0];
      if (first) { sample.value = `case:${first.id}`; loadSample(sample.value); }
    }
  });
})();
