const { PDFDocument, PDFName, PDFHexString } = PDFLib;
makeTabs($('#main'), [{ id: 'merge', label: 'Merge PDFs' }, { id: 'split', label: 'Split a PDF' }], id => { $('#paneMerge').hidden = id !== 'merge'; $('#paneSplit').hidden = id !== 'split'; });
const logCtl = logBox($('#logSlot'));
const NBM = TT.name.attach($('#mOut'), { key: 'merge', def: 'Merged', ext: '.pdf' });
TT.name.attach($('#sName'), { key: 'split', def: '{name}_{pages}', plain: true });
const mProg = new Progress($('#mProg')), sProg = new Progress($('#sProg'));

function addOutline(doc, marks) { // marks: [{title, page}] (page = zero-based index)
  if (!marks.length) return;
  const ctx = doc.context; const pages = doc.getPages(); const rootRef = ctx.nextRef(); const refs = marks.map(() => ctx.nextRef());
  marks.forEach((m, i) => {
    const d = ctx.obj({ Title: PDFHexString.fromText(m.title), Parent: rootRef, Dest: [pages[m.page].ref, PDFName.of('Fit')] });
    if (i > 0) d.set(PDFName.of('Prev'), refs[i - 1]);
    if (i < marks.length - 1) d.set(PDFName.of('Next'), refs[i + 1]);
    ctx.assign(refs[i], d);
  });
  ctx.assign(rootRef, ctx.obj({ Type: 'Outlines', First: refs[0], Last: refs[refs.length - 1], Count: marks.length }));
  doc.catalog.set(PDFName.of('Outlines'), rootRef);
  doc.catalog.set(PDFName.of('PageMode'), PDFName.of('UseOutlines'));
}
async function loadPdf(file) {
  const bytes = new Uint8Array(await file.arrayBuffer());
  try { const d = await PDFDocument.load(bytes, { updateMetadata: false }); if (d.getPageCount() < 1) throw new Error('no pages'); return d; }
  catch (e) { const m = String(e && e.message || e); throw new Error(/encrypt/i.test(m) ? 'password protected / encrypted' : 'damaged, or not a real PDF'); }
}

/* ============================ MERGE ============================ */
let MF = [], MRES = null;
function mAdd(files) {
  let skipped = 0, dup = 0;
  for (const f of files) {
    if (extOf(f.name) !== 'pdf') { skipped++; continue; }
    if (MF.some(x => x.file.name === f.name && x.file.size === f.size && x.label === (f.webkitRelativePath || f.name))) { dup++; continue; }
    MF.push({ file: f, label: f.webkitRelativePath || f.name, pages: undefined, err: null });
  }
  if (skipped || dup) showError(new Error((skipped ? skipped + ' file(s) skipped because they are not PDFs. ' : '') + (dup ? dup + ' already in the list.' : ''))); else clearError();
  MF.sort((a, b) => 0); mRender(); countPages();
}
let counting = false;
async function countPages() {
  if (counting) return; counting = true;
  try {
    if (MF.length > 100) return;
    for (const x of MF) { if (x.pages !== undefined || x.err) continue; try { const d = await loadPdf(x.file); x.pages = d.getPageCount(); } catch (e) { x.err = e.message; } mRender(); await tick(); }
  } finally { counting = false; }
}
function mRender() {
  const box = $('#mList'); box.innerHTML = '';
  MF.forEach((x, i) => {
    box.append(h('div', { class: 'listrow' }, h('span', { class: 'num' }, i + 1), h('span', { class: 'nm', title: x.label }, x.label),
      h('span', { class: x.err ? 'pill bad' : 'muted', title: x.err || '' }, x.err ? 'problem' : (x.pages !== undefined ? plural(x.pages, 'page') : '')), h('span', { class: 'muted' }, fmtBytes(x.file.size)),
      h('button', { class: 'small', onclick: () => { if (i > 0) { [MF[i - 1], MF[i]] = [MF[i], MF[i - 1]]; mRender(); } } }, '↑'),
      h('button', { class: 'small', onclick: () => { if (i < MF.length - 1) { [MF[i + 1], MF[i]] = [MF[i], MF[i + 1]]; mRender(); } } }, '↓'),
      h('button', { class: 'small', onclick: () => { MF.splice(i, 1); mRender(); } }, 'Remove')));
  });
  const tp = MF.reduce((s, x) => s + (x.pages || 0), 0);
  $('#mCount').textContent = MF.length ? MF.length + ' PDF(s) - ' + fmtBytes(MF.reduce((s, x) => s + x.file.size, 0)) + (tp ? ' - ' + tp.toLocaleString() + ' pages' : '') : 'No files yet.';
}
$('#mDropFiles').append(makeDrop({ text: 'Drop PDFs here', accept: '.pdf,application/pdf', multiple: true, onFiles: mAdd }).el);
$('#mDropFolder').append(makeDrop({ text: 'Click to add every PDF in a folder', folder: true, onFiles: mAdd }).el);
$('#mSortAZ').addEventListener('click', () => { MF.sort((a, b) => naturalCompare(a.label, b.label)); mRender(); });
$('#mSortZA').addEventListener('click', () => { MF.sort((a, b) => naturalCompare(b.label, a.label)); mRender(); });
$('#mRev').addEventListener('click', () => { MF.reverse(); mRender(); });
$('#mClear').addEventListener('click', () => { MF = []; mRender(); });

