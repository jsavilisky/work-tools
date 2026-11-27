const listA = new ListInput($('#srcA'), { label: 'A' });
const listB = new ListInput($('#srcB'), { label: 'B' });
const logCtl = logBox($('#logSlot'));
let RES = null, curTab = 'onlyA';

function group(items, norm) { // key -> {display, locs:[], n}
  const m = new Map(); let blanks = 0;
  for (const it of items) {
    const k = norm(it.raw); if (k === '') { blanks++; continue; }
    let g = m.get(k); if (!g) { g = { key: k, display: cellText(it.raw).trim(), locs: [], n: 0 }; m.set(k, g); }
    g.n++; g.locs.push(it.loc);
  }
  return { map: m, blanks };
}

$('#run').addEventListener('click', safe(async () => {
  const opts = { trim: $('#oTrim').checked, ci: $('#oCase').checked, seps: $('#oSeps').checked, zeros: $('#oZeros').checked };
  const norm = makeNormalizer(opts);
  const A = listA.items(), B = listB.items();
  if (!A.length && !B.length) throw new Error('Both lists are empty. Paste something or load a file first.');
  const ga = group(A, norm), gb = group(B, norm);
  const onlyA = [], onlyB = [], both = [], dupA = [], dupB = [];
  for (const [k, g] of ga.map) { if (gb.map.has(k)) both.push([g, gb.map.get(k)]); else onlyA.push(g); if (g.n > 1) dupA.push(g); }
  for (const [k, g] of gb.map) { if (!ga.map.has(k)) onlyB.push(g); if (g.n > 1) dupB.push(g); }
  RES = { opts, A, B, ga, gb, onlyA, onlyB, both, dupA, dupB };

  const log = new RunLog(APP.name, APP.ver);
  log.head('Inputs');
  log.add('List A: ' + listA.describe() + ' - ' + A.length + ' items (' + ga.map.size + ' unique)');
  log.add('List B: ' + listB.describe() + ' - ' + B.length + ' items (' + gb.map.size + ' unique)');
  log.head('Options');
  log.add('Ignore extra spaces: ' + opts.trim); log.add('Ignore case: ' + opts.ci); log.add('Treat separators as same: ' + opts.seps); log.add('Ignore leading zeros: ' + opts.zeros);
  log.head('Counts');
  log.add('Only in A: ' + onlyA.length); log.add('Only in B: ' + onlyB.length); log.add('In both: ' + both.length);
  log.add('Duplicated inside A: ' + dupA.length); log.add('Duplicated inside B: ' + dupB.length);
  const dump = (title, arr, f) => { log.head(title + ' (' + arr.length + ')'); arr.slice(0, 5000).forEach(x => log.add(f(x))); if (arr.length > 5000) log.add('... ' + (arr.length - 5000) + ' more not listed here (see the Excel download)'); };
  dump('Only in A', onlyA, g => g.display + '   [' + g.locs[0] + ']');
  dump('Only in B', onlyB, g => g.display + '   [' + g.locs[0] + ']');
  dump('Duplicates in A', dupA, g => g.display + '   x' + g.n + '  [' + g.locs.slice(0, 6).join(', ') + (g.n > 6 ? ', ...' : '') + ']');
  dump('Duplicates in B', dupB, g => g.display + '   x' + g.n + '  [' + g.locs.slice(0, 6).join(', ') + (g.n > 6 ? ', ...' : '') + ']');
  logCtl.set(log, 'List_Compare');
  RES.log = log;
  showResults();
}));

function tabData(id) {
  const R = RES;
  switch (id) {
    case 'onlyA': return { head: ['Item (from A)', 'Where in A', 'Times in A'], rows: R.onlyA.map(g => [g.display, g.locs[0], g.n]) };
    case 'onlyB': return { head: ['Item (from B)', 'Where in B', 'Times in B'], rows: R.onlyB.map(g => [g.display, g.locs[0], g.n]) };
    case 'both': return { head: ['Item (as written in A)', 'As written in B', 'Where in A', 'Where in B'], rows: R.both.map(([a, b]) => [a.display, b.display, a.locs[0], b.locs[0]]) };
    case 'dupA': return { head: ['Item', 'Times in A', 'Where'], rows: R.dupA.map(g => [g.display, g.n, g.locs.join(', ')]) };
    case 'dupB': return { head: ['Item', 'Times in B', 'Where'], rows: R.dupB.map(g => [g.display, g.n, g.locs.join(', ')]) };
  }
}
const TABS = [['onlyA', 'Only in A'], ['onlyB', 'Only in B'], ['both', 'In both'], ['dupA', 'Duplicates in A'], ['dupB', 'Duplicates in B']];
function showResults() {
  const R = RES; $('#resCard').hidden = false;
  const st = (n, label, cls) => '<div class="stat ' + (cls || '') + '"><b>' + n.toLocaleString() + '</b><span>' + label + '</span></div>';
  $('#stats').innerHTML = st(R.A.length, 'items in A (' + R.ga.map.size + ' unique)') + st(R.B.length, 'items in B (' + R.gb.map.size + ' unique)') +
    st(R.onlyA.length, 'only in A', R.onlyA.length ? 'warn' : 'good') + st(R.onlyB.length, 'only in B', R.onlyB.length ? 'warn' : 'good') + st(R.both.length, 'in both', 'good');
  const bar = $('#rtabs'); bar.innerHTML = '';
  TABS.forEach(([id, label]) => { const n = tabData(id).rows.length; const b = h('button', { class: id === curTab ? 'on' : '', onclick: () => { curTab = id; showResults(); } }, label + ' (' + n + ')'); bar.append(b); });
  const d = tabData(curTab); renderTable($('#resTable'), d.head, d.rows, { max: 2000 });
  $('#resCard').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}
$('#copyBtn').addEventListener('click', safe(async () => { if (!RES) return; const d = tabData(curTab); await copyText(d.rows.map(r => cellText(r[0])).join('\r\n')); $('#copyBtn').textContent = 'Copied!'; setTimeout(() => $('#copyBtn').textContent = 'Copy this list', 1200); }));
$('#dlBtn').addEventListener('click', safe(async () => {
  if (!RES) return; const R = RES;
  const sum = [['List Compare v' + APP.ver, ''], ['Run', stamp()], ['List A', listA.describe()], ['List B', listB.describe()], ['', ''],
    ['Items in A', R.A.length], ['Unique in A', R.ga.map.size], ['Items in B', R.B.length], ['Unique in B', R.gb.map.size], ['', ''],
    ['Only in A', R.onlyA.length], ['Only in B', R.onlyB.length], ['In both', R.both.length], ['Duplicates inside A', R.dupA.length], ['Duplicates inside B', R.dupB.length], ['', ''],
    ['Ignore extra spaces', R.opts.trim], ['Ignore case', R.opts.ci], ['Separators treated the same', R.opts.seps], ['Ignore leading zeros', R.opts.zeros]];
  const mk = (name, id) => { const d = tabData(id); return { name, rows: [d.head, ...d.rows], header: true, freeze: true, filter: true }; };
  const wb = await writeXlsx([{ name: 'Summary', rows: sum, widths: [30, 50] }, mk('Only in A', 'onlyA'), mk('Only in B', 'onlyB'), mk('In both', 'both'), mk('Duplicates in A', 'dupA'), mk('Duplicates in B', 'dupB')]);
  let name = $('#outName').value.trim() || 'List_Compare_Results.xlsx'; if (!/\.xlsx$/i.test(name)) name += '.xlsx';
  saveWithLog(wb, safeFileName(name), logCtl);
}));
