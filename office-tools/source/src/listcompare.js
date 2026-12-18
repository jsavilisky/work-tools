/* ================= Tab 1: compare two lists ================= */
function initLists() {
const listA = new ListInput($('#srcA'), { label: 'A' });
const listB = new ListInput($('#srcB'), { label: 'B' });
const logCtl = logBox($('#logSlot'));
const NB = TT.name.attach($('#outName'), { key: 'results', def: 'List_Compare_Results', ext: '.xlsx' });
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
  const st = (n, label, cls) => '<div class="stat ' + (cls || '') + '"><b>' + n.toLocaleString() + '</b><span class="lab">' + label + '</span></div>';
  $('#stats').innerHTML = st(R.A.length, 'items in A (' + R.ga.map.size + ' unique)') + st(R.B.length, 'items in B (' + R.gb.map.size + ' unique)') +
    st(R.onlyA.length, 'only in A', R.onlyA.length ? 'warn' : 'good') + st(R.onlyB.length, 'only in B', R.onlyB.length ? 'warn' : 'good') + st(R.both.length, 'in both', 'good');
  const bar = $('#rtabs'); bar.innerHTML = '';
  TABS.forEach(([id, label]) => { const n = tabData(id).rows.length; const b = h('button', { class: id === curTab ? 'on' : '', onclick: () => { curTab = id; showResults(); } }, label + ' (' + n + ')'); bar.append(b); });
  const d = tabData(curTab); renderTable($('#resTable'), d.head, d.rows, { max: 2000, name: (TABS.find(t => t[0] === curTab) || [0, 'Results'])[1] });
  $('#resCard').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}
$('#copyBtn').addEventListener('click', safe(async () => { if (!RES) return; const d = tabData(curTab); await copyText(d.rows.map(r => cellText(r[0])).join('\r\n')); $('#copyBtn').textContent = 'Copied!'; setTimeout(() => $('#copyBtn').textContent = 'Copy this list', 1200); }));
$('#dlBtn').addEventListener('click', safe(async () => {
  if (!RES) return; const R = RES;
  const sum = [['List Compare v' + APP.ver, ''], ['Run', stamp()], ['List A', listA.describe()], ['List B', listB.describe()], ['', ''],
    ['Items in A', R.A.length], ['Unique in A', R.ga.map.size], ['Items in B', R.B.length], ['Unique in B', R.gb.map.size], ['', ''],
    ['Only in A', R.onlyA.length], ['Only in B', R.onlyB.length], ['In both', R.both.length], ['Duplicates inside A', R.dupA.length], ['Duplicates inside B', R.dupB.length], ['', ''],
    ['Ignore extra spaces', R.opts.trim], ['Ignore case', R.opts.ci], ['Separators treated the same', R.opts.seps], ['Ignore leading zeros', R.opts.zeros]];
  const mk = (name, id) => { const d = tabData(id); return { name, rows: reorderRows('t.' + name, [d.head, ...d.rows]), header: true, freeze: true, filter: true }; };
  const wb = await writeXlsx([{ name: 'Summary', rows: sum, widths: [30, 50] }, mk('Only in A', 'onlyA'), mk('Only in B', 'onlyB'), mk('In both', 'both'), mk('Duplicates in A', 'dupA'), mk('Duplicates in B', 'dupB')]);
  saveWithLog(wb, NB.get(), logCtl);
}));
}

