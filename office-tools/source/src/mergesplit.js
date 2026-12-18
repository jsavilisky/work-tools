makeTabs($('#main'), [{ id: 'merge', label: 'Merge workbooks' }, { id: 'split', label: 'Split a workbook' }], id => { $('#paneMerge').hidden = id !== 'merge'; $('#paneSplit').hidden = id !== 'split'; });
const logCtl = logBox($('#logSlot'));
const NBM = TT.name.attach($('#mOut'), { key: 'merge', def: 'Merged', ext: '.xlsx' });
$('#mFmt').addEventListener('change', () => NBM.setExt($('#mFmt').value === 'csv' ? '.csv' : '.xlsx'));
const NBS = TT.name.attach($('#sOut'), { key: 'split', def: 'Split', ext: '.zip' });
$('#sOutMode').addEventListener('change', () => NBS.setExt($('#sOutMode').value === 'zip' ? '.zip' : '.xlsx'));
const mProg = new Progress($('#mProg')), sProg = new Progress($('#sProg'));
const OKEXT = ['xlsx', 'xlsm', 'csv', 'tsv'];
/*PICKCOLS*/

/* ============================ MERGE ============================ */
let MFILES = [], MRES = null;
function mAdd(files) {
  let skippedType = 0, dup = 0;
  for (const f of files) {
    if (f.name.startsWith('~$')) continue;
    if (!OKEXT.includes(extOf(f.name))) { skippedType++; continue; }
    if (MFILES.some(x => x.file.name === f.name && x.file.size === f.size && (x.file.webkitRelativePath || '') === (f.webkitRelativePath || ''))) { dup++; continue; }
    MFILES.push({ file: f, label: f.webkitRelativePath || f.name });
  }
  if (skippedType || dup) showError(new Error((skippedType ? skippedType + ' file(s) skipped because they are not .xlsx / .xlsm / .csv / .tsv. ' : '') + (dup ? dup + ' file(s) skipped because they were already in the list.' : '')));
  else clearError();
  mRender();
}
function mRender() {
  const box = $('#mList'); box.innerHTML = '';
  MFILES.forEach((x, i) => {
    box.append(h('div', { class: 'listrow' }, h('span', { class: 'num' }, i + 1), h('span', { class: 'nm', title: x.label }, x.label), h('span', { class: 'muted' }, fmtBytes(x.file.size)),
      h('button', { class: 'small', onclick: () => { if (i > 0) { [MFILES[i - 1], MFILES[i]] = [MFILES[i], MFILES[i - 1]]; mRender(); } } }, '↑'),
      h('button', { class: 'small', onclick: () => { if (i < MFILES.length - 1) { [MFILES[i + 1], MFILES[i]] = [MFILES[i], MFILES[i + 1]]; mRender(); } } }, '↓'),
      h('button', { class: 'small', onclick: () => { MFILES.splice(i, 1); mRender(); } }, 'Remove')));
  });
  $('#mCount').textContent = MFILES.length ? MFILES.length + ' file(s) - ' + fmtBytes(MFILES.reduce((s, x) => s + x.file.size, 0)) : 'No files yet.';
}
$('#mDropFiles').append(makeDrop({ text: 'Drop workbooks here', accept: '.xlsx,.xlsm,.csv,.tsv', multiple: true, onFiles: mAdd }).el);
$('#mDropFolder').append(makeDrop({ text: 'Click to add a whole folder', folder: true, onFiles: mAdd }).el);
$('#mSortAZ').addEventListener('click', () => { MFILES.sort((a, b) => naturalCompare(a.label, b.label)); mRender(); });
$('#mSortZA').addEventListener('click', () => { MFILES.sort((a, b) => naturalCompare(b.label, a.label)); mRender(); });
$('#mClear').addEventListener('click', () => { MFILES = []; mRender(); });

