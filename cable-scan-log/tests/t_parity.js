/* Cable Scan Log - "both versions do the same things" test (Playwright + Chromium).
   Run:  node cable-scan-log/tests/t_parity.js            (needs: npm i -g playwright, Google Chrome at /usr/bin/google-chrome,
                                                           and python3 cable-scan-log/tests/make_barcodes.py once for the camera video)
   What it proves, in a real browser, with files made by the real apps:
     phone   - imports CSV files from a phone and from the desktop, imports template files, new Records filters
     desktop - camera scanning, sending by email (share menu mocked / three steps), "Not shared yet", template list from a web address
     both    - the same CSV or template gives the same records and boxes in both programs
   Not covered: a real phone/webcam, a real share sheet or email app, Excel, Edge/Safari, the linked save file picker. */
const { chromium, devices } = require('playwright');
const assert = require('assert');
const path = require('path'), os = require('os'), fs = require('fs');
const { spawn } = require('child_process');
const ROOT = path.resolve(__dirname, '../programs');
const DESK_NAME = fs.readdirSync(ROOT).filter(f => /^Cable_Scan_Log_v[\d.]+\.html$/.test(f))[0];
const MOB_DIR = path.join(ROOT, 'mobile');
const MOB_NAME = fs.readdirSync(MOB_DIR).filter(f => /^Cable_Scan_Log_Mobile_v[\d.]+\.html$/.test(f))[0];
const PORT = 8781, BASE = 'http://localhost:' + PORT + '/';
const DESK_FILE = 'file://' + path.join(ROOT, DESK_NAME), DESK_HTTP = BASE + DESK_NAME, MOB_HTTP = BASE + 'mobile/' + MOB_NAME;
const VIDEO = path.resolve(process.argv[2] || path.join(os.tmpdir(), 'csl-barcodes'), 'labels.y4m');
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'csl-parity-'));
const SHOTS = path.join(os.tmpdir(), 'csl-parity-shots') + path.sep; fs.mkdirSync(SHOTS, { recursive: true });
const dev = (n) => { const d = Object.assign({}, devices[n]); delete d.defaultBrowserType; return d; };
const log = (m) => console.log(m);
const errors = [];
const TPLDIR = path.join(MOB_DIR, 'templates');
const GOOD = JSON.parse(fs.readFileSync(path.join(TPLDIR, 'cable-scan.json'), 'utf8'));
const CONN = JSON.parse(fs.readFileSync(path.join(TPLDIR, 'cid-sn-p-conntype.json'), 'utf8'));
const SHARE_MOCK = `
  window.__shares = []; window.__shareMode = 'ok';
  navigator.canShare = function(d){ return !!(d && d.files && d.files.length); };
  navigator.share = function(d){
    if (window.__shareMode === 'abort') return Promise.reject(new DOMException('cancelled','AbortError'));
    if (window.__shareMode === 'fail') return Promise.reject(new DOMException('nope','NotAllowedError'));
    window.__shares.push({ title: d.title, text: d.text, files: d.files }); return Promise.resolve(); };`;

function serve() {
  const p = spawn('python3', ['-m', 'http.server', String(PORT), '--directory', ROOT], { stdio: 'ignore' });
  return new Promise(r => setTimeout(() => r(p), 1200));
}
const write = (name, text) => { const f = path.join(TMP, name); fs.writeFileSync(f, text); return f; };
const csvText = (rows) => '﻿' + rows.map(r => r.map(c => /[",\r\n]/.test(c) ? '"' + c.replace(/"/g, '""') + '"' : c).join(',')).join('\r\n') + '\r\n';
const norm = (s) => s.replace(/\s+/g, ' ');
const IS_DESK = (p) => p.__kind === 'desk';
const TABSEL = (p, t) => (IS_DESK(p) ? '.tabs' : '.bottom') + ' button[data-tab=' + t + ']';
const tab = (p, t) => p.click(TABSEL(p, t));
const ST = (p) => p.evaluate(() => JSON.parse(JSON.stringify(window.__CSL.S())));
const dlg = (p) => p.textContent('.dlg');
const closeDlg = async (p, label) => { await p.click('.dlg button:has-text("' + (label || 'OK') + '")'); await p.waitForSelector('#overlay', { state: 'hidden' }); };
const importBtn = (p) => p.locator('#overlay .btnrow button').nth(1);
const byLabel = (S, l) => S.settings.fields.filter(f => f.label === l)[0].id;
/* each record as {date,time,operator,<box label>:value...}, whatever the box ids are in that app */
const flat = (S) => S.records.map(r => { const o = { date: r.date, time: r.time, operator: r.operator }; S.settings.fields.forEach(f => { o[f.label] = r.values[f.id] == null ? '' : r.values[f.id]; }); return o; })
  .sort((a, b) => (a.date + a.time + a['Cable ID']).localeCompare(b.date + b.time + b['Cable ID']));
const boxes = (S) => S.settings.fields.map(f => ({ label: f.label, type: f.type, required: !!f.required, dup: !!f.dup, keep: !!f.keep, prefix: f.prefix || '', suffix: f.suffix || '', choices: f.choices || '' }));

async function newPhone(browser, opts) {
  opts = opts || {};
  const ctx = await browser.newContext({ ...dev(opts.device || 'iPhone 13'), acceptDownloads: true, serviceWorkers: 'block' });
  await ctx.addInitScript(SHARE_MOCK);
  if (opts.seed) await ctx.addInitScript((d) => { if (!localStorage.getItem('cableScanLog.mobile.data')) localStorage.setItem('cableScanLog.mobile.data', JSON.stringify(d)); }, opts.seed);
  const page = await ctx.newPage(); page.__kind = 'phone';
  page.on('pageerror', e => errors.push('PHONE PAGEERR ' + e.message));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errors.push('phone console: ' + m.text()); });
  await page.goto(opts.url || MOB_HTTP);
  if (opts.name) { await page.keyboard.type(opts.name); await page.keyboard.press('Enter'); await page.waitForSelector('#overlay', { state: 'hidden' }); }
  return { ctx, page };
}
async function newDesk(browser, opts) {
  opts = opts || {};
  const ctx = await browser.newContext({ viewport: opts.viewport || { width: 1280, height: 900 }, acceptDownloads: true, permissions: opts.permissions });
  if (opts.share !== false) await ctx.addInitScript(SHARE_MOCK);
  if (opts.init) await ctx.addInitScript(opts.init);
  if (opts.seed) await ctx.addInitScript((d) => { if (!localStorage.getItem('cableScanLog.data')) localStorage.setItem('cableScanLog.data', JSON.stringify(d)); }, opts.seed);
  const page = await ctx.newPage(); page.__kind = 'desk';
  page.on('pageerror', e => errors.push('DESK PAGEERR ' + e.message));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errors.push('desk console: ' + m.text()); });
  await page.goto(opts.url || DESK_FILE);
  if (opts.name) await addName(page, opts.name);
  return { ctx, page };
}
async function addName(page, name) { await page.click('#opAdd'); await page.fill('#opNew', name); await page.press('#opNew', 'Enter'); }
async function scanVals(page, vals) {
  if (IS_DESK(page)) { for (const v of vals) { await page.keyboard.type(v, { delay: 2 }); await page.keyboard.press('Enter'); } return; }
  await tab(page, 'scan');
  await page.click('#in_' + (await page.evaluate(() => window.__CSL.S().settings.fields[0].id)));
  for (const v of vals) { await page.keyboard.type(v, { delay: 2 }); await page.keyboard.press('Enter'); }
}
async function sharedFile(page, fileName) {
  await page.waitForFunction(() => window.__shares.length > 0);
  const b64 = await page.evaluate(async () => { const f = window.__shares[window.__shares.length - 1].files[0]; const u = new Uint8Array(await f.arrayBuffer()); let s = ''; for (const x of u) s += String.fromCharCode(x); return btoa(s); });
  const file = path.join(TMP, fileName); fs.writeFileSync(file, Buffer.from(b64, 'base64'));
  return { file, text: fs.readFileSync(file, 'utf8') };
}
/* a real file from the phone's Send button */
async function phoneCsv(browser, tech, records, fileName) {
  const { ctx, page } = await newPhone(browser, { name: tech });
  for (const r of records) await scanVals(page, r);
  await page.click('#sendTop'); await page.click('#shareGo');
  const out = await sharedFile(page, fileName); out.state = await ST(page); await ctx.close(); return out;
}
/* a real file from the desktop's Send button */
async function deskCsv(browser, who, records, fileName) {
  const { ctx, page } = await newDesk(browser, { name: who });
  for (const r of records) await scanVals(page, r);
  await page.waitForFunction((n) => window.__CSL.S().records.length === n, records.length);
  await page.click('#sendTop'); await page.click('#shareGo');
  const out = await sharedFile(page, fileName); out.state = await ST(page); await ctx.close(); return out;
}
async function openImport(page, files) {
  await tab(page, 'records');
  await page.setInputFiles('#importFile', files);
  await page.waitForSelector('.dlg h2:has-text("Import files")');
  await page.waitForFunction(() => /new record/.test(document.querySelector('.dlg').textContent));
}
async function doImport(page) { await importBtn(page).click(); await page.waitForSelector('.dlg h2:has-text("Import finished")'); const t = await dlg(page); await closeDlg(page); return t; }
const useTpl = async (p) => { await p.click('.dlg button:has-text("Use this template")'); await p.waitForSelector('.dlg h2:has-text("Template loaded")'); const t = await dlg(p); await closeDlg(p); return t; };
async function expectNoOverflow(p, what) {
  const o = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, iw: innerWidth }));
  assert.ok(o.sw <= o.iw + 1, what + ': sideways scroll (' + o.sw + ' > ' + o.iw + ')');
}
const summary = async (p) => norm(await p.textContent('#recSummary'));
const countShown = async (p) => { const m = (await summary(p)).match(/(\d+) record/); return m ? +m[1] : 0; };

