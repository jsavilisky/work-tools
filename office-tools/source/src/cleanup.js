/*PATTERN*/
const logCtl = logBox($('#logSlot')); const prog = new Progress($('#prog'));
let TBL = null, RESULT = null;
/*PICKCOLS*/
const NB = TT.name.attach($('#outName'), { key: 'cleaned', def: '{file}_cleaned', ext: '.xlsx', file: () => TBL && TBL.name });
$('#outFmt').addEventListener('change', () => NB.setExt($('#outFmt').value === 'csv' ? '.csv' : '.xlsx'));
const loadDrop = makeDrop({ text: 'Drop an Excel or CSV file here', accept: '.xlsx,.xlsm,.csv,.tsv', onFiles: safe(async fs => {
  $('#loadInfo').textContent = 'Reading ' + fs[0].name + ' ...';
  TBL = await loadTable(fs[0]); RESULT = null; $('#dlBtn').disabled = true; $('#resCard').hidden = true;
  const box = $('#sheetList'); box.innerHTML = '';
  TBL.sheets.forEach((s, i) => { const c = h('input', { type: 'checkbox', 'data-i': i }); c.checked = s.rows.length > 0; box.append(h('label', { class: 'chk' }, c, ' ' + s.name + ' (' + s.rows.length.toLocaleString() + ' rows x ' + s.width + ' cols)')); });
  $('#sheetBox').hidden = false;
  $('#loadInfo').textContent = TBL.name + ' loaded.';
  NB.refresh();
}) });
$('#loadSlot').append(loadDrop.el);
$('#splitWhich').addEventListener('change', () => { $('#splitMaxWrap').hidden = $('#splitWhich').value !== 'every'; });
for (const [chk, box] of [['opFind', 'findBox'], ['opPat', 'patBox'], ['patAdv', 'patAdvBox'], ['opDedup', 'dedupBox'], ['opSplit', 'splitBox'], ['opCombine', 'combBox']]) $('#' + chk).addEventListener('change', () => { $('#' + box).hidden = !$('#' + chk).checked; });
$('#scopeCols').addEventListener('focus', () => { $('#scopeSome').checked = true; });

