const { PDFDocument, StandardFonts, rgb } = PDFLib;
const logCtl = logBox($('#logSlot')); const prog = new Progress($('#prog'));
let curPage = 0, timer = null, PREV = null;

/* ---------------- Code 128 ---------------- */
const C128 = ['212222','222122','222221','121223','121322','131222','122213','122312','132212','221213','221312','231212','112232','122132','122231','113222','123122','123221','223211','221132','221231','213212','223112','312131','311222','321122','321221','312212','322112','322211','212123','212321','232121','111323','131123','131321','112313','132113','132311','211313','231113','231311','112133','112331','132131','113123','113321','133121','313121','211331','231131','213113','213311','213131','311123','311321','331121','312113','312311','332111','314111','221411','431111','111224','111422','121124','121421','141122','141221','112214','112412','122114','122411','142112','142211','241211','221114','413111','241112','134111','111242','121142','121241','114212','124112','124211','411212','421112','421211','212141','214121','412121','111143','111341','131141','114113','114311','411113','411311','113141','114131','311141','411131','211412','211214','211232','2331112'];
function code128(text) {
  let codes;
  if (/^\d+$/.test(text) && text.length >= 4 && text.length % 2 === 0) { codes = [105]; for (let i = 0; i < text.length; i += 2) codes.push(parseInt(text.substr(i, 2), 10)); }
  else { codes = [104]; for (const ch of text) { const c = ch.charCodeAt(0); if (c < 32 || c > 126) throw new Error('character not allowed in Code 128'); codes.push(c - 32); } }
  let sum = codes[0]; for (let i = 1; i < codes.length; i++) sum += codes[i] * i;
  codes.push(sum % 103); codes.push(106);
  const widths = []; for (const c of codes) for (const d of C128[c]) widths.push(+d);
  return { widths, total: widths.reduce((a, b) => a + b, 0), codes };
}

/* ---------------- QR ---------------- */
const qrCache = new Map();
function makeQR(text, ecc) {
  const key = ecc + '|' + text; if (qrCache.has(key)) return qrCache.get(key);
  let res;
  try {
    const q = new QRLib.QRCode(-1, QRLib.ECL[ecc]); q.addData(unescape(encodeURIComponent(text))); q.make();
    const n = q.getModuleCount(); const dark = new Uint8Array(n * n);
    for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) dark[r * n + c] = q.isDark(r, c) ? 1 : 0;
    res = { n, dark };
  } catch (e) { res = { err: 'too much text for a QR code' }; }
  qrCache.set(key, res); return res;
}

/* ---------------- fonts / text ---------------- */
const FONTS = {};
async function initFonts() { const d = await PDFDocument.create(); FONTS.reg = await d.embedFont(StandardFonts.Helvetica); FONTS.bold = await d.embedFont(StandardFonts.HelveticaBold); }
const measure = (t, size, bold) => (bold ? FONTS.bold : FONTS.reg).widthOfTextAtSize(t, size);
function toWinAnsi(s) {
  s = String(s).replace(/\s+/g, ' ').trim(); let bad = 0;
  s = s.replace(/[‘’]/g, "'").replace(/[“”]/g, '"').replace(/[–—]/g, '-').replace(/…/g, '...').replace(/[^\x20-\x7E\xA1-\xFF]/g, () => { bad++; return '?'; });
  return { s, bad };
}