/* ================= Tab 2: check a folder against a list ================= */
function initAudit() {
const ts = new TableSource($('#srcList'), { cols: [{ key: 'id', label: 'Column with the IDs', def: 0 }, { key: 'note', label: 'Description / job column (optional)', optional: true }] });
const logCtl = logBox($('#aLogSlot')); const prog = new Progress($('#prog'));
const NB = TT.name.attach($('#aOutName'), { key: 'audit', def: 'Audit_Results', ext: '.xlsx' });
let FILES = [], ROOT = '', RES = null, curTab = 'all';
const fdrop = makeDrop({
  text: 'Click here and choose the folder to check', folder: true,
  onFiles: fs => {
    FILES = fs.map(f => ({ path: f.webkitRelativePath || f.name, name: f.name, size: f.size }));
    ROOT = (FILES[0] && FILES[0].path.split('/')[0]) || '';
    const dirs = new Set(FILES.map(f => f.path.split('/').slice(0, -1).join('/')));
    $('#folderInfo').textContent = 'Folder "' + ROOT + '": ' + FILES.length.toLocaleString() + ' files in ' + dirs.size.toLocaleString() + ' folders (names only are read - no file is opened).';
  }
});
$('#folderSlot').append(fdrop.el);

const tokRe = /[^\p{L}\p{N}]+/u; const tok = s => s.split(tokRe).filter(Boolean);
function typeSummary(hitFiles) {
  const m = new Map(); for (const f of hitFiles) m.set(f.ext || '(no ext)', (m.get(f.ext || '(no ext)') || 0) + 1);
  return m;
}

$('#aRun').addEventListener('click', safe(async () => {
  if (!ts.loaded) throw new Error('Load your list of IDs first (step 1).');
  if (!FILES.length) throw new Error('Choose the folder to check first (step 2).');
  const idCol = ts.idx('id'), noteCol = ts.idx('note');
  const ci = $('#aCase').checked, lookIn = $('#lookIn').value, mt = $('#matchType').value, sub = $('#oSub').checked, skipSys = $('#oSys').checked, flagMulti = $('#oMulti').checked;
  const req = $('#reqTypes').value.split(/[,;\s]+/).map(s => s.replace(/^\./, '').toLowerCase()).filter(Boolean);
  const opts = { ci, lookIn, mt, sub, skipSys, flagMulti, req };

  const rows = ts.sheet.rows; const ids = [];
  for (let i = ts.dataStart; i < rows.length; i++) {
    const raw = rows[i][idCol]; if (isBlank(raw)) continue;
    const text = cellText(raw).replace(/[\u00A0\u2007\u202F]/g, ' ').replace(/\s+/g, ' ').trim();
    ids.push({ row: i + 1, text, note: noteCol >= 0 ? cellText(rows[i][noteCol]) : '', key: ci ? text.toLowerCase() : text });
  }
  if (!ids.length) throw new Error('No IDs were found in that column. Check the column choice and the "first row is a header" box.');

  const files = []; let skipped = 0;
  for (const f of FILES) {
    const rel = f.path.split('/').slice(1); if (!rel.length) continue;
    if (!sub && rel.length > 1) { skipped++; continue; }
    const nm = f.name;
    if (skipSys && (/^(thumbs\.db|desktop\.ini|\.ds_store)$/i.test(nm) || nm.startsWith('~$') || nm.startsWith('.'))) { skipped++; continue; }
    const ext = extOf(nm); const base = ext ? nm.slice(0, nm.length - ext.length - 1) : nm;
    const folders = rel.slice(0, -1); const fold = s => ci ? s.toLowerCase() : s;
    const segs = (lookIn === 'path' ? [...folders, base] : [base]).map(fold);
    const hay = fold((lookIn === 'path' ? [...folders, nm] : [nm]).join('/'));
    files.push({ path: rel.join('/'), name: nm, ext, size: f.size, segs, full: fold(nm), hay });
  }
  if (!files.length) throw new Error('No files left to check in that folder (after skipping system files / sub-folders).');

  prog.set(0, 'Preparing ...'); await tick();
  const hitsOf = new Array(ids.length); const cache = new Map();
  let lookup;
  if (mt === 'whole') {
    const idTok = ids.map(i => tok(i.key)); const maxN = Math.min(30, Math.max(1, idTok.reduce((m, t) => Math.max(m, t.length), 1)));
    const index = new Map();
    files.forEach((f, fi) => { for (const seg of f.segs) { const t = tok(seg); for (let a = 0; a < t.length; a++) for (let n = 1; n <= maxN && a + n <= t.length; n++) { const k = t.slice(a, a + n).join(' '); let arr = index.get(k); if (!arr) { arr = []; index.set(k, arr); } if (arr[arr.length - 1] !== fi) arr.push(fi); } } });
    lookup = (id, idx) => { const t = idTok[idx]; return t.length ? (index.get(t.join(' ')) || []) : []; };
  } else if (mt === 'equals') {
    const map = new Map();
    files.forEach((f, fi) => { for (const k of new Set([...f.segs, f.full])) { let arr = map.get(k); if (!arr) { arr = []; map.set(k, arr); } arr.push(fi); } });
    lookup = id => map.get(id.key) || [];
  } else if (mt === 'contains') {
    lookup = id => { const out = []; for (let fi = 0; fi < files.length; fi++) if (files[fi].hay.includes(id.key)) out.push(fi); return out; };
  } else {
    lookup = id => { const out = []; for (let fi = 0; fi < files.length; fi++) { const f = files[fi]; if (f.full.startsWith(id.key) || f.segs.some(s => s.startsWith(id.key))) out.push(fi); } return out; };
  }
  const matched = new Uint8Array(files.length);
  for (let i = 0; i < ids.length; i++) {
    const id = ids[i];
    if (id.key === '') { hitsOf[i] = []; continue; }
    let hits = cache.get(id.key);
    if (!hits) { hits = id.key === '' ? [] : lookup(id, i); cache.set(id.key, hits); }
    hitsOf[i] = hits; for (const fi of hits) matched[fi] = 1;
    if (i % 100 === 0) { prog.set(i / ids.length, 'Checking ID ' + (i + 1).toLocaleString() + ' of ' + ids.length.toLocaleString() + ' ...'); await tick(); }
  }
  const listCount = new Map(); for (const id of ids) listCount.set(id.key, (listCount.get(id.key) || 0) + 1);

  const out = ids.map((id, i) => {
    const hf = hitsOf[i].map(fi => files[fi]); const tm = typeSummary(hf);
    const missingTypes = req.filter(r => !tm.has(r));
    let status = 'OK';
    if (!hf.length) status = 'MISSING'; else if (missingTypes.length) status = 'MISSING TYPE';
    else if (flagMulti && [...tm.values()].some(c => c > 1)) status = 'MULTIPLE';
    return { id, status, nFiles: hf.length, types: [...tm].map(([e, c]) => e + (c > 1 ? ' x' + c : '')).join(', '), missingTypes: missingTypes.join(', '), first: hf[0] ? hf[0].path : '', hf, times: listCount.get(id.key) };
  });
  const unmatched = files.filter((f, fi) => !matched[fi]);
  const cnt = s => out.filter(o => o.status === s).length;
  RES = { out, unmatched, files, opts, ids, skipped, counts: { OK: cnt('OK'), MISSING: cnt('MISSING'), TYPE: cnt('MISSING TYPE'), MULTIPLE: cnt('MULTIPLE') } };
  prog.done();

  const log = new RunLog(APP.name + ' - Expected vs Actual', APP.ver);
  log.head('Inputs');
  log.add('ID list: ' + ts.tbl.name + ' / sheet "' + ts.sheet.name + '" / ID column ' + colLetter(idCol) + (noteCol >= 0 ? ' / description column ' + colLetter(noteCol) : '') + ' - ' + ids.length + ' IDs');
  log.add('Folder: ' + ROOT + ' - ' + FILES.length + ' files read, ' + files.length + ' checked, ' + skipped + ' skipped');
  log.head('Options');
  log.add('Look in: ' + (lookIn === 'path' ? 'whole path (folders + file name)' : 'file name only'));
  log.add('Match type: ' + ({ whole: 'ID as its own piece of the name', contains: 'ID anywhere in the name', equals: 'name equals ID', starts: 'name starts with ID' })[mt]);
  log.add('Ignore case: ' + ci + ' | Include sub-folders: ' + sub + ' | Skip system files: ' + skipSys);
  log.add('Required file types: ' + (req.length ? req.join(', ') : '(none)') + ' | Flag multiple files of same type: ' + flagMulti);
  log.head('Counts');
  log.add('OK: ' + RES.counts.OK); log.add('MISSING: ' + RES.counts.MISSING); log.add('MISSING TYPE: ' + RES.counts.TYPE); if (flagMulti) log.add('MULTIPLE: ' + RES.counts.MULTIPLE);
  log.add('Files not matched by any ID: ' + unmatched.length);
  log.add('IDs listed more than once in your list: ' + [...listCount.values()].filter(c => c > 1).length);
  const bad = out.filter(o => o.status !== 'OK');
  log.head('IDs that are not OK (' + bad.length + ')');
  bad.slice(0, 5000).forEach(o => log.add(o.status.padEnd(13) + o.id.text + '   [row ' + o.id.row + ']' + (o.missingTypes ? '   missing: ' + o.missingTypes : '') + (o.status === 'MULTIPLE' ? '   has: ' + o.types : '')));
  if (bad.length > 5000) log.add('... ' + (bad.length - 5000) + ' more (see the Excel report)');
  log.head('Files not matched by any ID (' + unmatched.length + ')');
  unmatched.slice(0, 3000).forEach(f => log.add(f.path));
  if (unmatched.length > 3000) log.add('... ' + (unmatched.length - 3000) + ' more (see the Excel report)');
  logCtl.set(log, 'Audit'); RES.log = log;
  curTab = 'all'; showResults();
}));

function tabData(id) {
  const R = RES; const head = ['ID', 'Description', 'Status', 'Files found', 'File types found', 'Missing types', 'First matching file', 'Times in your list'];
  const idRows = list => list.map(o => [o.id.text, o.id.note, o.status, o.nFiles, o.types, o.missingTypes, o.first, o.times]);
  switch (id) {
    case 'all': return { head, rows: idRows(R.out) };
    case 'MISSING': return { head, rows: idRows(R.out.filter(o => o.status === 'MISSING')) };
    case 'TYPE': return { head, rows: idRows(R.out.filter(o => o.status === 'MISSING TYPE')) };
    case 'MULTIPLE': return { head, rows: idRows(R.out.filter(o => o.status === 'MULTIPLE')) };
    case 'OK': return { head, rows: idRows(R.out.filter(o => o.status === 'OK')) };
    case 'unmatched': return { head: ['File (path inside the folder)', 'Size', 'Type'], rows: R.unmatched.map(f => [f.path, fmtBytes(f.size), f.ext]) };
  }
}
function showResults() {
  const R = RES; $('#aResCard').hidden = false;
  const st = (n, label, cls) => '<div class="stat ' + (cls || '') + '"><b>' + n.toLocaleString() + '</b><span class="lab">' + label + '</span></div>';
  $('#aStats').innerHTML = st(R.out.length, 'IDs checked') + st(R.counts.OK, 'OK', 'good') + st(R.counts.MISSING, 'missing', R.counts.MISSING ? 'bad' : 'good') +
    (R.opts.req.length ? st(R.counts.TYPE, 'missing a required type', R.counts.TYPE ? 'warn' : 'good') : '') + (R.opts.flagMulti ? st(R.counts.MULTIPLE, 'multiple files', R.counts.MULTIPLE ? 'warn' : 'good') : '') +
    st(R.unmatched.length, 'files matched no ID', R.unmatched.length ? 'warn' : 'good');
  const tabs = [['all', 'All IDs', R.out.length], ['MISSING', 'Missing', R.counts.MISSING]];
  if (R.opts.req.length) tabs.push(['TYPE', 'Missing a type', R.counts.TYPE]);
  if (R.opts.flagMulti) tabs.push(['MULTIPLE', 'Multiple', R.counts.MULTIPLE]);
  tabs.push(['OK', 'OK', R.counts.OK], ['unmatched', 'Unmatched files', R.unmatched.length]);
  if (!tabs.some(t => t[0] === curTab)) curTab = 'all';
  const bar = $('#aRtabs'); bar.innerHTML = '';
  tabs.forEach(([id, label, n]) => bar.append(h('button', { class: id === curTab ? 'on' : '', onclick: () => { curTab = id; showResults(); } }, label + ' (' + n.toLocaleString() + ')')));
  const d = tabData(curTab);
  renderTable($('#aResTable'), d.head, d.rows, { max: 1500, name: (tabs.find(t => t[0] === curTab) || [0, 'Results'])[1], classes: curTab === 'unmatched' ? {} : { 2: c => c === 'OK' ? 'ok' : (c === 'MISSING' ? 'bad' : 'warn') } });
  $('#aResCard').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}
$('#aCopyBtn').addEventListener('click', safe(async () => { if (!RES) return; const d = tabData(curTab); await copyText(d.rows.map(r => cellText(r[0])).join('\r\n')); $('#aCopyBtn').textContent = 'Copied!'; setTimeout(() => $('#aCopyBtn').textContent = 'Copy the IDs on this tab', 1200); }));
$('#aDlBtn').addEventListener('click', safe(async () => {
  if (!RES) return; const R = RES;
  const styleRow = r => { const s = r[2]; const sty = s === 'OK' ? 'ok' : (s === 'MISSING' ? 'bad' : 'warn'); const c = r.slice(); c[2] = { v: s, s: sty }; return c; };
  const all = tabData('all'); const probs = all.rows.filter(r => r[2] !== 'OK');
  const matches = [['ID', 'Matching file (path inside the folder)', 'Size (bytes)']]; for (const o of R.out) for (const f of o.hf) matches.push([o.id.text, f.path, f.size]);
  const sum = [[APP.name + ' v' + APP.ver + ' - Expected vs Actual', ''], ['Run', stamp()], ['ID list', ts.tbl.name + ' / ' + ts.sheet.name], ['Folder', ROOT], ['', ''],
    ['IDs checked', R.out.length], ['OK', R.counts.OK], ['MISSING', R.counts.MISSING], ['MISSING TYPE', R.counts.TYPE], ['MULTIPLE', R.counts.MULTIPLE], ['Files that matched no ID', R.unmatched.length], ['', ''],
    ['Look in', R.opts.lookIn === 'path' ? 'whole path' : 'file name'], ['Match type', R.opts.mt], ['Required types', R.opts.req.join(', ')], ['Ignore case', R.opts.ci], ['Include sub-folders', R.opts.sub]];
  const un = tabData('unmatched');
  const sheets = [{ name: 'Summary', rows: sum, widths: [30, 50] },
    { name: 'Audit - all IDs', rows: reorderRows('t.All IDs', [all.head, ...all.rows.map(styleRow)]), header: true, freeze: true, filter: true },
    { name: 'Problems', rows: reorderRows('t.All IDs', [all.head, ...probs.map(styleRow)]), header: true, freeze: true, filter: true },
    { name: 'Matches', rows: matches, header: true, freeze: true, filter: true },
    { name: 'Unmatched files', rows: reorderRows('t.Unmatched files', [un.head, ...un.rows]), header: true, freeze: true, filter: true }];
  saveWithLog(await writeXlsx(sheets), NB.get(), logCtl);
}));
}

/* ---- the two tabs, each with its own Refresh ---- */
ttTab($('#tabLists'), 'Compare two lists', initLists);
ttTab($('#tabAudit'), 'Check a folder against a list', initAudit);
makeTabs($('#mtabs'), [{ id: 'Lists', label: 'Compare two lists' }, { id: 'Audit', label: 'Check a folder against a list (Expected vs Actual)' }], id => {
  clearError();
  for (const k of ['Lists', 'Audit']) { $('#tab' + k).hidden = k !== id; $('#how' + k).hidden = k !== id; }
});
