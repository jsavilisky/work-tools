/* Cable Scan Log desktop test - Playwright + Chromium.
   Run:  node cable-scan-log/tests/t_desktop.js [path to the desktop .html]     (needs: npm i -g playwright, Google Chrome at /usr/bin/google-chrome)
   The phone CSV files used here are made by the real phone app (programs/mobile) through its Send button, in an emulated iPhone,
   then imported into the desktop page opened from a saved file (file://), the way it is used.
   Not covered: a real phone's share sheet, files saved again by a real Excel, the linked save file (the browser's file picker
   cannot be driven here), Edge. */
const { chromium, devices } = require('playwright');
const assert = require('assert');
const path = require('path'), os = require('os'), fs = require('fs');
const { spawn } = require('child_process');
const ROOT = path.resolve(__dirname, '../programs');
const DESK_FILE = path.resolve(process.argv[2] || path.join(ROOT, fs.readdirSync(ROOT).filter(f => /^Cable_Scan_Log_v[\d.]+\.html$/.test(f))[0]));
const VER = DESK_FILE.match(/_v([\d.]+)\.html$/)[1];
const DESK = 'file://' + DESK_FILE;
const MOB_DIR = path.join(ROOT, 'mobile');
const MOB_NAME = fs.readdirSync(MOB_DIR).filter(f => /^Cable_Scan_Log_Mobile_v[\d.]+\.html$/.test(f))[0];
const PORT = 8779, MOB_URL = 'http://localhost:' + PORT + '/' + MOB_NAME;
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'csl-desk-'));
const SHOTS = path.join(os.tmpdir(), 'csl-desk-shots') + path.sep; fs.mkdirSync(SHOTS, { recursive: true });
const dev = (n) => { const d = Object.assign({}, devices[n]); delete d.defaultBrowserType; return d; };
const log = (m) => console.log(m);
const errors = [];
const GOOD = JSON.parse(fs.readFileSync(path.join(MOB_DIR, 'templates', 'cable-scan.json'), 'utf8'));
const CONN = JSON.parse(fs.readFileSync(path.join(MOB_DIR, 'templates', 'cid-sn-p-conntype.json'), 'utf8'));
const BOB_TPL = { format: 'cable-scan-log-template', version: 1, name: 'Parts check', description: 'test', boxes: [
  { name: 'Cable ID', type: 'text', required: true, warnDuplicate: true }, { name: 'S/N', type: 'text', required: true, warnDuplicate: true },
  { name: 'Clearfield Part #', type: 'text', required: true }, { name: 'Connector Type', type: 'text', required: true }] };
const TPLS = { 'index.json': { templates: ['cable-scan.json', 'parts.json'] }, 'cable-scan.json': GOOD, 'parts.json': BOB_TPL };
const SHARE_MOCK = `
  window.__shares = [];
  navigator.canShare = function(d){ return !!(d && d.files && d.files.length); };
  navigator.share = function(d){ window.__shares.push({ title: d.title, text: d.text, files: d.files }); return Promise.resolve(); };`;

function serve() {
  const p = spawn('python3', ['-m', 'http.server', String(PORT), '--directory', MOB_DIR], { stdio: 'ignore' });
  return new Promise(r => setTimeout(() => r(p), 1200));
}
/* ---------- phone side: makes real phone CSV files with the phone app's own Send button ---------- */
async function serveTemplates(page, map) {
  await page.route('**/templates/**', (route) => {
    const f = decodeURIComponent(new globalThis.URL(route.request().url()).pathname.split('/templates/')[1]);
    if (!(f in map)) return route.fulfill({ status: 404, body: 'nope' });
    const v = map[f]; return route.fulfill({ status: 200, contentType: 'application/json', body: typeof v === 'string' ? v : JSON.stringify(v) });
  });
}
async function phoneScan(page, vals) {
  await page.click('.bottom button[data-tab=scan]');
  await page.click('#in_' + (await page.evaluate(() => window.__CSL.S().settings.fields[0].id)));
  for (const v of vals) { await page.keyboard.type(v, { delay: 2 }); await page.keyboard.press('Enter'); }
}
async function phoneUse(page, label) {
  await page.click('.bottom button[data-tab=settings]'); await page.click('#tplLoadBtn');
  await page.waitForSelector('.dlg h2:has-text("Choose a template")');
  await page.waitForFunction(() => !document.querySelector('.dlg').textContent.includes('Loading the list'));
  await page.click('button.tplitem:has-text("' + label + '")');
  await page.waitForSelector('.dlg h2:has-text("Use")'); await page.click('.dlg button:has-text("Use this template")');
  await page.waitForSelector('#overlay', { state: 'hidden' });
}
async function phoneCsv(browser, tech, steps, fileName) {
  const ctx = await browser.newContext({ ...dev('iPhone 13'), acceptDownloads: true, serviceWorkers: 'block' });
  await ctx.addInitScript(SHARE_MOCK);
  const page = await ctx.newPage();
  page.on('pageerror', e => errors.push('PHONE PAGEERR ' + e.message));
  await serveTemplates(page, TPLS);
  await page.goto(MOB_URL); await page.keyboard.type(tech); await page.keyboard.press('Enter');
  for (const st of steps) { await phoneUse(page, st.template); for (const rec of st.records) await phoneScan(page, rec); }
  await page.click('#sendTop'); await page.click('#shareGo');
  await page.waitForFunction(() => window.__shares.length > 0);
  const b64 = await page.evaluate(async () => { const u = new Uint8Array(await window.__shares[0].files[0].arrayBuffer()); let s = ''; for (const x of u) s += String.fromCharCode(x); return btoa(s); });
  const file = path.join(TMP, fileName); fs.writeFileSync(file, Buffer.from(b64, 'base64'));
  const state = await page.evaluate(() => JSON.parse(JSON.stringify(window.__CSL.S())));
  await ctx.close();
  return { file, state, text: fs.readFileSync(file, 'utf8') };
}
/* ---------- desktop side ---------- */
async function fresh(browser, opts) {
  opts = opts || {};
  const ctx = await browser.newContext({ viewport: opts.viewport || { width: 1280, height: 900 }, acceptDownloads: true });
  if (opts.seed) await ctx.addInitScript((d) => { if (!localStorage.getItem('cableScanLog.data')) localStorage.setItem('cableScanLog.data', JSON.stringify(d)); }, opts.seed);
  const page = await ctx.newPage();
  page.on('pageerror', e => errors.push('PAGEERR ' + e.message));
  page.on('console', m => { if (m.type() === 'error') errors.push('console: ' + m.text()); });
  await page.goto(DESK);
  return { ctx, page };
}
async function addName(page, name) { await page.click('#opAdd'); await page.fill('#opNew', name); await page.press('#opNew', 'Enter'); }
async function scan(page, vals) { for (const v of vals) { await page.keyboard.type(v, { delay: 2 }); await page.keyboard.press('Enter'); } }
const DS = (p) => p.evaluate(() => JSON.parse(JSON.stringify(window.__CSL.S())));
const tab = (p, t) => p.click('.tabs button[data-tab=' + t + ']');
const dlg = (p) => p.textContent('.dlg');
const closeDlg = async (p, label) => { await p.click('.dlg button:has-text("' + (label || 'OK') + '")'); await p.waitForSelector('#overlay', { state: 'hidden' }); };
async function openImport(page, files) {
  await tab(page, 'records');
  await page.setInputFiles('#importFile', files);
  await page.waitForSelector('.dlg h2:has-text("Import files")');
  await page.waitForFunction(() => /new record/.test(document.querySelector('.dlg').textContent));
}
/* confirm a template: click "Use this template", then close the "Template loaded" notice that follows */
const useTpl = async (p) => { await p.click('.dlg button:has-text("Use this template")'); await p.waitForSelector('.dlg h2:has-text("Template loaded")'); return dlg(p); };
const importBtn = (p) => p.locator('#overlay .btnrow button').nth(1);
async function doImport(page) { await importBtn(page).click(); await page.waitForSelector('.dlg h2:has-text("Import finished")'); const t = await dlg(page); await closeDlg(page); return t; }
const write = (name, text) => { const f = path.join(TMP, name); fs.writeFileSync(f, text); return f; };
const fieldIdByLabel = (S, l) => S.settings.fields.filter(f => f.label === l)[0].id;
function seedData(fields, records) {
  return { version: '1.1', settings: { fields: fields, people: ['Desk Op'], sound: false, autoSave: true, dupScope: 'today' }, records: records || [], activity: [], retired: {} };
}
const F = (id, label, extra) => Object.assign({ id: id, label: label, type: 'text', required: false, dup: false, keep: false, prefix: '', suffix: '', choices: '' }, extra || {});