/* ---------------- sheets ---------------- */
const PRESETS = {
  '5160': { name: 'Avery 5160 / 8160 - 30 per sheet, 1" x 2-5/8"', pw: 8.5, ph: 11, cols: 3, rows: 10, lw: 2.625, lh: 1, ml: 0.1875, mt: 0.5, px: 2.75, py: 1 },
  '5161': { name: 'Avery 5161 / 8161 - 20 per sheet, 1" x 4"', pw: 8.5, ph: 11, cols: 2, rows: 10, lw: 4, lh: 1, ml: 0.15625, mt: 0.5, px: 4.1875, py: 1 },
  '5162': { name: 'Avery 5162 / 8162 - 14 per sheet, 1-1/3" x 4"', pw: 8.5, ph: 11, cols: 2, rows: 7, lw: 4, lh: 4 / 3, ml: 0.15625, mt: 5 / 6, px: 4.1875, py: 4 / 3 },
  '5163': { name: 'Avery 5163 / 8163 - 10 per sheet, 2" x 4"', pw: 8.5, ph: 11, cols: 2, rows: 5, lw: 4, lh: 2, ml: 0.15625, mt: 0.5, px: 4.1875, py: 2 },
  '5164': { name: 'Avery 5164 - 6 per sheet, 3-1/3" x 4"', pw: 8.5, ph: 11, cols: 2, rows: 3, lw: 4, lh: 10 / 3, ml: 0.15625, mt: 0.5, px: 4.1875, py: 10 / 3 },
  '5167': { name: 'Avery 5167 / 8167 - 80 per sheet, 1/2" x 1-3/4"', pw: 8.5, ph: 11, cols: 4, rows: 20, lw: 1.75, lh: 0.5, ml: 0.3, mt: 0.5, px: 2.05, py: 0.5 },
  's_30252': { name: 'Single label: 1-1/8" x 3-1/2" (address label rolls)', pw: 3.5, ph: 1.125, cols: 1, rows: 1, lw: 3.5, lh: 1.125, ml: 0, mt: 0, px: 3.5, py: 1.125 },
  's_2x1': { name: 'Single label: 2-1/4" x 1-1/4"', pw: 2.25, ph: 1.25, cols: 1, rows: 1, lw: 2.25, lh: 1.25, ml: 0, mt: 0, px: 2.25, py: 1.25 },
  's_4x6': { name: 'Single label: 4" x 6" (shipping)', pw: 4, ph: 6, cols: 1, rows: 1, lw: 4, lh: 6, ml: 0, mt: 0, px: 4, py: 6 },
};
(function fillPresets() {
  const sel = $('#preset'); const g1 = h('optgroup', { label: 'Sheets (US Letter, 8.5" x 11")' }), g2 = h('optgroup', { label: 'One label per page (label printers)' }), g3 = h('optgroup', { label: 'Other' });
  for (const [k, p] of Object.entries(PRESETS)) (k.startsWith('s_') ? g2 : g1).append(h('option', { value: k }, p.name));
  g3.append(h('option', { value: 'plain' }, 'Plain paper - I choose how many labels go across and down (Letter)'), h('option', { value: 'custom' }, 'Custom - type my own measurements'));
  sel.append(g1, g2, g3); sel.value = '5160';
})();
let lastPreset = '5160', outlinesTouched = false;
$('#outlines').addEventListener('change', () => { outlinesTouched = true; });
$('#preset').addEventListener('change', () => {
  const v = $('#preset').value; $('#customBox').hidden = v !== 'custom'; $('#plainBox').hidden = v !== 'plain';
  if (v === 'custom') { // start from the sheet that was showing, so the numbers are a good starting point
    let p = null; try { p = lastPreset === 'plain' ? plainSheet() : PRESETS[lastPreset]; } catch (e) { p = PRESETS['5160']; }
    if (p) { $('#unit').value = 'in'; for (const k of ['pw', 'ph', 'cols', 'rows', 'lw', 'lh', 'ml', 'mt', 'px', 'py']) $('#c_' + k).value = +(+p[k]).toFixed(4); }
  }
  // plain paper has no sticky backing to line up with, so show the outlines (cut lines) unless the person chose otherwise
  if (!outlinesTouched) $('#outlines').checked = v === 'plain';
  if (v !== 'custom') lastPreset = v;
});
$('#unit').addEventListener('change', () => { // convert shown numbers when the unit changes
  const toMm = $('#unit').value === 'mm'; for (const k of ['pw', 'ph', 'lw', 'lh', 'ml', 'mt', 'px', 'py']) { const el = $('#c_' + k); const v = parseFloat(el.value); if (!isNaN(v)) el.value = +(toMm ? v * 25.4 : v / 25.4).toFixed(3); }
});
/* Plain paper: Letter, upright. N across and M down, each label as big as fits inside the margin. */
function plainSheet() {
  const cols = parseInt($('#p_cols').value, 10), rows = parseInt($('#p_rows').value, 10), m = parseFloat($('#p_margin').value);
  if (!(cols >= 1 && cols <= 12) || !(rows >= 1 && rows <= 30)) throw new Error('Plain paper: labels across must be 1 to 12 and labels down 1 to 30.');
  if (!(m >= 0 && m <= 2)) throw new Error('Plain paper: the space around the edge must be between 0 and 2 inches.');
  const lw = (8.5 - 2 * m) / cols, lh = (11 - 2 * m) / rows;
  if (lw < 0.4 || lh < 0.3) throw new Error('Plain paper: ' + cols + ' across and ' + rows + ' down makes labels smaller than 0.4" x 0.3". Use fewer labels or a smaller edge space.');
  return { key: 'plain', name: 'Plain paper (Letter) - ' + cols + ' across x ' + rows + ' down', pw: 8.5, ph: 11, cols, rows, lw, lh, ml: m, mt: m, px: lw, py: lh };
}
function showPlainInfo(P) {
  const box = $('#plainInfo'); if (!box) return;
  const f = x => String(+x.toFixed(2));
  box.className = P ? 'okbox' : 'warnbox';
  box.textContent = P ? 'Each label will be ' + f(P.lw) + '" wide x ' + f(P.lh) + '" tall, ' + (P.cols * P.rows) + ' per page. Print at 100% on Letter paper, then cut along the lines.' : '';
}
function getSheet() {
  const v = $('#preset').value;
  if (v === 'plain') { try { const P = plainSheet(); showPlainInfo(P); return P; } catch (e) { showPlainInfo(null); $('#plainInfo').textContent = e.message.replace(/^Plain paper: /, ''); throw e; } }
  if (v !== 'custom') return Object.assign({ key: v }, PRESETS[v]);
  const u = $('#unit').value === 'mm' ? 1 / 25.4 : 1; const g = k => parseFloat($('#c_' + k).value);
  const P = { key: 'custom', name: 'Custom', pw: g('pw') * u, ph: g('ph') * u, cols: parseInt($('#c_cols').value, 10), rows: parseInt($('#c_rows').value, 10), lw: g('lw') * u, lh: g('lh') * u, ml: g('ml') * u, mt: g('mt') * u, px: g('px') * u, py: g('py') * u };
  for (const k of ['pw', 'ph', 'lw', 'lh', 'px', 'py']) if (!(P[k] > 0)) throw new Error('Custom sheet: please fill in every measurement with a number above zero.');
  if (!(P.ml >= 0) || !(P.mt >= 0) || !(P.cols >= 1) || !(P.rows >= 1)) throw new Error('Custom sheet: margins cannot be negative and there must be at least 1 label across and down.');
  return P;
}