$('#mRun').addEventListener('click', safe(async () => {
  if (!MF.length) throw new Error('Add at least one PDF first.');
  const bookmarks = $('#mBook').checked, maxFiles = Math.max(0, parseInt($('#mMaxFiles').value, 10) || 0), maxPages = Math.max(0, parseInt($('#mMaxPages').value, 10) || 0);
  const log = new RunLog(APP.name + ' (Merge)', APP.ver);
  log.head('Options'); log.add('Bookmarks: ' + bookmarks + ' | new output after files: ' + (maxFiles || 'never') + ' | after pages: ' + (maxPages || 'never'));
  log.head('Files in order');
  const parts = []; let cur = null; const failed = []; let totalPages = 0, okFiles = 0;
  const finish = async () => { if (cur && cur.n) { if (bookmarks) addOutline(cur.doc, cur.marks); const bytes = await cur.doc.save(); parts.push({ bytes, files: cur.n, pages: cur.pages, names: cur.names }); } cur = null; };
  for (let i = 0; i < MF.length; i++) {
    const x = MF[i]; mProg.set(i / MF.length, 'Adding ' + x.label + ' (' + (i + 1) + ' of ' + MF.length + ') ...'); await tick();
    let src; try { src = await loadPdf(x.file); } catch (e) { failed.push([x.label, 0, 'SKIPPED - ' + e.message]); log.add('SKIPPED ' + x.label + ' - ' + e.message); continue; }
    const np = src.getPageCount();
    if (cur && ((maxFiles && cur.n >= maxFiles) || (maxPages && cur.pages + np > maxPages && cur.n > 0))) await finish();
    if (!cur) cur = { doc: await PDFDocument.create(), marks: [], n: 0, pages: 0, names: [] };
    const pgs = await cur.doc.copyPages(src, src.getPageIndices());
    cur.marks.push({ title: stripExt(x.file.name), page: cur.doc.getPageCount() }); pgs.forEach(p => cur.doc.addPage(p));
    cur.n++; cur.pages += np; cur.names.push(x.label); totalPages += np; okFiles++;
    log.add('ADDED   ' + x.label + ' - ' + plural(np, 'page') + ' -> output part ' + (parts.length + 1));
  }
  await finish(); mProg.done();
  if (!parts.length) throw new Error('None of the PDFs could be read, so nothing was combined. See the list below.');
  let base = stripExt(NBM.get('')); base = safeFileName(base);
  const files = parts.length === 1 ? [{ name: base + '.pdf', bytes: parts[0].bytes }] : parts.map((p, i) => ({ name: base + '_part' + String(i + 1).padStart(2, '0') + '.pdf', bytes: p.bytes }));
  log.head('Output'); parts.forEach((p, i) => log.add(files[i].name + ' - ' + plural(p.files, 'file') + ', ' + plural(p.pages, 'page') + ', ' + fmtBytes(p.bytes.length)));
  log.head('Totals'); log.add('PDFs added: ' + okFiles); log.add('PDFs skipped: ' + failed.length); log.add('Pages: ' + totalPages);
  logCtl.set(log, 'PDF_Merge');
  MRES = { files, log };
  $('#mStats').innerHTML = [[okFiles, 'PDFs combined', 'good'], [failed.length, 'skipped', failed.length ? 'bad' : 'good'], [totalPages, 'pages'], [files.length, files.length === 1 ? 'output file' : 'output files (zip)']].map(([n, l, c]) => '<div class="stat ' + (c || '') + '"><b>' + n.toLocaleString() + '</b><span class="lab">' + l + '</span></div>').join('');
  $('#mWarn').innerHTML = failed.length ? '<div class="warnbox">' + failed.length + ' PDF(s) could not be used and were left out.</div>' : '';
  renderTable($('#mTable'), ['Output file', 'PDFs', 'Pages', 'Size'], files.map((f, i) => [f.name, parts[i].files, parts[i].pages, fmtBytes(f.bytes.length)]).concat(failed.map(f => [f[0], '', '', f[2]])), { max: 2000, name: 'Merge outputs' });
  $('#mRes').hidden = false; $('#mRes').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}));
