/* 404 page: show the path that was asked for, as a JDogo row with a null status. */
(() => {
  const el = document.getElementById('lostPath');
  if (!el) return;
  let p = location.pathname || '/';
  if (p.length > 48) p = `${p.slice(0, 47)}…`;
  el.textContent = /[,"\n]/.test(p) ? JSON.stringify(p) : p;
})();
