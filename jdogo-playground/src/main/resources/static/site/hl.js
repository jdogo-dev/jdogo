/* Syntax highlighting for JDogo and JSON. Returns HTML; input is always escaped.
   JDogo: header names, column forms (+ ^prefix $suffix =const @dict {nested}), ~ null, ^ repeat, numbers, quoted text.
   JSON: keys (the part JDogo writes once), strings, numbers, literals. */
(() => {
  'use strict';
  const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const span = (cls, s) => `<span class="${cls}">${esc(s)}</span>`;
  const NUM = /^-?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$/;
  const TOKENS = /"(?:[^"\\\n]|\\.)*"?|[,;[\]{}()]|[^,;[\]{}()"]+/g;

  function cell(run) {
    const t = run.trim();
    if (!t) return esc(run);
    if (t === '~') return span('h-null', run);
    if (t === '^') return span('h-rep', run);
    if (t === 'true' || t === 'false' || t === 'null') return span('h-kw', run);
    if (NUM.test(t)) return span('h-num', run);
    return esc(run);
  }

  function row(line) {
    let out = '';
    for (const m of line.matchAll(TOKENS)) {
      const t = m[0];
      if (t[0] === '"') out += span('h-str', t);
      else if (t.length === 1 && ',;[]{}()'.includes(t)) out += span('h-p', t);
      else out += cell(t);
    }
    return out;
  }

  function header(line) {
    // "!JDOGO/2 @doc" directive lines
    if (line.startsWith('!')) return span('h-dir', line);
    let out = '';
    let i = 0;
    const lead = /^@(?:=|\{\}|\[\]|:)?/.exec(line);
    if (lead) { out += span('h-at', lead[0]); i = lead[0].length; }
    let inForm = false;
    for (const m of line.slice(i).matchAll(TOKENS)) {
      const t = m[0];
      if (t[0] === '"') { out += span(inForm ? 'h-form' : 'h-name', t); continue; }
      if (t === ',') { inForm = false; out += span('h-p', t); continue; }
      if (t.length === 1 && ';[]{}()'.includes(t)) { out += span(inForm && t === ';' ? 'h-form' : 'h-p', t); continue; }
      if (inForm) { out += span('h-form', t); continue; }
      const f = /^([^+^$=@?]*)(.*)$/.exec(t);
      if (f[1]) out += span('h-name', f[1]);
      if (f[2]) {
        out += span('h-form', f[2]);
        if (f[2][0] === '@' || f[2][0] === '=' || f[2][0] === '^' || f[2][0] === '$') inForm = true;
      }
    }
    return out;
  }

  function jdogo(text) {
    const lines = text.split('\n');
    let headerDone = false;
    return lines.map((l, i) => {
      if (!headerDone && (l.startsWith('!') || (l.startsWith('@') && (i === 0 || lines[i - 1].startsWith('!'))))) {
        if (!l.startsWith('!')) headerDone = true;
        return header(l);
      }
      // record lines: " name=value" pairs after the fixed cells
      return row(l);
    }).join('\n');
  }

  const JSON_TOKENS = /("(?:[^"\\]|\\.)*")(\s*:)?|(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)|\b(true|false|null)\b|([{}[\],:])|(\s+|[^"\s{}[\],:]+)/g;
  function json(text) {
    let out = '';
    for (const m of text.matchAll(JSON_TOKENS)) {
      if (m[1]) out += m[2] ? span('h-key', m[1]) + esc(m[2]) : span('h-str', m[1]);
      else if (m[3]) out += span('h-num', m[3]);
      else if (m[4]) out += span('h-kw', m[4]);
      else if (m[5]) out += span('h-p', m[5]);
      else out += esc(m[6]);
    }
    return out;
  }

  const looksJson = (t) => /^\s*[[{"]/.test(t) && !/^\s*@/.test(t);
  function auto(text) { return looksJson(text) ? json(text) : jdogo(text); }

  window.JDogoHL = { jdogo, json, auto, looksJson };
})();
