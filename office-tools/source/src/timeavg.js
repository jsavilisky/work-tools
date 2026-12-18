const logCtl = logBox($('#logSlot'));
let PARSED = null;      // { rows:[{no,t,cable,conn,unit}], skips:[{no,why}], units:[names] } for the columns picked now
let SHOWN = null;       // what is on screen (for the downloads)
const NB = TT.name.box({ key: 'xlsx', def: '{file}_time_averages_{stamp}', ext: '.xlsx', label: 'Name for the Excel file', file: () => SHOWN && SHOWN.file });
$('#dlAll').closest('.row').insertAdjacentElement('beforebegin', NB.el);
let lastTbl = null, lastSheetKey = '', lastUnitKey = '', pendingUnit = null;

/* ================= reading dates and times =================
   A "stamp" is milliseconds counted as if the clock times were UTC. Nothing is ever converted between time zones,
   so 3:05 PM in the file is 3:05 PM here. */
const MON = { jan: 1, feb: 2, mar: 3, apr: 4, may: 5, jun: 6, jul: 7, aug: 8, sep: 9, oct: 10, nov: 11, dec: 12 };
const DAY_MS = 86400000, EXCEL_DAY0 = Date.UTC(1899, 11, 30);
function dayOk(y, m, d) { if (!(m >= 1 && m <= 12 && d >= 1 && d <= 31 && y >= 1900 && y <= 2200)) return false; const t = new Date(Date.UTC(y, m - 1, d)); return t.getUTCMonth() === m - 1 && t.getUTCDate() === d; }
function secsFromText(s) { // "3:05 PM", "15:05", "15:05:30", "3pm" -> seconds since midnight, or null
  s = s.trim(); let m = /^(\d{1,2}):(\d{2})(?::(\d{2})(?:[.,]\d+)?)?\s*([ap])?\.?(?:m\.?)?$/i.exec(s), h, mi, sec, ap;
  if (m) { h = +m[1]; mi = +m[2]; sec = m[3] ? +m[3] : 0; ap = m[4]; }
  else { m = /^(\d{1,2})\s*([ap])\.?m\.?$/i.exec(s); if (!m) return null; h = +m[1]; mi = 0; sec = 0; ap = m[2]; }
  if (mi > 59 || sec > 59) return null;
  if (ap) { if (h < 1 || h > 12) return null; h = h % 12 + (/p/i.test(ap) ? 12 : 0); } else if (h > 23) return null;
  return h * 3600 + mi * 60 + sec;
}
function dayFromText(s) { // -> { day (stamp of midnight), rest (text after the date) } or null
  s = s.trim().replace(/^(mon|tue|wed|thu|fri|sat|sun)[a-z]*\.?,?\s+/i, ''); let m, y, mo, d;
  if ((m = /^(\d{4})[-\/.](\d{1,2})[-\/.](\d{1,2})(?=$|[T\s,])/.exec(s))) { y = +m[1]; mo = +m[2]; d = +m[3]; }
  else if ((m = /^(\d{1,2})[-\/.](\d{1,2})[-\/.](\d{4}|\d{2})(?=$|[T\s,])/.exec(s))) {
    mo = +m[1]; d = +m[2]; y = +m[3]; if (m[3].length === 2) y += y < 70 ? 2000 : 1900;
    if (mo > 12 && d <= 12) { const t = mo; mo = d; d = t; }   // 25/12/2026 can only be day first
  }
  else if ((m = /^([A-Za-z]{3,9})\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})(?=$|[T\s,])/.exec(s))) { mo = MON[m[1].slice(0, 3).toLowerCase()]; d = +m[2]; y = +m[3]; }
  else if ((m = /^(\d{1,2})(?:st|nd|rd|th)?[\s-]+([A-Za-z]{3,9})\.?[\s,-]+(\d{4}|\d{2})(?=$|[T\s,])/.exec(s))) { mo = MON[m[2].slice(0, 3).toLowerCase()]; d = +m[1]; y = +m[3]; if (m[3].length === 2) y += y < 70 ? 2000 : 1900; }
  else return null;
  if (!dayOk(y, mo, d)) return null;
  return { day: Date.UTC(y, mo - 1, d), rest: s.slice(m[0].length).replace(/^[T,\s]+/, '').trim() };
}
/* One cell -> { day, secs } where either may be null: a date-only cell has no secs, a time-only cell has no day. null = not understood. */
function readCell(v) {
  if (v instanceof Date) { const secs = v.getUTCHours() * 3600 + v.getUTCMinutes() * 60 + v.getUTCSeconds(); return v.getUTCFullYear() === 1899 ? { day: null, secs } : { day: Date.UTC(v.getUTCFullYear(), v.getUTCMonth(), v.getUTCDate()), secs: secs || null, hasTime: !!secs }; }
  if (typeof v === 'number') {
    if (!isFinite(v) || v < 0 || v >= 2958466) return null;
    if (v < 1) return { day: null, secs: Math.round(v * 86400) % 86400 };
    let d = Math.floor(v), secs = Math.round((v - d) * 86400); if (secs >= 86400) { d++; secs -= 86400; }
    return { day: EXCEL_DAY0 + d * DAY_MS, secs: secs || null, hasTime: secs > 0 };
  }
  const s = String(v).trim(); if (s === '') return null;
  const t = secsFromText(s); if (t != null) return { day: null, secs: t };
  const dd = dayFromText(s); if (!dd) return null;
  if (dd.rest === '') return { day: dd.day, secs: null };
  const t2 = secsFromText(dd.rest); if (t2 == null) return null;
  return { day: dd.day, secs: t2, hasTime: true };
}
/* dv = the date cell, tv = the time cell (or undefined when there is no time column) -> { t } or { why } */
function readStamp(dv, tv) {
  const d = isBlank(dv) ? null : readCell(dv);
  if (isBlank(dv)) return { why: 'date is blank' };
  if (!d) return { why: 'date not understood ("' + cellText(dv).slice(0, 30) + '")' };
  if (d.day == null) return { why: 'the date column holds a time, not a date ("' + cellText(dv).slice(0, 30) + '")' };
  let secs;
  if (tv !== undefined && !isBlank(tv)) {
    const t = readCell(tv); if (!t || t.secs == null) return { why: 'time not understood ("' + cellText(tv).slice(0, 30) + '")' };
    secs = t.secs;
  } else if (d.secs != null && d.hasTime !== false) secs = d.secs;
  else return { why: tv !== undefined ? 'time is blank' : 'no time (the date has no time of day in it)' };
  return { t: d.day + secs * 1000 };
}