function changeCase(s, mode) {
  if (mode === 'upper') return s.toUpperCase();
  if (mode === 'lower') return s.toLowerCase();
  if (mode === 'title') return s.toLowerCase().replace(/(^|[\s\-\/(])(\p{L})/gu, (m, a, b) => a + b.toUpperCase());
  return s;
}
function parseNum(s, allowZeros) {
  if (!/^[+-]?(\d+|\d{1,3}(,\d{3})+)(\.\d+)?$/.test(s)) return null;
  const intPart = s.replace(/[+,\-]/g, '').split('.')[0];
  if (!allowZeros && intPart.length > 1 && intPart[0] === '0') return null;
  if (intPart.length > 15) return null;
  const n = Number(s.replace(/,/g, '')); return isFinite(n) ? n : null;
}
function cleanCell(old, o) {
  let v = old; const tags = [];
  if (typeof v === 'string') {
    let s = v;
    if (o.odd) { const t = s.replace(/[\u00A0\u2007\u202F]/g, ' ').replace(/[\u200B-\u200D\uFEFF\u2060]/g, '').replace(/[\t\r\n\u000B\u000C\u2028\u2029]+/g, ' ').replace(/[\u0000-\u0008\u000E-\u001F\u007F]/g, ''); if (t !== s) { tags.push('hidden junk'); s = t; } }
    if (o.trim) { const t = s.trim().replace(/ {2,}/g, ' '); if (t !== s) { tags.push('trim'); s = t; } }
    if (o.caseMode !== 'none') { const t = changeCase(s, o.caseMode); if (t !== s) { tags.push('case'); s = t; } }
    if (o.find) {
      for (const p of o.pairs) {
        let t = s;
        if (o.findWhole) { if (o.findCase ? s === p.f : s.toLowerCase() === p.f.toLowerCase()) t = p.r; }
        else t = s.replace(p.re, () => p.r);
        if (t !== s) { if (!tags.includes('find/replace')) tags.push('find/replace'); s = t; }
      }
    }
    if (o.pat) {
      for (const p of o.patRules) {
        const t = p.c.apply(s);
        if (t !== s) { if (!tags.includes('pattern replace')) tags.push('pattern replace'); s = t; }
      }
    }
    if (o.pad && /^\d+$/.test(s) && s.length < o.padN) { s = s.padStart(o.padN, '0'); tags.push('leading zeros'); }
    if (o.num) { const n = parseNum(s, o.numZeros); if (n !== null) { v = n; tags.push('text to number'); } else v = s; } else v = s;
    if (v === '') v = null;
  } else if (typeof v === 'number' && o.pad && Number.isInteger(v) && v >= 0 && String(v).length < o.padN) { v = String(v).padStart(o.padN, '0'); tags.push('leading zeros'); }
  return { v, tags, changed: tags.length > 0 && v !== old };
}
function splitPieces(s, delim, max, which) {
  if (which && which !== 'every') {   // split in just one place: 2 pieces at the first, last, 2nd or 3rd separator
    let i = -1;
    if (which === 'last') i = s.lastIndexOf(delim);
    else { const n = which === 'first' ? 1 : parseInt(which, 10); for (let k = 0; k < n; k++) { i = s.indexOf(delim, i < 0 ? 0 : i + delim.length); if (i < 0) break; } }
    return i < 0 ? [s] : [s.slice(0, i), s.slice(i + delim.length)];
  }
  let parts = s.split(delim);
  if (max > 0 && parts.length > max) parts = [...parts.slice(0, max - 1), parts.slice(max - 1).join(delim)];
  return parts;
}
function readOptions() {
  const o = {
    odd: $('#opOdd').checked, trim: $('#opTrim').checked, caseMode: $('#opCase').value, find: $('#opFind').checked, findCase: $('#findCase').checked, findWhole: $('#findWhole').checked,
    pat: $('#opPat').checked, patCase: $('#patCase').checked, patWhole: $('#patAdv').checked && $('#patWhole').checked, patRx: $('#patAdv').checked && $('#patRx').checked,
    pad: $('#opPad').checked, padN: Math.max(2, parseInt($('#padN').value, 10) || 6), num: $('#opNum').checked, numZeros: $('#numZeros').checked,
    blankRows: $('#opBlankRows').checked, blankCols: $('#opBlankCols').checked,
    dedup: $('#opDedup').checked, dupCase: $('#dupCase').checked, dupMove: $('#dupMove').checked, dupKeep: $('#dupKeep').value,
    split: $('#opSplit').checked, splitWhich: $('#splitWhich').value, splitMax: $('#splitWhich').value === 'every' ? (parseInt($('#splitMax').value, 10) || 0) : 0, splitKeep: $('#splitKeep').checked,
    combine: $('#opCombine').checked, combSep: $('#combSep').value, combName: $('#combName').value || 'Combined', combDel: $('#combDel').checked,
    hdr: $('#hdr').checked, scopeAll: $('#scopeAll').checked,
  };
  o.scopeCols = o.scopeAll ? [] : parseColList($('#scopeCols').value);
  if (!o.scopeAll && !o.scopeCols.length) throw new Error('You chose "only these columns" but did not type any. Example: A, C, E-G');
  o.dupCols = o.dedup ? parseColList($('#dupCols').value) : [];
  if (o.split) { o.splitIdx = colIndex($('#splitCol').value); if (o.splitIdx < 0) throw new Error('Type the letter of the column to split (for example B).'); const d = $('#splitDelim').value; o.splitDelim = d === 'custom' ? $('#splitCustom').value : (d === '\\t' ? '\t' : d); if (!o.splitDelim) throw new Error('Type the text to split at in the "Other text" box.'); }
  if (o.combine) { o.combCols = parseColList($('#combCols').value); if (o.combCols.length < 2) throw new Error('Type at least two columns to combine, for example A, C.'); }
  o.pairs = [];
  if (o.find) {
    $('#findTxt').value.split(/\r?\n/).forEach((line, i) => {
      if (!line.trim()) return; const k = line.indexOf('=>'); if (k < 0) throw new Error('Find/replace line ' + (i + 1) + ' needs "=>" in it. Example:  N/A => (blank)');
      const f = line.slice(0, k).trim(); const r = line.slice(k + 2).trim(); if (!f) throw new Error('Find/replace line ' + (i + 1) + ' has nothing to the left of =>');
      o.pairs.push({ f, r, re: new RegExp(f.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), o.findCase ? 'g' : 'gi') });
    });
    if (!o.pairs.length) throw new Error('Find and replace is ticked but no rules were typed.');
  }
  o.patRules = [];
  if (o.pat) {
    $('#patTxt').value.split(/\r?\n/).forEach((line, i) => {
      if (!line.trim()) return; const k = line.indexOf('=>'); if (k < 0) throw new Error('Pattern rule ' + (i + 1) + ' needs "=>" in it. Example:  R###C#### => R###-C####');
      const f = line.slice(0, k).trim(), r = line.slice(k + 2).trim(); if (!f) throw new Error('Pattern rule ' + (i + 1) + ' has nothing to the left of =>');
      try { o.patRules.push({ f, r, c: TTPAT.compile(f, r, { cs: o.patCase, whole: o.patWhole, rx: o.patRx }) }); }
      catch (e) { throw new Error('Pattern rule ' + (i + 1) + ': ' + e.message); }
    });
    if (!o.patRules.length) throw new Error('Find and replace by pattern is ticked but no rules were typed.');
  }
  return o;
}