/* ---------------- data ---------------- */
let dataMode = 'file', DATA = null, lastTpl = null;
const ts = new TableSource($('#dataFile'), { cols: [], headerDefault: true, onChange: () => refreshData() });
makeTabs($('#dataTabs'), [{ id: 'file', label: 'Excel / CSV file' }, { id: 'paste', label: 'Paste lines' }], id => { dataMode = id; $('#dataFile').hidden = id !== 'file'; $('#dataPaste').hidden = id !== 'paste'; refreshData(); });
$('#pasteTxt').addEventListener('input', () => refreshData());
function refreshData() {
  DATA = null;
  if (dataMode === 'file' && ts.loaded) {
    const sh = ts.sheet; const rows = [], nos = [];
    for (let i = ts.dataStart; i < sh.rows.length; i++) if (!sh.rows[i].every(isBlank)) { rows.push(sh.rows[i]); nos.push(i + 1); }
    DATA = { header: ts.hasHeader ? sh.rows[0] : null, rows, nos, width: sh.width, desc: ts.tbl.name + ' / sheet "' + sh.name + '"' };
  } else if (dataMode === 'paste') {
    const rows = [], nos = []; $('#pasteTxt').value.split(/\r?\n/).forEach((l, i) => { if (l.trim() === '') return; rows.push(l.split('\t').map(x => x.trim() === '' ? null : x.trim())); nos.push(i + 1); });
    if (rows.length) DATA = { header: null, rows, nos, width: rows.reduce((m, r) => Math.max(m, r.length), 1), desc: 'pasted lines' };
  }
  $('#dataInfo').textContent = DATA ? DATA.rows.length.toLocaleString() + ' rows ready (' + DATA.desc + ').' : 'Nothing loaded yet - the preview below uses sample text.';
  // chips + quantity column list
  const chips = $('#chips'); chips.innerHTML = '';
  const qsel = $('#qtyCol'); const oldQ = qsel.value; qsel.innerHTML = ''; qsel.append(h('option', { value: '' }, '(use the number on the left)'));
  if (DATA) {
    const seen = new Set();
    for (let j = 0; j < Math.min(DATA.width, 60); j++) {
      const hd = DATA.header ? cellText(DATA.header[j]).trim() : ''; const L = colLetter(j);
      const useName = hd && !seen.has(hd.toLowerCase()) && !/[{}]/.test(hd); seen.add(hd.toLowerCase());
      const tok = '{' + (useName ? hd : L) + '}';
      chips.append(h('span', { class: 'chip', title: 'Column ' + L, onclick: () => insertTok(tok) }, L + (hd ? ' - ' + (hd.length > 22 ? hd.slice(0, 22) + '...' : hd) : '')));
      qsel.append(h('option', { value: j }, L + (hd ? ' - ' + hd : '')));
    }
    if (oldQ !== '' && +oldQ < DATA.width) qsel.value = oldQ;
  }
  schedulePreview();
}
function insertTok(tok) {
  const el = lastTpl || $('#ln1'); const s = el.selectionStart == null ? el.value.length : el.selectionStart, e = el.selectionEnd == null ? s : el.selectionEnd;
  el.value = el.value.slice(0, s) + tok + el.value.slice(e); el.focus(); el.setSelectionRange(s + tok.length, s + tok.length); schedulePreview();
}
$$('.tpl').forEach(el => el.addEventListener('focus', () => { lastTpl = el; }));