/* ================= the arithmetic (no screen code in here) ================= */
function work(rows, capMin) {
  const byCable = new Map();
  for (const r of rows) { let c = byCable.get(r.cable); if (!c) byCable.set(r.cable, c = { id: r.cable, times: [], conns: new Set() }); c.times.push(r.t); if (r.conn) c.conns.add(r.conn); }
  const cap = capMin > 0 ? capMin : 0; const cables = []; let dSum = 0, dN = 0, dOne = 0, dOver = 0, dMin = null, dMax = null;
  for (const c of byCable.values()) {
    c.times.sort((a, b) => a - b); const n = c.times.length, first = c.times[0], last = c.times[n - 1];
    /* the time it took to do a cable: from its first test to its last test. One test = nothing to measure. */
    let mins = null, note = '';
    if (n === 1) { dOne++; note = 'Only one test - no time to measure'; }
    else { const m = (last - first) / 60000; if (cap && m > cap) { dOver++; note = 'Longer than the limit - not counted'; } else { mins = m; dSum += m; dN++; dMin = dMin == null ? m : Math.min(dMin, m); dMax = dMax == null ? m : Math.max(dMax, m); } }
    cables.push({ id: c.id, tests: n, conns: c.conns.size, first, last, mins, note });
  }
  cables.sort((a, b) => a.first - b.first || a.last - b.last || naturalCompare(a.id, b.id));
  /* cable to cable: each cable is compared with whichever earlier cable finished last, so a cable tested inside another one's time does not hide the real gap */
  const between = []; let bSum = 0, bN = 0, bOver = 0, bIgnored = 0, prev = null;
  for (const c of cables) {
    if (prev) {
      const m = (c.first - prev.last) / 60000; const row = { from: prev.id, to: c.id, ended: prev.last, started: c.first, mins: null, note: '' };
      if (m < 0) { row.note = 'Overlaps - not counted'; bOver++; }
      else if (cap && m > cap) { row.note = 'Longer than the limit - not counted'; bIgnored++; }
      else { row.mins = m; bSum += m; bN++; }
      between.push(row);
    }
    if (!prev || c.last > prev.last) prev = c;
  }
  return { cables, between, tests: rows.length, avgCable: dN ? dSum / dN : null, dN, dOne, dOver, dMin, dMax, avgBetween: bN ? bSum / bN : null, bN, bOver, bIgnored, _stamps: rows.map(r => r.t) };
}
function spanOf(stamps) { let a = Infinity, b = -Infinity; for (const t of stamps) { if (t < a) a = t; if (t > b) b = t; } return stamps.length ? [a, b] : [null, null]; }