function processSheet(sh, o, ctx) { // ctx: {log, stats, changes, logCount}
  const start = o.hdr ? 1 : 0; const width = sh.width; const scope = o.scopeAll ? null : new Set(o.scopeCols);
  let rows = sh.rows.map(r => r.slice()); let rowNo = rows.map((_, i) => i + 1);
  const st = ctx.stats; const tagCount = st.tags;
  for (let i = start; i < rows.length; i++) {
    const r = rows[i];
    for (let j = 0; j < width; j++) {
      if (scope && !scope.has(j)) continue;
      const old = r[j]; if (old == null) continue;
      const res = cleanCell(old, o);
      if (res.changed) {
        r[j] = res.v; st.cells++;
        for (const t of res.tags) tagCount[t] = (tagCount[t] || 0) + 1;
        const rec = [sh.name, colLetter(j) + (i + 1), cellText(old), res.v == null ? '(blank)' : cellText(res.v), res.tags.join(', ')];
        if (ctx.changes.length < 40) ctx.changes.push(rec);
        if (ctx.logCount < 30000) { ctx.log.add(sh.name + '!' + rec[1] + ': "' + rec[2] + '" -> "' + rec[3] + '"  [' + rec[4] + ']'); ctx.logCount++; }
      }
    }
  }
  let removedBlank = 0, dupRows = [];
  if (o.blankRows) {
    const kr = [], kn = [];
    rows.forEach((r, i) => { if (i < start || r.some(c => !isBlank(c))) { kr.push(r); kn.push(rowNo[i]); } else { removedBlank++; ctx.log.add(sh.name + ': removed blank row ' + rowNo[i]); } });
    rows = kr; rowNo = kn;
  }
  if (o.dedup) {
    const keyCols = o.dupCols.length ? o.dupCols : Array.from({ length: width }, (_, j) => j);
    const keyOf = r => keyCols.map(j => { let s = cellText(r[j]).trim(); return o.dupCase ? s.toLowerCase() : s; }).join('\u0001');
    const n = rows.length; const drop = new Uint8Array(n); const seen = new Map();
    const order = o.dupKeep === 'last' ? Array.from({ length: n - start }, (_, k) => n - 1 - k) : Array.from({ length: n - start }, (_, k) => start + k);
    for (const i of order) { const k = keyOf(rows[i]); if (seen.has(k)) drop[i] = 1; else seen.set(k, i); }
    const kr = [], kn = [];
    rows.forEach((r, i) => { if (drop[i]) { dupRows.push([rowNo[i], ...r]); ctx.log.add(sh.name + ': removed duplicate row ' + rowNo[i] + ' (same as row ' + rowNo[seen.get(keyOf(r))] + ')'); } else { kr.push(r); kn.push(rowNo[i]); } });
    rows = kr; rowNo = kn;
  }
  let outRows = rows; let newCols = 0;
  if (o.split || o.combine) {
    const sc = o.split ? o.splitIdx : -1; const delSet = o.combine && o.combDel ? new Set(o.combCols) : new Set();
    let nParts = 0, pieces = null;
    if (o.split) {
      pieces = rows.map((r, i) => { if (i < start) return null; const v = r[sc]; if (isBlank(v)) return []; return splitPieces(cellText(v), o.splitDelim, o.splitMax, o.splitWhich).map(x => { x = x.trim(); if (o.num) { const n = parseNum(x, o.numZeros); if (n !== null) return n; } return x === '' ? null : x; }); });
      nParts = o.splitWhich !== 'every' ? 2 : (o.splitMax > 0 ? o.splitMax : pieces.reduce((m, p) => Math.max(m, p ? p.length : 0), 0)); nParts = Math.max(nParts, 1);
      st.splitCells += pieces.filter(p => p && p.length > 1).length;
    }
    outRows = rows.map((r, i) => {
      const isH = i < start; const out = [];
      for (let j = 0; j < width; j++) {
        if (j === sc) {
          if (o.splitKeep && !delSet.has(j)) out.push(r[j]);
          const hd = cellText(r[j]) || ('Column ' + colLetter(j));
          for (let k = 0; k < nParts; k++) out.push(isH ? hd + ' ' + (k + 1) : (pieces[i][k] === undefined ? null : pieces[i][k]));
        } else if (!delSet.has(j)) out.push(r[j]);
      }
      if (o.combine) out.push(isH ? o.combName : o.combCols.map(j => cellText(r[j]).trim()).filter(x => x !== '').join(o.combSep) || null);
      return out;
    });
    if (o.split) { newCols += nParts - (o.splitKeep ? 0 : 1); ctx.log.add(sh.name + ': split column ' + colLetter(sc) + ' into ' + nParts + ' columns at ' + ({ every: 'every', first: 'the first', last: 'the last', 2: 'the 2nd', 3: 'the 3rd' }[o.splitWhich]) + ' "' + (o.splitDelim === '\t' ? 'TAB' : o.splitDelim) + '"'); }
    if (o.combine) ctx.log.add(sh.name + ': combined columns ' + o.combCols.map(colLetter).join(', ') + ' into a new last column "' + o.combName + '"' + (o.combDel ? ' and removed the originals' : ''));
  }
  let removedCols = 0;
  if (o.blankCols && outRows.length) {
    const w = outRows.reduce((m, r) => Math.max(m, r.length), 0); const keep = [];
    for (let j = 0; j < w; j++) if (outRows.some(r => !isBlank(r[j]))) keep.push(j); else { removedCols++; ctx.log.add(sh.name + ': removed blank column (position ' + colLetter(j) + ' in the result)'); }
    if (removedCols) outRows = outRows.map(r => keep.map(j => r[j] === undefined ? null : r[j]));
  }
  st.blankRows += removedBlank; st.dups += dupRows.length; st.blankCols += removedCols;
  return { rows: outRows, dupRows };
}