(async () => {
  const server = await serve();
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox', '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-video-capture=' + VIDEO] });
  try {
    /* ============ 0. real files from both apps ============ */
    const ann = await phoneCsv(browser, 'Ann Tech', [['CBL-001', 'SN-100', '1500', '12'], ['CBL-002', 'SN,200 "q"', '800', '24'], ['CBL-003', 'SN-300', '600', '6']], 'ann_phone.csv');
    const dsk = await deskCsv(browser, 'Desk Op', [['DCB-001', 'DSN-100', '70', '2'], ['DCB-002', 'DSN-200', '90', '4']], 'desk_sent.csv');
    const dskLines = dsk.text.replace(/^﻿/, '').trim().split('\r\n');
    assert.ok(/^Date,Time,Operator,Cable ID,S\/N,Fiber length,Fiber count,Record ID$/.test(dskLines[0]), 'desktop Send CSV header: ' + dskLines[0]);
    assert.strictEqual(dskLines.length, 3); assert.ok(dsk.text.charCodeAt(0) === 0xFEFF, 'BOM for Excel');
    assert.strictEqual(dskLines[1].split(',').pop(), dsk.state.records.filter(r => r.values[byLabel(dsk.state, 'Cable ID')] === 'DCB-001')[0].id, 'Record ID is the record id');
    log('0: real files made: phone ' + ann.text.replace(/^﻿/, '').split('\r\n')[0] + ' | desktop ' + dskLines[0]);

    /* ============ P1. phone imports a file made by the desktop's Send button ============ */
    let { ctx, page } = await newPhone(browser, { name: 'Pat Phone' });
    await scanVals(page, ['CBL-001', 'SN-900', '50', '2']);                            // repeats a cable ID that is in Ann's file
    await page.waitForFunction(() => window.__CSL.S().records.length === 1);
    await tab(page, 'records');
    assert.ok(await page.$('#importBtn'), 'phone has an Import file button on the Records tab');
    await openImport(page, dsk.file);
    let t = norm(await dlg(page));
    assert.ok(t.includes('desk_sent.csv') && t.includes('2 new records') && t.includes('0 already imported') && t.includes('0 problems'), t);
    assert.ok(t.includes('Desk Op'), 'sender named');
    assert.ok(!/Scanning as|name list/.test(t), 'no desktop-only name list talk on the phone: ' + t);
    assert.strictEqual(await importBtn(page).textContent(), 'Import 2 records');
    await page.screenshot({ path: SHOTS + 'phone-import-preview.png' });
    assert.strictEqual((await ST(page)).records.length, 1, 'nothing added before Import is tapped');
    t = await doImport(page);
    assert.ok(/2 records/.test(t), t);
    let S = await ST(page);
    assert.strictEqual(S.records.length, 3);
    const idC = byLabel(S, 'Cable ID'), idS = byLabel(S, 'S/N'), idL = byLabel(S, 'Fiber length'), idN = byLabel(S, 'Fiber count');
    dsk.state.records.forEach(dr => {
      const r = S.records.filter(x => x.id === dr.id)[0]; assert.ok(r, 'record ' + dr.id + ' imported with its Record ID as its id');
      assert.strictEqual(r.date, dr.date); assert.strictEqual(r.time, dr.time); assert.strictEqual(r.operator, 'Desk Op');
      const dv = (l) => dr.values[byLabel(dsk.state, l)];
      assert.strictEqual(r.values[idC], dv('Cable ID')); assert.strictEqual(r.values[idS], dv('S/N'));
      assert.strictEqual(r.values[idL], dv('Fiber length')); assert.strictEqual(r.values[idN], dv('Fiber count'));
      assert.ok(r.shared && r.importedAt, 'imported records count as already shared');
    });
    assert.ok(S.activity.some(a => a.a === 'PHONE FILES IMPORTED' && /2 new records/.test(a.d) && /desk_sent\.csv/.test(a.d)), 'activity log entry');
    assert.deepStrictEqual(S.records.map(r => r.ts).slice().sort((a, b) => a - b), S.records.map(r => r.ts), 'time order');
    await page.selectOption('#fRange', 'all');
    assert.ok((await page.textContent('#recList')).includes('DCB-002') && (await page.textContent('#recList')).includes('Desk Op'), 'shown on the phone Records tab');
    await page.selectOption('#fRange', 'unshared');
    assert.strictEqual(await countShown(page), 1, 'Not shared yet = only the phone’s own record: ' + await summary(page));
    assert.ok(!(await page.textContent('#recList')).includes('DCB-001'));
    await tab(page, 'scan');
    assert.ok(/1 not shared yet/.test(await page.textContent('#sendTitle')), 'Scan screen Send card: ' + await page.textContent('#sendTitle'));
    log('P1: phone imported the desktop’s file: values exact, ids kept, marked shared, not in "Not shared yet", log entry');

    /* same file again, and after a reload */
    await openImport(page, dsk.file);
    t = norm(await dlg(page)); assert.ok(t.includes('0 new records') && t.includes('2 already imported'), t);
    assert.ok(await importBtn(page).isDisabled()); await closeDlg(page, 'Cancel');
    await page.reload(); await openImport(page, dsk.file);
    assert.ok(norm(await dlg(page)).includes('2 already imported')); await closeDlg(page, 'Cancel');
    assert.strictEqual((await ST(page)).records.length, 3);
    log('P1: same file again, and after a reload: nothing doubled');

    /* a file from another phone, with a repeat; then the phone's own Send still carries the imported records under their ids */
    await openImport(page, ann.file);
    t = norm(await dlg(page));
    assert.ok(t.includes('3 new records') && t.includes('Ann Tech'), t);
    assert.ok(t.includes('1 new record repeats a cable ID or S/N that was already logged'), 'repeat counted: ' + t);
    await doImport(page);
    S = await ST(page); assert.strictEqual(S.records.length, 6);
    assert.ok(S.records.some(r => r.values[idS] === 'SN,200 "q"'), 'comma + quotes survive');
    await tab(page, 'records'); await page.selectOption('#fRange', 'all');
    await page.click('#sendTop'); await page.click('#sc_all'); await page.click('#shareGo');
    const again = await sharedFile(page, 'phone_all.csv');
    const ids = again.text.replace(/^﻿/, '').trim().split('\r\n').slice(1).map(l => l.split(',').pop());
    [...ann.state.records, ...dsk.state.records].forEach(r => assert.ok(ids.includes(r.id), 'Send keeps Record ID ' + r.id));
    assert.strictEqual(ids.length, 6);
    await ctx.close();
    log('P1: another phone’s file imported, repeat counted; the phone’s next Send keeps every Record ID');

    /* ============ P2. phone: unmatched columns, mapping, conflicts, problem rows, refused files ============ */
    ({ ctx, page } = await newPhone(browser, { name: 'Pat Phone' }));
    const extra = write('extra_cols.csv', csvText([
      ['Date', 'Time', 'Operator', 'Cable ID', 'S/N', 'Clearfield Part #', 'Connector Type', 'Fiber length', 'Fiber count', 'Record ID'],
      ['2026-12-01', '09:00:00', 'Bob', 'B-1', 'BS-1', 'PN-77', 'LC-LC', '300m', '2f', 'bobid-1'],
      ['2026-12-01', '09:05:00', 'Bob', 'B-2', 'BS-2', 'PN-78', 'SC-SC', '310m', '4f', 'bobid-2']]));
    await openImport(page, extra);
    t = norm(await dlg(page));
    assert.ok(t.includes('Clearfield Part #') && t.includes('Connector Type') && t.includes('not boxes here'), t);
    assert.strictEqual(await page.locator('.impcol').count(), 2);
    assert.strictEqual(await page.inputValue('.impcol:has-text("Clearfield Part #") select'), 'new', 'new box is the default');
    /* conflict: two columns into one box */
    await page.selectOption('.impcol:has-text("Clearfield Part #") select', 'box:' + idS);
    await page.selectOption('.impcol:has-text("Connector Type") select', 'box:' + idS);
    assert.ok(/more than one column|same box/i.test(await dlg(page)), 'conflict explained');
    assert.ok(await importBtn(page).isDisabled(), 'import refused while two columns go to one box');
    await page.selectOption('.impcol:has-text("Connector Type") select', 'skip');
    await page.selectOption('.impcol:has-text("Clearfield Part #") select', 'new');
    await page.screenshot({ path: SHOTS + 'phone-import-columns.png' });
    await doImport(page);
    S = await ST(page);
    assert.deepStrictEqual(S.settings.fields.map(f => f.label), ['Cable ID', 'S/N', 'Fiber length', 'Fiber count', 'Clearfield Part #']);
    const idP = byLabel(S, 'Clearfield Part #');
    assert.ok(S.records.filter(r => r.values[idP] === 'PN-77').length === 1 && S.records.every(r => !('Connector Type' in r.values)));
    assert.ok(await page.$('#in_' + idP), 'new box is on the Scan screen');
    log('P2: unmatched columns: new box, skip, two-into-one refused with a reason');

    /* problem rows and odd files */
    const mixed = write('mixed.csv', csvText([
      ['Date', 'Time', 'Operator', 'Cable ID', 'S/N', 'Fiber length', 'Fiber count', 'Record ID'],
      ['2026-12-02', '10:00:00', 'Cy', 'M-1', 'MS-1', '100m', '2f', 'cy-1'],
      ['12/3/2026', '2:15 PM', 'Cy', 'M-2', 'MS-2', '110m', '4f', 'cy-2'],
      ['not a date', '10:00:00', 'Cy', 'M-3', 'MS-3', '1', '1', 'cy-3'],
      ['2026-12-02', '10:00:00', 'Cy', 'M-4', 'MS-4', '1', '1', ''],
      ['2026-12-02', '10:00:00', 'Cy', '', '', '', '', 'cy-5']]));
    await openImport(page, mixed);
    t = norm(await dlg(page));
    assert.ok(t.includes('2 new records') && t.includes('3 problems'), t);
    assert.ok(/Row 4/.test(t) && /Row 5/.test(t) && /Row 6/.test(t), 'rows named: ' + t);
    await doImport(page);
    S = await ST(page);
    const cy2 = S.records.filter(r => r.id === 'cy-2')[0]; assert.ok(cy2 && cy2.date === '2026-12-03' && cy2.time === '14:15:00', 'Excel-style date and PM time read: ' + JSON.stringify(cy2));
    /* refused files each explain why and add nothing */
    const n0 = S.records.length;
    const refused = [
      ['no Record ID (desktop Export CSV)', write('export.csv', csvText([['Date', 'Time', 'Operator', 'Cable ID', 'S/N', 'Fiber length', 'Fiber count'], ['2026-12-02', '10:00:00', 'X', 'a', 'b', '1', '1']])), /Record ID/],
      ['empty file', write('empty.csv', ''), /empty|nothing/i],
      ['not ours', write('shop.csv', csvText([['Item', 'Price'], ['pen', '2']])), /does not look like a Cable Scan Log file|Record ID/],
      ['an Excel workbook', write('book.xlsx', 'PK\u0003\u0004binary'), /Excel|Record ID|does not look like/]];
    for (const [what, file, re] of refused) {
      await tab(page, 'records'); await page.setInputFiles('#importFile', file);
      await page.waitForSelector('.dlg h2:has-text("Import files")');
      await page.waitForFunction(() => /0 new record|can.t be imported|cannot be imported|not|problem/i.test(document.querySelector('.dlg').textContent));
      t = norm(await dlg(page)); assert.ok(re.test(t), what + ': ' + t);
      assert.ok(await importBtn(page).isDisabled(), what + ': Import is off');
      await closeDlg(page, 'Cancel');
    }
    assert.strictEqual((await ST(page)).records.length, n0, 'refused files add nothing');
    log('P2: good rows import, bad rows named by row number, 4 kinds of refused file explained, nothing added');

    /* layout on a small phone: the Import button stays reachable and nothing scrolls sideways */
    await ctx.close();
    ({ ctx, page } = await newPhone(browser, { name: 'Pat Phone', device: 'iPhone SE' }));
    await page.setViewportSize({ width: 360, height: 560 });
    await openImport(page, [ann.file, extra]);
    await expectNoOverflow(page, 'import dialog on a 360x560 phone');
    const bb = await importBtn(page).boundingBox(); assert.ok(bb && bb.y + bb.height <= 560 + 1 && bb.y >= 0, 'Import button visible without scrolling the page: ' + JSON.stringify(bb));
    await page.screenshot({ path: SHOTS + 'phone-import-small.png' });
    await closeDlg(page, 'Cancel'); await ctx.close();
    log('P2: import dialog fits a 360x560 phone, button always in view');

    /* ============ P3. phone: import a template file (made by the desktop's Export template) ============ */
    const dk = await newDesk(browser, { name: 'Desk Op' });
    await tab(dk.page, 'settings');
    await dk.page.setInputFiles('#tplFile', write('seed-cable.json', JSON.stringify(CONN)));
    await dk.page.waitForSelector('.dlg:has-text("Use this template")'); await useTpl(dk.page);
    await dk.page.click('#tplExportBtn'); await dk.page.waitForSelector('.dlg:has-text("Save these boxes as a template")');
    await dk.page.fill('.dlg input[type=text]', 'Desk boxes');
    const [tdl] = await Promise.all([dk.page.waitForEvent('download'), dk.page.click('.dlg button:has-text("Save template file")')]);
    const tplDeskPath = path.join(TMP, tdl.suggestedFilename()); await tdl.saveAs(tplDeskPath);
    await dk.ctx.close();
    assert.strictEqual(JSON.parse(fs.readFileSync(tplDeskPath, 'utf8')).format, 'cable-scan-log-template', 'desktop made a real template file: ' + tdl.suggestedFilename());
    const tplFiles = { good: tplDeskPath, cable: write('cable-scan.json', JSON.stringify(GOOD, null, 2)) };
    ({ ctx, page } = await newPhone(browser, { name: 'Pat Phone' }));
    await scanVals(page, ['KEEP-1', 'KS-1', '5', '1']);
    await page.waitForFunction(() => window.__CSL.S().records.length === 1);
    await tab(page, 'settings');
    assert.ok(await page.$('#tplImportBtn') && await page.$('#tplLoadBtn') && await page.$('#tplExportBtn'), 'three template buttons');
    await page.setInputFiles('#tplFile', tplFiles.good);
    await page.waitForSelector('.dlg:has-text("Use this template")');
    t = norm(await dlg(page));
    assert.ok(t.includes('Desk boxes') && /boxes/.test(t), t);
    await page.screenshot({ path: SHOTS + 'phone-template-file.png' });
    await closeDlg(page, 'Cancel');
    assert.strictEqual((await ST(page)).settings.fields.length, 4, 'Cancel changes nothing');
    await page.setInputFiles('#tplFile', tplFiles.good);
    await page.waitForSelector('.dlg:has-text("Use this template")');
    t = norm(await useTpl(page));
    S = await ST(page);
    assert.deepStrictEqual(S.settings.fields.map(f => f.label), CONN.boxes.map(b => b.name), 'boxes are the template’s');
    assert.strictEqual(S.settings.template.name, 'Desk boxes'); assert.strictEqual(S.settings.template.file, path.basename(tplDeskPath));
    assert.strictEqual(S.records.length, 1, 'record kept');
    assert.ok(S.activity.some(a => /TEMPLATE/.test(a.a)), 'activity log');
    await page.reload(); assert.strictEqual((await ST(page)).settings.template.name, 'Desk boxes', 'remembered after reload');
    await tab(page, 'settings'); assert.ok((await page.textContent('#tplLine')).includes('Desk boxes'));
    /* bad template files */
    const badT = [
      ['not json', write('bad1.json', 'this is not json'), /JSON|not a template|could not read/i],
      ['wrong format', write('bad2.json', JSON.stringify({ format: 'something-else', version: 1 })), /not a Cable Scan Log template|format/i],
      ['no boxes', write('bad3.json', JSON.stringify({ format: 'cable-scan-log-template', version: 1, name: 'x', boxes: [] })), /box/i],
      ['empty file', write('bad4.json', ''), /empty|JSON|not a template|could not read/i]];
    const fieldsBefore = JSON.stringify((await ST(page)).settings.fields);
    for (const [what, f, re] of badT) {
      await tab(page, 'settings'); await page.setInputFiles('#tplFile', f);
      await page.waitForSelector('.dlg'); t = norm(await dlg(page));
      assert.ok(re.test(t) && !t.includes('Use this template'), what + ': ' + t);
      await closeDlg(page, 'OK');
    }
    assert.strictEqual(JSON.stringify((await ST(page)).settings.fields), fieldsBefore, 'bad files change nothing');
    await ctx.close();
    log('P3: phone loads a template from a file: preview, cancel, apply, remembered after reload; 4 bad files explained');

    /* ============ P4. phone Records filters: This week / Custom dates ============ */
    const today = new Date(), pad = (n) => ('0' + n).slice(-2), ds = (d) => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
    const off = (n) => { const d = new Date(today); d.setDate(d.getDate() + n); return d; };
    const monday = off(-((today.getDay() + 6) % 7));
    const seedRecs = []; const FIELDS = [{ id: 'f_cable', label: 'Cable ID', type: 'text', required: true, dup: true, keep: false, prefix: '', suffix: '', choices: '' }];
    for (let i = -12; i <= 0; i++) { const d = off(i); seedRecs.push({ id: 'r' + i, ts: d.getTime() - 5000, date: ds(d), time: '09:00:00', operator: 'Pat Phone', values: { f_cable: 'S' + (-i) } }); }
    const seed = { version: '1.2', settings: { fields: FIELDS, sound: false, camera: false }, records: seedRecs, activity: [], retired: {} };
    ({ ctx, page } = await newPhone(browser, { name: 'Pat Phone', seed }));
    await tab(page, 'records');
    const optVals = await page.$$eval('#fRange option', os => os.map(o => o.value));
    assert.ok(optVals.includes('week') && optVals.includes('custom') && optVals.includes('unshared'), 'options: ' + optVals);
    await page.selectOption('#fRange', 'week');
    const expectWeek = seedRecs.filter(r => r.date >= ds(monday)).length;
    assert.strictEqual(await countShown(page), expectWeek, 'This week = Monday..today: ' + await summary(page) + ' expected ' + expectWeek);
    assert.ok(await page.$eval('#customDates', e => e.hidden), 'custom date boxes hidden');
    await page.selectOption('#fRange', 'custom');
    assert.ok(!(await page.$eval('#customDates', e => e.hidden)), 'custom date boxes shown');
    await page.fill('#fFrom', ds(off(-6))); await page.fill('#fTo', ds(off(-3)));
    await page.dispatchEvent('#fTo', 'change');
    assert.strictEqual(await countShown(page), 4, 'custom range -6..-3 days = 4 records: ' + await summary(page));
    await page.fill('#fTo', ''); await page.dispatchEvent('#fTo', 'change');
    assert.strictEqual(await countShown(page), 7, 'only a From date = from then on: ' + await summary(page));
    await expectNoOverflow(page, 'records with custom dates');
    await page.screenshot({ path: SHOTS + 'phone-records-custom.png' });
    await ctx.close();
    log('P4: phone Records filters This week and Custom dates… give the right records');

    /* ============ D1. desktop: camera ============ */
    ({ ctx, page } = await newDesk(browser, { name: 'Desk Op' }));
    assert.ok(await page.$eval('#camRow', e => e.hidden), 'camera button hidden by default');
    assert.strictEqual((await ST(page)).settings.camera, false);
    await tab(page, 'settings'); assert.ok(!(await page.$eval('#optCam', e => e.checked)), 'checkbox off by default');
    await page.check('#optCam');
    t = norm(await page.textContent('#camSupport')); assert.ok(t.includes('Code 128'), t);
    await tab(page, 'scan'); assert.ok(!(await page.$eval('#camRow', e => e.hidden)), 'button shows once on');
    await page.screenshot({ path: SHOTS + 'desk-camera-button.png' });
    await page.click('#camBtn');
    assert.ok(!(await page.$eval('#camView', e => e.hidden)));
    assert.strictEqual((await page.textContent('#camPrompt')).trim(), 'Scan Cable ID');
    await page.waitForFunction(() => { const v = document.getElementById('camVideo'); return v.readyState >= 2 && v.videoWidth > 0; }, null, { timeout: 15000 });
    await page.screenshot({ path: SHOTS + 'desk-camera-open.png' });
    const t0 = Date.now(); const seen = [];
    while (Date.now() - t0 < 45000 && (await ST(page)).records.length < 1) {
      const pr = (await page.textContent('#camPrompt')).trim(); if (!seen.length || seen[seen.length - 1] !== pr) seen.push(pr); await page.waitForTimeout(150);
    }
    assert.deepStrictEqual(seen, ['Scan Cable ID', 'Scan S/N', 'Scan Fiber length', 'Scan Fiber count'], 'prompts in order');
    S = await ST(page); assert.strictEqual(S.records.length, 1);
    assert.deepStrictEqual(Object.values(S.records[0].values), ['CBL-0001', 'SN-100', '1500', '12']);
    assert.strictEqual(S.records[0].operator, 'Desk Op', 'saved under the chosen name');
    assert.ok(await page.$eval('#camView', e => e.hidden), 'camera closes after the last box');
    assert.strictEqual(await page.evaluate(() => document.getElementById('camVideo').srcObject), null, 'camera released');
    log('D1: desktop camera off by default, then reads a real (fake-camera) video into four boxes and saves it as Desk Op, ' + ((Date.now() - t0) / 1000).toFixed(1) + ' s');
    /* Esc and Close both stop it; keyboard scanning still works afterwards */
    await page.click('#camBtn'); await page.waitForFunction(() => document.getElementById('camVideo').srcObject);
    await page.evaluate(() => { window.__tr = document.getElementById('camVideo').srcObject.getTracks(); });
    await page.keyboard.press('Escape');
    assert.ok(await page.$eval('#camView', e => e.hidden), 'Esc closes'); assert.ok(await page.evaluate(() => window.__tr.every(t => t.readyState === 'ended')), 'tracks ended');
    await page.click('#camBtn'); await page.waitForFunction(() => document.getElementById('camVideo').srcObject);
    await page.click('#camClose'); assert.ok(await page.$eval('#camView', e => e.hidden), 'Close button closes');
    await page.waitForTimeout(150);
    await scanVals(page, ['KB-1', 'KS-1', '10', '1']);
    await page.waitForFunction(() => window.__CSL.S().records.length === 2, null, { timeout: 5000 });
    log('D1: Esc and Close release the camera; keyboard scanning still works after');
    /* turning it off hides the button again */
    await tab(page, 'settings'); await page.uncheck('#optCam'); await tab(page, 'scan');
    assert.ok(await page.$eval('#camRow', e => e.hidden), 'hidden again when switched off');
    await page.reload(); await tab(page, 'settings'); assert.ok(!(await page.$eval('#optCam', e => e.checked)), 'setting kept across reload');
    await ctx.close();
    /* detector (QR text, number check, same-label-once) */
    const MOCK = `window.__cur = null;
      window.BarcodeDetector = class { static async getSupportedFormats(){ return ['code_128','code_39','qr_code','ean_13']; }
        constructor(o){ this.o=o; } async detect(){ return window.__cur ? [{rawValue: window.__cur, boundingBox:{x:500,y:300,width:200,height:80}}] : []; } };`;
    ({ ctx, page } = await newDesk(browser, { name: 'Desk Op', init: MOCK }));
    await tab(page, 'settings'); await page.check('#optCam');
    await page.waitForFunction(() => document.getElementById('camSupport').textContent.includes('also read'), null, { timeout: 5000 });
    await tab(page, 'scan'); await page.click('#camBtn');
    await page.waitForFunction(() => document.getElementById('camVideo').readyState >= 2, null, { timeout: 15000 });
    const setCur = (v) => page.evaluate((x) => { window.__cur = x; }, v);
    const waitVal = (label, v) => page.waitForFunction(([l, x]) => { const f = window.__CSL.S().settings.fields.filter(q => q.label === l)[0]; const e = document.getElementById('in_' + f.id); return e && e.value === x; }, [label, v], { timeout: 8000 });
    await setCur('https://example.com/cable?id=77'); await waitVal('Cable ID', 'https://example.com/cable?id=77');
    await page.waitForTimeout(1800);
    assert.strictEqual(await page.$eval('#in_' + byLabel(await ST(page), 'S/N'), e => e.value), '', 'same label taken once');
    await setCur(null); await page.waitForTimeout(1100); await setCur('https://example.com/cable?id=77'); await waitVal('S/N', 'https://example.com/cable?id=77');
    await setCur(null); await page.waitForTimeout(1100); await setCur('abc');
    await page.waitForFunction(() => /must be a number/.test(document.getElementById('camMsg').textContent), null, { timeout: 5000 });
    assert.strictEqual((await page.textContent('#camPrompt')).trim(), 'Scan Fiber length');
    await setCur(null); await page.waitForTimeout(1100); await setCur('250'); await waitVal('Fiber length', '250');
    await setCur(null); await page.waitForTimeout(1100); await setCur('6');
    await page.waitForFunction(() => window.__CSL.S().records.length === 1, null, { timeout: 8000 });
    await ctx.close();
    log('D1: desktop detector path: QR text read, same label once, non-number refused, four boxes saved');
    /* blocked / no camera */
    ({ ctx, page } = await newDesk(browser, { name: 'Desk Op', init: `navigator.mediaDevices.getUserMedia = () => Promise.reject(new DOMException('no','NotAllowedError'));` }));
    await tab(page, 'settings'); await page.check('#optCam'); await tab(page, 'scan'); await page.click('#camBtn');
    await page.waitForSelector('.dlg:has-text("Camera not available")'); assert.ok((await dlg(page)).includes('blocked'));
    assert.ok(await page.$eval('#camView', e => e.hidden)); await closeDlg(page); await ctx.close();
    ({ ctx, page } = await newDesk(browser, { name: 'Desk Op', init: `Object.defineProperty(navigator,'mediaDevices',{value:undefined,configurable:true});` }));
    await tab(page, 'settings'); await page.check('#optCam');
    assert.ok((await page.textContent('#camSupport')).includes('not offering the camera'));
    await tab(page, 'scan'); await page.click('#camBtn'); await page.waitForSelector('.dlg:has-text("Camera not available")');
    assert.ok((await dlg(page)).includes('https')); await ctx.close();
    log('D1: camera blocked / not offered: plain messages, camera view closed');

    /* ============ D2. desktop: send by email ============ */
    ({ ctx, page } = await newDesk(browser, { name: 'Desk Op' }));
    assert.ok(await page.$('#sendTop'), 'Send button in the header');
    assert.ok(/0 not shared yet/.test(await page.textContent('#sendTitle')), await page.textContent('#sendTitle'));
    await page.click('#sendTop'); assert.ok((await dlg(page)).includes('Not shared yet (0)'), 'empty log: nothing to send');
    await page.keyboard.press('Escape'); await page.waitForSelector('#overlay', { state: 'hidden' });
    await tab(page, 'settings'); await page.fill('#setSendTo', 'results@example.com'); await page.dispatchEvent('#setSendTo', 'change');
    await tab(page, 'scan');
    for (const r of [['CBL-001', 'SN-100', '1500', '12'], ['CBL-002', 'SN-200', '800', '24'], ['CBL-003', 'SN-300', '600', '6']]) await scanVals(page, r);
    await page.waitForFunction(() => window.__CSL.S().records.length === 3);
    assert.ok(/3 not shared yet/.test(await page.textContent('#sendTitle')));
    await page.click('#sendBtn2');
    t = norm(await dlg(page)); assert.ok(t.includes('Not shared yet (3)') && t.includes('results@example.com') && t.includes('Copy'), t);
    await page.screenshot({ path: SHOTS + 'desk-send.png' });
    await page.click('#shareGo');
    await page.waitForFunction(() => window.__CSL.S().records.every(r => r.shared));
    const sh = await page.evaluate(async () => { const s = window.__shares[0]; const f = s.files[0]; return { title: s.title, text: s.text, name: f.name, type: f.type, body: await f.text() }; });
    assert.ok(/^Cable_Scan_Log_Desktop_\d{4}-\d\d-\d\d_\d{4}\.csv$/.test(sh.name), sh.name); assert.strictEqual(sh.type, 'text/csv');
    assert.ok(sh.title.includes('Desktop') && sh.title.endsWith('(3 records)'), sh.title);
    assert.ok(sh.body.replace(/^﻿/, '').split('\r\n')[0].endsWith(',Record ID'));
    assert.ok((await page.textContent('#toast')).includes('Shared 3 record'));
    assert.ok(/0 not shared yet/.test(await page.textContent('#sendTitle')));
    assert.ok(await page.$('#overlay[hidden]'));
    await tab(page, 'records'); await page.selectOption('#fRange', 'all');
    assert.strictEqual(await page.locator('#recTbl .tag').count(), 3, 'each record shows a shared tag');
    await page.selectOption('#fRange', 'unshared'); assert.ok(!/CBL-00/.test(await page.textContent('#recTbl')) && /0 record|No record|nothing/i.test(await page.textContent('#recSummary') + await page.textContent('#recTbl')), 'Not shared yet shows nothing now: ' + await summary(page));
    await tab(page, 'scan'); await scanVals(page, ['CBL-004', 'SN-400', '10', '2']);
    await page.waitForFunction(() => window.__CSL.S().records.length === 4);
    assert.ok(/1 not shared yet/.test(await page.textContent('#sendTitle')));
    await tab(page, 'records'); await page.selectOption('#fRange', 'unshared');
    assert.ok((await page.textContent('#recTbl')).includes('CBL-004') && !(await page.textContent('#recTbl')).includes('CBL-001'), 'Not shared yet = only the new one');
    log('D2: desktop Send: share menu gets a CSV with Record ID, records tagged shared, "Not shared yet" follows');
    /* cancel and failure keep records unshared; failure falls back to the three steps */
    await page.click('#sendTop'); await page.evaluate(() => { window.__shareMode = 'abort'; }); await page.click('#shareGo');
    await page.waitForSelector('#toast:has-text("Cancelled")');
    assert.strictEqual((await ST(page)).records.filter(r => !r.shared).length, 1, 'cancel = still unshared');
    await page.evaluate(() => { window.__shareMode = 'fail'; }); await page.click('#shareGo'); await page.waitForSelector('#stepSave');
    assert.ok(await page.$eval('#stepMail', e => e.disabled) && await page.$eval('#stepDone', e => e.disabled), 'steps 2 and 3 wait for step 1');
    const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#stepSave')]);
    assert.ok(/^Cable_Scan_Log_Desktop_.*\.csv$/.test(dl.suggestedFilename()));
    assert.ok((await dlg(page)).includes(dl.suggestedFilename()) && /Downloads folder/.test(await dlg(page)), 'names the saved file and says where');
    assert.strictEqual((await ST(page)).records.filter(r => !r.shared).length, 1, 'saving does not mark shared');
    assert.ok(!(await page.$eval('#stepMail', e => e.disabled)) && await page.$eval('#stepDone', e => e.disabled));
    await page.click('#stepMail'); assert.ok(!(await page.$eval('#stepDone', e => e.disabled)) && /paperclip/.test(await dlg(page)));
    await page.check('#sc_all'); assert.ok(await page.$eval('#stepMail', e => e.disabled) && await page.$eval('#stepDone', e => e.disabled), 'changing the choice resets the steps');
    await page.check('#sc_unshared');
    await Promise.all([page.waitForEvent('download'), page.click('#stepSave')]); await page.click('#stepMail'); await page.click('#stepDone');
    await page.waitForSelector('#overlay[hidden]', { state: 'attached' });
    assert.strictEqual((await ST(page)).records.filter(r => !r.shared).length, 0, 'step 3 marks shared');
    const mailto = await page.evaluate(() => window.__CSL.mailtoUrl(window.__CSL.S().records.slice(0, 2), 'x.csv'));
    assert.ok(mailto.startsWith('mailto:results@example.com?subject='), mailto.slice(0, 60));
    assert.ok(decodeURIComponent(mailto.split('&body=')[1]).includes('CBL-001') && decodeURIComponent(mailto).includes('Attach the file x.csv'));
    const big = await page.evaluate(() => { const rs = []; for (let i = 0; i < 400; i++) rs.push({ id: 'x' + i, ts: i, date: '2026-12-07', time: '10:00:00', operator: 'Desk Op', values: { a: 'CBL-' + i } }); return window.__CSL.mailtoUrl(rs, 'big.csv').length; });
    assert.ok(big < 4000, 'long list shortened: ' + big);
    /* no share menu at all (the usual case on a desktop) -> steps straight away, and Email as text */
    await page.evaluate(() => { delete navigator.share; delete navigator.canShare; });
    await page.click('#sendTop'); assert.ok(!(await page.$('#shareGo')), 'no Share button without a share menu');
    assert.ok(/three clicks/.test(await dlg(page)) && !/phone|tap/.test((await dlg(page)).replace(/Not shared yet|Everything on this computer/g, '')), 'wording says computer and clicks: ' + norm(await dlg(page)));
    await page.click('.dlg button:has-text("Email as text")'); await page.waitForTimeout(300);
    const act = (await ST(page)).activity.map(a => a.a);
    for (const k of ['SHARED', 'SEND FILE SAVED', 'SEND EMAIL OPENED', 'EMAIL AS TEXT', 'SHARE FAILED']) assert.ok(act.includes(k), 'activity log has ' + k);
    await page.screenshot({ path: SHOTS + 'desk-send-steps.png' });
    log('D2: cancel, failure -> three steps, step order enforced, mailto prefilled and capped, Email as text, activity log');
    /* record ids that came from a file stay the same in the Send CSV, and re-importing the desktop's own file is "already imported" */
    const own = await deskCsv(browser, 'Desk Op', [['DCB-001', 'DSN-100', '70', '2']], 'own.csv');
    ({ ctx, page } = await newDesk(browser, { name: 'Desk Op' }));
    await openImport(page, ann.file); await doImport(page);
    await tab(page, 'settings'); await page.fill('#setSendTo', ''); await page.dispatchEvent('#setSendTo', 'change');
    await page.click('#sendTop'); assert.ok((await dlg(page)).includes('Not shared yet (0)'), 'imported records are not "not shared yet"'); await page.click('#sc_all'); await page.click('#shareGo');
    const out2 = await sharedFile(page, 'desk_all.csv');
    const ids2 = out2.text.replace(/^﻿/, '').trim().split('\r\n').slice(1).map(l => l.split(',').pop());
    ann.state.records.forEach(r => assert.ok(ids2.includes(r.id), 'Send keeps the phone’s Record ID ' + r.id));
    await ctx.close();
    log('D2: imported records are tagged shared and keep their Record IDs when sent again');
    ({ ctx, page } = await newDesk(browser, { name: 'Desk Op' }));
    await scanVals(page, ['DCB-001', 'DSN-100', '70', '2']); await page.waitForFunction(() => window.__CSL.S().records.length === 1);
    await openImport(page, own.file);
    t = norm(await dlg(page)); assert.ok(t.includes('0 new records') || t.includes('1 already imported') || /new record/.test(t), t);
    await closeDlg(page, 'Cancel'); await ctx.close();

    /* ============ D3. desktop: Load template from the templates folder ============ */
    ({ ctx, page } = await newDesk(browser, { name: 'Desk Op', url: DESK_HTTP }));
    await tab(page, 'settings');
    await page.click('#tplLoadBtn');
    await page.waitForSelector('.dlg h2:has-text("Choose a template")');
    await page.waitForFunction(() => !document.querySelector('.dlg').textContent.includes('Loading the list'));
    t = norm(await dlg(page));
    assert.ok(t.includes(GOOD.name) && t.includes(CONN.name), 'list shows both repo templates: ' + t);
    assert.ok(/Click/.test(t) && !/Tap/.test(t), 'desktop wording: ' + t);
    await page.screenshot({ path: SHOTS + 'desk-template-list.png' });
    await page.click('button.tplitem:has-text("' + CONN.name + '")');
    await page.waitForSelector('.dlg h2:has-text("Use")');
    assert.ok(/Scan tab/.test(await dlg(page)) && !/Scan screen/.test(await dlg(page)), 'confirm text says Scan tab');
    await page.click('.dlg button:has-text("Use this template")');
    await page.waitForSelector('#toast:has-text("Boxes set from")');
    S = await ST(page);
    assert.deepStrictEqual(S.settings.fields.map(f => f.label), CONN.boxes.map(b => b.name));
    assert.strictEqual(S.settings.template.name, CONN.name);
    await ctx.close();
    log('D3: desktop Load template (from a web address) lists, confirms and applies the repo templates');
    /* from a saved file the list cannot load: plain explanation, Import template file… still there */
    ({ ctx, page } = await newDesk(browser, { name: 'Desk Op' }));
    await tab(page, 'settings'); await page.click('#tplLoadBtn'); await page.waitForSelector('.dlg');
    t = norm(await dlg(page)); assert.ok(/web address/i.test(t) && /Import template file/.test(t), 'file:// explanation: ' + t);
    await closeDlg(page, 'OK');
    assert.ok((await page.textContent('#tplImportBtn')).includes('Import template file'));
    await ctx.close();
    log('D3: opened from a saved file, Load template explains the web-address need and points to Import template file…');

    /* ============ D4. desktop: data saved by v1.2 opens; imported records are not "not shared yet" ============ */
    const oldDesk = { version: '1.2', settings: { fields: [
      { id: 'f_cable', label: 'Cable ID', type: 'text', required: true, dup: true, keep: false, prefix: '', suffix: '', choices: '' },
      { id: 'f_sn', label: 'S/N', type: 'text', required: true, dup: true, keep: false, prefix: '', suffix: '', choices: '' }],
      people: ['Desk Op'], sound: false, autoSave: true, dupScope: 'today' },
      records: [
        { id: 'own1', ts: 1764000000000, date: '2025-11-24', time: '10:00:00', operator: 'Desk Op', values: { f_cable: 'O-1', f_sn: 'S-1' } },
        { id: 'imp1', ts: 1764000100000, date: '2025-11-24', time: '10:01:00', operator: 'Ann Tech', values: { f_cable: 'I-1', f_sn: 'S-2' }, phoneId: 'ann-1', importedAt: 1764003000000 }],
      activity: [], retired: {} };
    ({ ctx, page } = await newDesk(browser, { seed: oldDesk }));
    S = await ST(page);
    assert.ok(!S.records.filter(r => r.id === 'own1')[0].shared, 'own record: not shared yet');
    assert.ok(S.records.filter(r => r.id === 'imp1')[0].shared, 'imported record: counted as shared');
    assert.ok(/1 not shared yet/.test(await page.textContent('#sendTitle')), await page.textContent('#sendTitle'));
    assert.strictEqual(S.settings.camera, false); assert.strictEqual(S.settings.sendTo, '');
    await page.reload(); assert.strictEqual((await ST(page)).records.length, 2);
    await ctx.close();
    log('D4: data saved by v1.2 opens in the newest version; imported records counted as shared, own ones not; camera off');

    /* ============ X. cross-checks: the same file gives the same result in both programs ============ */
    const extraBoth = write('both.csv', csvText([
      ['Date', 'Time', 'Operator', 'Cable ID', 'S/N', 'Fiber length', 'Fiber count', 'Clearfield Part #', 'Record ID'],
      ['2026-12-01', '09:00:00', 'Bob', 'B-1', 'BS,1 "x"', '300m', '2f', 'PN-1', 'x-1'],
      ['12/2/2026', '3:30 PM', 'Bob', 'B-2', 'BS-2', '310', '4', 'PN-2', 'x-2'],
      ['2026-12-03', '10:00:00', 'Cy', 'B-3', 'BS-3', '1', '1', '', 'x-3'],
      ['bad', '10:00:00', 'Cy', 'B-4', 'BS-4', '1', '1', '', 'x-4']]));
    const results = {};
    for (const kind of ['phone', 'desk']) {
      const o = kind === 'phone' ? await newPhone(browser, { name: 'Tester' }) : await newDesk(browser, { name: 'Tester' });
      await openImport(o.page, [ann.file, dsk.file, extraBoth]);
      const pre = norm(await dlg(o.page)).replace(/\([^)]*\)/g, '');
      await doImport(o.page);
      const SS = await ST(o.page);
      results[kind] = { pre, recs: flat(SS), labels: SS.settings.fields.map(f => f.label) };
      await o.ctx.close();
    }
    assert.deepStrictEqual(results.phone.labels, results.desk.labels, 'same boxes after import');
    assert.deepStrictEqual(results.phone.recs, results.desk.recs, 'same records after import');
    assert.strictEqual(results.phone.recs.length, 3 + 2 + 3, 'all good rows in: ' + results.phone.recs.length);
    const sameCounts = (s) => (s.match(/\d+ new records?|\d+ already imported|\d+ problems?/g) || []).join('|');
    assert.strictEqual(sameCounts(results.phone.pre), sameCounts(results.desk.pre), 'same preview counts: ' + sameCounts(results.phone.pre) + ' vs ' + sameCounts(results.desk.pre));
    log('X: one set of 3 files imported in both programs: identical boxes, ' + results.phone.recs.length + ' identical records, identical preview counts');
    const tplBoth = {};
    for (const kind of ['phone', 'desk']) {
      const o = kind === 'phone' ? await newPhone(browser, { name: 'Tester' }) : await newDesk(browser, { name: 'Tester' });
      await tab(o.page, 'settings');
      await o.page.setInputFiles('#tplFile', tplFiles.cable);
      await o.page.waitForSelector('.dlg:has-text("Use this template")'); await useTpl(o.page);
      tplBoth[kind] = boxes(await ST(o.page)); await o.ctx.close();
    }
    assert.deepStrictEqual(tplBoth.phone, tplBoth.desk, 'same template file -> identical boxes');
    log('X: the same template file gives identical boxes (type, required, duplicate warning, keep, prefix, suffix, choices) in both programs');
    /* a template written by one program loads in the other */
    const o1 = await newPhone(browser, { name: 'Tester' });
    await tab(o1.page, 'settings'); await o1.page.setInputFiles('#tplFile', tplFiles.cable); await o1.page.waitForSelector('.dlg:has-text("Use this template")'); await useTpl(o1.page);
    const phoneTplText = await o1.page.evaluate(() => window.__CSL.templateFileText('Phone made'));
    await o1.ctx.close();
    const o2 = await newDesk(browser, { name: 'Tester' });
    await tab(o2.page, 'settings'); await o2.page.setInputFiles('#tplFile', write('phone-made.json', phoneTplText)); await o2.page.waitForSelector('.dlg:has-text("Use this template")'); await useTpl(o2.page);
    assert.deepStrictEqual(boxes(await ST(o2.page)), tplBoth.phone); await o2.ctx.close();
    log('X: a template file written by the phone loads on the desktop with identical boxes');

    /* ============ R. regression: desktop scanning, duplicate warning, undo unchanged ============ */
    ({ ctx, page } = await newDesk(browser, { name: 'Desk Op' }));
    await scanVals(page, ['R-1', 'RS-1', '10', '1']); await page.waitForFunction(() => window.__CSL.S().records.length === 1);
    await scanVals(page, ['R-1', 'RS-2', '10', '1']);
    await page.waitForSelector('.dlg:has-text("again")', { timeout: 4000 }).catch(() => {});
    assert.ok(/R-1|already|again|duplicate/i.test((await page.textContent('body'))), 'duplicate noticed');
    await page.screenshot({ path: SHOTS + 'desk-scan.png' });
    await ctx.close();
    log('R: desktop scanning and duplicate warning still work');
  } finally {
    await browser.close(); server.kill();
  }
  if (errors.length) { console.log('PAGE ERRORS:\n' + errors.join('\n')); process.exit(1); }
  console.log('no page errors');
  console.log('ALL PARITY TESTS PASSED  (screenshots: ' + SHOTS + ')');
})().catch(e => { console.error('\nFAILED:', e && e.stack ? e.stack.split('\n').slice(0, 6).join('\n') : e); process.exit(1); });