/* ================= formatting ================= */
const r2 = x => x == null ? null : Math.round(x * 100) / 100;
function fmtDur(min) { // 10.5 -> "10 min 30 s"
  if (min == null) return ''; const tot = Math.round(min * 60), hh = Math.floor(tot / 3600), mm = Math.floor(tot % 3600 / 60), ss = tot % 60;
  return [hh ? hh + ' h' : '', mm ? mm + ' min' : '', ss ? ss + ' s' : ''].filter(Boolean).join(' ') || '0 s';
}
const fmtMin = m => m == null ? '-' : (Math.round(m * 10) / 10).toLocaleString() + ' min';
const asDate = t => t == null ? null : new Date(t);   // a stamp as a Date whose UTC fields are the clock time (what the shared Excel writer expects)
function fmtStamp(t) { if (t == null) return ''; const d = new Date(t), S = d.getUTCSeconds(); return d.getUTCFullYear() + '-' + pad2(d.getUTCMonth() + 1) + '-' + pad2(d.getUTCDate()) + ' ' + pad2(d.getUTCHours()) + ':' + pad2(d.getUTCMinutes()) + (S ? ':' + pad2(S) : ''); }

/* ================= the file ================= */
const COLS = [
  { key: 'date', label: 'Test date', def: 0 },
  { key: 'time', label: 'Test time (none = the date column has the time too)', def: 1, optional: true },
  { key: 'cable', label: 'Cable ID', def: 2 },
  { key: 'conn', label: 'Connector (optional)', def: 3, optional: true },
  { key: 'unit', label: 'Serial number of the test unit (optional)', optional: true },
];
const ts = new TableSource($('#tsSlot'), { cols: COLS, headerDefault: true, onChange: () => fileChanged() });