$('#run').addEventListener('click', safe(async () => {
  if (!TBL) throw new Error('Load a workbook first (step 1).');
  const o = readOptions();
  const picked = $$('#sheetList input').filter(c => c.checked).map(c => +c.dataset.i);
  if (!picked.length) throw new Error('Tick at least one sheet to clean.');
  const log = new RunLog(APP.name, APP.ver);
  log.head('Input'); log.add('File: ' + TBL.name); log.add('Sheets cleaned: ' + picked.map(i => TBL.sheets[i].name).join(', '));
  log.head('Options');
  log.add('Applies to: ' + (o.scopeAll ? 'every column' : 'columns ' + o.scopeCols.map(colLetter).join(', ')) + ' | header row protected: ' + o.hdr);
  const on = [];
  if (o.odd) on.push('hidden junk'); if (o.trim) on.push('trim'); if (o.caseMode !== 'none') on.push('case: ' + o.caseMode); if (o.find) on.push('find/replace (' + o.pairs.map(p => p.f + ' => ' + p.r).join(' ; ') + ')');
  if (o.pat) on.push('pattern replace (' + o.patRules.map(p => p.f + ' => ' + p.r).join(' ; ') + ')' + (o.patRx ? ' [regular expressions]' : '') + (o.patWhole ? ' [complete IDs only]' : '') + (o.patCase ? ' [match case]' : ''));
  if (o.pad) on.push('leading zeros to ' + o.padN + ' digits'); if (o.num) on.push('text to number' + (o.numZeros ? ' (even with leading zeros)' : ''));
  if (o.blankRows) on.push('remove blank rows'); if (o.dedup) on.push('remove duplicates (' + (o.dupCols.length ? 'columns ' + o.dupCols.map(colLetter).join(',') : 'whole row') + ', keep ' + o.dupKeep + ')');
  if (o.split) on.push('split column ' + colLetter(o.splitIdx)); if (o.combine) on.push('combine columns'); if (o.blankCols) on.push('remove blank columns');
  log.add('Fixes: ' + (on.join('; ') || '(none selected)'));
  const stats = { cells: 0, tags: {}, blankRows: 0, blankCols: 0, dups: 0, splitCells: 0 }; const ctx = { log, stats, changes: [], logCount: 0 };
  const outSheets = []; const used = new Set();
  log.head('Changes');
  for (let k = 0; k < TBL.sheets.length; k++) {
    const sh = TBL.sheets[k];
    prog.set(k / TBL.sheets.length, 'Cleaning sheet "' + sh.name + '" ...'); await tick();
    if (!picked.includes(k)) { outSheets.push({ name: sh.name, rows: sh.rows, header: false, _unchanged: true }); continue; }
    const res = processSheet(sh, o, ctx);
    outSheets.push({ _cleaned: true, name: sh.name, rows: res.rows, header: o.hdr, freeze: o.hdr, filter: o.hdr, dupRows: res.dupRows, hdrRow: o.hdr ? sh.rows[0] : null, srcWidth: sh.width });
  }
  const finalSheets = [];
  for (const s of outSheets) {
    finalSheets.push(s);
    if (o.dedup && o.dupMove && s.dupRows && s.dupRows.length) {
      const w = s.srcWidth; const head = ['Original row', ...(s.hdrRow ? s.hdrRow.map((x, j) => x == null ? 'Column ' + colLetter(j) : x) : Array.from({ length: w }, (_, j) => 'Column ' + colLetter(j)))];
      finalSheets.push({ name: 'Dups - ' + s.name, rows: [head, ...s.dupRows], header: true, freeze: true });
    }
  }
  if (ctx.logCount >= 30000) log.add('... the log stops listing individual cells after 30,000 changes (' + stats.cells.toLocaleString() + ' cells changed in total)');
  log.head('Totals');
  log.add('Cells changed: ' + stats.cells); for (const [t, n] of Object.entries(stats.tags)) log.add('   ' + t + ': ' + n);
  log.add('Blank rows removed: ' + stats.blankRows); log.add('Duplicate rows removed: ' + stats.dups); log.add('Blank columns removed: ' + stats.blankCols);
  prog.done(); logCtl.set(log, 'Cleanup');
  RESULT = { sheets: finalSheets, o, stats, firstIdx: picked[0], log, view: 0 };
  $('#dlBtn').disabled = false;
  show(ctx);
}));

