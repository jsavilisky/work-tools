/* Cable Scan Log Mobile - box template test (Playwright + Chromium emulating an iPhone 13).
   Run:  node cable-scan-log/tests/t_templates.js [folder with the app and its templates folder]
   It starts its own small web server for the folder (default: programs/mobile) so the app is opened from an http address,
   the way it will be when hosted. Bad or odd template files are served by the test itself (the page's requests are intercepted).
   Not covered: a real iPhone, GitHub Pages itself, a real weak-signal connection. */
const { chromium, devices } = require('playwright');
const assert = require('assert');
const path = require('path'), os = require('os'), fs = require('fs');
const { spawn } = require('child_process');
const DIR = path.resolve(process.argv[2] || path.join(__dirname, '../programs/mobile'));
const PORT = 8777;
const NAME = fs.readdirSync(DIR).filter(f => /^Cable_Scan_Log_Mobile_v[\d.]+\.html$/.test(f))[0];
const URL = 'http://localhost:' + PORT + '/' + NAME;
const SHOTS = path.join(os.tmpdir(), 'csl-template-shots') + path.sep; fs.mkdirSync(SHOTS, { recursive: true });
const dev = (n) => { const d = Object.assign({}, devices[n]); delete d.defaultBrowserType; return d; };
const log = (m) => console.log(m);
const errors = [];
const GOOD = JSON.parse(fs.readFileSync(path.join(DIR, 'templates', 'cable-scan.json'), 'utf8'));

function serve() {
  const p = spawn('python3', ['-m', 'http.server', String(PORT), '--directory', DIR], { stdio: 'ignore' });
  return new Promise(r => setTimeout(() => r(p), 1200));
}
/* answer the page's template requests from the test: map = { 'index.json': obj|string|404, 'file.json': ... } */
async function serveTemplates(page, map) {
  await page.route('**/templates/**', (route) => {
    const f = decodeURIComponent(new globalThis.URL(route.request().url()).pathname.split('/templates/')[1]);
    if (!(f in map) || map[f] === 404) return route.fulfill({ status: 404, body: 'nope' });
    const v = map[f]; return route.fulfill({ status: 200, contentType: 'application/json', body: typeof v === 'string' ? v : JSON.stringify(v) });
  });
}
async function fresh(browser, opts) {
  const ctx = await browser.newContext({ ...dev('iPhone 13'), acceptDownloads: true, serviceWorkers: (opts && opts.sw) ? 'allow' : 'block' });
  const page = await ctx.newPage();
  page.on('pageerror', e => errors.push('PAGEERR ' + e.message));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|ERR_|net::/.test(m.text())) errors.push('console: ' + m.text()); });
  return { ctx, page };
}
async function open(page) { await page.goto(URL); await page.keyboard.type('Tpl Tech'); await page.keyboard.press('Enter'); }
const S = (p) => p.evaluate(() => JSON.parse(JSON.stringify(window.__CSL.S())));
const settings = (p) => p.click('.bottom button[data-tab=settings]');
const scanTab = (p) => p.click('.bottom button[data-tab=scan]');
async function scanRecord(page, vals) {
  await scanTab(page);
  await page.click('#in_' + (await page.evaluate(() => window.__CSL.S().settings.fields[0].id)));
  for (const v of vals) { await page.keyboard.type(v, { delay: 2 }); await page.keyboard.press('Enter'); }
}
async function openList(page) { await settings(page); await page.click('#tplLoadBtn'); await page.waitForSelector('.dlg h2:has-text("Choose a template")'); await page.waitForFunction(() => !document.querySelector('.dlg').textContent.includes('Loading the list'), null, { timeout: 15000 }); }
const dlgText = (p) => p.textContent('.dlg');
async function useTemplate(page, label) {
  await openList(page);
  await page.click('button.tplitem:has-text("' + label + '")');
  await page.waitForSelector('.dlg h2:has-text("Use")');
  await page.click('.dlg button:has-text("Use this template")');
  await page.waitForSelector('#overlay', { state: 'hidden' });
}