const PKM = pickCols({ key: 'merge', host: $('#mPick'), onChange: () => mPickSync() });
const MT = TT.tabs.make([{ label: 'Preview and columns', node: $('#mColsBox') }, { label: 'Merge report', node: $('#mRepBox') }], { label: 'Result' }); $('#mTabs').replaceWith(MT.el);
const mItems = () => MRES ? [{ where: '', names: PKM.left('merge', MRES.rows[0], MRES.named) }] : [];
function mPickSync() { const it = mItems(), n = it.length ? it[0].names.length : 0; pickNote($('#mPickNote'), it); MT.name(0, 'Preview and columns' + (n ? ' (' + n + ' left out)' : '')); }
$('#mDl2').addEventListener('click', () => $('#mDl').click());
$('#mRun').addEventListener('click', safe(async () => {
  if (!MFILES.length) throw new Error('Add at least one workbook first.');
  const o = { sheetMode: $('#mSheetMode').value, sheetName: $('#mSheetName').value.trim(), hdr: $('#mHdr').checked, byName: $('#mAlign').value === 'name', src: $('#mSrc').checked, skipBlank: $('#mSkipBlank').checked, fmt: $('#mFmt').value };
  if (o.sheetMode === 'named' && !o.sheetName) throw new Error('Type the sheet name to look for.');
  const log = new RunLog(APP.name + ' (Merge)', APP.ver);
  log.head('Options');
  log.add('Sheets taken: ' + ({ first: 'first sheet of each file', all: 'every sheet', named: 'sheet named "' + o.sheetName + '"' })[o.sheetMode]);
  log.add('Header row: ' + o.hdr + ' | Align columns by: ' + (o.byName ? 'header name' : 'position') + ' | Source columns: ' + o.src + ' | Skip blank rows: ' + o.skipBlank);
  log.head('Files (in merge order)');
  const unionKeys = [], unionDisp = []; const keyIdx = new Map(); const dataRows = []; const report = []; let failed = 0;
  for (let fi = 0; fi < MFILES.length; fi++) {
    const x = MFILES[fi]; mProg.set(fi / MFILES.length, 'Reading ' + x.label + ' (' + (fi + 1) + ' of ' + MFILES.length + ') ...'); await tick();
    let tbl;
    try { tbl = await loadTable(x.file); } catch (e) { failed++; report.push([x.label, '-', 0, 'COULD NOT READ: ' + e.message]); log.add('FAILED  ' + x.label + ' - ' + e.message); continue; }
    let picks = [];
    if (o.sheetMode === 'first') picks = [tbl.sheets[0]]; else if (o.sheetMode === 'all') picks = tbl.sheets.slice();
    else { const s = tbl.sheets.find(s => s.name.toLowerCase() === o.sheetName.toLowerCase()); if (s) picks = [s]; else { report.push([x.label, '-', 0, 'No sheet named "' + o.sheetName + '" - skipped']); log.add('SKIPPED ' + x.label + ' - no sheet named "' + o.sheetName + '" (sheets: ' + tbl.sheets.map(s => s.name).join(', ') + ')'); continue; } }
    for (const sh of picks) {
      if (!sh.rows.length) { report.push([x.label, sh.name, 0, 'Empty sheet']); log.add('EMPTY   ' + x.label + ' / ' + sh.name); continue; }
      const notes = []; let start = 0; let colMap = [];
      if (o.hdr) {
        start = 1; const seen = new Map();
        colMap = Array.from({ length: sh.width }, (_, j) => {
          const hd = cellText(sh.rows[0][j]).trim(); let key = (hd || ('(column ' + colLetter(j) + ')')).toLowerCase(); const disp = hd || ('Column ' + colLetter(j));
          if (seen.has(key)) { const n = seen.get(key) + 1; seen.set(key, n); key += '#' + n; } else seen.set(key, 1);
          if (o.byName) { if (!keyIdx.has(key)) { keyIdx.set(key, unionKeys.length); unionKeys.push(key); unionDisp.push(disp); notes.length < 3 && unionKeys.length > 1 && notes.push('new column "' + disp + '"'); } return keyIdx.get(key); }
          else { if (unionKeys[j] === undefined) { unionKeys[j] = key; unionDisp[j] = disp; } else if (unionKeys[j] !== key && notes.length < 5) notes.push('header at ' + colLetter(j) + ' is "' + disp + '" (first file has "' + unionDisp[j] + '")'); return j; }
        });
        if (!o.byName) for (let j = 0; j < sh.width; j++) if (unionKeys[j] === undefined) { unionKeys[j] = '(column ' + colLetter(j) + ')'; unionDisp[j] = 'Column ' + colLetter(j); }
      } else {
        colMap = Array.from({ length: sh.width }, (_, j) => j);
        for (let j = 0; j < sh.width; j++) if (unionDisp[j] === undefined) { unionKeys[j] = '(column ' + colLetter(j) + ')'; unionDisp[j] = 'Column ' + colLetter(j); }
      }
      let added = 0, blanks = 0;
      for (let i = start; i < sh.rows.length; i++) {
        const r = sh.rows[i];
        if (o.skipBlank && r.every(isBlank)) { blanks++; continue; }
        const out = []; for (let j = 0; j < r.length; j++) if (r[j] != null) out[colMap[j]] = r[j];
        dataRows.push({ src: [x.label, sh.name], vals: out }); added++;
      }
      if (o.byName && keyIdx.size && dataRows.length === added && fi === 0) notes.length = 0;
      report.push([x.label, sh.name, added, (blanks ? blanks + ' blank row(s) skipped. ' : '') + notes.join('; ')]);
      log.add('OK      ' + x.label + ' / ' + sh.name + ' - ' + added + ' rows added' + (blanks ? ', ' + blanks + ' blank skipped' : '') + (notes.length ? ' | ' + notes.join('; ') : ''));
    }
  }
  mProg.done();
  if (!dataRows.length && !unionDisp.length) throw new Error('Nothing could be merged - see the report below / try different sheet settings.');
  const w = unionDisp.length; const head = (o.src ? ['Source file', 'Source sheet'] : []).concat(unionDisp);
  const rows = [head]; for (const d of dataRows) { const r = o.src ? d.src.slice() : []; for (let j = 0; j < w; j++) r.push(d.vals[j] === undefined ? null : d.vals[j]); rows.push(r); }
  if (o.fmt === 'xlsx' && rows.length > 1048576) throw new Error('The combined result has ' + (rows.length - 1).toLocaleString() + ' rows - too many for one Excel sheet. Choose CSV for "Save as".');
  log.head('Totals'); log.add('Files: ' + MFILES.length + ' (' + failed + ' failed)'); log.add('Rows in the combined file: ' + dataRows.length.toLocaleString()); log.add('Columns: ' + head.length);
  logCtl.set(log, 'Merge');
  const named = head.map((x, j) => (o.src && j < 2) || (o.hdr && !/^Column [A-Z]{1,3}$/.test(String(x))));
  MRES = { rows, o, log, named }; $('#mDl').disabled = false;
  PKM.show('merge', head, named, rows.slice(1, 9)); MT.select(0); mPickSync();
  $('#mStats').innerHTML = [[MFILES.length - failed, 'files merged', 'good'], [failed, 'files failed', failed ? 'bad' : 'good'], [dataRows.length, 'rows combined'], [head.length, 'columns']].map(([n, l, c]) => '<div class="stat ' + (c || '') + '"><b>' + n.toLocaleString() + '</b><span class="lab">' + l + '</span></div>').join('');
  const warns = report.filter(r => /differs|new column|COULD NOT|No sheet|Empty/.test(r[3]));
  $('#mWarn').innerHTML = warns.length ? '<div class="warnbox">' + warns.length + ' file(s) have something worth a look - see the Notes column.</div>' : '';
  renderTable($('#mTable'), ['File', 'Sheet', 'Rows added', 'Notes'], report, { max: 2000, name: 'Merge report' });
  $('#mRes').hidden = false; $('#mRes').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}));