/* the result has two tabs: what changed, and a preview of the cleaned sheet (the totals stay above them) */
const RT = TT.tabs.make([{ label: 'What changed', node: $('#chgBox') }, { label: 'Preview and columns', node: $('#prevBox') }], { label: 'Result' });
$('#resTabs').replaceWith(RT.el);
function show(ctx) {
  const R = RESULT, st = R.stats; $('#resCard').hidden = false; RT.select(0);
  RT.name(0, 'What changed (' + st.cells.toLocaleString() + ' ' + (st.cells === 1 ? 'cell' : 'cells') + ')');
  const s = (n, label, cls) => '<div class="stat ' + (cls || '') + '"><b>' + n.toLocaleString() + '</b><span class="lab">' + label + '</span></div>';
  $('#stats').innerHTML = s(st.cells, 'cells changed', st.cells ? 'good' : '') + Object.entries(st.tags).map(([t, n]) => s(n, t)).join('') +
    (R.o.blankRows ? s(st.blankRows, 'blank rows removed') : '') + (R.o.dedup ? s(st.dups, 'duplicate rows removed') : '') + (R.o.blankCols ? s(st.blankCols, 'blank columns removed') : '');
  renderTable($('#chgTable'), ['Sheet', 'Cell', 'Before', 'After', 'What was done'], ctx.changes, { name: 'Changes' });
  const cl = R.sheets.map((x, i) => ({ x, i })).filter(c => c.x._cleaned);
  $('#pickSheet').innerHTML = cl.map(c => '<option value="' + c.i + '">' + esc(c.x.name) + '</option>').join(''); $('#pickSheetRow').hidden = cl.length < 2;
  R.view = cl.length ? cl[0].i : 0; drawPick();
  $('#resCard').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}
