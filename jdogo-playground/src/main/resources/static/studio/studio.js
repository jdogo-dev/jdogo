/* JDogo Studio 2.1 — Three Focused Pages: Overview, Try it, Evidence.
   Zero gradients. Precomputed build-time evidence with optional dev live refresh. */
(() => {
  'use strict';

  // ---------- DOM & formatting helpers ----------
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const nf = new Intl.NumberFormat('en-US');
  const n = (v) => (v == null || Number.isNaN(v) ? '—' : nf.format(Math.round(v)));
  const pct = (v, d = 1) => `${v.toFixed(d)}%`;
  const signed = (v) => `${v >= 0 ? '−' : '+'}${Math.abs(v).toFixed(1)}%`;
  const kb = (b) => (b == null ? '—' : `${n(b / 1024)} KB`);
  const tokens = (v) => `${n(v)} ${Math.round(v) === 1 ? 'token' : 'tokens'}`;
  // Bytes with a unit that never rounds a small size down to "0 KB"
  const size = (b) => b < 1024 ? `${n(b)} B` : b < 10 * 1024 ? `${(b / 1024).toFixed(1)} KB` : `${n(b / 1024)} KB`;
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch { /* ignore */ } },
  };

  async function api(path, body) {
    const opts = body === undefined ? {} : {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
    };
    const res = await fetch(path, opts);
    const text = await res.text();
    let data;
    try { data = JSON.parse(text); } catch { throw new Error(`The server returned ${res.status}: ${text.slice(0, 160)}`); }
    if (!res.ok) throw new Error(data.error || `The server returned ${res.status}`);
    return data;
  }

  // ---------- Theme Switcher ----------
  const root = document.documentElement;
  const savedTheme = store.get('jdogo-studio-theme');
  if (savedTheme) root.dataset.theme = savedTheme;
  $('#themeBtn').addEventListener('click', () => {
    const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
    root.dataset.theme = dark ? 'light' : 'dark';
    store.set('jdogo-studio-theme', root.dataset.theme);
  });

  // ---------- Evidence Loading ----------
  let evidenceP = null;
  async function loadEvidence() {
    if (evidenceP) return evidenceP;
    evidenceP = (async () => {
      const res = await fetch('/studio/evidence.json');
      if (!res.ok) throw new Error('Could not load /studio/evidence.json');
      const ev = await res.json();
      return ev;
    })();
    return evidenceP;
  }

  // ---------- Router (3 Pages: overview, try, evidence) ----------
  const PAGES = ['overview', 'try', 'evidence'];
  const pageInits = {};
  const ready = {};

  function showPage(page, sub) {
    if (!PAGES.includes(page)) page = 'overview';
    $$('.benches button').forEach((b) => b.setAttribute('aria-selected', String(b.dataset.page === page)));
    $$('.page').forEach((s) => s.classList.toggle('on', s.id === `page-${page}`));

    if (page === 'try' && sub) {
      switchTryTab(sub);
    }

    if (pageInits[page] && !ready[page]) {
      ready[page] = true;
      pageInits[page]();
    }
  }

  function route() {
    const hash = (location.hash || '').replace(/^#/, '');
    const parts = hash.split('/');
    const page = parts[0] || 'overview';
    const sub = parts[1] || '';
    showPage(page, sub);
  }

  $$('.benches button').forEach((b) => b.addEventListener('click', () => {
    location.hash = `#${b.dataset.page}`;
  }));
  addEventListener('hashchange', route);

  // ---------- Token Tapes Drawing Helper ----------
  const FORMAT_COLOR = {
    jdogo: 'var(--jdogo)', toon: 'var(--toon)', json: 'var(--json)',
    avro: 'var(--other)', yaml: 'var(--other)'
  };
  function drawTapes(el, rows, maxVal) {
    const top = Math.max(1, maxVal ?? Math.max(...rows.map((r) => r.value || 0)));
    el.innerHTML = rows.map((r) => `
      <div class="tape${r.emph ? ' is-jdogo' : ''}${r.failed ? ' failed' : ''}">
        <span class="name">${esc(r.label)}</span>
        <span class="track"><span class="fill" style="width:0;--c:${r.color || FORMAT_COLOR[r.id] || 'var(--other)'}"></span></span>
        <span class="val">${esc(r.display ?? n(r.value))}${r.sub ? `<small class="muted" style="margin-left:6px">${esc(r.sub)}</small>` : ''}</span>
      </div>`).join('');
    requestAnimationFrame(() => {
      $$('.fill', el).forEach((f, i) => {
        const row = rows[i];
        if (row && row.value != null) {
          f.style.width = `${Math.max(1, (row.value / top) * 100)}%`;
        }
      });
    });
  }

  // ======================================================================
  // 1. PAGE: Overview
  // ======================================================================
  const TRIP_SETS = [
    ['nested_orders', 'Nested Orders'],
    ['users3', 'User Directory'],
    ['inventory3', 'Product Inventory'],
    ['ledger3', 'Payments Ledger'],
    ['sparse_events', 'Sparse Telemetry'],
  ];
  const TRIP_SAMPLE = 4;
  const tripCache = new Map();
  const spanCache = new Map();
  const trip = { key: null, mode: 'text' };

  function tokenPieces(text) {
    if (!spanCache.has(text)) spanCache.set(text, api('/api/tokens/spans', { text, encoding: 'cl100k' }));
    return spanCache.get(text);
  }

  async function drawTriptych(ev, key) {
    trip.key = key;
    $$('#tripSeg button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.set === key)));
    const rows = ev.datasets[key];
    if (!rows) return;

    let pair = tripCache.get(key);
    if (!pair) {
      pair = await Promise.all([
        api('/api/compare', { data: rows, title: key }),
        api('/api/compare', { data: rows.slice(0, TRIP_SAMPLE), title: key }),
      ]);
      tripCache.set(key, pair);
    }
    if (trip.key !== key) return;
    const [full, sample] = pair;
    const ids = ['json', 'toon', 'jdogo'];
    const byId = (r, id) => r.formats.find((f) => f.id === id);
    const fF = Object.fromEntries(ids.map((id) => [id, byId(full, id)]));
    const sF = Object.fromEntries(ids.map((id) => [id, byId(sample, id)]));
    const max = Math.max(...ids.map((id) => fF[id].tokensCl100k));
    const SHORT = { json: 'JSON', toon: 'TOON', jdogo: 'JDogo' };

    $('#triptych').innerHTML = ids.map((id) => {
      const f = fF[id];
      const rel = (f.tokensCl100k / fF.json.tokensCl100k) * 100;
      return `<div class="trip-col ${id}">
        <div class="trip-top">
          <div class="trip-name"><b>${esc(SHORT[id])}</b><span>${id === 'json' ? 'minified' : `${rel.toFixed(0)}% of JSON`}</span></div>
          <div class="trip-count"><span class="n">${n(f.tokensCl100k)}</span><span class="u">tokens</span></div>
          <div class="trip-bar"><i data-w="${(f.tokensCl100k / max) * 100}"></i></div>
          <div class="trip-facts"><span><b>${f.bytes >= 1024 ? `${(f.bytes / 1024).toFixed(1)} KB` : `${n(f.bytes)} B`}</b> on wire</span>
            <span class="${f.lossless ? '' : 'bad'}">${f.lossless ? 'exact round trip' : 'changed data'}</span></div>
        </div>
        <pre data-fmt="${id}">${esc(sF[id].sample || '')}${rows.length > TRIP_SAMPLE ? '\n…' : ''}</pre>
      </div>`;
    }).join('');

    if (trip.mode === 'tokens') {
      showTokens(sF, rows.length > TRIP_SAMPLE, key);
    }
    requestAnimationFrame(() => $$('#triptych .trip-bar i').forEach((i) => { i.style.width = `${i.dataset.w}%`; }));
    $('#tripMeta').textContent = `${n(rows.length)} records`;
    const toonVsJson = fF.toon.tokensCl100k / fF.json.tokensCl100k;
    $('#tripNote').textContent = `Counts are for all ${n(rows.length)} records with the GPT-4 tokenizer; the text shows the first ${TRIP_SAMPLE}. `
      + `JDogo writes each key once in a header, then only values. ${toonVsJson > 1 ? 'On this dataset TOON is longer than JSON because nested objects fall back to indented key: value lines.' : 'TOON does the same for flat tables but repeats keys inside nested objects.'}`;
  }

  async function showTokens(sF, more, key) {
    const ids = ['json', 'toon', 'jdogo'];
    try {
      const all = await Promise.all(ids.map((id) => tokenPieces(sF[id].sample || '')));
      if (trip.key !== key || trip.mode !== 'tokens') return;
      ids.forEach((id, i) => {
        const pre = $(`#triptych pre[data-fmt="${id}"]`);
        if (!pre) return;
        pre.classList.add('tok');
        pre.innerHTML = all[i].pieces.map((piece, j) => `<span class="t${j % 2}">${esc(piece)}</span>`).join('') + (more ? '\n…' : '');
        pre.dataset.tokens = `${n(all[i].tokens)} tokens in first ${TRIP_SAMPLE} records`;
      });
      $('#tripNote').textContent = `Each shaded block is one GPT-4 token in the first ${TRIP_SAMPLE} records. JSON spends tokens repeating quotes, braces, and keys. JDogo hoists the schema once.`;
    } catch (e) {
      $('#tripNote').textContent = `Couldn't split text into tokens: ${e.message}`;
    }
  }

  async function initOverview() {
    const ev = await loadEvidence();
    const tot = ev.totals || {};
    const bTot = tot.benchmark || {};
    const cTot = tot.correctness || {};
    const dateStr = (ev.builtAt || 'unknown date').slice(0, 10);

    // Headline numbers from BENCHMARK set
    $('#dateTok').textContent = dateStr;
    $('#dateGz').textContent = dateStr;
    $('#dateCorr').textContent = dateStr;

    if (bTot.vsJsonTokensPct != null) {
      $('#statTok').innerHTML = `−${bTot.vsJsonTokensPct.toFixed(1)}% <span class="stat-sub">vs JSON</span>`;
      $('#statTokToon').textContent = `−${bTot.vsToonTokensPct.toFixed(1)}% vs TOON`;
      const jTok = bTot.formats?.json?.tokensCl100k;
      const tTok = bTot.formats?.toon?.tokensCl100k;
      const jdTok = bTot.formats?.jdogo?.tokensCl100k;
      $('#statTokDesc').textContent = `${n(jdTok)} JDogo vs ${n(jTok)} JSON · ${n(tTok)} TOON tokens`;
    }

    if (bTot.vsJsonGzipPct != null) {
      $('#statGz').innerHTML = `−${bTot.vsJsonGzipPct.toFixed(1)}% <span class="stat-sub">vs JSON</span>`;
      $('#statGzToon').textContent = `−${bTot.vsToonGzipPct.toFixed(1)}% vs TOON`;
      $('#statGzAvro').textContent = `−${bTot.vsAvroGzipPct.toFixed(1)}% vs Avro`;
      const jdGz = bTot.formats?.jdogo?.gzip;
      const jGz = bTot.formats?.json?.gzip;
      const tGz = bTot.formats?.toon?.gzip;
      const aGz = bTot.formats?.avro?.gzip;
      $('#statGzDesc').textContent = `${kb(jdGz)} JDogo vs ${kb(jGz)} JSON · ${kb(tGz)} TOON · ${kb(aGz)} Avro (gzipped)`;
    }

    // Exact round trips on CORRECTNESS set
    if (cTot.summaryLine) {
      const jdTrips = cTot.formats?.jdogo?.exactRoundTrips ?? '—';
      const cCount = cTot.count ?? '—';
      $('#statCorr').textContent = `${jdTrips} / ${cCount}`;
      $('#statCorrExtra').textContent = cTot.summaryLine;
    }

    // Triptych datasets
    const sets = TRIP_SETS.filter(([k]) => ev.datasets && ev.datasets[k]);
    $('#tripSeg').innerHTML = sets.map(([k, l]) => `<button data-set="${esc(k)}" aria-pressed="false">${esc(l)}</button>`).join('');
    const show = (k) => drawTriptych(ev, k).catch((e) => { $('#tripNote').textContent = `Couldn't render dataset: ${e.message}`; });
    $$('#tripSeg button').forEach((b) => b.addEventListener('click', () => show(b.dataset.set)));
    $$('#tripMode button').forEach((b) => b.addEventListener('click', () => {
      trip.mode = b.dataset.mode;
      $$('#tripMode button').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
      if (trip.key) show(trip.key);
    }));

    if (sets.length) {
      show(sets[0][0]);
    }
  }

  // ======================================================================
  // 2. PAGE: Try it
  // ======================================================================
  function switchTryTab(tab) {
    if (!['compare', 'ask'].includes(tab)) tab = 'compare';
    $$('.subnav button').forEach((b) => b.setAttribute('aria-current', String(b.dataset.try === tab)));
    $$('.try-panel').forEach((p) => p.classList.toggle('on', p.id === `try-${tab}`));
  }
  $$('.subnav button').forEach((b) => b.addEventListener('click', () => {
    location.hash = `#try/${b.dataset.try}`;
  }));

  let tryCases = [];
  let tryMode = 'compact';

  async function initTry() {
    const ev = await loadEvidence();
    tryCases = (ev.transfer || []).filter((c) => c.set === 'benchmark');

    // Sample select
    const sel = $('#trySampleSelect');
    sel.innerHTML = '<option value="">Choose a benchmark sample…</option>'
      + tryCases.map((c) => `<option value="${esc(c.id)}">${esc(c.title)} (${esc(c.group)})</option>`).join('');

    sel.addEventListener('change', async () => {
      const cid = sel.value;
      if (!cid) return;
      try {
        const r = await api('/api/compare', { caseId: cid });
        let raw = r.dataJson || '';
        try { raw = JSON.stringify(JSON.parse(raw), null, 2); } catch {}
        $('#tryInput').value = raw;
        updateInputSize();
        compareInput();
      } catch (e) {
        showTryError(`Could not load sample: ${e.message}`);
      }
    });

    $('#tryInput').addEventListener('input', updateInputSize);
    $('#tryClearBtn').addEventListener('click', () => {
      $('#tryInput').value = '';
      $('#trySampleSelect').value = '';
      updateInputSize();
      $('#tryResults').hidden = true;
      $('#tryError').hidden = true;
    });

    $('#tryPrettifyBtn').addEventListener('click', () => {
      const v = $('#tryInput').value.trim();
      if (!v) return;
      try {
        const obj = JSON.parse(v);
        $('#tryInput').value = JSON.stringify(obj, null, 2);
        updateInputSize();
      } catch (e) {
        showTryError(`Cannot prettify invalid JSON: ${e.message}`);
      }
    });

    $$('#tryJdogoMode button').forEach((b) => b.addEventListener('click', () => {
      tryMode = b.dataset.mode;
      $$('#tryJdogoMode button').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
      if (!$('#tryResults').hidden) {
        compareInput();
      }
    }));

    $('#tryCompareBtn').addEventListener('click', compareInput);

    // Init Ask tab
    initAskTab(ev);

    // Initial default sample
    if (!$('#tryInput').value && tryCases.length) {
      sel.value = tryCases[0].id;
      sel.dispatchEvent(new Event('change'));
    }
  }

  function updateInputSize() {
    const bytes = new Blob([$('#tryInput').value]).size;
    $('#tryInputSize').textContent = `${n(bytes)} bytes`;
    if (bytes > 1024 * 1024) {
      showTryError(`Payload exceeds 1 MB limit (${(bytes / 1024 / 1024).toFixed(2)} MB). Please paste a payload under 1 MB.`);
    } else {
      $('#tryError').hidden = true;
    }
  }

  function showTryError(msg) {
    const err = $('#tryError');
    err.textContent = msg;
    err.hidden = false;
    // The results on screen belong to the previous input: hide them so they are not read as this input's.
    $('#tryResults').hidden = true;
  }

  async function compareInput() {
    const text = $('#tryInput').value.trim();
    if (!text) {
      showTryError('Please paste a JSON payload or choose a benchmark sample.');
      return;
    }
    const byteSize = new Blob([text]).size;
    if (byteSize > 1024 * 1024) {
      showTryError(`Payload exceeds 1 MB limit (${(byteSize / 1024 / 1024).toFixed(2)} MB). Please paste a payload under 1 MB.`);
      return;
    }
    let data;
    try {
      data = JSON.parse(text);
    } catch (e) {
      showTryError(`Invalid JSON: ${e.message}`);
      return;
    }
    $('#tryError').hidden = true;
    $('#tryCompareBtn').disabled = true;
    $('#tryCompareBtn').textContent = 'Comparing…';

    try {
      const r = await api('/api/compare', { data, title: 'Your Input' });
      renderTryResults(r);
    } catch (e) {
      showTryError(`Comparison failed: ${e.message}`);
    } finally {
      $('#tryCompareBtn').disabled = false;
      $('#tryCompareBtn').textContent = 'Compare formats';
    }
  }

  function renderTryResults(r) {
    const byId = (id) => r.formats.find((f) => f.id === id);
    const j = byId('json');
    const t = byId('toon');
    const jdId = tryMode === 'readable' ? 'jdogo_readable' : 'jdogo';
    let jd = byId(jdId) || byId('jdogo');

    $('#tryResults').hidden = false;

    // JSON
    if (j) {
      $('#resJsonTok').textContent = `${tokens(j.tokensCl100k)}`;
      $('#resJsonMeta').textContent = `${n(j.bytes)} B · Gzip: ${j.gzipBytes ? n(j.gzipBytes) + ' B' : 'n/a'} · Exact round trip: ${j.lossless ? 'Yes' : 'No'}`;
      $('#resJsonPre').textContent = j.sample || JSON.stringify(r.dataJson, null, 2);
    }

    // TOON
    if (t) {
      const rel = j ? ((t.tokensCl100k / j.tokensCl100k) * 100).toFixed(0) : 100;
      $('#resToonTok').textContent = `${tokens(t.tokensCl100k)} (${rel}%)`;
      $('#resToonMeta').textContent = `${n(t.bytes)} B · Gzip: ${t.gzipBytes ? n(t.gzipBytes) + ' B' : 'n/a'} · Exact round trip: ${t.lossless ? 'Yes' : 'No'}`;
      $('#resToonPre').textContent = t.sample || '(TOON output unavailable)';
    }

    // JDogo
    if (jd) {
      const rel = j ? ((jd.tokensCl100k / j.tokensCl100k) * 100).toFixed(0) : 100;
      $('#resJdogoTok').textContent = `${tokens(jd.tokensCl100k)} (${rel}%)`;
      $('#resJdogoMeta').textContent = `${n(jd.bytes)} B · Gzip: ${jd.gzipBytes ? n(jd.gzipBytes) + ' B' : 'n/a'} · Exact round trip: ${jd.lossless ? 'Yes' : 'No'}`;
      $('#resJdogoPre').textContent = jd.sample || '(JDogo output unavailable)';
    }
  }

  // --- Ask: replay of recorded model replies (E7/E8). No model is called from this page. ---
  // Each recorded reply holds the question, the expression the model wrote from the schema card (or NEED_ROWS),
  // the expected answer, and what the same model answered when it read all the rows instead.
  let askData = null;
  let askReplays = [];
  const fmtVal = (v) => {
    if (v == null) return '—';
    if (typeof v === 'number') return Number.isInteger(v) ? n(v) : String(Math.round(v * 1e6) / 1e6);
    return Array.isArray(v) ? v.join(', ') : String(v);
  };

  async function initAskTab(ev) {
    const sel = $('#askDataset');
    const replays = ev.replays || [];
    const dKeys = Object.keys(ev.datasets || {}).filter((k) => replays.some((r) => r.dataset === k));
    sel.innerHTML = dKeys.map((k) => {
      const qs = new Set(replays.filter((r) => r.dataset === k).map((r) => r.question)).size;
      return `<option value="${esc(k)}">${esc(k)} · ${ev.datasets[k].length} rows · ${qs} questions</option>`;
    }).join('');

    const loadAskData = async () => {
      const key = sel.value;
      askData = ev.datasets[key] || [];
      askReplays = replays.filter((r) => r.dataset === key);
      const questions = [...new Set(askReplays.map((r) => r.question))];
      $('#askQuestionSelect').innerHTML = questions.map((q, i) => `<option value="${i}">${esc(q)}</option>`).join('');
      $('#askQuestionSelect').dataset.questions = JSON.stringify(questions);
      $('#askExprOutput').hidden = true;
      try {
        const card = await api('/api/compute/schemacard', { data: askData });
        $('#askSchemaPre').textContent = card.schemaCard || '';
        $('#askSchemaMeta').textContent = `${n(card.tokens)} tokens for the schema card`;
      } catch (e) {
        $('#askSchemaPre').textContent = `Could not build the schema card: ${e.message}`;
      }
      fillModels();
    };

    const fillModels = () => {
      const qs = JSON.parse($('#askQuestionSelect').dataset.questions || '[]');
      const q = qs[Number($('#askQuestionSelect').value) || 0];
      const models = askReplays.filter((r) => r.question === q).map((r) => r.model);
      const prev = $('#askModelSelect').value;
      $('#askModelSelect').innerHTML = models.map((m) => `<option>${esc(m)}</option>`).join('');
      if (models.includes(prev)) $('#askModelSelect').value = prev;
      showReplay();
    };

    sel.addEventListener('change', loadAskData);
    $('#askQuestionSelect').addEventListener('change', fillModels);
    $('#askModelSelect').addEventListener('change', showReplay);
    $('#askExprBtn').addEventListener('click', runOwnExpression);
    $('#askExprInput').addEventListener('keydown', (e) => { if (e.key === 'Enter') runOwnExpression(); });

    if (dKeys.length) {
      sel.value = dKeys[0];
      loadAskData();
    } else {
      $('#askOutput').innerHTML = '<div class="empty">No recorded replies in this build\'s evidence file.</div>';
    }
  }

  async function showReplay() {
    const qs = JSON.parse($('#askQuestionSelect').dataset.questions || '[]');
    const q = qs[Number($('#askQuestionSelect').value) || 0];
    const r = askReplays.find((x) => x.question === q && x.model === $('#askModelSelect').value);
    const out = $('#askOutput');
    if (!r) { out.innerHTML = '<div class="empty">Pick a question.</div>'; return; }
    const rec = r.recorded || {};
    const wroteQuery = rec.route === 'EXPR';
    let computed = '';
    if (wroteQuery) {
      try {
        const res = await api('/api/compute/eval', { expression: r.routingReply, data: askData });
        const v = res.result || {};
        computed = v.ok ? fmtVal(v.value) : `error: ${v.error}`;
      } catch (e) {
        computed = `error: ${e.message}`;
      }
    }
    const verdict = (ok) => ok ? '<span class="badge badge-accent">correct</span>' : '<span class="badge badge-warn">wrong</span>';
    const routeLine = wroteQuery
      ? `<b>Wrote a query</b> <code>${esc(r.routingReply)}</code>`
      : rec.route === 'NEED_ROWS'
        ? '<b>Asked for the rows</b> (<code>NEED_ROWS</code>): the question needs them, so ask() sends the rows'
        : `<b>Reply could not be read</b> <code>${esc(r.routingReply)}</code>: ask() falls back to the rows`;
    out.innerHTML = `
      <div class="replay">
        <div class="replay-row"><span class="muted">Model</span><span>${esc(r.model)}</span></div>
        <div class="replay-row"><span class="muted">From the schema card</span><span>${routeLine}</span></div>
        ${wroteQuery ? `<div class="replay-row"><span class="muted">SDK computes now</span><span><b class="replay-val">${esc(computed)}</b> ${verdict(rec.correct)}${rec.silent ? ' <span class="muted">a wrong answer the SDK could not detect</span>' : ''}</span></div>` : ''}
        <div class="replay-row"><span class="muted">Correct answer</span><span>${esc(fmtVal(r.expected))}</span></div>
        <div class="replay-row"><span class="muted">Same model reading all rows</span><span>${esc(String(r.plainReply ?? '—').slice(0, 160))} ${r.plainCorrect == null ? '' : verdict(r.plainCorrect)}</span></div>
        <div class="replay-row"><span class="muted">Prompt size</span><span>${n(r.routingPromptTokens)} tokens with the schema card · ${n(r.plainPromptTokens)} with the rows</span></div>
      </div>`;
  }

  async function runOwnExpression() {
    const expr = $('#askExprInput').value.trim();
    const out = $('#askExprOutput');
    if (!expr || !askData) return;
    out.hidden = false;
    out.innerHTML = '<span class="muted">Computing…</span>';
    try {
      const res = await api('/api/compute/eval', { expression: expr, data: askData });
      const v = res.result || {};
      out.innerHTML = v.ok
        ? `<span class="muted">Result</span> <b class="replay-val">${esc(fmtVal(v.value))}</b>`
        : `<span class="err-text">${esc(v.error || 'The expression could not be evaluated.')}</span>`;
    } catch (e) {
      out.innerHTML = `<span class="err-text">${esc(e.message)}</span>`;
    }
  }

  // ======================================================================
  // 3. PAGE: Evidence
  // ======================================================================
  async function initEvidence() {
    const ev = await loadEvidence();
    const t = ev.transfer || [];
    const bCases = t.filter((c) => c.set === 'benchmark');
    const cCases = t.filter((c) => c.set === 'correctness');

    // Section 1: Benchmark Table (60 cases)
    const groups = [...new Set(bCases.map((c) => c.group))];
    const gSel = $('#benchGroupFilter');
    gSel.innerHTML = '<option value="">All groups (' + bCases.length + ')</option>'
      + groups.map((g) => `<option value="${esc(g)}">${esc(g)} (${bCases.filter((x) => x.group === g).length})</option>`).join('');

    function renderBenchTable() {
      const q = $('#benchSearch').value.trim().toLowerCase();
      const g = gSel.value;
      const list = bCases.filter((c) => (!g || c.group === g) && (!q || `${c.title} ${c.id} ${c.group}`.toLowerCase().includes(q)));
      const tbody = $('#benchTableBody');

      if (!list.length) {
        tbody.innerHTML = '<tr><td colspan="8" class="empty">No benchmark case matches the filter.</td></tr>';
        return;
      }

      tbody.innerHTML = list.map((c) => {
        const j = c.formats?.json || {};
        const tn = c.formats?.toon || {};
        const jd = c.formats?.jdogo || {};
        const vsJson = j.cl100k ? signed((1 - jd.cl100k / j.cl100k) * 100) : '—';
        const vsToon = tn.cl100k ? signed((1 - jd.cl100k / tn.cl100k) * 100) : '—';
        return `<tr>
          <td><b>${esc(c.title)}</b><div class="muted" style="font-size:0.75rem">${esc(c.id)}</div></td>
          <td>${esc(c.group)}</td>
          <td>${n(j.cl100k || 0)} <small class="muted">${j.gzip ? size(j.gzip) : ''}</small></td>
          <td>${n(tn.cl100k || 0)} <small class="muted">${tn.gzip ? size(tn.gzip) : ''}</small></td>
          <td class="jdcol best"><b>${n(jd.cl100k || 0)}</b> <small class="muted">${jd.gzip ? size(jd.gzip) : ''}</small></td>
          <td class="best">${vsJson}</td>
          <td class="${tn.cl100k && jd.cl100k <= tn.cl100k ? 'best' : 'lost'}">${vsToon}</td>
          <td>${jd.roundTrip ? '<span style="color:var(--jdogo)">✓ Exact</span>' : '<span style="color:var(--danger)">✕ Changed</span>'}</td>
        </tr>`;
      }).join('');
    }

    $('#benchSearch').addEventListener('input', renderBenchTable);
    gSel.addEventListener('change', renderBenchTable);
    renderBenchTable();

    // Section 2: Correctness KPIs & Failing Lists
    const tot = ev.totals || {};
    const cTot = tot.correctness || {};
    const fMap = cTot.formats || {};

    $('#corrKpiJdogo').textContent = `${fMap.jdogo?.exactRoundTrips ?? '—'} / ${cCases.length}`;
    $('#corrKpiJson').textContent = `${fMap.json?.exactRoundTrips ?? '—'} / ${cCases.length}`;
    $('#corrKpiToon').textContent = `${fMap.toon?.exactRoundTrips ?? '—'} / ${cCases.length}`;
    $('#corrKpiAvro').textContent = `${fMap.avro?.exactRoundTrips ?? '—'} / ${cCases.length}`;

    const failList = (fmt, label) => {
      const fails = cTot.failing?.[fmt] || [];
      $(`#${fmt}FailHead`).textContent = `${label} failing cases (${fails.length} of ${cCases.length})`;
      $(`#${fmt}FailList`).innerHTML = fails.map((f) => `
        <li><b>${esc(f.id)}</b>: ${esc(f.title)} (${esc(f.group)})</li>
      `).join('');
    };
    failList('toon', 'TOON');
    failList('avro', 'Avro');

    // Section 3: Speed Tapes
    const sp = ev.speed?.formats || {};
    const spIds = ['jdogo', 'json', 'toon'];
    const encRows = spIds.filter((id) => sp[id]?.encodeUs).map((id) => ({
      id, label: id.toUpperCase(), value: sp[id].encodeUs / 1000,
      emph: id === 'jdogo', display: `${(sp[id].encodeUs / 1000).toFixed(2)} ms`,
    })).sort((a, b) => a.value - b.value);
    const decRows = spIds.filter((id) => sp[id]?.decodeUs).map((id) => ({
      id, label: id.toUpperCase(), value: sp[id].decodeUs / 1000,
      emph: id === 'jdogo', display: `${(sp[id].decodeUs / 1000).toFixed(2)} ms`,
    })).sort((a, b) => a.value - b.value);

    drawTapes($('#evEncodeTapes'), encRows);
    drawTapes($('#evDecodeTapes'), decRows);

    // Section 4: Model Reading Accuracy
    const models = ev.reading?.models || [];
    const tbl = $('#evReadingTable');
    tbl.innerHTML = `
      <thead>
        <tr>
          <th>Model</th>
          <th>JSON Accuracy</th>
          <th>TOON Accuracy</th>
          <th class="jdcol">JDogo Accuracy</th>
          <th>JDogo Prompt Token Savings</th>
        </tr>
      </thead>
      <tbody>
        ${models.map((m) => {
          const jf = m.formats?.JSON || {};
          const tf = m.formats?.TOON || {};
          const jdf = m.formats?.JDogo || {};
          const save = jf.promptTokens ? ((1 - jdf.promptTokens / jf.promptTokens) * 100).toFixed(0) : '0';
          return `<tr>
            <td><b>${esc(m.name || m.id)}</b></td>
            <td>${jf.correct} / ${jf.n} <small class="muted">(${n(jf.promptTokens)} tok)</small></td>
            <td>${tf.correct} / ${tf.n} <small class="muted">(${n(tf.promptTokens)} tok)</small></td>
            <td class="jdcol best"><b>${jdf.correct} / ${jdf.n}</b> <small class="muted">(${n(jdf.promptTokens)} tok)</small></td>
            <td class="best">−${save}% vs JSON</td>
          </tr>`;
        }).join('')}
      </tbody>
    `;
  }

  // ---------- Sentences with figures, computed from the evidence file (never typed by hand) ----------
  function fillComputedClaims(ev) {
    const set = (id, html) => { const el = document.getElementById(id); if (el) el.innerHTML = html; };
    const cases = ev.transfer || [];
    const bench = cases.filter((c) => c.set === 'benchmark');
    const tot = ev.totals || {};
    const bT = tot.benchmark || {};
    const cT = tot.correctness || {};
    const f = (c, id) => c.formats?.[id] || {};

    if (bT.vsJsonTokensPct != null) {
      set('fitTokens', `${pct(bT.vsJsonTokensPct)} fewer prompt tokens than JSON and ${pct(bT.vsToonTokensPct)} fewer than TOON on the ${bench.length}-case benchmark set`);
    }
    const sp = ev.speed?.formats || {};
    const ms = (us) => `${(us / 1000).toFixed(2)} ms`;
    const speed = sp.jdogo && sp.json
      ? `; on a 2,000-row table it decodes in ${ms(sp.jdogo.decodeUs)} against ${ms(sp.json.decodeUs)} for JSON`
      : '';
    if (cT.formats?.jdogo) {
      set('fitTransfer', `${cT.formats.jdogo.exactRoundTrips} of ${cT.count} edge and torture cases come back exactly, and gzipped it is ${pct(bT.vsJsonGzipPct)} smaller than JSON${speed}`);
    }

    const avroSmaller = bench.filter((c) => f(c, 'avro').roundTrip && f(c, 'avro').bytes < f(c, 'jdogo').bytes);
    const avroRaw = bT.formats?.avro?.bytes;
    const jdRaw = bT.formats?.jdogo?.bytes;
    if (avroRaw != null && jdRaw != null) {
      const avroLine = `Without compression, Avro (with a schema agreed in advance) is smaller than JDogo on ${avroSmaller.length} of ${bench.length} benchmark cases. Over the whole set JDogo is smaller: ${kb(jdRaw)} against ${kb(avroRaw)} raw, ${kb(bT.formats.jdogo.gzip)} against ${kb(bT.formats.avro.gzip)} gzipped.`;
      set('fitAvro', `Avro is smaller on ${avroSmaller.length} of ${bench.length} benchmark cases when nothing is compressed`);
      set('limAvro', avroLine);
    }

    const small = cases.filter((c) => (f(c, 'json').cl100k || 0) > 0 && f(c, 'json').cl100k < 100);
    const weak = small.filter((c) => f(c, 'jdogo').cl100k > 0.9 * f(c, 'json').cl100k);
    if (small.length) {
      set('limTiny', `Under 100 tokens there is little structure to remove: in ${weak.length} of the ${small.length} test cases that small, JDogo saves less than 10% over JSON.`);
    }

    const models = ev.reading?.models || [];
    if (models.length) {
      const sum = (k, fld) => models.reduce((a, m) => a + (m.formats?.[k]?.[fld] || 0), 0);
      const e1 = ev.experiments?.E1?.arms || [];
      const arm = (id) => e1.find((a) => a.id === id);
      const comp = arm('JDOGO_COMPUTE_SCHEMA');
      const rows = arm('JDOGO_AUTO');
      const e1Line = comp && rows ? ` The gain is in compute mode: ${comp.correct} of ${comp.of} counting questions right when the model writes a query, against ${rows.correct} of ${rows.of} when it reads the rows (E1).` : '';
      set('limReading', `Reading the rows, models were about equally accurate with each format: JSON ${sum('JSON', 'correct')}, TOON ${sum('TOON', 'correct')} and JDogo ${sum('JDogo', 'correct')} of ${sum('JDogo', 'n')} answers.${e1Line}`);
    }

    const run = (k) => ev.experiments?.[k]?.summary?.pooled;
    const e7 = run('E7');
    const e8 = run('E8');
    const part = (label, r) => `${label}: ${r.routeCorrect} of ${r.calls} replies took the right route (${pct(100 * r.routeCorrect / r.calls)}), with ${r.silentErrors} wrong answer${r.silentErrors === 1 ? '' : 's'} the SDK could not detect`;
    const parts = [e7 && part('E7', e7), e8 && part('E8, with group-by', e8)].filter(Boolean);
    if (parts.length) set('evRoutingLine', `${parts.join('. ')}. Group-by stays off in ask() until the E9 test.`);
  }

  // ---------- Init Page Handlers ----------
  pageInits.overview = initOverview;
  pageInits.try = initTry;
  pageInits.evidence = initEvidence;

  // ---------- Freshness bar status ----------
  loadEvidence().then((ev) => {
    fillComputedClaims(ev);
    const el = $('#freshStatusText');
    if (el) {
      el.textContent = `Figures measured ${ev.builtAt ? 'on ' + ev.builtAt.slice(0, 10) : '(date unknown)'}, when this site was built. Model results are recorded runs; this site calls no models.`;
    }
  }).catch(() => {
    const el = $('#freshStatusText');
    if (el) el.textContent = 'Evidence data pending.';
  });

  // ---------- Initial boot ----------
  route();
})();