$('#mDl').addEventListener('click', safe(async () => {
  if (!MRES) return; const f = MRES.files;
  if (f.length === 1) return saveWithLog(new Blob([f[0].bytes], { type: 'application/pdf' }), f[0].name, logCtl);
  const zip = new JSZip(); f.forEach(x => zip.file(x.name, x.bytes)); if (logCtl.chk.checked) zip.file('_merge_log.txt', MRES.log.blob());
  saveWithLog(await zip.generateAsync({ type: 'blob', compression: 'STORE' }), stripExt(f[0].name).replace(/_part\d+$/, '') + '_parts.zip', logCtl);
}));

/* ============================ SPLIT ============================ */
let SF = null, SDOC = null, SRES = null;
$('#sDrop').append(makeDrop({ text: 'Drop a PDF here', accept: '.pdf,application/pdf', onFiles: safe(async fs => {
  SF = fs[0]; $('#sInfo').textContent = 'Reading ...'; SDOC = await loadPdf(SF);
  $('#sInfo').textContent = SF.name + ' - ' + plural(SDOC.getPageCount(), 'page') + ', ' + fmtBytes(SF.size); SRES = null; $('#sRes').hidden = true;
}) }).el);
$$('[data-tok]').forEach(b => b.addEventListener('click', () => { const i = $('#sName'); i.value += b.dataset.tok; i.dispatchEvent(new Event('input')); i.focus(); }));
$('#sN').addEventListener('focus', () => { $('#sEvery').checked = true; });
$('#sRangeTxt').addEventListener('focus', () => { $('#sRanges').checked = true; });
$('#sRemoveTxt').addEventListener('focus', () => { $('#sRemove').checked = true; });