function setCol(key, j) { const sel = ts.colSel[key], txt = ts.colTxt[key]; if (!sel) return; sel.value = j < 0 ? '' : String(j); txt.value = j < 0 ? '' : colLetter(j); }
function looksLikeHeader(row) {
  const cells = row.filter(v => !isBlank(v)); if (!cells.length) return false;
  return cells.every(v => typeof v === 'string' && !/^[-+]?[\d.,]+$/.test(v.trim()) && !dayFromText(v) && secsFromText(v) == null);
}
function guessColumns(header) { // role -> column, from the titles
  const out = {}, taken = new Set(); const hd = header.map(x => cellText(x).toLowerCase().replace(/[_\-]+/g, ' ').trim());
  const UNITW = /unit|instrument|otdr|tester|device|module|model|serial|\bs\/?n\b|\bsn\b/, CABLEW = /cable|fib(er|re)|\blink\b|\bcid\b|\blabel\b|\basset\b/;
  const roles = [
    ['date', h => /\bdate\b|timestamp|date ?time/.test(h)],
    ['time', h => /\btime\b/.test(h) && !/date/.test(h)],                       // "Date/Time" is the date column
    ['conn', h => /connector|\bconn\b|\bport\b|\bend\b|\bside\b/.test(h)],
    ['cable', h => CABLEW.test(h) || (/\bid\b/.test(h) && !UNITW.test(h))],
    ['unit', h => UNITW.test(h) && !CABLEW.test(h)],                              // "Cable S/N" is the cable, not the unit
  ];
  for (const [role, ok] of roles) {
    for (let j = 0; j < hd.length; j++) { if (taken.has(j) || !hd[j] || !ok(hd[j])) continue; out[role] = j; taken.add(j); break; }
  }
  if (out.cable == null && out.unit != null && !/unit|instrument|otdr|tester|device|module|model/.test(hd[out.unit])) { out.cable = out.unit; delete out.unit; }   // a lone "S/N" column is most likely the cable
  return out;
}
function fileChanged() {
  if (!ts.loaded) return;
  if (ts.tbl !== lastTbl) {                                                 // a new file: prefer a sheet called Data
    lastTbl = ts.tbl; lastSheetKey = '';
    const k = ts.tbl.sheets.findIndex(s => /^data$/i.test(s.name.trim()) && s.rows.length);
    if (k >= 0 && k !== ts.sheetIdx) { ts.sheetIdx = k; ts.sheetSel.value = String(k); ts.buildCols(); ts.updateInfo(); }
  }
  const key = ts.sheetIdx + '|' + ts.tbl.sheets.length;
  if (key !== lastSheetKey) {                                               // a new sheet: guess the header row and the columns
    lastSheetKey = key; const sh = ts.sheet; const first = sh.rows[0] || [];
    if (ts.hasHeader !== looksLikeHeader(first)) { ts.hdrChk.checked = looksLikeHeader(first); ts.buildCols(); }
    if (ts.hasHeader) { const g = guessColumns(first); for (const k2 of ['date', 'time', 'cable', 'conn', 'unit']) if (g[k2] != null) setCol(k2, g[k2]); if (g.date != null && g.time == null && g.cable != null) setCol('time', -1); }
  }
  recompute();
}

/* ================= from sheet rows to test rows ================= */
function parseSheet() {
  const sh = ts.sheet; const ci = { date: ts.idx('date'), time: ts.idx('time'), cable: ts.idx('cable'), conn: ts.idx('conn'), unit: ts.idx('unit') };
  const rows = [], skips = [], unitCount = new Map();
  for (let i = ts.dataStart; i < sh.rows.length; i++) {
    const r = sh.rows[i], no = i + 1;
    const used = [ci.date, ci.time, ci.cable].filter(j => j >= 0).map(j => r[j]); if (used.every(isBlank)) continue;     // an empty line in the sheet
    const cable = isBlank(r[ci.cable]) ? '' : cellText(r[ci.cable]).replace(/\s+/g, ' ').trim();
    if (!cable) { skips.push({ no, why: 'cable ID is blank' }); continue; }
    const st = readStamp(r[ci.date], ci.time >= 0 ? r[ci.time] : undefined); if (st.why) { skips.push({ no, why: st.why }); continue; }
    const unit = ci.unit >= 0 ? (isBlank(r[ci.unit]) ? '(no serial number)' : cellText(r[ci.unit]).trim()) : '';
    rows.push({ no, t: st.t, cable, conn: ci.conn >= 0 && !isBlank(r[ci.conn]) ? cellText(r[ci.conn]).trim() : '', unit });
    if (ci.unit >= 0) unitCount.set(unit, (unitCount.get(unit) || 0) + 1);
  }
  const units = [...unitCount.keys()].sort(naturalCompare);
  return { rows, skips, units, unitCount, ci };
}
let tmr = null;
$('#capMin').addEventListener('input', () => { clearTimeout(tmr); tmr = setTimeout(render, 150); });
$('#unitSel').addEventListener('change', render);
function recompute() {
  try { clearError(); PARSED = parseSheet(); } catch (e) { PARSED = null; showError(e); }
  const P = PARSED; $('#optCard').hidden = !P;
  if (!P) { $('#resCard').hidden = true; return; }
  const uk = [ts.tbl.name, ts.sheetIdx, P.ci.unit, ts.hasHeader].join('|'); const sel = $('#unitSel'); const keep = uk === lastUnitKey ? sel.value : null; lastUnitKey = uk;
  sel.innerHTML = '';
  const multi = P.units.length > 1; $('#unitWrap').hidden = !multi; $('#unitHelp').hidden = !multi;
  if (multi) {
    for (const u of P.units) sel.append(h('option', { value: 'u:' + u }, u + ' (' + P.unitCount.get(u).toLocaleString() + ' tests)'));
    sel.append(h('option', { value: '*' }, 'All units mixed together (not usually wanted)'));
    sel.value = keep && [...sel.options].some(o => o.value === keep) ? keep : sel.options[0].value;
  }
  render();
}

