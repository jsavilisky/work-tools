/* ===== Column picker for what a program downloads (Workbook Merge and Split, Excel Cleanup) =====
   Shows every column of the result with a tick box (its letter and its header name). A column that is
   unticked is left out of the file that gets downloaded. The choice is remembered by header name, so the
   same column stays out next time; columns that have no header name of their own are not remembered.
   At least one column always stays. */
(() => {
  if (document.getElementById('ttPickCss')) return;
  const st = document.createElement('style'); st.id = 'ttPickCss';
  st.textContent = '.pk-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:4px 14px;max-height:230px;overflow:auto;border:1px solid var(--line);border-radius:6px;padding:8px 10px;margin:8px 0;background:var(--soft)}'
    + '.pk-item{display:flex;align-items:center;gap:6px;min-width:0;cursor:pointer}'
    + '.pk-item .pk-l{color:var(--muted);font-size:12px;min-width:26px}'
    + '.pk-item .pk-n{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}'
    + '.pk-item.off .pk-n{text-decoration:line-through;color:var(--muted)}'
    + '.pk-note{font-size:13px;margin:2px 0 8px}';
  document.head.append(st);
})();

function pickCols(o) { // o: { key, host, preview (default true), onChange(id) }
  const KEY = 'pick.' + TT.prog() + '.' + o.key, mem = new Map();
  const nm = x => String(x == null ? '' : x).trim();
  const isN = (named, i) => Array.isArray(named) ? !!named[i] : !!named;
  function keysOf(H, named) { const seen = {}; return H.map((x, i) => { const b = nm(x).toLowerCase(); if (!b || !isN(named, i)) return null; seen[b] = (seen[b] || 0) + 1; return seen[b] > 1 ? b + '#' + seen[b] : b; }); }
  const stored = () => { const v = TT.store.get(KEY, []); return Array.isArray(v) ? v : []; };
  function goneOf(id, H, named) {
    const g = new Set(), k = keysOf(H, named), st = stored(), m = mem.get(id);
    k.forEach((n, i) => { if (n ? st.includes(n) : (m && m.has(i))) g.add(i); });
    return g.size >= H.length ? new Set() : g; // never leave nothing
  }
  function setOff(id, H, named, i, off) {
    const k = keysOf(H, named)[i];
    if (k) { const st = stored().filter(n => n !== k); if (off) st.push(k); TT.store.set(KEY, st.slice(-300)); }
    else { let m = mem.get(id); if (!m) mem.set(id, m = new Set()); if (off) m.add(i); else m.delete(i); }
  }
  const keep = (id, H, named) => { const g = goneOf(id, H, named); return H.map((_, i) => i).filter(i => !g.has(i)); };
  const cut = (id, H, named, rows) => { const k = keep(id, H, named); return k.length === H.length ? rows : rows.map(r => k.map(j => r[j] === undefined ? null : r[j])); };
  const left = (id, H, named) => { const g = goneOf(id, H, named); return H.map((x, i) => g.has(i) ? (nm(x) || 'Column ' + colLetter(i)) : null).filter(x => x !== null); };

  function show(id, H, named, prev) {
    const host = o.host; host.innerHTML = '';
    const remembers = keysOf(H, named).some(k => k);
    host.append(h('div', { class: 'muted' }, 'Untick a column to leave it out of the file you download. ' + (remembers ? 'The choice is remembered by column name, so the same column stays out next time.' : 'These columns have no header names, so the choice is not remembered.')));
    const list = h('div', { class: 'pk-list' }), note = h('div', { class: 'pk-note', role: 'status' }), pv = h('div', {});
    const items = H.map((x, i) => {
      const cb = h('input', { type: 'checkbox' });
      const lab = h('label', { class: 'chk pk-item' }, cb, h('span', { class: 'pk-l' }, colLetter(i)), ' ', h('span', { class: 'pk-n', title: nm(x) }, nm(x) || '(no name)'));
      cb.addEventListener('change', () => {
        if (!cb.checked && goneOf(id, H, named).size >= H.length - 1) { cb.checked = true; sync('At least one column has to stay in the file.'); return; }
        setOff(id, H, named, i, !cb.checked); sync(); o.onChange && o.onChange(id);
      });
      list.append(lab); return { cb, lab };
    });
    const all = h('button', { class: 'small', type: 'button' }, 'Tick all');
    all.addEventListener('click', () => { H.forEach((_, i) => setOff(id, H, named, i, false)); sync(); o.onChange && o.onChange(id); });
    host.append(list, h('div', { class: 'row tight' }, all, note));
    if (o.preview !== false) host.append(h('div', { class: 'muted' }, 'The first rows of the file you will download:'), pv);
    function sync(msg) {
      const g = goneOf(id, H, named);
      items.forEach((it, i) => { it.cb.checked = !g.has(i); it.lab.classList.toggle('off', g.has(i)); });
      const n = H.length - g.size;
      note.textContent = msg || (g.size ? n + ' of ' + H.length + ' columns will be in the download. ' + g.size + ' left out.' : 'All ' + H.length + ' columns will be in the download.');
      if (o.preview !== false) { const k = keep(id, H, named); renderTable(pv, k.map(j => nm(H[j]) || colLetter(j)), (prev || []).map(r => k.map(j => r[j] === undefined ? null : r[j])), { save: false }); }
    }
    sync();
  }
  return { show, keep, cut, left };
}

/* the yellow note above the result tabs: which columns will be left out (nothing is shown when none are) */
function pickNote(el, items) { // items: [{ where, names }]
  el.innerHTML = '';
  const used = items.filter(x => x.names.length); if (!used.length) return;
  const txt = used.map(x => (x.where ? x.where + ': ' : '') + x.names.slice(0, 6).join(', ') + (x.names.length > 6 ? ' and ' + (x.names.length - 6) + ' more' : '')).join('; ');
  el.append(h('div', { class: 'warnbox' }, 'Left out of the download: ' + txt + '. You can change this under "Preview and columns" below.'));
}
/* a copy of the run log with the columns that were left out written into it */
function pickLog(base, items, what) {
  const L = new RunLog(base.tool, base.ver); L.lines = base.lines.slice();
  L.head('Columns left out of the ' + what);
  const used = items.filter(x => x.names.length);
  if (!used.length) L.add('(none - every column is in the download)');
  else used.forEach(x => L.add((x.where ? x.where + ': ' : '') + x.names.length + ' left out: ' + x.names.join(', ')));
  return L;
}