/* ---------------- settings & label building ---------------- */
function getSettings() {
  const num = (id, d) => { const v = parseFloat($('#' + id).value); return isNaN(v) ? d : v; };
  return {
    layout: $('#layout').value, align: $('#align').value, pad: Math.max(0, num('pad', 0.06)),
    lines: [1, 2, 3].map(i => ({ tpl: $('#ln' + i).value, size: Math.min(60, Math.max(4, num('sz' + i, 10))), bold: $('#b' + i).checked })),
    codeTpl: $('#codeVal').value, codeText: $('#codeText').checked, ecc: $('#qrEcc').value,
    qtyN: Math.min(500, Math.max(1, parseInt($('#qtyN').value, 10) || 1)), qtyCol: $('#qtyCol').value === '' ? -1 : +$('#qtyCol').value,
    startAt: Math.max(1, parseInt($('#startAt').value, 10) || 1), outlines: $('#outlines').checked,
  };
}
const SAMPLE = { header: null, width: 3, rows: [['SAMPLE-0001', 'Second line', 'Third line'], ['SAMPLE-0002', 'Second line', 'Third line'], ['CBL-12345-A', 'Building 2, Rack 14', 'Port 07'], ['ABC 123456789', 'x', 'y']], nos: [1, 2, 3, 4] };
function buildLabels(S, data) {
  const hmap = new Map(); if (data.header) data.header.forEach((x, j) => { const k = cellText(x).trim().toLowerCase(); if (k && !hmap.has(k)) hmap.set(k, j); });
  const today = new Date().toISOString().slice(0, 10); const unknown = new Set(); let bad = 0;
  const res = (tpl, row, ctx) => tpl.replace(/\{([^{}]+)\}/g, (m, tok) => {
    const t = tok.trim(); const lt = t.toLowerCase();
    if (hmap.has(lt)) return cellText(row[hmap.get(lt)]).trim();
    if (lt === 'row') return String(ctx.rowNo); if (lt === 'copy') return String(ctx.copy); if (lt === 'date') return today;
    const ci = colIndex(t); if (ci >= 0 && ci < data.width) return cellText(row[ci]).trim();
    unknown.add(t); return '';
  });
  const labels = [];
  data.rows.forEach((row, ri) => {
    let q = S.qtyN; if (S.qtyCol >= 0) { q = parseInt(cellText(row[S.qtyCol]), 10); if (!(q >= 1)) q = 1; q = Math.min(q, 500); }
    for (let c = 1; c <= q; c++) {
      const ctx = { rowNo: data.nos[ri], copy: c };
      const lines = S.lines.map(l => { const t = toWinAnsi(res(l.tpl, row, ctx)); bad += t.bad; return t.s; });
      let code = res(S.codeTpl, row, ctx).replace(/\s+/g, ' ').trim();
      labels.push({ lines, code, rowNo: ctx.rowNo, copy: c });
    }
  });
  return { labels, unknown: [...unknown], bad };
}

