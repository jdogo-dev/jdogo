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
  if (HL) {
    document.querySelectorAll('.prose .code pre').forEach((pre) => {
      const t = pre.textContent;
      if (/^(@|!JDOGO)/.test(t)) pre.innerHTML = HL.jdogo(t);
      else if (/^\s*[[{]\s*["{[\n]/.test(t) && !/=>|function|import /.test(t)) {
        try { JSON.parse(t); pre.innerHTML = HL.json(t); } catch { /* not plain JSON */ }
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
