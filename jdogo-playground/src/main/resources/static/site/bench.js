/* Benchmarks page: everything is computed from studio/evidence.json. */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const nf = new Intl.NumberFormat('en-US');
  const n = (v) => (v == null || Number.isNaN(v) ? '—' : nf.format(Math.round(v)));
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const kb = (b) => (b == null ? '—' : b < 10240 ? `${(b / 1024).toFixed(1)} KB` : `${n(b / 1024)} KB`);
  const delta = (a, b) => (b ? (a / b - 1) * 100 : null);
  const pctCell = (v) => (v == null ? '<td>—</td>' : `<td class="${v <= 0 ? 'good' : 'bad'}">${v <= 0 ? '−' : '+'}${Math.abs(v).toFixed(1)}%</td>`);

  const FORMATS = [
    ['jdogo', 'JDogo'], ['jdogo_readable', 'JDogo readable'], ['jdogo_typed', 'JDogo typed'], ['toon', 'TOON'],
    ['json', 'JSON'], ['avro', 'Avro (binary)'], ['yaml', 'YAML'], ['xml', 'XML'], ['json_pretty', 'JSON, pretty'],
  ];
  const state = { set: 'benchmark', tok: 'tokensCl100k' };

  function seg(id, key, onChange) {
    $$(`#${id} button`).forEach((b) => b.addEventListener('click', () => {
      $$(`#${id} button`).forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
      state[key] = b.dataset[key === 'set' ? 'set' : 'tok'];
      onChange();
    }));
  }

  fetch('/studio/evidence.json').then((r) => r.json()).then((ev) => {
    document.querySelectorAll('[aria-busy]').forEach((el) => el.removeAttribute('aria-busy'));
    // ---------- totals ----------
    function totals() {
      const t = ev.totals[state.set];
      const f = t.formats;
      const jsonTok = f.json[state.tok];
      const max = Math.max(...FORMATS.map(([k]) => f[k]?.[state.tok] || 0));
      const rows = FORMATS.filter(([k]) => f[k]).sort((a, b) => f[a[0]][state.tok] - f[b[0]][state.tok]);
      $('#totTable').innerHTML = `<caption class="visually-hidden">Totals by format</caption><thead><tr><th>Format</th><th class="bar-col">Prompt tokens</th><th>vs JSON</th><th>Bytes</th><th>Gzipped</th><th>Exact round trips</th></tr></thead><tbody>${rows.map(([k, label]) => {
        const x = f[k];
        const trips = x.exactRoundTrips == null ? '<span class="muted">not measured</span>' : `${x.exactRoundTrips}/${x.totalCases}`;
        return `<tr class="${k === 'jdogo' ? 'jd' : ''}">
          <th scope="row">${label}</th>
          <td class="bar-col"><span class="ibar"><i style="width:${(x[state.tok] / max * 100).toFixed(1)}%"></i></span><b>${n(x[state.tok])}</b></td>
          ${k === 'json' ? '<td class="muted">baseline</td>' : pctCell(delta(x[state.tok], jsonTok))}
          <td>${kb(x.bytes)}</td><td>${kb(x.gzip)}</td>
          <td class="${x.exactRoundTrips != null && x.exactRoundTrips < x.totalCases ? 'bad' : ''}">${trips}</td></tr>`;
      }).join('')}</tbody>`;
    }
    seg('setSeg', 'set', totals);
    seg('tokSeg', 'tok', () => { totals(); cases(); });
    totals();

    // ---------- per case ----------
    const bench = (ev.transfer || []).filter((c) => c.set === 'benchmark');
    const groups = [...new Set(bench.map((c) => c.group))];
    $('#caseGroup').innerHTML += groups.map((g) => `<option>${esc(g)}</option>`).join('');
    let sortKey = 'vsJson', sortDir = 1;
    const tk = () => (state.tok === 'tokensCl100k' ? 'cl100k' : 'o200k');
    const metric = (c, key) => {
      const f = c.formats;
      if (key === 'title') return c.title;
      if (key === 'vsJson') return delta(f.jdogo?.[tk()], f.json?.[tk()]);
      if (key === 'vsToon') return delta(f.jdogo?.[tk()], f.toon?.[tk()]);
      return f[key]?.[tk()];
    };
    function cases() {
      const q = $('#caseSearch').value.trim().toLowerCase();
      const g = $('#caseGroup').value;
      const list = bench.filter((c) => (!g || c.group === g) && (!q || `${c.title} ${c.id} ${c.group}`.toLowerCase().includes(q)))
        .sort((a, b) => {
          const x = metric(a, sortKey), y = metric(b, sortKey);
          return (typeof x === 'string' ? x.localeCompare(y) : (x ?? 0) - (y ?? 0)) * sortDir;
        });
      const th = (key, label) => `<th scope="col" aria-sort="${sortKey === key ? (sortDir > 0 ? 'ascending' : 'descending') : 'none'}"><button data-sort="${key}">${label}</button></th>`;
      $('#caseTable').innerHTML = `<caption class="visually-hidden">Benchmark cases</caption><thead><tr>${th('title', 'Case')}${th('json', 'JSON')}${th('toon', 'TOON')}${th('jdogo', 'JDogo')}${th('vsJson', 'vs JSON')}${th('vsToon', 'vs TOON')}<th scope="col">Exact</th></tr></thead><tbody>${
        list.length ? list.map((c) => {
          const f = c.formats;
          return `<tr><th scope="row"><b>${esc(c.title)}</b><small>${esc(c.group)}</small></th>
            <td>${n(f.json?.[tk()])}</td><td>${n(f.toon?.[tk()])}</td><td class="jdv">${n(f.jdogo?.[tk()])}</td>
            ${pctCell(metric(c, 'vsJson'))}${pctCell(metric(c, 'vsToon'))}
            <td>${f.jdogo?.roundTrip ? '<span class="ok">Yes</span>' : '<span class="bad">No</span>'}</td></tr>`;
        }).join('') : '<tr><td colspan="7" class="muted">No case matches. Clear the filter to see all 60.</td></tr>'
      }</tbody>`;
      $$('#caseTable [data-sort]').forEach((b) => b.addEventListener('click', () => {
        if (sortKey === b.dataset.sort) sortDir = -sortDir; else { sortKey = b.dataset.sort; sortDir = 1; }
        cases();
      }));
    }
    $('#caseSearch').addEventListener('input', cases);
    $('#caseGroup').addEventListener('change', cases);
    cases();

    // ---------- round trips ----------
    const ct = ev.totals.correctness;
    const tripIds = [['jdogo', 'JDogo'], ['json', 'JSON'], ['yaml', 'YAML'], ['toon', 'TOON'], ['avro', 'Avro']].filter(([k]) => ct.formats[k]?.exactRoundTrips != null);
    $('#trips').innerHTML = tripIds.map(([k, l]) => {
      const x = ct.formats[k];
      const ok = x.exactRoundTrips === ct.count;
      return `<div class="trip ${k === 'jdogo' ? 'jd' : ''} ${ok ? '' : 'lossy'}"><b>${x.exactRoundTrips}<small>/${ct.count}</small></b><span>${l}</span></div>`;
    }).join('');
    const fails = (k, label) => {
      const list = ct.failing?.[k] || [];
      $(`#${k}FailHead`).textContent = `Where ${label} changes data: ${list.length} cases`;
      $(`#${k}Fails`).innerHTML = list.map((f) => `<li><b>${esc(f.title)}</b> <span class="muted">${esc(f.group)}</span></li>`).join('');
    };
    fails('toon', 'TOON');
    fails('avro', 'Avro');
    if (ct.failing?.yaml) fails('yaml', 'YAML'); else document.getElementById('yamlFailHead')?.parentElement.remove();

    // ---------- speed ----------
    const sp = ev.speed?.formats || {};
    const spIds = [['jdogo', 'JDogo'], ['json', 'JSON'], ['avro', 'Avro'], ['toon', 'TOON']];
    const bars = (field) => {
      const rows = spIds.filter(([k]) => sp[k]?.[field]).map(([k, l]) => ({ k, l, v: sp[k][field] / 1000 })).sort((a, b) => a.v - b.v);
      const max = Math.max(...rows.map((r) => r.v));
      return rows.map((r) => `<div class="hb ${r.k === 'jdogo' ? 'jd' : ''}"><span>${r.l}</span><i><em style="width:${(r.v / max * 100).toFixed(1)}%"></em></i><b>${r.v.toFixed(2)} ms</b></div>`).join('');
    };
    $('#encBars').innerHTML = bars('encodeUs');
    $('#decBars').innerHTML = bars('decodeUs');
    if (ev.speed?.repeats) $('#speedLede').textContent = `Java, median of ${ev.speed.repeats} runs on ${n(2000)} rows. Lower is faster. Timings vary from run to run by a few percent.`;

    // ---------- models ----------
    const models = ev.reading?.models || [];
    const cell = (x) => (x ? `${x.correct}/${x.n}<small>${n(x.promptTokens)} tokens</small>` : '—');
    $('#readTable').innerHTML = `<caption class="visually-hidden">Model reading accuracy</caption><thead><tr><th>Model</th><th>JSON</th><th>TOON</th><th>JDogo</th><th>JDogo prompt vs JSON</th></tr></thead><tbody>${models.map((m) => {
      const f = m.formats || {};
      return `<tr><th scope="row">${esc(m.name)}</th><td>${cell(f.JSON)}</td><td>${cell(f.TOON)}</td><td class="jdv">${cell(f.JDogo)}</td>${pctCell(delta(f.JDogo?.promptTokens, f.JSON?.promptTokens))}</tr>`;
    }).join('')}</tbody>`;
    const sum = (k) => models.reduce((a, m) => a + (m.formats?.[k]?.correct || 0), 0);
    const of = models.reduce((a, m) => a + (m.formats?.JDogo?.n || 0), 0);
    $('#readingLede').textContent = `Reading rows, models are about equally accurate in every format (JSON ${sum('JSON')}, TOON ${sum('TOON')}, JDogo ${sum('JDogo')} of ${of}). JDogo gets there with far fewer prompt tokens.`;

    const e1 = ev.experiments?.E1;
    const e7 = ev.experiments?.E7?.summary?.pooled;
    if (e1) {
      const max = Math.max(...e1.arms.map((a) => a.of));
      $('#computeRuns').innerHTML = `<h3>${esc(e1.title)}</h3><p class="muted">${esc(e1.note)}</p><div class="arms">${e1.arms.map((a) =>
        `<div class="hb ${a.id === 'JDOGO_COMPUTE_SCHEMA' ? 'jd' : ''}"><span>${esc(a.label)}</span><i><em style="width:${(a.correct / max * 100).toFixed(1)}%"></em></i><b>${a.correct}/${a.of}</b></div>`).join('')}</div>${
        e7 ? `<p class="muted">Routing in <code>ask()</code>: ${e7.routeCorrect} of ${e7.calls} replies took the right path with ${e7.silentErrors} silent errors, and the routed prompt averaged ${n(e7.routingPromptTokens)} tokens against ${n(e7.plainPromptTokens)} with rows.</p>` : ''}`;
    }
  }).catch((e) => {
    $('#main').insertAdjacentHTML('afterbegin', `<p class="callout warn">The data file did not load (${esc(e.message)}). Reload, or open <a href="/studio/evidence.json">evidence.json</a> directly.</p>`);
  });
})();