/* ---------------- label layout (points; y measured from top) ---------------- */
function layoutLabel(L, G, S) {
  const prims = [], warns = []; const pad = S.pad * 72; const box = { x: pad, y: pad, w: G.w - 2 * pad, h: G.h - 2 * pad };
  if (box.w < 10 || box.h < 8) { warns.push('label too small for the inner margin'); return { prims, warns }; }
  const hasCode = L.code !== ''; const gap = Math.min(6, box.h * 0.05 + 2); let textBox = null, codeBox = null, kind = null;
  switch (S.layout) {
    case 'text': textBox = box; break;
    case 'bar': kind = 'bar'; codeBox = box; break;
    case 'qr': kind = 'qr'; codeBox = box; break;
    case 'text_bar': kind = 'bar'; if (hasCode) { const bh = Math.max(14, Math.min(box.h * 0.5, box.h - 12 - gap)); codeBox = { x: box.x, y: box.y + box.h - bh, w: box.w, h: bh }; textBox = { x: box.x, y: box.y, w: box.w, h: box.h - bh - gap }; } else textBox = box; break;
    default: kind = 'qr'; if (hasCode) { const side = Math.min(box.h, box.w * 0.5), left = S.layout === 'qr_left'; codeBox = { x: left ? box.x : box.x + box.w - side, y: box.y + (box.h - side) / 2, w: side, h: side }; textBox = { x: left ? box.x + side + gap : box.x, y: box.y, w: box.w - side - gap, h: box.h }; } else textBox = box;
  }
  if (textBox) {
    const lines = S.lines.map((l, i) => ({ text: L.lines[i], size: l.size, bold: l.bold })).filter(l => l.text !== '');
    if (lines.length && textBox.h > 4 && textBox.w > 6) {
      const total = lines.reduce((s, l) => s + l.size * 1.18, 0); const k = total > textBox.h ? textBox.h / total : 1;
      for (const l of lines) {
        l.size = Math.max(4, l.size * k); let w = measure(l.text, l.size, l.bold);
        if (w > textBox.w) { l.size = Math.max(4, l.size * textBox.w / w * 0.995); w = measure(l.text, l.size, l.bold); if (w > textBox.w + 0.05) { const orig = l.text; let t = l.text; while (t.length > 1 && measure(t + '...', l.size, l.bold) > textBox.w) t = t.slice(0, -1); l.text = t + '...'; warns.push('text cut off: "' + orig + '"'); } }
      }
      const tot2 = lines.reduce((s, l) => s + l.size * 1.18, 0); if (tot2 > textBox.h + 0.5) warns.push('text does not fit the height of the label');
      let y = textBox.y + Math.max(0, (textBox.h - tot2) / 2);
      for (const l of lines) { prims.push({ t: 't', x: S.align === 'center' ? textBox.x + textBox.w / 2 : textBox.x, y: y + l.size * 0.82, size: l.size, bold: l.bold, text: l.text, anchor: S.align === 'center' ? 'm' : 's' }); y += l.size * 1.18; }
    } else if (lines.length) warns.push('no room for text');
  }
  if (kind && !hasCode && !textBox) warns.push('blank label (nothing to print)');
  if (codeBox && hasCode) {
    if (kind === 'bar') {
      const ct = toWinAnsi(L.code); let txt = ct.s; if (/[\xA1-\xFF]/.test(txt)) { txt = txt.replace(/[\xA1-\xFF]/g, '?'); ct.bad++; }
      if (ct.bad) warns.push('barcode text had characters Code 128 cannot hold - shown as ?');
      let enc; try { enc = code128(txt); } catch (e) { warns.push('barcode error: ' + e.message); return { prims, warns }; }
      let textH = S.codeText ? Math.min(9, Math.max(6, codeBox.h * 0.22)) : 0; let barH = codeBox.h - (textH ? textH + 1 : 0); if (barH < 6) { barH = codeBox.h; textH = 0; }
      const quiet = 10; const mw = codeBox.w / (enc.total + 2 * quiet);
      if (mw < 0.45) warns.push('barcode "' + txt + '" is very dense (about ' + (mw / 72 * 1000).toFixed(1) + ' mil bars) and may not scan - use shorter text or a bigger label');
      const use = Math.min(mw, 1.7); const x0 = codeBox.x + (codeBox.w - enc.total * use) / 2; let pos = 0;
      enc.widths.forEach((w, i) => { if (i % 2 === 0) prims.push({ t: 'r', x: x0 + pos * use, y: codeBox.y, w: w * use, h: barH }); pos += w; });
      if (textH) { let size = textH * 0.95; const w = measure(txt, size, false); if (w > codeBox.w) size = Math.max(4, size * codeBox.w / w); prims.push({ t: 't', x: codeBox.x + codeBox.w / 2, y: codeBox.y + barH + 1 + size * 0.82, size, bold: false, text: txt, anchor: 'm' }); }
    } else {
      const q = makeQR(L.code, S.ecc); if (q.err) { warns.push('QR code for "' + L.code.slice(0, 30) + '": ' + q.err); return { prims, warns }; }
      const quiet = 2; const side = Math.min(codeBox.w, codeBox.h); const ms = side / (q.n + 2 * quiet);
      if (ms < 0.7) warns.push('QR code for "' + L.code.slice(0, 30) + '" is very small/dense and may not scan');
      const x0 = codeBox.x + (codeBox.w - ms * q.n) / 2, y0 = codeBox.y + (codeBox.h - ms * q.n) / 2;
      for (let r = 0; r < q.n; r++) { let c = 0; while (c < q.n) { if (q.dark[r * q.n + c]) { let e = c; while (e < q.n && q.dark[r * q.n + e]) e++; prims.push({ t: 'r', x: x0 + c * ms, y: y0 + r * ms, w: (e - c) * ms, h: ms + 0.08 }); c = e; } else c++; } }
    }
  }
  return { prims, warns };
}
function placeLabels(labels, P, startAt) {
  const per = P.cols * P.rows; const pages = [];
  labels.forEach((lab, k) => { const idx = startAt - 1 + k; const pn = Math.floor(idx / per), slot = idx % per; (pages[pn] || (pages[pn] = [])).push({ lab, r: Math.floor(slot / P.cols), c: slot % P.cols }); });
  for (let i = 0; i < pages.length; i++) if (!pages[i]) pages[i] = [];
  return pages;
}
const origin = (P, r, c) => ({ x: P.ml * 72 + c * P.px * 72, y: P.mt * 72 + r * P.py * 72 });

