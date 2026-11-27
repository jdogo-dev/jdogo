/* Docs: close the sidebar on small screens, highlight the section in view. */
(() => {
  'use strict';
  const side = document.querySelector('.side-toggle');
  if (side && matchMedia('(max-width: 820px)').matches) side.open = false;

  const links = [...document.querySelectorAll('.docs-toc a')];
  if (!links.length || !('IntersectionObserver' in window)) return;
  const byId = new Map(links.map((a) => [a.getAttribute('href').slice(1), a]));
  const visible = new Set();
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => (e.isIntersecting ? visible.add(e.target.id) : visible.delete(e.target.id)));
    const heads = [...document.querySelectorAll('.prose h2[id]')];
    const first = heads.find((h) => visible.has(h.id));
    if (!first) return;
    links.forEach((a) => a.classList.toggle('on', a === byId.get(first.id)));
  }, { rootMargin: '-80px 0px -60% 0px' });
  document.querySelectorAll('.prose h2[id]').forEach((h) => io.observe(h));
})();

/* Docs: highlight JDogo and JSON samples, and search (Ctrl+K or /). */
(() => {
  'use strict';
  const HL = window.JDogoHL;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // Highlight blocks whose text is a JDogo document or JSON (code in other languages is left alone)
  // Data samples also get a link that opens them in the playground (the share-link format: base64url text)
  const b64u = (txt) => btoa(String.fromCharCode(...new TextEncoder().encode(txt))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  const addTry = (pre, text) => {
    if (text.length > 4000) return;
    const a = document.createElement('a');
    a.className = 'code-try';
    a.href = `/playground#compare&d=${b64u(text)}`;
    a.textContent = 'Open in playground';
    pre.parentElement.appendChild(a);
  };
  if (HL) {
    document.querySelectorAll('.prose .code pre').forEach((pre) => {
      const t = pre.textContent;
      if (/^(@|!JDOGO)/.test(t)) {
        pre.innerHTML = HL.jdogo(t);
        if (!/->|→/.test(t)) addTry(pre, t); // annotated examples are not documents
      } else if (/^\s*[[{]\s*["{[\n]/.test(t) && !/=>|function|import /.test(t)) {
        try { JSON.parse(t); pre.innerHTML = HL.json(t); addTry(pre, t); } catch { /* not plain JSON */ }
      }
    });
  }

  // ---------- search ----------
  let index = null;
  const load = () => (index ||= fetch('/docs/search.json').then((r) => r.json()).catch(() => []));
  const dlg = document.createElement('dialog');
  dlg.className = 'search-dlg';
  dlg.setAttribute('aria-label', 'Search the docs');
  dlg.innerHTML = `<form method="dialog" class="search-box">
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="m16 16 4.5 4.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
      <input type="search" placeholder="Search the docs" aria-label="Search the docs" autocomplete="off" spellcheck="false" role="combobox" aria-controls="searchResults" aria-expanded="true">
      <kbd>Esc</kbd>
    </form>
    <ul id="searchResults" role="listbox" aria-label="Results"></ul>
    <p class="search-foot"><kbd>↑</kbd> <kbd>↓</kbd> to move, <kbd>Enter</kbd> to open</p>`;
  document.body.appendChild(dlg);
  const q = dlg.querySelector('input');
  const list = dlg.querySelector('ul');
  let hits = [];
  let sel = 0;

  function score(e, words) {
    const h = `${e.page} ${e.heading}`.toLowerCase();
    const t = e.text.toLowerCase();
    let s = 0;
    for (const w of words) {
      if (h.includes(w)) s += 10;
      else if (t.includes(w)) s += 2;
      else return 0;
    }
    return s;
  }
  function mark(text, words) {
    let out = esc(text);
    words.forEach((w) => { out = out.replace(new RegExp(`(${w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'ig'), '<mark>$1</mark>'); });
    return out;
  }
  function snippet(text, words) {
    const i = Math.max(0, text.toLowerCase().indexOf(words[0] || ''));
    const start = Math.max(0, i - 50);
    return (start ? '…' : '') + text.slice(start, start + 150) + (text.length > start + 150 ? '…' : '');
  }
  async function render() {
    const words = q.value.toLowerCase().split(/\s+/).filter(Boolean);
    const idx = await load();
    if (!words.length) {
      hits = idx.filter((e) => !e.heading).slice(0, 8);
    } else {
      hits = idx.map((e) => [score(e, words), e]).filter(([s]) => s > 0).sort((a, b) => b[0] - a[0]).slice(0, 12).map(([, e]) => e);
    }
    sel = 0;
    list.innerHTML = hits.length ? hits.map((e, i) => `<li role="option" id="sr${i}" aria-selected="${i === 0}"><a href="${esc(e.url)}">
        <b>${mark(e.heading || e.page, words)}</b><span class="sr-page">${e.heading ? esc(e.page) : 'Page'}</span>
        <span class="sr-text">${mark(snippet(e.text, words), words)}</span></a></li>`).join('')
      : `<li class="sr-none">Nothing matches “${esc(q.value)}”. Try a function name, like <code>ask</code> or <code>dumps</code>.</li>`;
    q.setAttribute('aria-activedescendant', hits.length ? 'sr0' : '');
  }
  function move(d) {
    if (!hits.length) return;
    sel = (sel + d + hits.length) % hits.length;
    list.querySelectorAll('li').forEach((li, i) => li.setAttribute('aria-selected', String(i === sel)));
    q.setAttribute('aria-activedescendant', `sr${sel}`);
    list.children[sel].scrollIntoView({ block: 'nearest' });
  }
  function open() {
    if (dlg.open) return;
    dlg.showModal();
    q.select();
    render();
  }
  q.addEventListener('input', render);
  q.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowDown') { e.preventDefault(); move(1); }
    if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
    if (e.key === 'Enter') { e.preventDefault(); const a = list.children[sel]?.querySelector('a'); if (a) location.href = a.href; dlg.close(); }
  });
  dlg.addEventListener('click', (e) => { if (e.target === dlg) dlg.close(); });
  document.querySelectorAll('[data-search]').forEach((b) => b.addEventListener('click', open));
  addEventListener('keydown', (e) => {
    const typing = /INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName || '');
    if ((e.key === 'k' && (e.ctrlKey || e.metaKey)) || (e.key === '/' && !typing)) { e.preventDefault(); open(); }
  });
})();

/* Docs: the format step-through, and "Copy as Markdown" for the page. */
(() => {
  'use strict';
  const HL = window.JDogoHL;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  document.querySelectorAll('[data-stepper]').forEach((box) => {
    const steps = JSON.parse(box.querySelector('.step-data').textContent);
    const pre = box.querySelector('pre');
    const label = box.querySelector('.step-label');
    const dots = box.querySelector('.step-dots');
    const prev = box.querySelector('[data-prev]');
    const next = box.querySelector('[data-next]');
    let i = 0;
    dots.innerHTML = steps.map((s, k) => `<li><button type="button" data-k="${k}" aria-label="Step ${k + 1}: ${esc(s.name)}">${k + 1}</button></li>`).join('');
    const show = (k) => {
      i = Math.max(0, Math.min(steps.length - 1, k));
      const s = steps[i];
      const first = steps[0].tokens;
      pre.innerHTML = s.name === 'JSON' ? (HL ? HL.json(JSON.stringify(JSON.parse(s.text), null, 0).replace(/\},\{/g, '},\n{')) : esc(s.text)) : (HL ? HL.jdogo(s.text) : esc(s.text));
      const saved = Math.round((1 - s.tokens / first) * 100);
      label.innerHTML = `<b>${i + 1}. ${esc(s.name)}</b>: ${s.why} <span class="step-tok">${s.tokens} tokens${i ? `, ${saved}% fewer than JSON` : ''}</span>`;
      prev.disabled = i === 0;
      next.disabled = i === steps.length - 1;
      dots.querySelectorAll('button').forEach((b, k) => b.setAttribute('aria-current', String(k === i)));
    };
    prev.addEventListener('click', () => show(i - 1));
    next.addEventListener('click', () => show(i + 1));
    dots.addEventListener('click', (e) => { const b = e.target.closest('[data-k]'); if (b) show(+b.dataset.k); });
    show(0);
  });

  // ---------- copy the page as Markdown ----------
  const article = document.querySelector('.prose');
  if (!article) return;
  function md(node) {
    if (node.nodeType === 3) {
      // whitespace between block elements is layout, not text
      if (!node.textContent.trim() && /^(ARTICLE|DIV|UL|OL|TABLE|THEAD|TBODY|TR|NAV)$/.test(node.parentNode?.tagName || '')) return '';
      return node.textContent.replace(/\s+/g, ' ');
    }
    if (node.nodeType !== 1) return '';
    const el = node;
    if (el.matches('.anchor, .code-copy, .code-try, .pager, .copy-md, script, .step-bar, .tabs')) return '';
    const kids = () => [...el.childNodes].map(md).join('');
    switch (el.tagName) {
      case 'H1': return `# ${kids().trim()}\n\n`;
      case 'H2': return `## ${kids().trim()}\n\n`;
      case 'H3': return `### ${kids().trim()}\n\n`;
      case 'P': return `${kids().trim()}\n\n`;
      case 'STRONG': case 'B': return `**${kids().trim()}**`;
      case 'CODE': return el.closest('pre') ? el.textContent : `\`${el.textContent}\``;
      case 'A': return `[${kids().trim()}](${new URL(el.getAttribute('href'), location.href).href})`;
      case 'PRE': return `\`\`\`\n${el.textContent.replace(/\n$/, '')}\n\`\`\`\n\n`;
      case 'UL': return [...el.children].map((li) => `- ${md(li).trim()}`).join('\n') + '\n\n';
      case 'OL': return [...el.children].map((li, k) => `${k + 1}. ${md(li).trim()}`).join('\n') + '\n\n';
      case 'TABLE': {
        const rows = [...el.querySelectorAll('tr')].map((tr) => [...tr.children].map((c) => md(c).trim().replace(/\|/g, '\\|')));
        if (!rows.length) return '';
        return `| ${rows[0].join(' | ')} |\n|${rows[0].map(() => '---').join('|')}|\n${rows.slice(1).map((r) => `| ${r.join(' | ')} |`).join('\n')}\n\n`;
      }
      case 'DIV':
        if (el.getAttribute('role') === 'tabpanel') {
          const name = document.getElementById(el.getAttribute('aria-labelledby'))?.textContent || '';
          return `${name}:\n\n${kids()}`;
        }
        return kids();
      default: return kids();
    }
  }
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'copy-md';
  btn.textContent = 'Copy as Markdown';
  btn.addEventListener('click', async () => {
    const text = md(article).replace(/\n{3,}/g, '\n\n').trim() + '\n';
    try { await navigator.clipboard.writeText(text); btn.textContent = 'Copied'; } catch { btn.textContent = 'Copy blocked by the browser'; }
    setTimeout(() => { btn.textContent = 'Copy as Markdown'; }, 1600);
  });
  const h1 = article.querySelector('h1');
  if (h1) h1.insertAdjacentElement('beforebegin', btn);
})();