$('#mDl').addEventListener('click', safe(async () => {
  if (!MRES) return;
  const rows = PKM.cut('merge', MRES.rows[0], MRES.named, MRES.rows);
  logCtl.set(pickLog(MRES.log, mItems(), 'combined file'), 'Merge');
  if (MRES.o.fmt === 'csv') saveWithLog(csvBlob(rows), NBM.get('.csv'), logCtl);
  else saveWithLog(await writeXlsx([{ name: 'Merged', rows, header: true, freeze: true, filter: true }]), NBM.get('.xlsx'), logCtl);
}));

/* ============================ SPLIT ============================ */
let SRES = null;
const sTs = new TableSource($('#sSrc'), { cols: [{ key: 'key', label: 'Column to split by', def: 0 }], onChange: () => { SRES = null; $('#sDl').disabled = true; } });
$('#sN').addEventListener('focus', () => { $('#sByN').checked = true; });
$('#sOutMode').addEventListener('change', () => { const z = $('#sOutMode').value === 'zip'; $('#sOut').value = z ? 'Split.zip' : 'Split.xlsx'; });

const PKS = pickCols({ key: 'split', host: $('#sPick'), onChange: () => sPickSync() });
const ST = TT.tabs.make([{ label: 'Preview and columns', node: $('#sColsBox') }, { label: 'Groups', node: $('#sRepBox') }], { label: 'Result' }); $('#sTabs').replaceWith(ST.el);
const sItems = () => SRES ? [{ where: '', names: PKS.left('split', SRES.H, SRES.named) }] : [];
function sPickSync() { const it = sItems(), n = it.length ? it[0].names.length : 0; pickNote($('#sPickNote'), it); ST.name(0, 'Preview and columns' + (n ? ' (' + n + ' left out)' : '')); }
$('#sRun').addEventListener('click', safe(async () => {
  if (!sTs.loaded) throw new Error('Load a workbook first.');
  const sh = sTs.sheet; const hasH = sTs.hasHeader; const header = hasH ? sh.rows[0] : null; const start = sTs.dataStart;
  const byN = $('#sByN').checked; const N = Math.max(1, parseInt($('#sN').value, 10) || 1000); const ci = $('#sCase').checked;
  const keyCol = sTs.idx('key');
  const groups = new Map();
  for (let i = start; i < sh.rows.length; i++) {
    const r = sh.rows[i]; let k, disp;
    if (byN) { const g = Math.floor((i - start) / N) + 1; k = 'p' + g; disp = null; }
    else { const v = r[keyCol]; disp = isBlank(v) ? '(blank)' : cellText(v).trim(); k = ci ? disp.toLowerCase() : disp; }
    let g = groups.get(k); if (!g) { g = { name: disp, rows: [] }; groups.set(k, g); } g.rows.push(r);
  }
  let list = [...groups.values()];
  if (byN) { const wd = String(list.length).length; list.forEach((g, i) => { g.name = 'Part ' + String(i + 1).padStart(Math.max(2, wd), '0') + ' (rows ' + (i * N + 1 + start) + '-' + (i * N + g.rows.length + start) + ')'; }); }
  if (!byN && $('#sSort').checked) list.sort((a, b) => naturalCompare(a.name, b.name));
  if (!list.length) throw new Error('There are no data rows to split.');
  const outMode = $('#sOutMode').value, fmt = $('#sFmt').value, prefix = $('#sPrefix').value.trim();
  const log = new RunLog(APP.name + ' (Split)', APP.ver);
  log.head('Input'); log.add('File: ' + sTs.tbl.name + ' / sheet "' + sh.name + '" - ' + (sh.rows.length - start) + ' data rows' + (hasH ? ' + header' : ''));
  log.head('Options'); log.add(byN ? 'Cut into pieces of ' + N + ' rows' : 'One group per value in column ' + colLetter(keyCol) + ' (ignore case: ' + ci + ')');
  log.add('Output: ' + (outMode === 'zip' ? 'separate ' + fmt + ' files in a zip' : 'one workbook, one sheet per group'));
  log.head('Groups (' + list.length + ')'); list.forEach(g => log.add(g.name + ' - ' + g.rows.length + ' rows'));
  if (outMode === 'sheets' && list.length > 250) throw new Error(list.length + ' groups is too many sheets for one workbook. Choose "separate files" instead.');
  const H = Array.from({ length: sh.width }, (_, j) => hasH && !isBlank(header[j]) ? cellText(header[j]) : 'Column ' + colLetter(j));
  const named = hasH ? Array.from({ length: sh.width }, (_, j) => !isBlank(header[j])) : false;
  SRES = { list, byN, hasH, header, outMode, fmt, prefix, sheetName: sh.name, srcName: sTs.tbl.name, log, H, named }; $('#sDl').disabled = false;
  PKS.show('split', H, named, list[0].rows.slice(0, 8)); ST.select(0); sPickSync();
  logCtl.set(log, 'Split');
  $('#sStats').innerHTML = [[list.length, 'groups made', 'good'], [sh.rows.length - start, 'data rows'], [Math.max(...list.map(g => g.rows.length)), 'rows in the biggest group']].map(([n, l, c]) => '<div class="stat ' + (c || '') + '"><b>' + n.toLocaleString() + '</b><span class="lab">' + l + '</span></div>').join('');
  $('#sWarn').innerHTML = list.some(g => g.name === '(blank)') ? '<div class="warnbox">Some rows had nothing in the split column - they are in the group called (blank).</div>' : '';
  renderTable($('#sTable'), [byN ? 'Part' : 'Value', 'Rows'], list.map(g => [g.name, g.rows.length]), { max: 2000, name: 'Split groups' });
  $('#sRes').hidden = false; $('#sRes').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}));