/* ---------------- preview ---------------- */
function schedulePreview() { clearTimeout(timer); timer = setTimeout(renderPreview, 200); }
document.addEventListener('input', e => { if (e.target.closest('#main') && !e.target.closest('#dataFile') && e.target.id !== 'pasteTxt') schedulePreview(); });
document.addEventListener('change', e => { if (e.target.closest('#main') && !e.target.closest('#dataFile')) schedulePreview(); });
$('#prev').addEventListener('click', () => { curPage = Math.max(0, curPage - 1); renderPreview(true); });
$('#next').addEventListener('click', () => { curPage++; renderPreview(true); });
function renderPreview(keepPage) {
  const out = $('#preview'); if (!FONTS.reg) return;
  try {
    const P = getSheet(), S = getSettings(); const data = DATA || SAMPLE; const sample = !DATA;
    const per = P.cols * P.rows; if (S.startAt > per) throw new Error('"Start on label number" must be between 1 and ' + per + ' for this sheet.');
    const { labels, unknown, bad } = buildLabels(S, data); const pages = placeLabels(labels, P, S.startAt);
    if (!keepPage) curPage = 0; curPage = Math.min(curPage, Math.max(0, pages.length - 1));
    const W = P.pw * 72, H = P.ph * 72; const G = { w: P.lw * 72, h: P.lh * 72 }; const warns = new Set();
    if (P.ml + (P.cols - 1) * P.px + P.lw > P.pw + 0.02 || P.mt + (P.rows - 1) * P.py + P.lh > P.ph + 0.02) warns.add('The labels do not fit on the page with these measurements.');
    if (unknown.length) warns.add('These {names} were not found in your data and print as blank: ' + unknown.join(', '));
    if (bad) warns.add(bad + ' character(s) the label font cannot show were replaced with ?');
    let svg = '<svg class="prev" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + ' ' + H + '" width="' + Math.round(W * (W < 400 ? 2.4 : 1)) + '">';
    for (let r = 0; r < P.rows; r++) for (let c = 0; c < P.cols; c++) { const o = origin(P, r, c); svg += '<rect x="' + o.x + '" y="' + o.y + '" width="' + G.w + '" height="' + G.h + '" fill="none" stroke="' + (S.outlines ? '#000' : '#cfcfcf') + '" stroke-width="' + (S.outlines ? 0.6 : 0.4) + '"' + (S.outlines ? '' : ' stroke-dasharray="3 3"') + '/>'; }
    for (const it of (pages[curPage] || [])) {
      const o = origin(P, it.r, it.c); const lay = layoutLabel(it.lab, G, S); lay.warns.forEach(w => warns.add(w));
      for (const p of lay.prims) {
        if (p.t === 'r') svg += '<rect x="' + (o.x + p.x).toFixed(2) + '" y="' + (o.y + p.y).toFixed(2) + '" width="' + p.w.toFixed(2) + '" height="' + p.h.toFixed(2) + '"/>';
        else svg += '<text x="' + (o.x + p.x).toFixed(2) + '" y="' + (o.y + p.y).toFixed(2) + '" font-size="' + p.size.toFixed(2) + '" font-family="Helvetica,Arial,sans-serif" font-weight="' + (p.bold ? 700 : 400) + '" text-anchor="' + (p.anchor === 'm' ? 'middle' : 'start') + '">' + esc(p.text) + '</text>';
      }
    }
    svg += '</svg>'; out.innerHTML = svg;
    $('#pageInfo').textContent = 'Page ' + (curPage + 1) + ' of ' + pages.length + ' - ' + labels.length.toLocaleString() + ' label(s), ' + per + ' per page' + (sample ? ' (sample text - load your data above)' : '');
    $('#prev').disabled = curPage <= 0; $('#next').disabled = curPage >= pages.length - 1;
    $('#warnings').innerHTML = warns.size ? '<div class="warnbox"><b>Check these:</b><ul style="margin:4px 0 0 18px;padding:0">' + [...warns].slice(0, 8).map(w => '<li>' + esc(w) + '</li>').join('') + (warns.size > 8 ? '<li>...and ' + (warns.size - 8) + ' more</li>' : '') + '</ul>' + (warns.size ? '<div class="muted">(The preview only checks the page shown; the final log checks every label.)</div>' : '') + '</div>' : '';
    PREV = { ok: true };
  } catch (e) { out.innerHTML = '<div class="warnbox">' + esc(e.message) + '</div>'; $('#warnings').innerHTML = ''; PREV = null; }
}