/* ================= showing the results ================= */
function render() {
  const P = PARSED; if (!P) return;
  const capRaw = $('#capMin').value.trim(); const cap = capRaw === '' ? 0 : parseFloat(capRaw);
  if (capRaw !== '' && !(cap >= 0)) { showError(new Error('"Leave out anything longer than" needs a number of minutes, like 60. Leave it empty to count everything.')); return; }
  clearError();
  const multi = P.units.length > 1, selVal = multi ? $('#unitSel').value : '*';
  const rows = multi && selVal !== '*' ? P.rows.filter(r => 'u:' + r.unit === selVal) : P.rows;
  const unitName = multi ? (selVal === '*' ? 'all units mixed together' : selVal.slice(2)) : (P.units.length === 1 ? P.units[0] : '');
  // read info
  const skipHtml = P.skips.length ? '<div class="warnbox"><b>' + plural(P.skips.length, 'row') + ' could not be used</b> and ' + (P.skips.length === 1 ? 'was' : 'were') + ' skipped. First ones: <ul style="margin:4px 0 0 18px;padding:0">' + P.skips.slice(0, 6).map(s => '<li>row ' + s.no + ' - ' + esc(s.why) + '</li>').join('') + (P.skips.length > 6 ? '<li>...and ' + (P.skips.length - 6).toLocaleString() + ' more (they are all in the Excel download and the log)</li>' : '') + '</ul></div>' : '';
  $('#readInfo').innerHTML = '<div class="' + (P.rows.length ? 'okbox' : 'warnbox') + '">' + (P.rows.length ? plural(P.rows.length, 'test row') + ' read' + (multi ? ' from ' + plural(P.units.length, 'test unit') : '') + '.' : 'No usable test rows were found. Check the column choices above, and whether row 1 is a header.') + '</div>' + skipHtml;
  if (!rows.length) { $('#resCard').hidden = true; SHOWN = null; return; }
  const R = work(rows, cap); const [first, last] = spanOf(R._stamps); R.first = first; R.last = last;
  const byUnit = P.units.length > 1 ? P.units.map(u => { const w = work(P.rows.filter(r => r.unit === u), cap); const [a, b] = spanOf(w._stamps); return { unit: u, w, a, b }; }) : [];
  SHOWN = { P, R, cap, unitName, selVal, byUnit, file: ts.tbl.name, sheet: ts.sheet.name };
  $('#resCard').hidden = false;
  $('#unitNote').innerHTML = unitName ? '<div class="okbox">Showing: <b>' + esc(unitName) + '</b>' + (multi && selVal === '*' ? '. The tests of different units are mixed here, so cable-to-cable times may overlap. Pick one unit above for its own numbers.' : '') + '</div>' : '';
  const s = (big, label, sub) => '<div class="stat"><b>' + esc(big) + '</b><span class="lab">' + esc(label) + (sub ? '<br>' + esc(sub) : '') + '</span></div>';
  $('#stats').innerHTML = s(R.tests.toLocaleString(), 'tests used') + s(R.cables.length.toLocaleString(), 'cables') +
    s(fmtMin(R.avgCable), 'to do one cable (average)', R.avgCable == null ? '' : '= ' + fmtDur(R.avgCable)) + s(fmtMin(R.avgBetween), 'between one cable and the next', R.avgBetween == null ? '' : '= ' + fmtDur(R.avgBetween));
  const notes = [];
  if (R.avgCable == null) notes.push('Every cable was tested only once' + (R.dOver ? ' or took longer than the limit' : '') + ', so there is no time to do a cable to measure. A cable needs at least two tests.');
  else if (R.dOne) notes.push(plural(R.dOne, 'cable') + ' had only one test, so ' + (R.dOne === 1 ? 'its' : 'their') + ' time cannot be measured. ' + (R.dOne === 1 ? 'It is' : 'They are') + ' not in the average.');
  if (R.avgBetween == null && R.cables.length > 1) notes.push('No cable-to-cable gap could be counted (they overlap or are over the limit).');
  if (R.cables.length === 1) notes.push('Only one cable was found, so there is no cable-to-cable time.');
  if (cap) notes.push('Left out because they were longer than ' + cap + ' min: ' + plural(R.dOver, 'cable') + ' (time to do it) and ' + plural(R.bIgnored, 'cable-to-cable gap') + '.');
  if (R.bOver) notes.push(plural(R.bOver, 'cable') + ' started before the cable before it had finished (overlap) - not counted in the cable-to-cable average.');
  $('#noGapNote').innerHTML = notes.map(n => '<div class="muted">' + esc(n) + '</div>').join('');
  const T = tables(SHOWN, true), F = tables(SHOWN, false), nw = { 3: () => 'nw', 4: () => 'nw', 6: () => 'nw' };
  renderTable($('#cableTbl'), T.cable.h, T.cable.rows, { classes: nw, save: { headers: F.cable.h, rows: F.cable.rows, name: 'By cable' } });
  renderTable($('#betweenTbl'), T.between.h, T.between.rows, { classes: { 2: () => 'nw', 3: () => 'nw', 5: () => 'nw' }, save: { headers: F.between.h, rows: F.between.rows, name: 'Between cables' } });
  RT.hide(2, !byUnit.length); RT.select(0);
  if (byUnit.length) renderTable($('#unitTbl'), T.unit.h, T.unit.rows, { classes: { 5: () => 'nw', 6: () => 'nw' }, save: { headers: F.unit.h, rows: F.unit.rows, name: 'By unit' } });
}