/* the split files are written when you download, so the columns you left out are left out of every file */
$('#sDl').addEventListener('click', safe(async () => {
  if (!SRES) return; const R = SRES, items = sItems(), log = pickLog(R.log, items, 'split files');
  const mk = g => PKS.cut('split', R.H, R.named, R.hasH ? [R.header, ...g.rows] : g.rows);
  sProg.set(0, 'Building ...'); await tick();
  const outName = NBS.get(R.outMode === 'zip' ? '.zip' : '.xlsx');
  let blob, fname;
  if (R.outMode === 'sheets') {
    const index = [['Sheet', R.byN ? 'Part' : 'Value', 'Rows']]; const used = new Set(['index']); const sheets = [];
    for (const g of R.list) { const nm = safeSheetName(g.name, used); index.push([nm, g.name, g.rows.length]); sheets.push({ name: nm, rows: mk(g), header: R.hasH, freeze: R.hasH, filter: R.hasH }); }
    blob = await writeXlsx([{ name: 'Index', rows: index, header: true }, ...sheets.map(x => ({ ...x, name: x.name }))]); fname = stripExt(outName) + '.xlsx';
  } else {
    const zip = new JSZip(); const usedN = new Set();
    for (let i = 0; i < R.list.length; i++) {
      const g = R.list[i]; sProg.set(i / R.list.length, 'Writing file ' + (i + 1) + ' of ' + R.list.length + ' ...'); if (i % 10 === 0) await tick();
      const nm = uniqueName(safeFileName((R.prefix ? R.prefix + ' ' : '') + (g.name || 'group')) + '.' + R.fmt, usedN);
      const rows = mk(g);
      const b = R.fmt === 'csv' ? csvBlob(rows) : await writeXlsx([{ name: safeSheetName(R.sheetName, new Set()), rows, header: R.hasH, freeze: R.hasH, filter: R.hasH }]);
      zip.file(nm, b); log.add('  wrote ' + nm + ' (' + g.rows.length + ' rows)');
    }
    zip.file('_split_log.txt', log.blob());
    blob = await zip.generateAsync({ type: 'blob', compression: 'DEFLATE' }); fname = stripExt(outName) + '.zip';
  }
  sProg.done(); logCtl.set(log, 'Split'); saveWithLog(blob, safeFileName(fname), logCtl);
}));
$('#sDl2').addEventListener('click', () => $('#sDl').click());