/* which columns of the cleaned sheets go in the download (the choice is remembered by column name) */
const PKC = pickCols({ key: 'clean', host: $('#pick'), preview: false, onChange: () => { pickSync(); drawPreview(); } });
const pc = s => s._pc || (s._pc = (() => { const W = s.rows.reduce((m, r) => Math.max(m, r.length), 0), hd = RESULT.o.hdr && s.rows.length ? s.rows[0] : null;
  return { H: Array.from({ length: W }, (_, j) => hd && !isBlank(hd[j]) ? cellText(hd[j]) : 'Column ' + colLetter(j)), named: hd ? Array.from({ length: W }, (_, j) => !isBlank(hd[j])) : false }; })());
const vid = s => 'sheet:' + s.name;
function cleanItems() { const cl = RESULT.sheets.filter(s => s._cleaned); return cl.map(s => ({ where: cl.length > 1 ? s.name : '', names: PKC.left(vid(s), pc(s).H, pc(s).named) })); }
function pickSync() { const it = cleanItems(), n = it.reduce((a, x) => a + x.names.length, 0); pickNote($('#pickNote'), it); RT.name(1, 'Preview and columns' + (n ? ' (' + n + ' left out)' : '')); }
function drawPick() { const s = RESULT.sheets[RESULT.view]; if (!s || !s._cleaned) { pickSync(); return; } PKC.show(vid(s), pc(s).H, pc(s).named, null); pickSync(); drawPreview(); }
function drawPreview() {
  const R = RESULT, s = R.sheets[R.view]; if (!s || !s._cleaned) return;
  const k = PKC.keep(vid(s), pc(s).H, pc(s).named), cut = r => k.map(j => r[j] === undefined ? null : r[j]);
  const w = Math.min(14, k.length), rows = s.rows.slice(0, 15).map(r => cut(r).slice(0, w));
  // the saved copy of this preview is the whole cleaned sheet (without the columns left out), not only the 15 rows shown
  const sv = (R.o.hdr && s.rows.length) ? { headers: cut(s.rows[0]).map((x, j) => isBlank(x) ? 'Column ' + colLetter(j) : x), rows: s.rows.slice(1).map(cut) } : { headers: k.map((_, j) => colLetter(j)), rows: s.rows.map(cut) };
  renderTable($('#preview'), Array.from({ length: w }, (_, j) => colLetter(j)), rows, { save: { ...sv, name: 'Cleaned - ' + s.name } });
}
$('#pickSheet').addEventListener('change', () => { RESULT.view = +$('#pickSheet').value; drawPick(); });
$('#dlBtn2').addEventListener('click', () => $('#dlBtn').click());
$('#dlBtn').addEventListener('click', safe(async () => {
  if (!RESULT) return;
  const R = RESULT, fmt = $('#outFmt').value; const name = NB.get(fmt === 'csv' ? '.csv' : '.xlsx');
  const sheets = R.sheets.map(s => s._cleaned ? { ...s, rows: PKC.cut(vid(s), pc(s).H, pc(s).named, s.rows) } : s);
  logCtl.set(pickLog(R.log, cleanItems(), 'cleaned file'), 'Cleanup');
  if (fmt === 'csv') { const s = sheets.find(x => !x._unchanged) || sheets[0]; saveWithLog(csvBlob(s.rows), name, logCtl); }
  else saveWithLog(await writeXlsx(sheets), name, logCtl);
}));