function parseRanges(str, n) {
  const out = [];
  for (const tok of str.split(/[,;]+/).map(s => s.trim()).filter(Boolean)) {
    let m, a, b;
    if ((m = /^(\d+)$/.exec(tok))) { a = b = +m[1]; }
    else if ((m = /^(\d+)\s*-\s*(\d*)$/.exec(tok))) { a = +m[1]; b = m[2] === '' ? n : +m[2]; }
    else if ((m = /^-\s*(\d+)$/.exec(tok))) { a = 1; b = +m[1]; }
    else throw new Error('Can\'t understand "' + tok + '". Use numbers like 1-3, 5, 8-');
    if (a < 1 || b < a || b > n) throw new Error('"' + tok + '" is outside this PDF (it has pages 1 to ' + n + ').');
    out.push([a, b]);
  }
  if (!out.length) throw new Error('Type the page ranges first, for example 1-3, 4-6, 9');
  return out;
}
$('#sRun').addEventListener('click', safe(async () => {
  if (!SDOC) throw new Error('Choose a PDF first.');
  const n = SDOC.getPageCount(); let ranges, oneFile = false, mode;
  if ($('#sPer').checked) { mode = 'every page'; ranges = Array.from({ length: n }, (_, i) => [i + 1, i + 1]); }
  else if ($('#sEvery').checked) { mode = 'every N pages'; const k = Math.max(1, parseInt($('#sN').value, 10) || 1); ranges = []; for (let a = 1; a <= n; a += k) ranges.push([a, Math.min(n, a + k - 1)]); }
  else if ($('#sRanges').checked) { mode = 'page ranges'; ranges = parseRanges($('#sRangeTxt').value, n); oneFile = $('#sOne').checked; }
  else { mode = 'remove pages'; const rm = parseRanges($('#sRemoveTxt').value, n); const del = new Set(); rm.forEach(([a, b]) => { for (let p = a; p <= b; p++) del.add(p); }); if (del.size >= n) throw new Error('That would remove every page.'); ranges = []; let s = null; for (let p = 1; p <= n + 1; p++) { if (p <= n && !del.has(p)) { if (s === null) s = p; } else if (s !== null) { ranges.push([s, p - 1]); s = null; } } oneFile = true; }
  const name0 = stripExt(SF.name); const tmpl = $('#sName').value.trim() || '{name}_{pages}';
  const log = new RunLog(APP.name + ' (Split)', APP.ver);
  log.head('Input'); log.add('File: ' + SF.name + ' - ' + plural(n, 'page')); log.head('Options'); log.add('Mode: ' + mode + (oneFile ? ' (all selected pages into one PDF)' : '')); log.add('Ranges: ' + ranges.map(r => r[0] === r[1] ? r[0] : r[0] + '-' + r[1]).join(', '));
  const outs = []; const usedN = new Set(); const groups = oneFile ? [ranges] : ranges.map(r => [r]);
  const wd = Math.max(2, String(groups.length).length);
  for (let gi = 0; gi < groups.length; gi++) {
    const g = groups[gi]; sProg.set(gi / groups.length, 'Writing file ' + (gi + 1) + ' of ' + groups.length + ' ...'); if (gi % 5 === 0) await tick();
    const idx = []; g.forEach(([a, b]) => { for (let p = a; p <= b; p++) idx.push(p - 1); });
    const doc = await PDFDocument.create(); (await doc.copyPages(SDOC, idx)).forEach(p => doc.addPage(p));
    const pagesTxt = oneFile ? (mode === 'remove pages' ? 'without_removed' : 'selected') : (g[0][0] === g[0][1] ? 'p' + g[0][0] : 'p' + g[0][0] + '-' + g[0][1]);
    const fname = uniqueName(safeFileName(tmpl.replace(/\{name\}/g, name0).replace(/\{part\}/g, String(gi + 1).padStart(wd, '0')).replace(/\{pages\}/g, pagesTxt)) + '.pdf', usedN);
    const bytes = await doc.save(); outs.push({ name: fname, bytes, pages: idx.length }); log.add('WROTE   ' + fname + ' - ' + plural(idx.length, 'page') + ' (from page' + (oneFile ? 's ' + g.map(r => r[0] === r[1] ? r[0] : r[0] + '-' + r[1]).join(', ') : ' ' + (g[0][0] === g[0][1] ? g[0][0] : g[0][0] + '-' + g[0][1])) + ')');
  }
  sProg.done(); logCtl.set(log, 'PDF_Split'); SRES = { outs, log, name0 };
  $('#sStats').innerHTML = [[outs.length, outs.length === 1 ? 'PDF made' : 'PDFs made', 'good'], [n, 'pages in the original'], [outs.reduce((s, o) => s + o.pages, 0), 'pages written']].map(([c, l, k]) => '<div class="stat ' + (k || '') + '"><b>' + c.toLocaleString() + '</b><span class="lab">' + l + '</span></div>').join('');
  renderTable($('#sTable'), ['File', 'Pages', 'Size'], outs.map(o => [o.name, o.pages, fmtBytes(o.bytes.length)]), { max: 2000, name: 'Split outputs' });
  $('#sRes').hidden = false; $('#sRes').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}));
$('#sDl').addEventListener('click', safe(async () => {
  if (!SRES) return; const o = SRES.outs;
  if (o.length === 1) return saveWithLog(new Blob([o[0].bytes], { type: 'application/pdf' }), o[0].name, logCtl);
  const zip = new JSZip(); o.forEach(x => zip.file(x.name, x.bytes)); zip.file('_split_log.txt', SRES.log.blob());
  saveWithLog(await zip.generateAsync({ type: 'blob', compression: 'STORE' }), safeFileName(SRES.name0 + '_split') + '.zip', logCtl);
}));