/* ---------------- PDF ---------------- */
$('#make').addEventListener('click', safe(async () => {
  if (!DATA) throw new Error('Load your data (step 1) first - right now only sample text is showing.');
  const P = getSheet(), S = getSettings(); const per = P.cols * P.rows;
  if (S.startAt > per) throw new Error('"Start on label number" must be between 1 and ' + per + '.');
  const { labels, unknown, bad } = buildLabels(S, DATA); if (!labels.length) throw new Error('There are no labels to print.');
  const pages = placeLabels(labels, P, S.startAt); const W = P.pw * 72, H = P.ph * 72, G = { w: P.lw * 72, h: P.lh * 72 };
  const doc = await PDFDocument.create(); const fReg = await doc.embedFont(StandardFonts.Helvetica), fBold = await doc.embedFont(StandardFonts.HelveticaBold);
  const log = new RunLog(APP.name, APP.ver); const allWarns = [];
  log.head('Input'); log.add('Data: ' + DATA.desc + ' - ' + DATA.rows.length + ' rows -> ' + labels.length + ' labels');
  log.head('Design'); log.add('Layout: ' + $('#layout').selectedOptions[0].textContent + ' | align: ' + S.align + ' | inner margin: ' + S.pad + ' in');
  S.lines.forEach((l, i) => log.add('Line ' + (i + 1) + ': "' + l.tpl + '" size ' + l.size + (l.bold ? ' bold' : '')));
  log.add('Code: "' + S.codeTpl + '" (' + (/^(qr|qr_left|qr_right)$/.test(S.layout) ? 'QR, error correction ' + S.ecc : (/^(bar|text_bar)$/.test(S.layout) ? 'Code 128' : 'none')) + ')');
  log.add('Copies: ' + (S.qtyCol >= 0 ? 'from column ' + colLetter(S.qtyCol) : S.qtyN + ' each'));
  log.head('Sheet'); log.add(P.name + ' - ' + P.cols + ' x ' + P.rows + ' labels, label ' + P.lw.toFixed(3) + ' x ' + P.lh.toFixed(3) + ' in, page ' + P.pw.toFixed(3) + ' x ' + P.ph.toFixed(3) + ' in, first label used: #' + S.startAt + ', outlines: ' + S.outlines);
  log.head('Labels printed'); let nLog = 0, nWarn = 0, nBlank = 0;
  for (let pi = 0; pi < pages.length; pi++) {
    prog.set(pi / pages.length, 'Drawing page ' + (pi + 1) + ' of ' + pages.length + ' ...'); if (pi % 3 === 0) await tick();
    const page = doc.addPage([W, H]);
    if (S.outlines) for (let r = 0; r < P.rows; r++) for (let c = 0; c < P.cols; c++) { const o = origin(P, r, c); page.drawRectangle({ x: o.x, y: H - o.y - G.h, width: G.w, height: G.h, borderColor: rgb(0, 0, 0), borderWidth: 0.5 }); }
    for (const it of pages[pi]) {
      const o = origin(P, it.r, it.c); const lay = layoutLabel(it.lab, G, S);
      for (const p of lay.prims) {
        if (p.t === 'r') page.drawRectangle({ x: o.x + p.x, y: H - (o.y + p.y + p.h), width: p.w, height: p.h, color: rgb(0, 0, 0) });
        else { const f = p.bold ? fBold : fReg; const w = p.anchor === 'm' ? f.widthOfTextAtSize(p.text, p.size) : 0; page.drawText(p.text, { x: o.x + p.x - w / 2, y: H - (o.y + p.y), size: p.size, font: f, color: rgb(0, 0, 0) }); }
      }
      if (!lay.prims.length) nBlank++;
      if (nLog < 20000) { log.add('Page ' + (pi + 1) + ' row ' + (it.r + 1) + ' col ' + (it.c + 1) + ': ' + it.lab.lines.filter(Boolean).join(' | ') + (it.lab.code ? '   [code: ' + it.lab.code + ']' : '') + (lay.warns.length ? '   !! ' + lay.warns.join('; ') : '')); nLog++; }
      if (lay.warns.length) { nWarn++; lay.warns.forEach(w => allWarns.push(w)); }
    }
  }
  prog.done();
  log.head('Warnings'); if (unknown.length) log.add('Names not found in the data (printed blank): ' + unknown.join(', ')); if (bad) log.add(bad + ' character(s) replaced with ? (not in the label font)');
  log.add(nWarn + ' label(s) had a warning, ' + nBlank + ' label(s) came out blank.'); if (nLog >= 20000) log.add('(the list above stops at 20,000 labels)');
  logCtl.set(log, 'Labels');
  let name = $('#outName').value.trim() || 'Labels.pdf'; if (!/\.pdf$/i.test(name)) name += '.pdf';
  saveWithLog(new Blob([await doc.save()], { type: 'application/pdf' }), safeFileName(name), logCtl);
  const msg = labels.length.toLocaleString() + ' label(s) on ' + pages.length + ' page(s) saved.' + (nWarn ? ' ' + nWarn + ' label(s) have warnings - see the log.' : '');
  $('#warnings').innerHTML = '<div class="' + (nWarn ? 'warnbox' : 'okbox') + '">' + esc(msg) + '</div>';
}));

initFonts().then(() => { refreshData(); }).catch(showError);