(async () => {
  const server = await serve();
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox'] });
  try {
    /* ============ 0. real phone files ============ */
    const ann = await phoneCsv(browser, 'Ann Tech', [{ template: 'Cable scan', records: [['CBL-001', 'SN-100', '1500', '12'], ['CBL-002', 'SN-200', '800', '24'], ['CBL-003', 'SN,300 "x"', '600', '6']] }], 'ann.csv');
    const bob = await phoneCsv(browser, 'Bob Tech', [{ template: 'Cable scan', records: [['CBL-010', 'SN-1000', '300', '2']] }, { template: 'Parts check', records: [['CBL-011', 'SN-1100', 'PN-77', 'LC-LC'], ['CBL-012', 'SN-1200', 'PN-78', 'MPO8']] }], 'bob.csv');
    log('phone files: ' + ann.text.replace(/^﻿/, '').split('\r\n')[0]);
    log('phone files: ' + bob.text.replace(/^﻿/, '').split('\r\n')[0]);
    assert.strictEqual(ann.state.records.length, 3); assert.strictEqual(bob.state.records.length, 3);
    assert.ok(/Connector Type,Fiber length,Fiber count,Record ID/.test(bob.text), 'bob file has the removed boxes as extra columns');

    /* ============ A. basic import into the default boxes ============ */
    let { ctx, page } = await fresh(browser);
    assert.ok((await page.textContent('h1')).includes('v' + VER));
    await addName(page, 'Desk Op');
    await scan(page, ['CBL-001', 'SN-900', '50', '2']);               // CBL-001 is already logged on this computer
    await page.waitForFunction(() => window.__CSL.S().records.length === 1);
    await openImport(page, ann.file);
    let t = await dlg(page);
    assert.ok(t.includes('ann.csv') && t.includes('3 new records') && t.includes('0 already imported') && t.includes('0 problems'), t);
    assert.ok(t.includes('1 new record repeats a cable ID or S/N that was already logged'), 'repeat count: ' + t);
    assert.ok(t.includes('Ann Tech'), 'tech name shown');
    assert.ok(t.includes('Matched by name: Cable ID, S/N, Fiber length, Fiber count'), t);
    assert.strictEqual((await importBtn(page).textContent()), 'Import 3 records');
    await page.screenshot({ path: SHOTS + 'desk-import-preview.png' });
    let before = await DS(page); assert.strictEqual(before.records.length, 1, 'nothing added before Import is clicked');
    t = await doImport(page);
    assert.ok(t.includes('3 records') && t.includes('imported'), t);
    let S = await DS(page);
    assert.strictEqual(S.records.length, 4);
    const imp = S.records.filter(r => r.phoneId);
    assert.strictEqual(imp.length, 3);
    const idCable = fieldIdByLabel(S, 'Cable ID'), idSn = fieldIdByLabel(S, 'S/N'), idLen = fieldIdByLabel(S, 'Fiber length'), idCnt = fieldIdByLabel(S, 'Fiber count');
    ann.state.records.forEach(pr => {
      const r = imp.filter(x => x.phoneId === pr.id)[0]; assert.ok(r, 'record ' + pr.id + ' imported');
      assert.strictEqual(r.date, pr.date); assert.strictEqual(r.time, pr.time); assert.strictEqual(r.operator, 'Ann Tech');
      const pv = (l) => pr.values[ann.state.settings.fields.filter(f => f.label === l)[0].id];
      assert.strictEqual(r.values[idCable], pv('Cable ID')); assert.strictEqual(r.values[idSn], pv('S/N'));
      assert.strictEqual(r.values[idLen], pv('Fiber length')); assert.strictEqual(r.values[idCnt], pv('Fiber count'));
    });
    assert.ok(imp.some(r => r.values[idSn] === 'SN,300 "x"'), 'comma and quotes survive');
    assert.ok(imp.some(r => r.values[idLen] === '1500m' && r.values[idCnt] === '12f'), 'suffix is exactly as the phone saved it (not added again)');
    assert.ok(S.settings.people.includes('Ann Tech') && S.settings.people.includes('Desk Op'));
    assert.ok(S.activity.some(a => a.a === 'PHONE FILES IMPORTED' && /3 new records/.test(a.d) && /ann\.csv/.test(a.d)), 'activity log entry');
    assert.deepStrictEqual(S.records.map(r => r.ts).slice().sort((a, b) => a - b), S.records.map(r => r.ts), 'records stay in time order');
    await page.selectOption('#fRange', 'all');
    const tbl = await page.textContent('#recTbl'); assert.ok(tbl.includes('CBL-003') && tbl.includes('Ann Tech'), 'shown on the Records tab');
    assert.ok((await page.textContent('#opSel')).includes('Ann Tech'), 'name in the Scanning as list');
    log('A: import ok - 3 new, values exact, repeat noted, name list + activity log updated');

    /* ============ B. importing the same file again ============ */
    await openImport(page, ann.file);
    t = await dlg(page);
    assert.ok(t.includes('0 new records') && t.includes('3 already imported'), t);
    assert.ok(await importBtn(page).isDisabled(), 'Import button is off when nothing is new');
    await closeDlg(page, 'Cancel');
    assert.strictEqual((await DS(page)).records.length, 4);
    /* reload the page and try again: the record IDs are kept in the saved data */
    await page.reload(); await openImport(page, ann.file);
    assert.ok((await dlg(page)).includes('3 already imported')); await closeDlg(page, 'Cancel');
    /* a second file with the same records in it (as if the tech sent twice under another name) */
    const annCopy = write('ann_again.csv', ann.text); await openImport(page, [annCopy, bob.file]);
    t = await dlg(page);
    assert.ok(t.includes('ann_again.csv') && t.includes('3 already imported') && t.includes('bob.csv'), t);
    await closeDlg(page, 'Cancel');
    log('B: same file again, after reload, and under another name: nothing doubled');

    /* ============ C. two files at once, unmatched columns become a new box ============ */
    await openImport(page, [ann.file, bob.file]);
    t = await dlg(page);
    assert.ok(/3 new records to add, 3 already imported, 0 problems/.test(t.replace(/\s+/g, ' ')), t);
    assert.ok(t.includes('Clearfield Part #') && t.includes('Connector Type') && t.includes('Add as a new box'), 'asks about the two unmatched columns');
    assert.strictEqual(await page.locator('.impcol').count(), 2);
    assert.strictEqual(await page.inputValue('.impcol:has-text("Clearfield Part #") select'), 'new', 'new box is the default');
    await page.screenshot({ path: SHOTS + 'desk-import-columns.png' });
    await doImport(page);
    S = await DS(page);
    const idPart = fieldIdByLabel(S, 'Clearfield Part #'), idConn = fieldIdByLabel(S, 'Connector Type');
    assert.deepStrictEqual(S.settings.fields.map(f => f.label), ['Cable ID', 'S/N', 'Fiber length', 'Fiber count', 'Clearfield Part #', 'Connector Type']);
    assert.strictEqual(S.records.length, 7);
    const b11 = S.records.filter(r => r.values[idPart] === 'PN-77')[0];
    assert.ok(b11 && b11.values[idConn] === 'LC-LC' && b11.values[idCable] === 'CBL-011' && b11.operator === 'Bob Tech');
    assert.ok(S.records.filter(r => r.operator === 'Bob Tech' && r.values[idLen] === '300m').length === 1, 'Bob Fiber length from the removed column matched by name');
    assert.ok(await page.$('#in_' + idPart), 'new box is on the Scan screen');
    await tab(page, 'records'); await page.selectOption('#fRange', 'all');
    const [dx] = await Promise.all([page.waitForEvent('download'), page.click('#expXlsx')]);
    const xl = path.join(TMP, 'after-import.xlsx'); await dx.saveAs(xl);
    const xb = fs.readFileSync(xl); assert.ok(xb.length > 500 && xb[0] === 0x50 && xb[1] === 0x4b, 'Excel export of imported records is a real .xlsx (zip)');
    assert.ok(xb.toString('latin1').includes('sharedStrings') || xb.toString('latin1').includes('sheet1'), 'has a sheet');
    const csv = await page.evaluate(() => window.__CSL.toCSV(window.__CSL.S().records));
    assert.strictEqual(csv.split('\r\n')[0], 'Date,Time,Operator,Cable ID,S/N,Fiber length,Fiber count,Clearfield Part #,Connector Type');
    await ctx.close();
    log('C: two files together, unmatched columns added as new boxes, CSV export header ok');

    /* ============ D. map / skip / conflicts ============ */
    const seed = seedData([F('f_a', 'Cable ID', { required: true, dup: true }), F('f_b', 'S/N', { required: true, dup: true }), F('f_n', 'Notes'), F('f_l', 'Location')]);
    ({ ctx, page } = await fresh(browser, { seed }));
    await openImport(page, bob.file);
    t = await dlg(page);
    assert.strictEqual(await page.locator('.impcol').count(), 4, 'Clearfield Part #, Connector Type, Fiber length, Fiber count are unmatched here');
    await page.selectOption('.impcol:has-text("Clearfield Part #") select', 'box:f_n');
    await page.selectOption('.impcol:has-text("Connector Type") select', 'box:f_n');
    t = await dlg(page); assert.ok(t.includes('Two columns are going into the same box (Notes)'), t);
    assert.ok(await importBtn(page).isDisabled(), 'conflict turns Import off');
    await page.screenshot({ path: SHOTS + 'desk-import-conflict.png' });
    await page.selectOption('.impcol:has-text("Connector Type") select', 'skip');
    await page.selectOption('.impcol:has-text("Fiber length") select', 'box:f_l');
    await page.selectOption('.impcol:has-text("Fiber count") select', 'skip');
    t = await dlg(page); assert.ok(!t.includes('Two columns'), 'conflict gone'); assert.ok(!(await importBtn(page).isDisabled()));
    await doImport(page);
    S = await DS(page);
    assert.deepStrictEqual(S.settings.fields.map(f => f.id), ['f_a', 'f_b', 'f_n', 'f_l'], 'no box added');
    const r11 = S.records.filter(r => r.values.f_a === 'CBL-011')[0], r10 = S.records.filter(r => r.values.f_a === 'CBL-010')[0];
    assert.deepStrictEqual(r11.values, { f_a: 'CBL-011', f_b: 'SN-1100', f_n: 'PN-77' }, JSON.stringify(r11.values));
    assert.deepStrictEqual(r10.values, { f_a: 'CBL-010', f_b: 'SN-1000', f_l: '300m' }, JSON.stringify(r10.values));
    log('D: map to a box, skip, and two columns into one box (refused) all work');
    await ctx.close();

    /* ============ E. odd files: problems, dates and times saved by Excel, other separators ============ */
    ({ ctx, page } = await fresh(browser, { seed: seedData([F('f_a', 'Cable ID', { required: true, dup: true }), F('f_b', 'Notes')]) }));
    const H = 'Date,Time,Operator,Cable ID,Notes,Record ID';
    const odd = write('odd.csv', '﻿' + [H,
      '2026-12-07,09:00:01,Cy Tech,C-1,fine,idA',
      '2026-12-07,09:00:02,Cy Tech,C-2,no record id,',
      '2026-13-40,09:00:03,Cy Tech,C-3,bad date,idC',
      '2026-12-07,25:00:00,Cy Tech,C-4,bad time,idD',
      '2026-12-07,09:00:05,Cy Tech,,,idE',
      '',
      '12/8/2026,2:05 PM,Cy Tech,C-6,excel style,idF',
      '25/12/2026,12:00 AM,Cy Tech,C-7,day first,idG',
      '12/9/26,13:30,Cy Tech,C-8,two digit year,idH',
      '2026-12-07,09:00:09,Cy Tech,"C-9","line one\r\nline two, with comma",idI',
      '2026-12-07,09:00:10,Cy Tech,C-10',
      '2026-12-07,09:00:11,Cy Tech,C-11,dup id,idA'].join('\r\n') + '\r\n');
    await openImport(page, odd);
    t = (await dlg(page)).replace(/\s+/g, ' ');
    assert.ok(/5 new records to add, 1 already imported, 5 problems/.test(t), t);
    assert.ok(t.includes('Row 3: no Record ID') && t.includes('Row 4: the date “2026-13-40” is not understood') && t.includes('Row 5: the time “25:00:00” is not understood') && t.includes('Row 6: nothing was scanned in this row') && t.includes('Row 12: no Record ID'), t);
    await page.screenshot({ path: SHOTS + 'desk-import-problems.png' });
    await doImport(page);
    S = await DS(page);
    const byId = (id) => S.records.filter(r => r.phoneId === id)[0];
    assert.ok(byId('idA') && byId('idF') && byId('idG') && byId('idH') && byId('idI') && byId('idEx') === undefined);
    assert.deepStrictEqual([byId('idF').date, byId('idF').time], ['2026-12-08', '14:05:00'], 'US style date + PM time');
    assert.deepStrictEqual([byId('idG').date, byId('idG').time], ['2026-12-25', '00:00:00'], 'day-first when the first number is over 12; 12 AM');
    assert.deepStrictEqual([byId('idH').date, byId('idH').time], ['2026-12-09', '13:30:00']);
    assert.strictEqual(byId('idI').values.f_b, 'line one\r\nline two, with comma', 'quoted line break and comma kept');
    assert.strictEqual(S.records.filter(r => r.phoneId === 'idA').length, 1, 'same Record ID twice in one file is added once');
    assert.ok(byId('idJ') === undefined);
    assert.ok(S.records.filter(r => r.values.f_a === 'C-10').length === 0, 'a short row with no Record ID cell is a problem, not imported');
    await ctx.close();
    log('E: bad rows reported with row numbers; Excel-style dates/times, two-digit years, line breaks in quotes handled');

    /* ============ F. other separators and line endings ============ */
    ({ ctx, page } = await fresh(browser, { seed: seedData([F('f_a', 'Cable ID', { required: true }), F('f_b', 'Notes')]) }));
    const variants = {
      'semi.csv': 'Date;Time;Operator;Cable ID;Notes;Record ID\r\n2026-12-01;08:00:00;Di;S-1;"a;b";s1\r\n',
      'tab.csv': 'Date\tTime\tOperator\tCable ID\tNotes\tRecord ID\n2026-12-01\t08:00:01\tDi\tT-1\tnote\tt1\n',
      'lf.csv': 'Date,Time,Operator,Cable ID,Notes,Record ID\n2026-12-01,08:00:02,Di,L-1,"x ""q"" y",l1\n',
      'cr.csv': 'Date,Time,Operator,Cable ID,Notes,Record ID\r2026-12-01,08:00:03,Di,R-1,,r1\r',
      'sep.csv': 'sep=;\r\nDate;Time;Operator;Cable ID;Notes;Record ID\r\n2026-12-01;08:00:04;Di;P-1;ok;p1\r\n',
      'caps.csv': 'DATE, time ,OPERATOR,cable id,NOTES,record id\r\n2026-12-01,08:00:05,Di,K-1,ok,k1\r\n'
    };
    const vfiles = Object.keys(variants).map(k => write(k, variants[k]));
    await openImport(page, vfiles);
    t = (await dlg(page)).replace(/\s+/g, ' ');
    assert.ok(/6 new records to add, 0 already imported, 0 problems/.test(t), t);
    await doImport(page); S = await DS(page);
    assert.strictEqual(S.records.length, 6);
    assert.strictEqual(S.records.filter(r => r.values.f_b === 'a;b').length, 1);
    assert.strictEqual(S.records.filter(r => r.values.f_b === 'x "q" y').length, 1);
    assert.strictEqual(S.settings.people.filter(p => p === 'Di').length, 1, 'a name used by 6 records is added once');
    await ctx.close();
    log('F: semicolon, tab, LF, CR, sep= line and different header capitals all read');

    /* ============ G. files that cannot be imported ============ */
    ({ ctx, page } = await fresh(browser));
    await addName(page, 'Desk Op'); await scan(page, ['CBL-077', 'SN-77', '10', '1']);
    await page.waitForFunction(() => window.__CSL.S().records.length === 1);
    const ownCsv = await page.evaluate(() => window.__CSL.toCSV(window.__CSL.S().records));
    const bads = [write('own.csv', ownCsv), write('empty.csv', ''), write('words.csv', 'hello\r\nthere\r\n'), write('nodate.csv', 'Time,Operator,Cable ID,Record ID\r\n09:00:00,A,B,C\r\n'), write('book.xlsx', 'x')];
    await openImport(page, [ann.file, ...bads]);
    t = (await dlg(page)).replace(/\s+/g, ' ');
    assert.ok(t.includes('own.csv') && t.includes('no “Record ID” column'), t);
    assert.ok(t.includes('empty.csv') && t.includes('the file is empty'), t);
    assert.ok(t.includes('words.csv') && t.includes('needs Date, Time and Operator columns'), t);
    assert.ok(t.includes('nodate.csv') && t.includes('needs Date, Time and Operator columns'));
    assert.ok(t.includes('book.xlsx') && t.includes('Excel file'), t);
    assert.ok(/3 new records to add/.test(t), 'the good file still counts');
    await page.screenshot({ path: SHOTS + 'desk-import-badfiles.png' });
    await doImport(page); assert.strictEqual((await DS(page)).records.length, 4);
    await openImport(page, [bads[0], bads[1]]);
    assert.ok(await importBtn(page).isDisabled(), 'only bad files: nothing to import'); await closeDlg(page, 'Cancel');
    log('G: files without Record ID, empty, not ours, and Excel workbooks are refused with a reason; good files still import');

    /* ============ H. backup and restore keep the Record IDs; delete an imported record ============ */
    const [dl] = await Promise.all([page.waitForEvent('download'), (async () => { await tab(page, 'settings'); await page.click('#backupBtn'); })()]);
    const bk = path.join(TMP, 'backup.json'); await dl.saveAs(bk);
    assert.ok(JSON.parse(fs.readFileSync(bk, 'utf8')).records.filter(r => r.phoneId).length === 3, 'phone Record IDs are in the backup');
    await page.click('#clearAllBtn'); await page.fill('.dlg input', 'DELETE'); await page.click('.dlg button:has-text("Delete everything")');
    await page.waitForFunction(() => window.__CSL.S().records.length === 0);
    await page.setInputFiles('#restoreFile', bk); await page.click('.dlg button:has-text("Replace")').catch(async () => { await page.click('.dlg button.danger'); });
    await page.waitForFunction(() => window.__CSL.S().records.length === 4);
    await openImport(page, ann.file); assert.ok((await dlg(page)).includes('3 already imported'), 'still remembered after a restore'); await closeDlg(page, 'Cancel');
    /* deleting an imported record brings it back at the next import (its Record ID is gone with it) */
    await tab(page, 'records'); await page.selectOption('#fRange', 'all');
        await page.evaluate(() => { const tr = Array.from(document.querySelectorAll('#recTbl tr')).filter(x => x.textContent.includes('CBL-003'))[0]; Array.from(tr.querySelectorAll('button')).filter(x => /delete/i.test(x.textContent))[0].click(); });
    await page.click('.dlg button.danger'); await page.waitForFunction(() => window.__CSL.S().records.length === 3);
    await openImport(page, ann.file); t = (await dlg(page)).replace(/\s+/g, ' ');
    assert.ok(/1 new record to add, 2 already imported/.test(t), t); await doImport(page);
    assert.strictEqual((await DS(page)).records.length, 4); await ctx.close();
    log('H: Record IDs survive backup/restore; a deleted imported record can be imported again');

    /* ============ I. the CSV reader against random files ============ */
    ({ ctx, page } = await fresh(browser));
    const fuzz = await page.evaluate(() => {
      const alpha = ['a', 'B', '7', ' ', ',', '"', '\n', '\r', ';', '\t', 'é', '#', '/', '-']; let seed = 12345;
      const rnd = (n) => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed % n; };
      const q = (v) => /[",\r\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
      let bad = 0, n = 0;
      for (let it = 0; it < 400; it++) {
        const cols = 3 + rnd(5), rows = 1 + rnd(8), data = [];
        for (let r = 0; r < rows; r++) { const row = []; for (let c = 0; c < cols; c++) { let s = ''; const len = rnd(6); for (let k = 0; k < len; k++) s += alpha[rnd(alpha.length)]; row.push(s); } data.push(row); }
        const nl = ['\r\n', '\n'][rnd(2)], bom = rnd(2) ? '﻿' : '';
        const txt = bom + data.map(r => r.map(q).join(',')).join(nl) + (rnd(2) ? nl : '');
        const got = window.__CSL.parseCsv(txt); n++;
        if (JSON.stringify(got) !== JSON.stringify(data)) { bad++; if (bad < 3) console.log('MISMATCH', JSON.stringify(txt), JSON.stringify(got)); }
      }
      return { bad, n };
    });
    assert.strictEqual(fuzz.bad, 0, fuzz.bad + ' of ' + fuzz.n + ' random files read wrongly');
    log('I: CSV reader matched ' + fuzz.n + ' random files (commas, quotes, line breaks, BOM) exactly');
    /* a big file */
    const big = ['Date,Time,Operator,Cable ID,Record ID'];
    for (let i = 0; i < 6000; i++) big.push('2026-11-' + String(1 + (i % 28)).padStart(2, '0') + ',' + String(8 + (i % 10)).padStart(2, '0') + ':' + String(i % 60).padStart(2, '0') + ':00,Big Tech,BIG-' + i + ',big' + i);
    const bigFile = write('big.csv', big.join('\r\n') + '\r\n');
    const t0 = Date.now(); await openImport(page, bigFile); const tPrev = Date.now() - t0;
    assert.ok((await dlg(page)).includes('6000 new records'));
    const t1 = Date.now(); await doImport(page); const tImp = Date.now() - t1;
    assert.strictEqual((await DS(page)).records.length, 6000);
    log('I: 6000-record file: preview ' + tPrev + ' ms, import ' + tImp + ' ms');
    await tab(page, 'scan'); await ctx.close();

    /* ============ J. an older (v1.1) saved data set opens in v1.2 ============ */
    const old = seedData([F('f_cable', 'Cable ID', { required: true, dup: true }), F('f_sn', 'S/N', { required: true, dup: true }), F('f_len', 'Fiber length', { type: 'number', required: true, suffix: 'm' }), F('f_cnt', 'Fiber count', { type: 'number', required: true })],
      [{ id: 'old1', ts: 1764000000000, date: '2025-11-24', time: '10:00:00', operator: 'Old Op', values: { f_cable: 'OLD-1', f_sn: 'S-1', f_len: '100m', f_cnt: '2' } }]);
    ({ ctx, page } = await fresh(browser, { seed: old }));
    S = await DS(page); assert.strictEqual(S.records.length, 1); assert.strictEqual(S.records[0].values.f_cable, 'OLD-1');
    await tab(page, 'settings'); assert.ok((await page.textContent('#tplLine')).includes('No template loaded'));
    await tab(page, 'scan'); await addName(page, 'Desk Op'); await scan(page, ['NEW-1', 'S-2', '5', '1']); await page.waitForFunction(() => window.__CSL.S().records.length === 2);
    assert.strictEqual((await DS(page)).version, VER);
    await openImport(page, ann.file);
    assert.ok((await dlg(page)).includes('3 new records')); await doImport(page);
    assert.strictEqual((await DS(page)).records.length, 5);
    await ctx.close();
    log('J: data saved by v1.1 opens, scans and imports in v' + VER + '');

    /* ============ K. templates on the desktop ============ */
    ({ ctx, page } = await fresh(browser));
    await addName(page, 'Desk Op');
    await tab(page, 'settings');
    assert.ok((await page.textContent('#tplLine')).includes('No template loaded'));
    /* export */
    await page.click('#tplExportBtn'); await page.waitForSelector('.dlg h2:has-text("Save these boxes as a template")');
    await page.click('.dlg button:has-text("Save template file")');
    assert.ok(await page.$('.dlg input[style*="border"]') || (await dlg(page)).includes('Save these boxes'), 'a name is needed');
    await page.fill('.dlg input[aria-label="Template name"]', 'Desk boxes'); await page.fill('.dlg input[aria-label="Description"]', 'made on the desktop');
    const [dl2] = await Promise.all([page.waitForEvent('download'), page.click('.dlg button:has-text("Save template file")')]);
    assert.strictEqual(dl2.suggestedFilename(), 'desk-boxes.json');
    const exp1 = path.join(TMP, 'desk-boxes.json'); await dl2.saveAs(exp1);
    const expObj = JSON.parse(fs.readFileSync(exp1, 'utf8'));
    assert.deepStrictEqual(Object.keys(expObj), ['format', 'version', 'name', 'description', 'boxes']);
    assert.strictEqual(expObj.boxes.length, 4); assert.strictEqual(expObj.description, 'made on the desktop');
    assert.ok(await page.evaluate((o) => window.__CSL.checkTemplate(o).ok, expObj), 'the exported file passes the checker');
    await page.waitForSelector('.dlg h2:has-text("Template file saved")'); t = await dlg(page);
    assert.ok(t.includes('desk-boxes.json') && t.includes('templates/index.json'), t); await closeDlg(page);
    assert.ok((await DS(page)).activity.some(a => a.a === 'TEMPLATE EXPORTED'));
    log('K: export saves ' + expObj.boxes.length + ' boxes as desk-boxes.json, next steps for the phones shown');

    /* import the template files that ship for the phone app */
    const impTpl = async (file) => { await page.setInputFiles('#tplFile', file); };
    await tab(page, 'settings');
    await impTpl(path.join(MOB_DIR, 'templates', 'cable-scan.json'));
    await page.waitForSelector('.dlg h2:has-text("Use “Cable scan”?")'); t = await dlg(page);
    assert.ok(t.includes('Fiber length — number, required, adds “m”') && t.includes('Cable ID — scan / text, required'), t);
    await page.screenshot({ path: SHOTS + 'desk-template-confirm.png' });
    await useTpl(page); await closeDlg(page);
    S = await DS(page);
    assert.deepStrictEqual(S.settings.fields.map(f => [f.label, f.type, f.required, f.dup, f.suffix]), [['Cable ID', 'text', true, true, ''], ['S/N', 'text', true, true, ''], ['Fiber length', 'number', true, false, 'm'], ['Fiber count', 'number', true, false, 'f']]);
    assert.ok(S.settings.fields[0].id === 'f_cable', 'a box with the same name keeps its id');
    assert.ok((await page.textContent('#tplLine')).includes('Boxes from the template Cable scan.') && !(await page.textContent('#tplLine')).includes('changed by hand'));
    /* a change by hand shows */
    await page.locator('#fieldsEditor .frow').nth(1).locator('input[type=checkbox]').first().uncheck();
    assert.ok((await page.textContent('#tplLine')).includes('changed by hand since'), 'changed by hand');
    /* scan a record, then load the other template: old boxes with records stay as extra columns */
    await tab(page, 'scan'); await page.click('#in_f_cable'); await scan(page, ['CBL-5', 'SN-5', '10', '1']);
    await page.waitForFunction(() => window.__CSL.S().records.length === 1);
    const t2 = write('conn.json', JSON.stringify(CONN)); await tab(page, 'settings'); await impTpl(t2);
    await page.waitForSelector('.dlg h2:has-text("Use “CID-SN-P#-CONNTYPE”?")'); t = await useTpl(page);
    assert.ok(t.includes('kept as extra columns') && t.includes('Fiber length') && t.includes('Fiber count'), t); await closeDlg(page);
    S = await DS(page);
    /* the boxes come from the sample file in the repository, which can be edited by hand, so the expected boxes are read from it */
    assert.deepStrictEqual(S.settings.fields.map(f => f.label), CONN.boxes.map(b => b.name));
    const li = CONN.boxes.findIndex(b => b.type === 'list');
    assert.deepStrictEqual(S.settings.fields[li].choices.split('\n'), CONN.boxes[li].choices);
    assert.strictEqual(S.retired.f_len, 'Fiber length'); assert.strictEqual(S.retired.f_cnt, 'Fiber count');
    assert.strictEqual(await page.locator('#fieldsEditor .frow').count(), CONN.boxes.length);
    let c2 = await page.evaluate(() => window.__CSL.toCSV(window.__CSL.S().records)); assert.strictEqual(c2.split('\r\n')[0], 'Date,Time,Operator,' + CONN.boxes.map(b => b.name).join(',') + ',Fiber length,Fiber count');
    /* going back brings the old boxes back with their data, no duplicate columns */
    await impTpl(path.join(MOB_DIR, 'templates', 'cable-scan.json')); await useTpl(page); await closeDlg(page);
    S = await DS(page); assert.ok(!S.retired.f_len && S.settings.fields[2].id === 'f_len', 'revived the removed box');
    c2 = await page.evaluate(() => window.__CSL.toCSV(window.__CSL.S().records)); assert.ok(/1500|10m/.test(c2) || /,10m,1f/.test(c2), c2);
    assert.strictEqual(c2.split('\r\n')[0].split(',').length, new Set(c2.split('\r\n')[0].split(',')).size, 'no repeated column names');
    log('K: import of both repo templates, same-name boxes keep their data, old boxes kept/revived, "changed by hand" shown');

    /* bad template files change nothing */
    const snap = JSON.stringify((await DS(page)).settings.fields);
    const badTpls = {
      'notjson.json': ['{"format": "cable-scan-log-template", "version": 1,', 'is not valid JSON'],
      'other.json': [JSON.stringify({ hello: 1 }), '"format" should be'],
      'typo.json': [JSON.stringify(Object.assign({}, GOOD, { boxes: [Object.assign({}, GOOD.boxes[0], { requierd: true })] })), 'unknown setting "requierd"'],
      'twice.json': [JSON.stringify(Object.assign({}, GOOD, { boxes: [GOOD.boxes[0], GOOD.boxes[0]] })), 'same name'],
      'list.json': [JSON.stringify(Object.assign({}, GOOD, { boxes: [{ name: 'Type', type: 'list' }] })), 'needs "choices"'],
      'array.json': ['[1,2]', 'not a template file']
    };
    for (const k of Object.keys(badTpls)) {
      await impTpl(write(k, badTpls[k][0]));
      await page.waitForSelector('.dlg h2:has-text("problem"), .dlg h2:has-text("Not a template")'); t = await dlg(page);
      assert.ok(t.includes(badTpls[k][1]), k + ': ' + t); assert.ok(t.includes(k), k + ': the message names the file');
      await closeDlg(page);
      assert.strictEqual(JSON.stringify((await DS(page)).settings.fields), snap, k + ' changed the boxes');
    }
    /* cancel at the confirmation */
    await impTpl(path.join(MOB_DIR, 'templates', 'cid-sn-p-conntype.json')); await page.waitForSelector('.dlg h2:has-text("Use")'); await closeDlg(page, 'Cancel');
    assert.strictEqual(JSON.stringify((await DS(page)).settings.fields), snap, 'cancel leaves the boxes alone');
    log('K: 6 kinds of bad template file are explained and change nothing; Cancel changes nothing');

    /* the loaded template is remembered: after a reload and in a backup file */
    await page.reload(); await tab(page, 'settings');
    assert.ok((await page.textContent('#tplLine')).includes('Boxes from the template Cable scan'), 'still shown after a reload');
    const [dlb] = await Promise.all([page.waitForEvent('download'), page.click('#backupBtn')]);
    const bkp = path.join(TMP, 'backup2.json'); await dlb.saveAs(bkp);
    assert.strictEqual(JSON.parse(fs.readFileSync(bkp, 'utf8')).settings.template.name, 'Cable scan', 'template name is in the backup');
    await ctx.close();

    /* ============ L. templates both ways between phone and desktop ============ */
    ({ ctx, page } = await fresh(browser)); await addName(page, 'Desk Op'); await tab(page, 'settings');
    /* desktop -> phone: a template made on the desktop (suffix, list, flags) loads on the phone with the same boxes */
    await page.locator('#fieldsEditor .frow').nth(2).locator('select').selectOption('select');
    await page.locator('#fieldsEditor .frow').nth(2).locator('textarea').fill('Tested\nCleaned\nRepaired');
    await page.locator('#fieldsEditor .frow').nth(3).locator('input[placeholder="e.g. m"]').fill('ft');
    await page.locator('#fieldsEditor .frow').nth(3).locator('input[placeholder="e.g. m"]').dispatchEvent('change');
    await page.locator('#fieldsEditor .frow').nth(0).locator('input[placeholder="e.g. SN:"]').fill('CID:');
    await page.locator('#fieldsEditor .frow').nth(0).locator('input[placeholder="e.g. SN:"]').dispatchEvent('change');
    const deskSig = await page.evaluate(() => window.__CSL.tplSig(window.__CSL.S().settings.fields));
    await page.click('#tplExportBtn'); await page.fill('.dlg input[aria-label="Template name"]', 'Round trip');
    const [dl3] = await Promise.all([page.waitForEvent('download'), page.click('.dlg button:has-text("Save template file")')]);
    const rt = path.join(TMP, 'round-trip.json'); await dl3.saveAs(rt); await closeDlg(page);
    const mctx = await browser.newContext({ ...dev('iPhone 13'), serviceWorkers: 'block' }); await mctx.addInitScript(SHARE_MOCK);
    const mp = await mctx.newPage(); mp.on('pageerror', e => errors.push('PHONE PAGEERR ' + e.message));
    await serveTemplates(mp, { 'index.json': { templates: ['round-trip.json'] }, 'round-trip.json': fs.readFileSync(rt, 'utf8') });
    await mp.goto(MOB_URL); await mp.keyboard.type('Ph'); await mp.keyboard.press('Enter');
    await mp.click('.bottom button[data-tab=settings]'); await mp.click('#tplLoadBtn');
    await mp.waitForFunction(() => !document.querySelector('.dlg').textContent.includes('Loading the list'));
    await mp.click('button.tplitem:has-text("Round trip")'); await mp.click('.dlg button:has-text("Use this template")'); await mp.waitForSelector('#overlay', { state: 'hidden' });
    const phoneSig = await mp.evaluate(() => window.__CSL.tplSig(window.__CSL.S().settings.fields));
    assert.strictEqual(phoneSig, deskSig, 'phone boxes equal desktop boxes');
    /* phone -> desktop: export on the phone, import on the desktop */
    await mp.click('#tplExportBtn'); await mp.fill('.dlg input[aria-label="Template name"]', 'From phone'); await mp.click('.dlg button:has-text("Save template file")');
    await mp.waitForFunction(() => window.__shares.length > 0);
    const phoneFile = await mp.evaluate(async () => await window.__shares[window.__shares.length - 1].files[0].text());
    const pf = write('from-phone.json', phoneFile); await mctx.close();
    await page.setInputFiles('#tplFile', pf); await page.waitForSelector('.dlg h2:has-text("Use “From phone”?")'); await useTpl(page); await closeDlg(page);
    assert.strictEqual(await page.evaluate(() => window.__CSL.tplSig(window.__CSL.S().settings.fields)), phoneSig, 'desktop boxes equal phone boxes after import');
    log('L: a template made on the desktop loads on the phone, and one exported on the phone loads on the desktop, with identical boxes');
    await ctx.close();

    /* ============ M. looks, and the old scan flow still works ============ */
    for (const vp of [{ width: 1280, height: 800 }, { width: 1024, height: 620 }]) {
      ({ ctx, page } = await fresh(browser, { viewport: vp }));
      await openImport(page, [odd, bob.file]);
      const box = await page.evaluate(() => { const r = document.querySelector('.dlg').getBoundingClientRect(); return { t: r.top, b: r.bottom, l: r.left, r: r.right, vh: innerHeight, vw: innerWidth, sw: document.documentElement.scrollWidth }; });
      assert.ok(box.t >= 0 && box.b <= box.vh + 1 && box.l >= 0 && box.r <= box.vw + 1, JSON.stringify(box));
      assert.ok(box.sw <= box.vw + 1, 'no sideways scroll');
      await page.screenshot({ path: SHOTS + 'desk-import-' + vp.width + '.png' });
      await closeDlg(page, 'Cancel');
      await tab(page, 'settings'); await page.locator('#tplLine').scrollIntoViewIfNeeded(); await page.screenshot({ path: SHOTS + 'desk-settings-' + vp.width + '.png' });
      await ctx.close();
    }
    log('M: preview dialog stays inside the window at 1280x800 and 1024x620 (it scrolls when tall)');
    ({ ctx, page } = await fresh(browser)); await addName(page, 'Desk Op');
    await scan(page, ['CBL-1', 'SN-1', '1500', '12']); await page.waitForFunction(() => window.__CSL.S().records.length === 1);
    await scan(page, ['CBL-1', 'SN-2', '10', '1']); await page.waitForSelector('.dlg h2:has-text("Duplicate")'); await closeDlg(page, 'Cancel');
    await page.click('#undoBtn'); await page.waitForSelector('.dlg h2:has-text("Undo")'); await closeDlg(page, 'No, keep it');
    assert.strictEqual((await DS(page)).records.length, 1);
    log('M: normal scanning, duplicate warning and undo still work');
    await ctx.close();
    assert.deepStrictEqual(errors, [], 'page errors: ' + errors.join(' | '));
    log('\nALL DESKTOP TESTS PASSED');
  } catch (e) {
    console.error('\nFAILED:', e && e.stack || e); if (errors.length) console.error('page errors:', errors);
    process.exitCode = 1;
  } finally { await browser.close(); server.kill(); }
})();