/* the results have tabs: the time to do each cable, the time between cables, and (with more than one test unit) all the units side by side. The totals stay above them. */
const RT = TT.tabs.make([{ label: 'Time to do each cable', node: $('#cableBox') }, { label: 'Time from one cable to the next', node: $('#betweenBox') }, { label: 'All test units', node: $('#unitBlock') }], { label: 'Results' });
$('#resTabs').replaceWith(RT.el);
/* the tables, as arrays - the screen and the Excel file use the same ones */
function tables(S, text) {   // text = true: times as short text for the screen; false: real Excel dates for the file
  const R = S.R; const D = text ? fmtStamp : asDate;
  const cable = { h: ['Cable ID', 'Tests', 'Connectors', 'Started', 'Finished', 'Minutes to do the cable', 'Note'],
    rows: R.cables.map(c => [c.id, c.tests, c.conns || null, D(c.first), D(c.last), r2(c.mins), c.note]) };
  const between = { h: ['From cable', 'To cable', 'From cable ended', 'To cable started', 'Minutes between', 'Note'], rows: R.between.map(b => [b.from, b.to, D(b.ended), D(b.started), r2(b.mins), b.note]) };
  const unit = { h: ['Test unit', 'Tests', 'Cables', 'Average minutes to do a cable', 'Average minutes between cables', 'First test', 'Last test'],
    rows: S.byUnit.map(u => [u.unit, u.w.tests, u.w.cables.length, r2(u.w.avgCable), r2(u.w.avgBetween), D(u.a), D(u.b)]) };
  const skipped = { h: ['Sheet row', 'Why it was skipped'], rows: S.P.skips.map(k => [k.no, k.why]) };
  const colTxt = k => { const j = S.P.ci[k]; return j < 0 ? '(none)' : colLetter(j) + (ts.hasHeader && ts.sheet.rows[0] && !isBlank(ts.sheet.rows[0][j]) ? ' - ' + cellText(ts.sheet.rows[0][j]) : ''); };
  const summary = { h: ['Item', 'Value'], rows: [
    ['Source file', S.file], ['Sheet', S.sheet], ['Test unit shown', S.unitName || '(no serial number column)'],
    ['Date column', colTxt('date')], ['Time column', colTxt('time')], ['Cable ID column', colTxt('cable')], ['Connector column', colTxt('conn')], ['Unit serial column', colTxt('unit')],
    ['Leave out anything longer than (min)', S.cap || 'no limit'], ['', ''],
    ['Tests used', R.tests], ['Rows skipped (whole file)', S.P.skips.length], ['Cables', R.cables.length],
    ['Average minutes to do a cable (first test to last test)', r2(R.avgCable)], ['Cables counted', R.dN], ['Cables with one test (not counted)', R.dOne], ['Cables over the limit (not counted)', R.dOver],
    ['Shortest cable (min)', r2(R.dMin)], ['Longest cable (min)', r2(R.dMax)],
    ['Average minutes between cables', r2(R.avgBetween)], ['Cable-to-cable gaps counted', R.bN], ['Cables that overlapped (not counted)', R.bOver], ['Cable-to-cable gaps left out (over the limit)', R.bIgnored],
    ['First test', D(R.first)], ['Last test', D(R.last)]] };
  return { cable, between, unit, skipped, summary };
}

