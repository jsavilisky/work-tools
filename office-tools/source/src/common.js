'use strict';
/*tt:js*/
const TT={
rf:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12a8 8 0 1 1-2.7-6"/><path d="M20 4v5h-5"/></svg>',
/* a Refresh button; onclick is what it does */
btn(onclick,label,title){const b=document.createElement('button');b.type='button';b.className='tt-refresh';b.innerHTML=TT.rf+'<span>'+(label||'Refresh')+'</span>';if(title)b.title=title;b.onclick=onclick;return b},
/* asks a question in a box on top of the page; resolves true for the OK button, false for Cancel, Esc or a click outside */
ask(title,msg,ok){return new Promise(res=>{const d=document.createElement('div');d.className='tt-ask';d.innerHTML='<div class="box" role="alertdialog" aria-modal="true"><h3></h3><p></p><div class="row"><button type="button" class="c">Cancel</button><button type="button" class="pri o"></button></div></div>';
d.querySelector('h3').textContent=title;d.querySelector('p').textContent=msg;const o=d.querySelector('.o');o.textContent=ok||'OK';
const kd=e=>{if(e.key==='Escape'){e.preventDefault();e.stopPropagation();done(false)}},done=v=>{document.removeEventListener('keydown',kd,true);d.remove();res(v)};
d.querySelector('.c').onclick=()=>done(false);o.onclick=()=>done(true);d.onclick=e=>{if(e.target===d)done(false)};
document.addEventListener('keydown',kd,true);document.body.append(d);d.querySelector('.c').focus()})},
/* waits (up to ms) until isBusy() says the job has really stopped */
async stopped(isBusy,ms){for(let t=0;t<(ms||15000)/50&&isBusy();t++)await new Promise(r=>setTimeout(r,50))}
};
/*/tt:js*/
/* ====================== basic helpers ====================== */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
function h(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  if (attrs) for (const [k, v] of Object.entries(attrs)) {
    if (v === false || v == null) continue;
    if (k === 'class') e.className = v;
    else if (k === 'html') e.innerHTML = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (v === true) e.setAttribute(k, '');
    else e.setAttribute(k, v);
  }
  for (const c of kids.flat(3)) { if (c == null || c === false) continue; e.append(c.nodeType ? c : document.createTextNode(String(c))); }
  return e;
}
function esc(s) { return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); }
const tick = () => new Promise(r => setTimeout(r, 0));
const pad2 = n => String(n).padStart(2, '0');
function stamp(d = new Date()) { return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()) + ' ' + pad2(d.getHours()) + ':' + pad2(d.getMinutes()) + ':' + pad2(d.getSeconds()); }
function fileStamp(d = new Date()) { return d.getFullYear() + pad2(d.getMonth() + 1) + pad2(d.getDate()) + '_' + pad2(d.getHours()) + pad2(d.getMinutes()) + pad2(d.getSeconds()); }
function fmtBytes(n) { if (n < 1024) return n + ' B'; if (n < 1048576) return (n / 1024).toFixed(1) + ' KB'; if (n < 1073741824) return (n / 1048576).toFixed(1) + ' MB'; return (n / 1073741824).toFixed(2) + ' GB'; }
function plural(n, w, p) { return n + ' ' + (n === 1 ? w : (p || w + 's')); }
function stripExt(name) { return name.replace(/\.[^./\\]+$/, ''); }
function extOf(name) { const m = /\.([^./\\]+)$/.exec(name); return m ? m[1].toLowerCase() : ''; }
function naturalCompare(a, b) { return String(a).localeCompare(String(b), undefined, { numeric: true, sensitivity: 'base' }); }
const WIN_RESERVED = /^(con|prn|aux|nul|com[1-9]|lpt[1-9])$/i;
function safeFileName(s, fallback = 'file') {
  s = String(s).replace(/[\\/:*?"<>|\u0000-\u001f]/g, '_').replace(/\s+/g, ' ').trim().replace(/[. ]+$/, '');
  if (s.length > 100) s = s.slice(0, 100).trim();
  if (!s) s = fallback;
  if (WIN_RESERVED.test(s)) s = '_' + s;
  return s;
}
function uniqueName(name, used, sep = '_') { // used: Set of lower-case names
  let n = name, i = 2; const m = /^(.*?)(\.[^.]+)?$/.exec(name); const base = m[1], ext = m[2] || '';
  while (used.has(n.toLowerCase())) { n = base + sep + i + ext; i++; }
  used.add(n.toLowerCase()); return n;
}

/* ====================== columns ====================== */
function colLetter(i) { let s = '', n = i + 1; while (n > 0) { const m = (n - 1) % 26; s = String.fromCharCode(65 + m) + s; n = Math.floor((n - 1) / 26); } return s; }
function colIndex(L) { L = String(L).trim().toUpperCase(); if (!/^[A-Z]{1,3}$/.test(L)) return -1; let n = 0; for (const ch of L) n = n * 26 + (ch.charCodeAt(0) - 64); return n - 1; }
function parseColList(str) { // "A,C,E-G" -> [0,2,4,5,6]
  const out = [];
  for (const part of String(str).split(/[,;\s]+/).filter(Boolean)) {
    const m = part.split('-');
    if (m.length === 2) { const a = colIndex(m[0]), b = colIndex(m[1]); if (a < 0 || b < 0) throw new Error('Bad column range: ' + part); for (let i = Math.min(a, b); i <= Math.max(a, b); i++) out.push(i); }
    else { const a = colIndex(part); if (a < 0) throw new Error('Bad column: "' + part + '" (use letters like A, C, E-G)'); out.push(a); }
  }
  return [...new Set(out)];
}

/* ====================== value formatting ====================== */
function fmtDate(d) {
  const y = d.getUTCFullYear(), H = d.getUTCHours(), M = d.getUTCMinutes(), S = d.getUTCSeconds();
  if (y === 1899) return pad2(H) + ':' + pad2(M) + ':' + pad2(S);
  return y + '-' + pad2(d.getUTCMonth() + 1) + '-' + pad2(d.getUTCDate()) + ((H || M || S) ? ' ' + pad2(H) + ':' + pad2(M) + ':' + pad2(S) : '');
}
function numText(n) { if (!isFinite(n)) return String(n); return String(Number(n.toPrecision(15))); }
function cellText(v) { if (v == null) return ''; if (v instanceof Date) return fmtDate(v); if (typeof v === 'number') return numText(v); if (typeof v === 'boolean') return v ? 'TRUE' : 'FALSE'; return String(v); }
function isBlank(v) { return v == null || (typeof v === 'string' && v.trim() === ''); }
function makeNormalizer(o) { // {trim, ci, seps, zeros}
  return v => {
    let s = cellText(v);
    if (o.trim !== false) s = s.replace(/[\u00A0\u2007\u202F]/g, ' ').replace(/[\u200B-\u200D\uFEFF]/g, '').replace(/\s+/g, ' ').trim();
    if (o.seps) s = s.replace(/[\s\-_.\/\\]+/g, '-');
    if (o.zeros) s = s.replace(/^0+(?=\d)/, '');
    if (o.ci !== false) s = s.toLowerCase();
    return s;
  };
}

/* ====================== messages / errors ====================== */
function showError(e) {
  const msg = (e && e.message) ? e.message : String(e);
  console.error(e);
  let bar = $('#errbar'); if (!bar) return alert(msg);
  bar.hidden = false; bar.className = 'errbar'; bar.innerHTML = ''; bar.append(h('button', { class: 'small', onclick: () => { bar.hidden = true; } }, 'Close'), '⚠ ' + msg);
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
function showNote(msg) { // a calm message (not an error), in the same bar
  const bar = $('#errbar'); if (!bar) return;
  bar.hidden = false; bar.className = 'errbar note'; bar.innerHTML = ''; bar.append(h('button', { class: 'small', onclick: () => { bar.hidden = true; } }, 'Close'), msg);
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
function clearError() { const bar = $('#errbar'); if (bar) bar.hidden = true; }
window.addEventListener('error', ev => showError(ev.error || ev.message));
window.addEventListener('unhandledrejection', ev => showError(ev.reason));
function safe(fn) { return async (...a) => { try { clearError(); return await fn(...a); } catch (e) { Progress.reset(); if (e instanceof Stopped) showNote(e.message); else showError(e); } }; }

/* ====================== downloads & log ====================== */
function downloadBlob(blob, name) {
  const a = document.createElement('a'); const url = URL.createObjectURL(blob);
  a.href = url; a.download = name; document.body.appendChild(a); a.click();
  setTimeout(() => { a.remove(); URL.revokeObjectURL(url); }, 5000);
}
class RunLog {
  constructor(tool, ver) {
    this.lines = []; this.tool = tool; this.ver = ver;
    this.add('='.repeat(64)); this.add(tool + ' v' + ver + ' - run log'); this.add('Run started: ' + stamp()); this.add('='.repeat(64));
  }
  add(s = '') { this.lines.push(String(s)); return this; }
  head(s) { this.add(''); this.add('--- ' + s + ' ---'); return this; }
  text() { return this.lines.join('\r\n') + '\r\n'; }
  blob() { return new Blob(['\uFEFF' + this.text()], { type: 'text/plain;charset=utf-8' }); }
}
function logBox(root) { // adds the auto-log checkbox + manual log button; returns controller
  const chk = h('input', { type: 'checkbox', id: 'autoLog' }); chk.checked = true;
  const btn = h('button', { class: 'small' }, 'Download log of last run');
  const ctl = { lastLog: null, lastName: 'run', chk, btn };
  btn.disabled = true;
  btn.addEventListener('click', () => { if (ctl.lastLog) downloadBlob(ctl.lastLog.blob(), ctl.lastName + '_log_' + fileStamp() + '.txt'); });
  root.append(h('div', { class: 'logbox' }, h('label', { class: 'chk' }, chk, ' Also download a change log (.txt) every time I download results'), ' ', btn,
    h('div', { class: 'muted' }, 'The log lists what was read, which options were used, and what was changed.')));
  ctl.set = (log, name) => { ctl.lastLog = log; ctl.lastName = name || 'run'; btn.disabled = false; };
  return ctl;
}
function saveWithLog(blob, name, ctl) {
  downloadBlob(blob, name);
  if (ctl && ctl.lastLog && ctl.chk.checked) setTimeout(() => downloadBlob(ctl.lastLog.blob(), stripExt(name) + '_log.txt'), 500);
}
async function copyText(text) {
  try { await navigator.clipboard.writeText(text); }
  catch (e) { const t = h('textarea', { style: 'position:fixed;left:-999px' }); t.value = text; document.body.append(t); t.select(); document.execCommand('copy'); t.remove(); }
}
/* Progress: bar + "x of y" text + percent + time left + Stop button; keeps the screen awake while it runs.
   Stop works by making the next set() throw Stopped; safe() catches it and says nothing was saved. */
class Stopped extends Error { constructor() { super('Stopped. Nothing was saved or changed.'); this.name = 'Stopped'; } }
function fmtLeft(s) { s = Math.round(s); return s < 90 ? 'about ' + s + ' s left' : s < 5400 ? 'about ' + Math.round(s / 60) + ' min left' : 'about ' + Math.floor(s / 3600) + ' h ' + Math.round(s % 3600 / 60) + ' min left'; }
class Progress {
  constructor(root) {
    this.txt = h('div', { class: 'muted pg-text' }); this.bar = h('div', { class: 'bar' }, h('i'));
    this.stopBtn = h('button', { class: 'small pg-stop', type: 'button' }, 'Stop');
    this.el = h('div', { class: 'pg', hidden: true }, this.txt, h('div', { class: 'pg-row' }, this.bar, this.stopBtn));
    this.stopped = false; this.t0 = 0; this.wl = null; this.base = '';
    this.stopBtn.addEventListener('click', () => { this.stopped = true; this.stopBtn.disabled = true; this.txt.textContent = 'Stopping ...'; });
    root.append(this.el); Progress.all.push(this);
  }
  set(frac, text) {
    if (this.stopped) throw new Stopped();
    const now = performance.now();
    if (this.el.hidden) { this.el.hidden = false; this.t0 = now; this.stopBtn.disabled = false; this.hold(); }
    frac = Math.max(0, Math.min(1, frac)); this.bar.firstChild.style.width = Math.round(frac * 100) + '%';
    if (text != null) this.base = String(text).replace(/\s*\.{3}$/, '');
    let t = this.base;
    if (frac > 0 && frac < 1) { t += ' · ' + Math.floor(frac * 100) + '%'; const el = now - this.t0; if (frac >= 0.02 && el >= 2000) t += ' · ' + fmtLeft(el / frac * (1 - frac) / 1000); }
    this.txt.textContent = t;
  }
  done() { this.el.hidden = true; this.stopped = false; this.release(); }
  hold() { try { navigator.wakeLock.request('screen').then(l => { if (this.el.hidden) l.release().catch(() => { }); else this.wl = l; }).catch(() => { }); } catch (e) { } }
  release() { try { this.wl && this.wl.release().catch(() => { }); } catch (e) { } this.wl = null; }
}
Progress.all = [];
Progress.reset = () => Progress.all.forEach(p => p.done());
function makeTabs(root, defs, onSwitch) {
  const bar = h('div', { class: 'tabs' }); const btns = {};
  defs.forEach(d => { const b = h('button', { onclick: () => sw(d.id) }, d.label); btns[d.id] = b; bar.append(b); });
  function sw(id) { for (const k in btns) btns[k].classList.toggle('on', k === id); onSwitch(id); }
  root.prepend(bar); sw(defs[0].id); return { sw };
}
function makeDrop({ text, accept, multiple, onFiles, folder }) {
  const input = h('input', { type: 'file', hidden: true }); if (accept) input.accept = accept; if (multiple) input.multiple = true;
  if (folder) { input.setAttribute('webkitdirectory', ''); input.multiple = true; }
  const el = h('div', { class: 'drop' }, h('b', null, text || 'Drop files here'), h('div', { class: 'muted' }, 'or click to choose'));
  el.addEventListener('click', () => input.click());
  el.addEventListener('dragover', e => { e.preventDefault(); el.classList.add('over'); });
  el.addEventListener('dragleave', () => el.classList.remove('over'));
  el.addEventListener('drop', e => {
    e.preventDefault(); el.classList.remove('over');
    if (folder) return showError(new Error('Browsers cannot read a dragged-in folder. Click the box and choose the folder instead.'));
    const fs = Array.from(e.dataTransfer.files); if (fs.length) onFiles(multiple ? fs : [fs[0]]);
  });
  input.addEventListener('change', () => { const fs = Array.from(input.files); input.value = ''; if (fs.length) onFiles(fs); });
  el.append(input);
  return { el, input };
}
/* The saved table is the WHOLE table (every row), not only the rows shown on screen. */
function textTable(headers, rows, title) {
  const cl = v => cellText(v).replace(/[\r\n\t]+/g, ' ');
  const w = headers.map(x => cl(x).length);
  for (const r of rows) for (let c = 0; c < w.length; c++) { const n = cl(r[c]).length; if (n > w[c]) w[c] = Math.min(n, 60); }
  const ln = r => headers.map((_, c) => cl(r[c]).padEnd(w[c])).join('  ').trimEnd();
  return [title, 'Date: ' + stamp(), plural(rows.length, 'row') + '.', '', ln(headers), w.map(n => '-'.repeat(n)).join('  '), ...rows.map(ln)].join('\r\n') + '\r\n';
}
function saveBar(headers, rows, name) {
  if (!rows.length) return null;
  const sel = h('select', { 'aria-label': 'File type' }, h('option', { value: 'xlsx' }, 'Excel (.xlsx)'), h('option', { value: 'csv' }, 'CSV (.csv)'), h('option', { value: 'txt' }, 'Text (.txt)'));
  const note = h('span', { class: 'muted' });
  const btn = h('button', { class: 'small', type: 'button' }, 'Download');
  btn.addEventListener('click', safe(async () => {
    const f = sel.value, base = safeFileName(APP.name + '_' + name).replace(/\s+/g, '_') + '_' + fileStamp(); btn.disabled = true;
    try {
      if (f === 'xlsx') downloadBlob(await writeXlsx([{ name, rows: [headers, ...rows], header: true, freeze: true, filter: true }]), base + '.xlsx');
      else if (f === 'csv') downloadBlob(csvBlob([headers, ...rows]), base + '.csv');
      else downloadBlob(new Blob(['﻿' + textTable(headers, rows, APP.name + ' v' + APP.ver + ' - ' + name)], { type: 'text/plain;charset=utf-8' }), base + '.txt');
    } finally { btn.disabled = false; }
    note.textContent = 'Saved ' + plural(rows.length, 'row') + ' as ' + base + '.' + f + '. Nothing was changed.';
  }));
  return h('div', { class: 'savebar' }, h('label', null, 'Save this table as ', sel), btn, note);
}
function renderTable(root, headers, rows, opts = {}) { // opts.save = false (no save bar) or {headers, rows, name} to save something other than what is shown
  const max = opts.max || 1000; const cls = opts.classes || {};
  const shown = rows.slice(0, max);
  let html = '<div class="tbl-wrap"><table class="t"><thead><tr>' + headers.map(x => '<th>' + esc(x) + '</th>').join('') + '</tr></thead><tbody>';
  for (const r of shown) html += '<tr>' + r.map((c, i) => { const k = cls[i] ? cls[i](c, r) : ''; return '<td' + (k ? ' class="' + k + '"' : '') + '>' + esc(cellText(c)) + '</td>'; }).join('') + '</tr>';
  html += '</tbody></table></div>';
  if (rows.length > max) html += '<div class="muted">Showing the first ' + max.toLocaleString() + ' of ' + rows.length.toLocaleString() + ' rows - the download has everything.</div>';
  if (!rows.length) html = '<div class="muted">Nothing to show.</div>';
  root.innerHTML = html;
  if (opts.save !== false) { const sv = opts.save || { headers, rows, name: opts.name || 'Table' }; const bar = saveBar(sv.headers, sv.rows, sv.name); if (bar) root.prepend(bar); }
}

/* ====================== CSV ====================== */
function parseCSV(text, delim) {
  if (text.charCodeAt(0) === 0xFEFF) text = text.slice(1);
  if (!delim) {
    const first = text.split(/\r?\n/, 1)[0] || ''; let best = ',', bc = 0;
    for (const d of [',', ';', '\t', '|']) { const c = first.split(d).length - 1; if (c > bc) { bc = c; best = d; } }
    delim = best;
  }
  const rows = []; let row = [], field = '', inQ = false, i = 0; const n = text.length;
  const pushField = () => { row.push(field === '' ? null : field); field = ''; };
  while (i < n) {
    const ch = text[i];
    if (inQ) { if (ch === '"') { if (text[i + 1] === '"') { field += '"'; i += 2; continue; } inQ = false; i++; continue; } field += ch; i++; continue; }
    if (ch === '"' && field === '') { inQ = true; i++; continue; }
    if (ch === delim) { pushField(); i++; continue; }
    if (ch === '\r') { if (text[i + 1] === '\n') i++; pushField(); rows.push(row); row = []; i++; continue; }
    if (ch === '\n') { pushField(); rows.push(row); row = []; i++; continue; }
    field += ch; i++;
  }
  if (field !== '' || row.length) { pushField(); rows.push(row); }
  return rows;
}
function toCSV(rows, delim = ',') {
  const q = v => { const s = cellText(v); return (s.includes(delim) || s.includes('"') || s.includes('\n') || s.includes('\r')) ? '"' + s.replace(/"/g, '""') + '"' : s; };
  return rows.map(r => r.map(q).join(delim)).join('\r\n') + '\r\n';
}
function csvBlob(rows) { return new Blob(['\uFEFF' + toCSV(rows)], { type: 'text/csv;charset=utf-8' }); }

/* ====================== XLSX reader (no external library besides JSZip) ====================== */
const BUILTIN_DATE_FMT = new Set([14, 15, 16, 17, 18, 19, 20, 21, 22, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 45, 46, 47, 50, 51, 52, 53, 54, 55, 56, 57, 58]);
function isDateFormatCode(code) {
  if (!code) return false;
  let c = code.replace(/"[^"]*"/g, '').replace(/\[[^\]]*\]/g, '').replace(/\\./g, '').replace(/_./g, '').split(';')[0];
  if (/^\s*general\s*$/i.test(c)) return false;
  return /[ydhsm]/i.test(c);
}
function serialToDate(serial, date1904) {
  if (date1904) serial += 1462;
  const ms = Math.round((serial - 25569) * 86400000 / 1000) * 1000;
  return new Date(ms);
}
function dateToSerial(d) { return Math.round((d.getTime() / 86400000 + 25569) * 1e9) / 1e9; }
function siText(si) {
  let s = '';
  for (const ch of si.children) {
    const n = ch.localName;
    if (n === 't') s += ch.textContent;
    else if (n === 'r') for (const t of ch.children) if (t.localName === 't') s += t.textContent;
  }
  return s;
}
function childNamed(el, name) { for (const c of el.children) if (c.localName === name) return c; return null; }
async function readXlsx(ab) {
  let zip;
  try { zip = await JSZip.loadAsync(ab); } catch (e) { throw new Error('That file is not a valid .xlsx workbook (it could be damaged, password protected, or an old .xls file).'); }
  const getXml = async p => { const f = zip.file(p); if (!f) return null; return new DOMParser().parseFromString(await f.async('string'), 'application/xml'); };
  const wb = await getXml('xl/workbook.xml');
  if (!wb) throw new Error('That file does not look like an Excel workbook (xl/workbook.xml is missing).');
  const rels = await getXml('xl/_rels/workbook.xml.rels');
  const relMap = {};
  if (rels) for (const r of rels.getElementsByTagNameNS('*', 'Relationship')) relMap[r.getAttribute('Id')] = r.getAttribute('Target');
  const wbPr = wb.getElementsByTagNameNS('*', 'workbookPr')[0];
  const date1904 = !!(wbPr && /^(1|true)$/i.test(wbPr.getAttribute('date1904') || ''));
  const shared = []; const ssx = await getXml('xl/sharedStrings.xml');
  if (ssx) for (const si of ssx.getElementsByTagNameNS('*', 'si')) shared.push(siText(si));
  const dateXf = []; const stx = await getXml('xl/styles.xml');
  if (stx) {
    const fmts = {};
    for (const nf of stx.getElementsByTagNameNS('*', 'numFmt')) fmts[nf.getAttribute('numFmtId')] = nf.getAttribute('formatCode');
    const cx = stx.getElementsByTagNameNS('*', 'cellXfs')[0];
    if (cx) for (const xf of cx.children) { const id = parseInt(xf.getAttribute('numFmtId') || '0', 10); dateXf.push(BUILTIN_DATE_FMT.has(id) || isDateFormatCode(fmts[id])); }
  }
  const RNS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships';
  const sheets = [];
  for (const sh of wb.getElementsByTagNameNS('*', 'sheet')) {
    const name = sh.getAttribute('name'); const rid = sh.getAttributeNS(RNS, 'id') || sh.getAttribute('r:id');
    let target = relMap[rid]; if (!target) continue;
    const path = target.startsWith('/') ? target.slice(1) : 'xl/' + target.replace(/^\.\//, '');
    const sx = await getXml(path); if (!sx || !sx.getElementsByTagNameNS('*', 'sheetData')[0]) continue;
    const rows = []; let maxC = 0;
    for (const rowEl of sx.getElementsByTagNameNS('*', 'row')) {
      const rAttr = rowEl.getAttribute('r'); const rIdx = rAttr ? parseInt(rAttr, 10) - 1 : rows.length; let auto = 0;
      for (const c of rowEl.children) {
        if (c.localName !== 'c') continue;
        const ref = c.getAttribute('r'); let ci;
        if (ref) { const m = /^([A-Z]+)/.exec(ref); ci = colIndex(m[1]); } else ci = auto;
        auto = ci + 1;
        const t = c.getAttribute('t'), s = c.getAttribute('s'); let v = null;
        if (t === 'inlineStr') { const is = childNamed(c, 'is'); v = is ? siText(is) : ''; }
        else {
          const vEl = childNamed(c, 'v');
          if (vEl) {
            const raw = vEl.textContent;
            if (t === 's') v = shared[parseInt(raw, 10)];
            else if (t === 'str' || t === 'e') v = raw;
            else if (t === 'b') v = raw === '1';
            else { const n = parseFloat(raw); v = isNaN(n) ? raw : ((s != null && dateXf[+s]) ? serialToDate(n, date1904) : n); }
          }
        }
        if (v === null || v === undefined || v === '') continue;
        (rows[rIdx] || (rows[rIdx] = []))[ci] = v; if (ci + 1 > maxC) maxC = ci + 1;
      }
    }
    let last = rows.length - 1; while (last >= 0 && !rows[last]) last--; rows.length = last + 1;
    for (let i = 0; i < rows.length; i++) { const r = rows[i] || []; const o = new Array(maxC); for (let j = 0; j < maxC; j++) o[j] = r[j] === undefined ? null : r[j]; rows[i] = o; }
    sheets.push({ name, rows, width: maxC, hidden: /hidden/i.test(sh.getAttribute('state') || '') });
  }
  if (!sheets.length) throw new Error('No worksheets could be read from that workbook.');
  return { sheets };
}
async function loadTable(file) {
  const ext = extOf(file.name);
  if (ext === 'xls') throw new Error('"' + file.name + '" is an old .xls file. Open it in Excel, choose Save As > Excel Workbook (.xlsx), then load the new file.');
  if (['xlsx', 'xlsm', 'xltx', 'xltm'].includes(ext)) { const wb = await readXlsx(await file.arrayBuffer()); return { name: file.name, kind: 'xlsx', sheets: wb.sheets }; }
  const text = await file.text(); let rows;
  if (ext === 'txt') rows = text.replace(/^\uFEFF/, '').split(/\r?\n/).map(l => l.includes('\t') ? l.split('\t').map(x => x === '' ? null : x) : [l === '' ? null : l]);
  else rows = parseCSV(text, ext === 'tsv' ? '\t' : null);
  let last = rows.length - 1; while (last >= 0 && rows[last].every(x => x == null)) last--; rows.length = last + 1;
  const width = rows.reduce((m, r) => Math.max(m, r.length), 0);
  for (const r of rows) while (r.length < width) r.push(null);
  return { name: file.name, kind: 'csv', sheets: [{ name: stripExt(file.name), rows, width }] };
}

/* ====================== XLSX writer ====================== */
function xmlEsc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function xmlClean(s) { return s.replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\uFFFE\uFFFF]/g, ''); }
function safeSheetName(name, used) {
  let n = String(name == null ? 'Sheet' : name).replace(/[\[\]:*?\/\\]/g, '_').replace(/^'+|'+$/g, '').trim() || 'Sheet';
  n = n.slice(0, 31); let base = n, i = 2;
  while (used.has(n.toLowerCase())) { const suf = ' (' + i + ')'; n = base.slice(0, 31 - suf.length) + suf; i++; }
  used.add(n.toLowerCase()); return n;
}
const STYLE_IDX = { hdr: 1, date: 2, datetime: 3, time: 4, warn: 5, bad: 6, ok: 7 };
function stylesXml() {
  return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">' +
    '<numFmts count="3"><numFmt numFmtId="164" formatCode="yyyy\\-mm\\-dd"/><numFmt numFmtId="165" formatCode="yyyy\\-mm\\-dd\\ hh:mm:ss"/><numFmt numFmtId="166" formatCode="hh:mm:ss"/></numFmts>' +
    '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts>' +
    '<fills count="6"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>' +
    '<fill><patternFill patternType="solid"><fgColor rgb="FFFFD9B0"/><bgColor indexed="64"/></patternFill></fill>' +
    '<fill><patternFill patternType="solid"><fgColor rgb="FFFFF2CC"/><bgColor indexed="64"/></patternFill></fill>' +
    '<fill><patternFill patternType="solid"><fgColor rgb="FFFFC7CE"/><bgColor indexed="64"/></patternFill></fill>' +
    '<fill><patternFill patternType="solid"><fgColor rgb="FFC6EFCE"/><bgColor indexed="64"/></patternFill></fill></fills>' +
    '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>' +
    '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>' +
    '<cellXfs count="8"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>' +
    '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>' +
    '<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>' +
    '<xf numFmtId="165" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>' +
    '<xf numFmtId="166" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>' +
    '<xf numFmtId="0" fontId="0" fillId="3" borderId="0" xfId="0" applyFill="1"/>' +
    '<xf numFmtId="0" fontId="0" fillId="4" borderId="0" xfId="0" applyFill="1"/>' +
    '<xf numFmtId="0" fontId="0" fillId="5" borderId="0" xfId="0" applyFill="1"/></cellXfs>' +
    '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>';
}
function sheetXml(sh) {
  const rows = sh.rows; const nR = rows.length; let nC = 0;
  for (const r of rows) if (r.length > nC) nC = r.length;
  if (nR > 1048576) throw new Error('Too many rows for one Excel sheet (' + nR.toLocaleString() + '). Excel allows 1,048,576. Choose CSV output instead.');
  if (nC > 16384) throw new Error('Too many columns for one Excel sheet (' + nC + ').');
  const widths = sh.widths || (() => {
    const w = new Array(nC).fill(8); const lim = Math.min(nR, 300);
    for (let i = 0; i < lim; i++) { const r = rows[i]; for (let j = 0; j < r.length; j++) { let v = r[j]; if (v && typeof v === 'object' && !(v instanceof Date)) v = v.v; const len = cellText(v).split('\n').reduce((m, x) => Math.max(m, x.length), 0) + 2; if (len > w[j]) w[j] = len; } }
    return w.map(x => Math.min(60, x));
  })();
  let x = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">';
  x += '<dimension ref="A1:' + colLetter(Math.max(nC, 1) - 1) + Math.max(nR, 1) + '"/>';
  x += '<sheetViews><sheetView workbookViewId="0"' + (sh.tabSelected ? ' tabSelected="1"' : '') + '>' + (sh.freeze ? '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>' : '') + '</sheetView></sheetViews>';
  x += '<sheetFormatPr defaultRowHeight="15"/>';
  if (nC) x += '<cols>' + widths.map((w, i) => '<col min="' + (i + 1) + '" max="' + (i + 1) + '" width="' + w + '" customWidth="1"/>').join('') + '</cols>';
  x += '<sheetData>';
  for (let i = 0; i < nR; i++) {
    const r = rows[i]; let rx = '';
    for (let j = 0; j < r.length; j++) {
      let v = r[j], st = (sh.header && i === 0) ? 1 : 0;
      if (v && typeof v === 'object' && !(v instanceof Date)) { if (v.s && STYLE_IDX[v.s]) st = STYLE_IDX[v.s]; v = v.v; }
      if (v == null || v === '') { if (st) rx += '<c r="' + colLetter(j) + (i + 1) + '" s="' + st + '"/>'; continue; }
      const ref = colLetter(j) + (i + 1);
      if (v instanceof Date) { const ser = dateToSerial(v); const sty = st || (v.getUTCFullYear() === 1899 ? 4 : ((v.getUTCHours() || v.getUTCMinutes() || v.getUTCSeconds()) ? 3 : 2)); rx += '<c r="' + ref + '" s="' + sty + '"><v>' + ser + '</v></c>'; }
      else if (typeof v === 'number') { if (isFinite(v)) rx += '<c r="' + ref + '"' + (st ? ' s="' + st + '"' : '') + '><v>' + v + '</v></c>'; else rx += '<c r="' + ref + '" t="inlineStr"><is><t>' + String(v) + '</t></is></c>'; }
      else if (typeof v === 'boolean') rx += '<c r="' + ref + '" t="b"' + (st ? ' s="' + st + '"' : '') + '><v>' + (v ? 1 : 0) + '</v></c>';
      else { let s = xmlClean(String(v)); if (s.length > 32767) s = s.slice(0, 32767); rx += '<c r="' + ref + '" t="inlineStr"' + (st ? ' s="' + st + '"' : '') + '><is><t xml:space="preserve">' + xmlEsc(s) + '</t></is></c>'; }
    }
    x += '<row r="' + (i + 1) + '">' + rx + '</row>';
  }
  x += '</sheetData>';
  if (sh.filter && nR > 0 && nC > 0) x += '<autoFilter ref="A1:' + colLetter(nC - 1) + nR + '"/>';
  x += '</worksheet>';
  return x;
}
async function writeXlsx(sheets) { // sheets: [{name, rows, header, freeze, filter, widths}]
  const zip = new JSZip(); const used = new Set(); const names = [];
  sheets.forEach((s, i) => { names.push(safeSheetName(s.name, used)); if (i === 0) s.tabSelected = true; });
  zip.file('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>' + sheets.map((_, i) => '<Override PartName="/xl/worksheets/sheet' + (i + 1) + '.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>').join('') + '</Types>');
  zip.file('_rels/.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>');
  zip.file('xl/workbook.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><bookViews><workbookView/></bookViews><sheets>' + names.map((n, i) => '<sheet name="' + xmlEsc(n) + '" sheetId="' + (i + 1) + '" r:id="rId' + (i + 1) + '"/>').join('') + '</sheets></workbook>');
  zip.file('xl/_rels/workbook.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + sheets.map((_, i) => '<Relationship Id="rId' + (i + 1) + '" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet' + (i + 1) + '.xml"/>').join('') + '<Relationship Id="rId' + (sheets.length + 1) + '" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>');
  zip.file('xl/styles.xml', stylesXml());
  sheets.forEach((s, i) => zip.file('xl/worksheets/sheet' + (i + 1) + '.xml', sheetXml(s)));
  return zip.generateAsync({ type: 'blob', compression: 'DEFLATE', mimeType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
}

/* ====================== TableSource: load a workbook, pick sheet + columns ====================== */
class TableSource {
  constructor(root, o) {
    this.o = Object.assign({ cols: [], headerDefault: true, onChange() { }, accept: '.xlsx,.xlsm,.csv,.tsv,.txt', dropText: 'Drop an Excel or CSV file here' }, o);
    this.root = root; this.tbl = null; this.sheetIdx = 0; this.colSel = {}; this.colTxt = {};
    root.classList.add('tsrc');
    this.drop = makeDrop({ text: this.o.dropText, accept: this.o.accept, onFiles: fs => this.load(fs[0]) });
    this.info = h('div', { class: 'muted' });
    this.sheetSel = h('select', { onchange: () => { this.sheetIdx = +this.sheetSel.value; this.buildCols(); this.updateInfo(); this.o.onChange(this); } });
    this.hdrChk = h('input', { type: 'checkbox' }); this.hdrChk.checked = this.o.headerDefault;
    this.hdrChk.addEventListener('change', () => { this.buildCols(); this.o.onChange(this); });
    this.ctl = h('div', { class: 'row', hidden: true }, h('label', null, 'Sheet: ', this.sheetSel), h('label', { class: 'chk' }, this.hdrChk, ' First row is a header'));
    this.colBox = h('div', { class: 'cols' });
    root.append(this.drop.el, this.info, this.ctl, this.colBox);
  }
  async load(file) {
    this.info.textContent = 'Reading ' + file.name + ' ...';
    try {
      const tbl = await loadTable(file); this.tbl = tbl; this.file = file;
      this.sheetSel.innerHTML = '';
      tbl.sheets.forEach((s, i) => this.sheetSel.append(h('option', { value: i }, s.name + ' (' + s.rows.length.toLocaleString() + ' rows)')));
      let first = tbl.sheets.findIndex(s => s.rows.length > 0); if (first < 0) first = 0;
      this.sheetIdx = first; this.sheetSel.value = String(first);
      this.ctl.hidden = false; this.buildCols(); this.updateInfo(); this.o.onChange(this);
    } catch (e) { this.info.textContent = ''; showError(e); }
  }
  updateInfo() { const s = this.sheet; this.info.textContent = s ? this.tbl.name + ' - sheet "' + s.name + '": ' + s.rows.length.toLocaleString() + ' rows x ' + s.width + ' columns' : ''; }
  get sheet() { return this.tbl && this.tbl.sheets[this.sheetIdx]; }
  get loaded() { return !!this.tbl; }
  get hasHeader() { return this.hdrChk.checked; }
  get header() { return (this.hasHeader && this.sheet) ? (this.sheet.rows[0] || []) : []; }
  get dataStart() { return this.hasHeader ? 1 : 0; }
  idx(key) { const s = this.colSel[key]; return (!s || s.value === '') ? -1 : +s.value; }
  buildCols() {
    const s = this.sheet; const old = {}; for (const k in this.colSel) old[k] = this.colSel[k].value;
    this.colBox.innerHTML = ''; this.colSel = {}; this.colTxt = {};
    if (!s) return;
    this.o.cols.forEach((cd, n) => {
      const sel = h('select'); const txt = h('input', { type: 'text', class: 'letter', maxlength: 3, placeholder: 'A' });
      if (cd.optional) sel.append(h('option', { value: '' }, '(none)'));
      for (let j = 0; j < Math.max(s.width, 1); j++) {
        const hd = this.hasHeader ? cellText((s.rows[0] || [])[j]) : cellText((s.rows[0] || [])[j]);
        sel.append(h('option', { value: j }, colLetter(j) + ' - ' + (hd.length > 28 ? hd.slice(0, 28) + '...' : hd || '(empty)')));
      }
      let want = old[cd.key] !== undefined && old[cd.key] !== '' && +old[cd.key] < s.width ? old[cd.key] : (cd.def != null ? String(Math.min(cd.def, s.width - 1)) : (cd.optional ? '' : String(Math.min(n, s.width - 1))));
      if (old[cd.key] === '' && cd.optional) want = '';
      sel.value = want; txt.value = want === '' ? '' : colLetter(+want);
      sel.addEventListener('change', () => { txt.value = sel.value === '' ? '' : colLetter(+sel.value); this.o.onChange(this); });
      txt.addEventListener('input', () => { const i = colIndex(txt.value); if (i >= 0 && i < s.width) { sel.value = String(i); this.o.onChange(this); } });
      this.colSel[cd.key] = sel; this.colTxt[cd.key] = txt;
      this.colBox.append(h('div', { class: 'colpick' }, h('b', null, cd.label), h('div', { class: 'inl' }, sel, h('span', { class: 'muted' }, 'or type'), txt)));
    });
  }
}

/* ====================== ListInput: paste a list OR take a column from a file ====================== */
class ListInput {
  constructor(root, { label }) {
    this.mode = 'paste';
    this.ta = h('textarea', { rows: 7, placeholder: 'One item per line - paste straight from Excel or a document' });
    this.pasteBox = h('div', null, this.ta);
    this.fileBox = h('div'); this.ts = new TableSource(this.fileBox, { cols: [{ key: 'v', label: 'Column to use', def: 0 }] });
    root.append(this.pasteBox, this.fileBox);
    makeTabs(root, [{ id: 'paste', label: 'Paste a list' }, { id: 'file', label: 'From an Excel / CSV file' }], id => { this.mode = id; this.pasteBox.hidden = id !== 'paste'; this.fileBox.hidden = id !== 'file'; });
  }
  items() { // [{raw, loc}]
    const out = [];
    if (this.mode === 'paste') { this.ta.value.split(/\r?\n/).forEach((l, i) => { if (l.trim() !== '') out.push({ raw: l.trim(), loc: 'line ' + (i + 1) }); }); }
    else {
      if (!this.ts.loaded) throw new Error('Load a file for this list first (or switch to the Paste tab).');
      const c = this.ts.idx('v'); const rows = this.ts.sheet.rows;
      for (let i = this.ts.dataStart; i < rows.length; i++) { const v = rows[i][c]; if (!isBlank(v)) out.push({ raw: v, loc: 'row ' + (i + 1) }); }
    }
    return out;
  }
  describe() { return this.mode === 'paste' ? 'pasted list' : (this.ts.loaded ? this.ts.tbl.name + ' / sheet "' + this.ts.sheet.name + '" / column ' + colLetter(this.ts.idx('v')) : 'no file'); }
}

/* ====================== page boot ====================== */
/* ---- Refresh ---- */
const ttBusy = list => (list || Progress.all).some(p => !p.el.hidden);
const ttStopAll = list => (list || Progress.all).forEach(p => { if (!p.el.hidden) p.stopBtn.click(); });
const ttASK = ['Stop and start over?', 'This screen is still working. Refresh stops the job. What it has already done stays done, and everything you picked here is cleared.', 'Stop and refresh'];
/* a program with one screen: Refresh starts the program over, the way it was when it opened */
function ttScreen(title) {
  const host = $('#ttHead'); if (!host) return;
  host.append(h('h2', null, title), TT.btn(async () => {
    if (ttBusy()) { if (!await TT.ask(...ttASK)) return; ttStopAll(); await TT.stopped(() => ttBusy()); }
    location.reload();
  }, 'Refresh', 'Start this program over, the way it was when you opened it.'));
}
/* a tab with its own Refresh: host holds the tab's markup, init() wires it up; Refresh rebuilds only this tab */
function ttTab(host, name, init) {
  const tpl = host.innerHTML, body = h('div', { class: 'tt-body' }); let mine = [];
  const build = () => { const n0 = Progress.all.length; body.innerHTML = tpl; init(); mine = Progress.all.slice(n0); };
  host.innerHTML = '';
  host.append(h('div', { class: 'tt-panelhead' }, h('h2', null, name), TT.btn(async () => {
    if (ttBusy(mine)) { if (!await TT.ask(...ttASK)) return; ttStopAll(mine); await TT.stopped(() => ttBusy(mine)); }
    mine.forEach(p => { const i = Progress.all.indexOf(p); if (i >= 0) Progress.all.splice(i, 1); p.release(); });
    clearError(); build();
  }, 'Refresh', 'Start this tab over. The other tab is not touched.')), body);
  build();
}
function bootCommon() {
  const h1 = $('header.top h1'); if (h1) document.title = h1.textContent + ' v' + (APP && APP.ver);
  if (APP && APP.screen) ttScreen(APP.screen);
}