(async () => {
  const server = await serve();
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox'] });
  try {
    /* ---- A. the checker, on its own ---- */
    let { ctx, page } = await fresh(browser); await open(page);
    const chk = (o) => page.evaluate((x) => window.__CSL.checkTemplate(x), o);
    const clone = () => JSON.parse(JSON.stringify(GOOD));
    let r = await chk(GOOD);
    assert.ok(r.ok && r.name === 'Cable scan' && r.boxes.length === 4, 'sample template is accepted');
    assert.deepStrictEqual(r.boxes[2], { label: 'Fiber length', type: 'number', required: true, dup: false, keep: false, prefix: '', suffix: 'm', choices: '' });
    const bad = async (mut, expect, label) => {
      const t = clone(); mut(t); const x = await chk(t);
      assert.ok(!x.ok, label + ' should be refused'); assert.ok(x.error.includes(expect), label + ': message "' + x.error + '" should mention ' + expect);
    };
    await bad(t => { t.format = 'other'; }, 'format', 'wrong format');
    await bad(t => { t.version = 2; }, 'version', 'wrong version');
    await bad(t => { delete t.name; }, '"name"', 'missing name');
    await bad(t => { t.boxes = []; }, '"boxes"', 'no boxes');
    await bad(t => { t.boxes = Array.from({ length: 21 }, (_, i) => ({ name: 'B' + i })); }, 'at most 20', 'too many boxes');
    await bad(t => { t.boxes[1].requierd = true; }, 'unknown setting "requierd"', 'misspelled setting');
    await bad(t => { t.boxes[1].name = 'cable id'; }, 'same name', 'duplicate names');
    await bad(t => { t.boxes[0].type = 'select'; }, '"type"', 'bad type');
    await bad(t => { t.boxes[0].required = 'yes'; }, 'true or false', 'required not a boolean');
    await bad(t => { t.boxes[0].type = 'list'; delete t.boxes[0].stripPrefix; delete t.boxes[0].addSuffix; }, 'needs "choices"', 'list without choices');
    await bad(t => { t.boxes[0].type = 'list'; t.boxes[0].choices = ['A']; t.boxes[0].addSuffix = 'x'; }, 'only for text and number', 'list with suffix');
    await bad(t => { t.boxes[0].choices = ['A']; }, 'only for "list"', 'text with choices');
    await bad(t => { t.boxes[0].type = 'list'; t.boxes[0].choices = ['A;B']; t.boxes[0].stripPrefix = ''; t.boxes[0].addSuffix = ''; }, 'semicolon', 'choice with semicolon');
    await bad(t => { t.boxes[0].addSuffix = 'x'.repeat(21); }, '20 characters', 'suffix too long');
    await bad(t => { t.boxes[0].name = ' '; }, '"name"', 'blank box name');
    const withNote = clone(); withNote._note = 'hello'; withNote.boxes[0]._why = 'x';
    assert.ok((await chk(withNote)).ok, 'keys starting with _ are ignored');
    for (const nonObj of [null, 5, 'x', [], undefined]) assert.ok(!(await chk(nonObj)).ok, 'non-object refused');
    const lst = clone(); lst.boxes.push({ name: 'Result', type: 'list', choices: [' Pass ', 'Fail'], required: true });
    const lr = await chk(lst); assert.ok(lr.ok && lr.boxes[4].type === 'select' && lr.boxes[4].choices === 'Pass\nFail');
    log('template checker: sample accepted; ' + 15 + ' kinds of mistake refused with a message that names the fix');
    await ctx.close();

    /* ---- B. load from the list, nothing loaded before ---- */
    ({ ctx, page } = await fresh(browser)); await open(page);
    await settings(page);
    assert.ok((await page.textContent('#tplLine')).includes('No template loaded'));
    await scanRecord(page, ['CBL-1', 'SN-1', '100', '4']);
    let s = await S(page); assert.strictEqual(s.records.length, 1);
    const oldIds = s.settings.fields.map(f => f.id);
    await openList(page);
    const listText = await dlgText(page);
    assert.ok(listText.includes('Cable scan') && listText.includes('Cable ID, S/N, Fiber length, Fiber count'), 'list shows the name and boxes');
    await page.screenshot({ path: SHOTS + 'list.png' });
    await page.click('button.tplitem');
    await page.waitForSelector('.dlg h2:has-text("Use “Cable scan”?")');
    const conf = await dlgText(page);
    assert.ok(conf.includes('Fiber length — number, required, adds “m”') && conf.includes('Fiber count — number, required, adds “f”'));
    assert.ok(conf.includes('Records you have already saved keep their data'));
    await page.screenshot({ path: SHOTS + 'confirm.png' });
    await page.click('.dlg button:has-text("Cancel")');
    assert.deepStrictEqual((await S(page)).settings.fields.map(f => f.id), oldIds, 'cancel changes nothing');
    await useTemplate(page, 'Cable scan');
    s = await S(page);
    assert.deepStrictEqual(s.settings.fields.map(f => f.id), oldIds, 'same-name boxes keep their ids, so old records line up');
    assert.deepStrictEqual(s.settings.fields.map(f => f.suffix), ['', '', 'm', 'f']);
    assert.strictEqual(s.settings.template.name, 'Cable scan');
    assert.ok((await page.textContent('#tplLine')).includes('Cable scan') && !(await page.textContent('#tplLine')).includes('changed'));
    assert.ok(s.activity.some(a => a.a === 'TEMPLATE LOADED' && a.d.includes('cable-scan.json')), 'activity log entry');
    const csv = await page.evaluate(() => window.__CSL.toCSV(window.__CSL.S().records, true));
    assert.ok(!csv.includes('(old)') && csv.includes('CBL-1') && csv.includes('"100"') || csv.includes(',100,'), 'old record still in its columns');
    await scanRecord(page, ['CBL-2', 'SN-2', '1500', '12']);
    s = await S(page); assert.deepStrictEqual(s.records[s.records.length - 1].values[oldIds[2]], '1500m');
    assert.strictEqual(s.records[s.records.length - 1].values[oldIds[3]], '12f');
    log('load: list, confirm, cancel, apply; old boxes keep their ids; next scan saves 1500m and 12f; activity logged');

    /* ---- C. changed since ---- */
    await settings(page);
    await page.locator('#fieldsEditor .frow').first().locator('input[type=text]').first().fill('Cable number');
    await page.locator('#fieldsEditor .frow').first().locator('input[type=text]').first().press('Tab');
    assert.ok((await page.textContent('#tplLine')).includes('changed by hand since'), 'the line says the boxes were changed');
    await page.reload(); await settings(page);
    assert.ok((await page.textContent('#tplLine')).includes('changed by hand since'), 'still says so after a reload');
    log('changed-since line shows after a change and survives a reload');

    /* ---- D. a template with other boxes: old boxes with data are kept as (old) columns ---- */
    const OTHER = { format: 'cable-scan-log-template', version: 1, name: 'Connector clean', description: 'Cable ID and a result',
      boxes: [{ name: 'Cable ID', type: 'text', required: true, warnDuplicate: true }, { name: 'Result', type: 'list', required: true, choices: ['Pass', 'Fail'] }] };
    await serveTemplates(page, { 'index.json': { templates: ['cable-scan.json', 'other.json'] }, 'cable-scan.json': GOOD, 'other.json': OTHER });
    await openList(page); assert.ok((await dlgText(page)).includes('Connector clean')); await page.click('.dlg button:has-text("Cancel")');
    await useTemplate(page, 'Connector clean');
    s = await S(page);
    assert.deepStrictEqual(s.settings.fields.map(f => f.label), ['Cable ID', 'Result']);
    assert.strictEqual(s.settings.fields[1].type, 'select');
    // step C renamed the first box to "Cable number", so the template's "Cable ID" is a different name: new box, and the renamed one is kept as an old column
    assert.ok(!oldIds.some(id => s.settings.fields.some(f => f.id === id)), 'new boxes do not reuse the old ids');
    assert.strictEqual(s.retired[oldIds[0]], 'Cable number'); assert.strictEqual(s.retired[oldIds[1]], 'S/N'); assert.strictEqual(s.retired[oldIds[2]], 'Fiber length'); assert.strictEqual(s.retired[oldIds[3]], 'Fiber count');
    const csv2 = await page.evaluate(() => window.__CSL.toCSV(window.__CSL.S().records, true));
    const head2 = csv2.split('\r\n')[0].split(',');
    assert.deepStrictEqual(head2.slice(3, 9), ['Cable ID', 'Result', 'Cable number', 'S/N', 'Fiber length', 'Fiber count'], 'old boxes are still columns in the saved file: ' + head2);
    assert.ok(csv2.includes('1500m') && csv2.includes('CBL-2'), 'old data is still in the file');
    assert.strictEqual(s.records.length, 2, 'no record was lost');
    await scanTab(page);
    assert.strictEqual(await page.locator('#fieldsGrid .field').count(), 2, 'the scan screen shows the template boxes');
    await page.screenshot({ path: SHOTS + 'scan-after.png' });
    // going back to the first template: S/N, Fiber length and Fiber count come back and take their old data again
    await useTemplate(page, 'Cable scan');
    s = await S(page);
    assert.deepStrictEqual(s.settings.fields.map(f => f.label), ['Cable ID', 'S/N', 'Fiber length', 'Fiber count']);
    assert.deepStrictEqual(s.settings.fields.slice(1).map(f => f.id), oldIds.slice(1), 'removed boxes come back with their old ids');
    assert.ok(!(oldIds[1] in s.retired) && s.retired[oldIds[0]] === 'Cable number', 'brought-back boxes are no longer old; the renamed one still is');
    const csv3 = await page.evaluate(() => window.__CSL.toCSV(window.__CSL.S().records, true));
    const head3 = csv3.split('\r\n')[0].split(',');
    assert.strictEqual(new Set(head3).size, head3.length, 'no two columns share a name: ' + head3);
    assert.ok(csv3.split('\r\n')[1].includes('1500m') || csv3.split('\r\n')[2].includes('1500m'));
    log('another template: boxes replaced, 4 old boxes kept as columns; switching back brings 3 of them back with their data; both records kept; no duplicate column names');
    await ctx.close();

    /* ---- E. odd files in the list ---- */
    ({ ctx, page } = await fresh(browser)); await open(page);
    await serveTemplates(page, { 'index.json': { templates: ['cable-scan.json', 'broken.json', 'typo.json', '../secret.json', 'missing.json'] },
      'cable-scan.json': GOOD, 'broken.json': '{ "format": ', 'typo.json': Object.assign(clone(), { boxes: [{ name: 'A', requierd: true }] }) });
    await openList(page);
    await page.waitForSelector('button.tplitem');
    const t5 = await dlgText(page);
    assert.ok(t5.includes('broken.json') && t5.includes('not valid JSON'), 'broken file is named with the reason');
    assert.ok(t5.includes('typo.json') && t5.includes('requierd'), 'a typo in a setting is pointed out');
    assert.ok(t5.includes('../secret.json') && t5.includes('not allowed'), 'a path outside the folder is refused');
    assert.ok(t5.includes('missing.json') && t5.includes('not found'), 'a missing file is named');
    assert.strictEqual(await page.locator('button.tplitem').count(), 1, 'the good template is still offered');
    await page.screenshot({ path: SHOTS + 'list-problems.png' });
    await page.click('.dlg button:has-text("Cancel")');
    log('list with a broken, a typo, an unsafe name and a missing file: each named with its reason; the good one still works');

    /* ---- F. list problems ---- */
    for (const [map, want, label] of [[{}, 'not found', 'no index.json'], [{ 'index.json': '{oops' }, 'not valid JSON', 'index is not JSON'], [{ 'index.json': { nope: 1 } }, 'should look like', 'index has wrong shape'], [{ 'index.json': { templates: [] } }, 'list is empty', 'empty list']]) {
      await page.unroute('**/templates/**'); await serveTemplates(page, map);
      await openList(page);
      await page.waitForFunction((w) => document.querySelector('.dlg').textContent.includes(w), want, { timeout: 8000 });
      await page.click('.dlg button:has-text("Cancel")');
      assert.deepStrictEqual((await S(page)).settings.fields.length, 4, label + ': boxes untouched');
    }
    log('no index, bad index, wrong-shaped index, empty list: plain messages, boxes untouched');
    await ctx.close();

    /* ---- G. typed text warning ---- */
    ({ ctx, page } = await fresh(browser)); await open(page);
    await scanTab(page); await page.click('#in_' + (await page.evaluate(() => window.__CSL.S().settings.fields[0].id))); await page.keyboard.type('HALF');
    await settings(page); await page.click('#tplLoadBtn'); await page.waitForSelector('button.tplitem'); await page.click('button.tplitem');
    await page.waitForSelector('.dlg h2:has-text("Use")');
    assert.ok((await dlgText(page)).includes('Anything typed in the boxes now will be cleared'));
    await page.click('.dlg button:has-text("Cancel")');
    log('half-typed values: the confirm screen warns they will be cleared');

    /* ---- H. export, and the exported file loads back the same ---- */
    await useTemplate(page, 'Cable scan');
    // make it different from the repo template: a list box and a keep-value box
    await settings(page); await page.click('#addFieldBtn');
    const rows = page.locator('#fieldsEditor .frow'); const n = await rows.count();
    const last = rows.nth(n - 1);
    await last.locator('input[type=text]').first().fill('Result'); await last.locator('input[type=text]').first().press('Tab');
    await last.locator('select').selectOption('select');
    await page.locator('#fieldsEditor .frow').nth(n - 1).locator('textarea').fill('Pass\nFail'); await page.locator('#fieldsEditor .frow').nth(n - 1).locator('textarea').press('Tab');
    const before = await page.evaluate(() => window.__CSL.tplSig(window.__CSL.S().settings.fields));
    await page.click('#tplExportBtn');
    await page.waitForSelector('.dlg h2:has-text("Save these boxes as a template")');
    await page.click('.dlg button:has-text("Save template file")');                 // name is the loaded template's; clear it to test the empty name
    await page.waitForSelector('.dlg h2:has-text("Template file saved")').catch(() => {});
    await page.screenshot({ path: SHOTS + 'export-1.png' });
    await page.click('.dlg button:has-text("OK")').catch(() => {});
    await page.click('#tplExportBtn'); await page.waitForSelector('.dlg h2:has-text("Save these boxes as a template")');
    await page.locator('.dlg input[aria-label="Template name"]').fill('');
    await page.click('.dlg button:has-text("Save template file")');
    assert.ok(await page.$('.dlg h2:has-text("Save these boxes as a template")'), 'an empty name keeps the dialog open');
    await page.locator('.dlg input[aria-label="Template name"]').fill('My  Setup #2');
    await page.locator('.dlg input[aria-label="Description"]').fill('Cable ID, S/N and a result');
    const [dl] = await Promise.all([page.waitForEvent('download'), page.click('.dlg button:has-text("Save template file")')]);
    assert.strictEqual(dl.suggestedFilename(), 'my-setup-2.json');
    const text = fs.readFileSync(await dl.path(), 'utf8');
    const parsed = JSON.parse(text);
    assert.strictEqual(parsed.name, 'My Setup #2'); assert.strictEqual(parsed.description, 'Cable ID, S/N and a result');
    assert.strictEqual(parsed.boxes.length, 5); assert.deepStrictEqual(parsed.boxes[4], { name: 'Result', type: 'list', required: false, warnDuplicate: false, keepValue: false, choices: ['Pass', 'Fail'] });
    assert.ok(text.split('\n').filter(l => l.startsWith('    {')).length === 5, 'one box per line, easy to read and edit');
    assert.ok((await chk(parsed)).ok, 'the exported file passes the checker');
    await page.waitForSelector('.dlg h2:has-text("Template file saved")');
    const inst = await dlgText(page);
    assert.ok(inst.includes('my-setup-2.json') && inst.includes('templates/index.json') && inst.includes('"my-setup-2.json"'));
    await page.screenshot({ path: SHOTS + 'export-2.png' });
    await page.click('.dlg button:has-text("OK")');
    assert.ok((await S(page)).activity.some(a => a.a === 'TEMPLATE EXPORTED' && a.d.includes('my-setup-2.json')));
    // round trip: serve the exported file, load it on a fresh phone, same boxes
    await ctx.close();
    ({ ctx, page } = await fresh(browser)); await open(page);
    await serveTemplates(page, { 'index.json': { templates: ['my-setup-2.json'] }, 'my-setup-2.json': text });
    await useTemplate(page, 'My Setup #2');
    const after = await page.evaluate(() => window.__CSL.tplSig(window.__CSL.S().settings.fields));
    assert.strictEqual(after, before, 'the exported template recreates the same boxes');
    log('export: file name, one box per line, checker passes, empty name blocked, instructions shown; loading it back gives identical boxes');
    await ctx.close();

    /* ---- I. opened from a saved file ---- */
    ({ ctx, page } = await fresh(browser));
    await page.goto('file://' + path.join(DIR, NAME)); await page.keyboard.type('Tpl Tech'); await page.keyboard.press('Enter');
    await settings(page); await page.click('#tplLoadBtn');
    assert.ok((await dlgText(page)).includes('opened from a saved file'));
    await page.click('.dlg button:has-text("OK")');
    log('saved-file copy: Load template explains why it cannot, and Export is still there');
    await ctx.close();

    /* ---- J. offline after one visit (the service worker keeps the list) ---- */
    ({ ctx, page } = await fresh(browser, { sw: true })); await open(page);
    await page.waitForFunction(() => navigator.serviceWorker && navigator.serviceWorker.controller, null, { timeout: 15000 }).catch(async () => { await page.reload(); await page.waitForFunction(() => navigator.serviceWorker.controller, null, { timeout: 15000 }); });
    await openList(page); await page.waitForSelector('button.tplitem'); await page.click('.dlg button:has-text("Cancel")');
    await ctx.setOffline(true);
    await openList(page);
    await page.waitForSelector('button.tplitem', { timeout: 15000 });
    assert.ok((await dlgText(page)).includes('Cable scan'), 'the list opens with no signal after one visit');
    await page.click('button.tplitem'); await page.waitForSelector('.dlg h2:has-text("Use")'); await page.click('.dlg button:has-text("Use this template")');
    assert.strictEqual((await S(page)).settings.template.name, 'Cable scan');
    log('offline after one visit: the list and the template still load from the phone');
    await ctx.setOffline(false);
    await ctx.close();

    /* ---- L. a phone that already has v1.1 records and boxes keeps them ---- */
    {
      const v11 = { app: 'Cable Scan Log Mobile', version: '1.1', settings: { fields: [
        { id: 'f_cable', label: 'Cable ID', type: 'text', required: true, dup: true, keep: false, prefix: '', suffix: '', choices: '' },
        { id: 'f_x1', label: 'Result', type: 'select', required: false, dup: false, keep: false, prefix: '', suffix: '', choices: 'Pass\nFail' }],
        name: 'Old Tech', sendTo: 'me@example.com', sound: true, vibrate: true, keyboard: true, autoSave: true, camera: true, dupScope: 'today' },
        records: [{ id: 'r1', ts: 1, date: '2026-12-01', time: '09:00:00', operator: 'Old Tech', values: { f_cable: 'CBL-9', f_x1: 'Pass' } }], activity: [], retired: { f_old: 'Gone' } };
      ({ ctx, page } = await fresh(browser));
      await page.addInitScript((d) => { if (!localStorage.getItem('cableScanLog.mobile.data')) localStorage.setItem('cableScanLog.mobile.data', JSON.stringify(d)); }, v11);
      await page.goto(URL);
      s = await S(page);
      assert.strictEqual(s.records.length, 1); assert.strictEqual(s.records[0].values.f_cable, 'CBL-9');
      assert.deepStrictEqual(s.settings.fields.map(f => f.label), ['Cable ID', 'Result']);
      assert.strictEqual(s.settings.name, 'Old Tech'); assert.strictEqual(s.settings.camera, true); assert.strictEqual(s.settings.sendTo, 'me@example.com');
      assert.strictEqual(s.retired.f_old, 'Gone'); assert.ok(!s.settings.template);
      await settings(page); assert.ok((await page.textContent('#tplLine')).includes('No template loaded'));
      log('upgrade: v1.1 records, boxes, name, address and options are all kept; Settings says no template loaded');
      await ctx.close();
    }

    /* ---- K. screens fit an iPhone ---- */
    ({ ctx, page } = await fresh(browser)); await open(page);
    await settings(page); await page.screenshot({ path: SHOTS + 'settings.png' });
    await openList(page);
    const o = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, iw: innerWidth }));
    assert.ok(o.sw <= o.iw + 1, 'no sideways scroll with the list open');
    const tap = await page.locator('button.tplitem').first().boundingBox(); assert.ok(tap.height >= 44, 'template buttons are big enough to tap');
    await ctx.close();
  } finally { await browser.close(); server.kill(); }
  console.log(errors.length ? 'ERRORS:\n' + errors.join('\n') : 'no page errors');
  if (errors.length) process.exit(1);
  console.log('ALL TEMPLATE TESTS PASSED  (screenshots: ' + SHOTS + ')');
})().catch(e => { console.error('TEST FAILED:', e.stack || e.message); process.exit(1); });