/* ================= download + log ================= */
$('#dlAll').addEventListener('click', safe(async () => {
  const S = SHOWN; if (!S) throw new Error('There are no results to download yet.');
  const T = tables(S, false); const sheets = [{ name: 'Summary', rows: [T.summary.h, ...T.summary.rows], header: true, freeze: true }];
  sheets.push({ name: 'By cable', rows: reorderRows('t.By cable', [T.cable.h, ...T.cable.rows]), header: true, freeze: true, filter: true });
  sheets.push({ name: 'Between cables', rows: reorderRows('t.Between cables', [T.between.h, ...T.between.rows]), header: true, freeze: true, filter: true });
  if (S.byUnit.length) sheets.push({ name: 'By unit', rows: reorderRows('t.By unit', [T.unit.h, ...T.unit.rows]), header: true, freeze: true });
  if (S.P.skips.length) sheets.push({ name: 'Skipped rows', rows: [T.skipped.h, ...T.skipped.rows], header: true, freeze: true });
  const log = new RunLog(APP.name, APP.ver);
  log.head('Input'); log.add('File: ' + S.file + ' / sheet "' + S.sheet + '"'); for (const [a, b] of T.summary.rows.slice(2, 9)) log.add(a + ': ' + cellText(b));
  log.head('Rows'); log.add('Test rows used: ' + S.P.rows.length + ' | rows skipped: ' + S.P.skips.length);
  S.P.skips.slice(0, 20000).forEach(k => log.add('   skipped row ' + k.no + ': ' + k.why));
  log.head('Results for: ' + (S.unitName || 'all rows')); for (const [a, b] of T.summary.rows.slice(10)) if (a) log.add(a + ': ' + cellText(b));
  log.head('Each cable'); T.cable.rows.slice(0, 20000).forEach(r => log.add(cellText(r[0]) + ': ' + r[1] + ' test(s), started ' + cellText(r[3]) + ', finished ' + cellText(r[4]) + ', ' + (r[5] == null ? 'no time counted' + (r[6] ? ' (' + r[6] + ')' : '') : r[5] + ' min to do the cable')));
  if (S.byUnit.length) { log.head('Each test unit'); T.unit.rows.forEach(r => log.add(cellText(r[0]) + ': ' + r[1] + ' tests, ' + r[2] + ' cables, to do a cable ' + (r[3] == null ? '-' : r[3] + ' min') + ', between cables ' + (r[4] == null ? '-' : r[4] + ' min'))); }
  logCtl.set(log, 'Test_Time_Averages');
  saveWithLog(await writeXlsx(sheets), NB.get(), logCtl);
}));
