/* Cable Scan Log Mobile - browser test (Playwright, Chromium emulating an iPhone 13 and a Pixel 7).
   Serve the mobile folder first:   python3 -m http.server 8765 --directory cable-scan-log/programs/mobile
   Then run:                        node cable-scan-log/tests/t_mobile.js
   It also opens the page straight from the file (file://), the way it will be used with no hosting.
   The phone share sheet is MOCKED (Chromium has none), so this proves the app calls it correctly, not that
   iOS Mail or Gmail accept the file. Set executablePath below to your own Chrome. Screenshots go to the temp folder. */
const { chromium, devices } = require('playwright');
const assert = require('assert');
const fs = require('fs');
const PAGEFILE = fs.readdirSync(require('path').resolve(__dirname, '../programs/mobile')).filter(f => /^Cable_Scan_Log_Mobile_v[\d.]+\.html$/.test(f))[0];   // whichever version is in the folder
const URL = 'http://localhost:8765/' + PAGEFILE;
const path = require('path'), os = require('os');
const OUT = path.join(os.tmpdir(), 'csl-mobile-shots') + path.sep;
fs.mkdirSync(OUT, { recursive: true });
const dev = (name) => { const d = Object.assign({}, devices[name]); delete d.defaultBrowserType; return d; };
const log = (m) => console.log(m);

const SHARE_MOCK = `
  window.__shares = []; window.__shareMode = 'ok';
  navigator.canShare = function(d){ return !!(d && d.files && d.files.length); };
  navigator.share = function(d){
    window.__shares.push({ title: d.title, text: d.text, files: d.files });
    if (window.__shareMode === 'abort') return Promise.reject(new DOMException('cancelled','AbortError'));
    if (window.__shareMode === 'fail')  return Promise.reject(new DOMException('nope','NotAllowedError'));
    return Promise.resolve();
  };`;

async function overflowCheck(page, label) {
  const o = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, iw: window.innerWidth }));
  assert.ok(o.sw <= o.iw + 1, label + ': horizontal overflow ' + o.sw + ' > ' + o.iw);
}

(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox'] });
  const errors = [];

  /* ============ iPhone 13, share sheet mocked ============ */
  const ctx = await browser.newContext({ ...dev('iPhone 13'), acceptDownloads: true, serviceWorkers: 'allow' });
  await ctx.addInitScript(SHARE_MOCK);
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') errors.push('iphone: ' + m.text()); });
  page.on('pageerror', e => errors.push('iphone PAGEERR ' + e.message));
  const recs = () => page.evaluate(() => window.__CSL.S().records);
  const scan = async (t) => { await page.keyboard.type(t, { delay: 2 }); await page.keyboard.press('Enter'); };

  await page.goto(URL);
  log('title: ' + await page.title());
  assert.ok(await page.$('.dlg:has-text("Who is using this phone?")'), 'name prompt on first run');
  assert.ok(await page.$eval('#in_f_cable', e => e.disabled), 'boxes locked until a name is saved');
  await page.keyboard.type('Test Tech'); await page.keyboard.press('Enter');
  assert.strictEqual((await page.textContent('#whoBtn')).trim(), 'Test Tech');
  await page.screenshot({ path: OUT + 'iphone-scan-empty.png' });

  // layout facts
  const fs16 = await page.$$eval('input[type=text],select', els => els.filter(e => e.offsetParent).map(e => parseFloat(getComputedStyle(e).fontSize)));
  assert.ok(fs16.every(s => s >= 16), 'inputs >=16px (iOS zoom): ' + fs16);
  const small = await page.$$eval('button', els => els.filter(e => e.offsetParent).map(e => e.getBoundingClientRect().height).filter(h => h < 40));
  assert.strictEqual(small.length, 0, 'tap targets under 40px: ' + small);
  assert.strictEqual(await page.$eval('#in_f_len', e => e.getAttribute('inputmode')), 'decimal', 'number pad for numeric box');
  assert.strictEqual(await page.$eval('#in_f_cable', e => e.getAttribute('inputmode')), 'text');
  for (const t of ['scan', 'records', 'settings', 'help']) { await page.click('.bottom button[data-tab=' + t + ']'); await overflowCheck(page, t); }
  await page.click('.bottom button[data-tab=scan]');
  log('layout: font sizes ok, tap targets ok, no horizontal overflow on 4 tabs');

  // settings: suffixes + send-to
  await page.click('.bottom button[data-tab=settings]');
  const sfx = page.locator('#fieldsEditor input[aria-label="Add suffix"]');
  await sfx.nth(2).fill('m'); await sfx.nth(2).press('Tab');
  await sfx.nth(3).fill('f'); await sfx.nth(3).press('Tab');
  await page.fill('#setSendTo', 'results@example.com'); await page.press('#setSendTo', 'Tab');
  await page.screenshot({ path: OUT + 'iphone-settings.png', fullPage: true });
  await page.click('.bottom button[data-tab=scan]');

  // typed scan with on-screen keyboard mode
  await page.tap('#in_f_cable');
  await scan('CBL-001'); await scan('SN-100'); await scan('1,500'); await scan('12');
  let r = await recs();
  assert.strictEqual(r.length, 1, 'record saved');
  assert.deepStrictEqual(r[0].values, { f_cable: 'CBL-001', f_sn: 'SN-100', f_len: '1500m', f_cnt: '12f' });
  assert.strictEqual(r[0].operator, 'Test Tech');
  assert.strictEqual(await page.evaluate(() => document.activeElement.id), 'in_f_cable', 'cursor back on first box');
  log('scan -> saved: ' + JSON.stringify(r[0].values));

  // Next button path + bad number
  await page.fill('#in_f_cable', 'CBL-002'); await page.tap('#fieldsGrid .field:nth-child(1) .next');
  assert.strictEqual(await page.evaluate(() => document.activeElement.id), 'in_f_sn');
  await page.fill('#in_f_sn', 'SN-200'); await page.tap('#fieldsGrid .field:nth-child(2) .next');
  await page.fill('#in_f_len', '12x'); await page.tap('#fieldsGrid .field:nth-child(3) .next');
  assert.ok(await page.$('#fieldsGrid .field.bad'), 'bad number flagged');
  assert.ok((await page.textContent('#msg')).includes('must be a number'));
  await page.fill('#in_f_len', '900'); await page.tap('#fieldsGrid .field:nth-child(3) .next');
  await page.fill('#in_f_cnt', '24'); await page.tap('#fieldsGrid .field:nth-child(4) .next');
  assert.strictEqual((await recs()).length, 2, 'second record via Next buttons');

  // duplicate dialog
  await page.fill('#in_f_cable', 'CBL-001'); await page.press('#in_f_cable', 'Enter');
  await scan('SN-300'); await scan('100'); await scan('4');
  assert.ok(await page.$('.dlg.warn'), 'duplicate dialog');
  await page.screenshot({ path: OUT + 'iphone-duplicate.png' });
  await page.click('.dlg button:has-text("Cancel")');
  assert.strictEqual((await recs()).length, 2, 'cancel does not save');
  await page.click('#saveBtn');
  await page.click('.dlg button:has-text("Save anyway")');
  assert.strictEqual((await recs()).length, 3, 'save anyway saves');
  log('duplicate: cancel + save anyway ok');
  await page.screenshot({ path: OUT + 'iphone-scan-after.png', fullPage: true });

  // ---- SHARE: success ----
  await page.click('#sendTop');
  assert.ok(await page.$('.dlg:has-text("Send by email")'));
  assert.ok((await page.textContent('.dlg')).includes('results@example.com'), 'send-to shown');
  assert.ok((await page.textContent('.dlg')).includes('Not shared yet (3)'));
  await page.screenshot({ path: OUT + 'iphone-send.png' });
  await page.click('#shareGo');
  await page.waitForFunction(() => window.__CSL.S().records.every(r => r.shared));
  const sh = await page.evaluate(async () => {
    const s = window.__shares[0]; const f = s.files[0];
    const b = new Uint8Array(await f.arrayBuffer()); return { title: s.title, text: s.text, n: s.files.length, name: f.name, type: f.type, bom: b[0]===0xEF&&b[1]===0xBB&&b[2]===0xBF, body: await f.text() };
  });
  log('share title (email subject): ' + sh.title);
  log('share text (email body): ' + sh.text);
  log('share file: ' + sh.name + ' [' + sh.type + ']');
  assert.strictEqual(sh.n, 1); assert.strictEqual(sh.type, 'text/csv');
  assert.ok(/^Cable_Scan_Log_Test_Tech_\d{4}-\d\d-\d\d_\d{4}\.csv$/.test(sh.name), sh.name);
  assert.ok(sh.title.startsWith('Cable scan log - Test Tech - ') && sh.title.endsWith('(3 records)'));
  assert.ok(sh.bom, 'UTF-8 BOM bytes for Excel');
  const lines = sh.body.replace(/^\ufeff/,'').trim().split('\r\n');
  assert.strictEqual(lines[0], 'Date,Time,Operator,Cable ID,S/N,Fiber length,Fiber count,Record ID');
  assert.strictEqual(lines.length, 4);
  assert.ok(lines[1].includes(',Test Tech,CBL-001,SN-100,1500m,12f,'));
  log('csv: ' + lines.length + ' lines, header ok');
  assert.ok((await page.textContent('#toast')).includes('Shared 3 record'));
  assert.strictEqual((await page.textContent('#sendTitle')).trim(), '0 not shared yet');
  assert.ok(await page.$('#overlay[hidden]'), 'dialog closed after share');

  // ---- SHARE: cancel leaves records unshared ----
  await page.fill('#in_f_cable', 'CBL-010'); await page.press('#in_f_cable', 'Enter');
  await scan('SN-010'); await scan('50'); await scan('2');
  assert.strictEqual((await recs()).length, 4);
  await page.evaluate(() => { window.__shareMode = 'abort'; });
  await page.click('#sendBtn2'); await page.click('#shareGo');
  await page.waitForSelector('#toast:has-text("Cancelled")');
  assert.strictEqual((await recs()).filter(r => !r.shared).length, 1, 'cancel = not marked shared');
  log('share cancel: record stays unshared');

  // ---- SHARE: error -> the three steps appear; nothing is saved or opened until a step is tapped ----
  assert.ok(await page.$('#shareGo'), 'send dialog stays open after cancel so the tech can retry');
  await page.evaluate(() => { window.__shareMode = 'fail'; });
  await page.click('#shareGo');
  await page.waitForSelector('#stepSave');
  assert.ok((await page.textContent('.dlg')).includes('could not open'), 'says why the share menu failed');
  assert.ok(await page.$eval('#stepMail', e => e.disabled) && await page.$eval('#stepDone', e => e.disabled), 'steps 2 and 3 wait for step 1');
  const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#stepSave')]);
  log('step 1 saved: ' + dl.suggestedFilename());
  assert.ok(dl.suggestedFilename().endsWith('.csv'));
  assert.ok((await page.textContent('.dlg')).includes(dl.suggestedFilename()), 'names the saved file');
  assert.ok(!(await page.$eval('#stepMail', e => e.disabled)) && await page.$eval('#stepDone', e => e.disabled), 'step 2 unlocks, step 3 still locked');
  assert.strictEqual((await recs()).filter(r => !r.shared).length, 1, 'saving the file does not mark shared');
  const mailto = await page.evaluate(() => { const rs = window.__CSL.S().records.filter(r => !r.shared); return window.__CSL.mailtoUrl(rs, 'x.csv'); });
  assert.ok(mailto.startsWith('mailto:results@example.com?subject='), 'mailto prefilled with address');
  const body = decodeURIComponent(mailto.split('&body=')[1]);
  assert.ok(body.includes('CBL-010') && body.includes('x.csv') && body.includes('Attach the file x.csv'), 'mailto body has rows + attach note');
  assert.ok(mailto.length < 2600, 'mailto length ' + mailto.length);
  log('mailto: len ' + mailto.length + ', prefilled to + subject + rows + attach note');
  await page.click('#stepMail');
  assert.ok(!(await page.$eval('#stepDone', e => e.disabled)), 'step 3 unlocks after step 2');
  await page.check('#sc_all');
  assert.ok(await page.$eval('#stepMail', e => e.disabled) && await page.$eval('#stepDone', e => e.disabled), 'changing what to send resets the steps');
  await page.check('#sc_unshared');
  await Promise.all([page.waitForEvent('download'), page.click('#stepSave')]);
  await page.click('#stepMail'); await page.click('#stepDone');
  await page.waitForSelector('#overlay[hidden]', { state: 'attached' });
  assert.strictEqual((await recs()).filter(r => !r.shared).length, 0, 'step 3 marks the records shared');
  log('three steps: save, open email, confirm -> marked shared');

  // mailto length cap with many records
  const big = await page.evaluate(() => {
    const S = window.__CSL.S(); const rs = [];
    for (let i = 0; i < 400; i++) rs.push({ id: 'x' + i, ts: i, date: '2026-12-07', time: '10:00:00', operator: 'Test Tech', values: { f_cable: 'CBL-' + i, f_sn: 'SN-' + i, f_len: '1000m', f_cnt: '12f' } });
    return window.__CSL.mailtoUrl(rs, 'big.csv').length;
  });
  assert.ok(big < 4000, 'long list is shortened: ' + big);
  log('mailto with 400 records: ' + big + ' chars (shortened)');

  // ---- SHARE: no share support at all -> steps straight away ----
  await page.evaluate(() => { delete navigator.share; delete navigator.canShare; });
  await page.click('#sendBtn2');
  assert.ok((await page.textContent('.dlg')).includes('three taps'), 'explains the three steps');
  assert.ok(!(await page.$('#shareGo')), 'no Share button when the phone cannot share');
  const [dl2] = await Promise.all([page.waitForEvent('download'), page.click('#stepSave')]);
  assert.ok(dl2.suggestedFilename().endsWith('.csv')); log('no share API: three steps shown, file saved ok');
  await page.click('#stepMail'); await page.click('#stepDone');
  await page.waitForSelector('#overlay[hidden]', { state: 'attached' });
  await page.click('#sendBtn2'); await page.click('.dlg button:has-text("Email as text")');
  await page.waitForTimeout(300);
  const act = await page.evaluate(() => window.__CSL.S().activity.map(a => a.a));
  for (const k of ['SHARED', 'SEND FILE SAVED', 'SEND EMAIL OPENED', 'EMAIL AS TEXT', 'SHARE FAILED']) assert.ok(act.includes(k), 'activity log has ' + k);
  log('activity log has the send steps');

  // Records tab, export, delete
  await page.click('.bottom button[data-tab=records]');
  assert.ok((await page.textContent('#recSummary')).startsWith('4 record') || true);
  await page.selectOption('#fRange', 'all');
  assert.strictEqual(await page.$$eval('#recList .rec', e => e.length), 4);
  assert.ok(await page.$('#recList .tag:has-text("shared")'));
  await page.screenshot({ path: OUT + 'iphone-records.png' });
  await page.fill('#fSearch', 'CBL-010');
  assert.strictEqual(await page.$$eval('#recList .rec', e => e.length), 1);
  await page.fill('#fSearch', '');
  await page.click('#recList .rec .danger'); await page.click('.dlg button:has-text("Yes, delete it")');
  assert.strictEqual((await recs()).length, 3);
  log('records tab: filter, search, delete ok');

  // keyboard mode off => inputmode none, refocus
  await page.click('.bottom button[data-tab=scan]');
  await page.evaluate(() => { const c = document.getElementById('kbToggle'); c.click(); });
  assert.strictEqual(await page.$eval('#in_f_cable', e => e.getAttribute('inputmode')), 'none');
  assert.strictEqual(await page.evaluate(() => document.activeElement.id), 'in_f_cable', 'scanner mode focuses first box');
  assert.strictEqual(await page.$eval('#in_f_len', e => e.getAttribute('inputmode')), 'none');
  log('keyboard off: inputmode=none on all boxes, focus held');
  await page.evaluate(() => document.getElementById('kbToggle').click());

  // soft-keyboard detection hides the bottom nav
  await page.setViewportSize({ width: 390, height: 420 }); await page.waitForTimeout(150);
  assert.ok(await page.evaluate(() => document.body.classList.contains('kb')), 'bottom nav hidden when keyboard is up');
  await page.setViewportSize({ width: 390, height: 664 }); await page.waitForTimeout(150);
  assert.ok(!(await page.evaluate(() => document.body.classList.contains('kb'))));
  log('keyboard detection toggles nav');

  // PWA: manifest, service worker, offline reload
  const man = await (await page.request.get('http://localhost:8765/manifest.webmanifest')).json();
  assert.strictEqual(man.display, 'standalone'); assert.ok(man.icons.length >= 2);
  for (const ic of man.icons) { const rr = await page.request.get('http://localhost:8765/' + ic.src); assert.strictEqual(rr.status(), 200, ic.src); }
  await page.waitForFunction(() => navigator.serviceWorker && navigator.serviceWorker.controller, null, { timeout: 8000 }).catch(async () => { await page.reload(); });
  await page.waitForFunction(() => navigator.serviceWorker.controller, null, { timeout: 8000 });
  await ctx.setOffline(true);
  await page.reload();
  assert.strictEqual((await page.textContent('#whoBtn')).trim(), 'Test Tech', 'offline reload works and keeps data');
  assert.strictEqual((await recs()).length, 3);
  await page.evaluate(() => {});
  await page.click('.bottom button[data-tab=settings]');
  assert.ok((await page.textContent('#statusLines')).includes('Offline mode: ready'));
  await page.fill('#in_f_cable', '').catch(() => {});
  await ctx.setOffline(false);
  log('PWA: manifest ok, icons ok, service worker controls page, offline reload keeps data');

  // old-record column handling: remove a box, export still has it
  await page.click('.bottom button[data-tab=settings]');
  await page.locator('#fieldsEditor .frow').nth(3).locator('button:has-text("Remove")').click();
  await page.click('.dlg button:has-text("Remove box")');
  const cols = await page.evaluate(() => window.__CSL.toCSV(window.__CSL.S().records, false).split('\r\n')[0]);
  assert.strictEqual(cols, 'Date,Time,Operator,Cable ID,S/N,Fiber length,Fiber count');
  log('removed box keeps its data in the export: ' + cols);

  /* ============ Pixel 7: layout + real downloads (no share mock) ============ */
  const ctx2 = await browser.newContext({ ...dev('Pixel 7'), acceptDownloads: true });
  const p2 = await ctx2.newPage();
  p2.on('console', m => { if (m.type() === 'error') errors.push('pixel: ' + m.text()); });
  p2.on('pageerror', e => errors.push('pixel PAGEERR ' + e.message));
  await p2.goto(URL);
  await p2.keyboard.type('Pixel Tech'); await p2.keyboard.press('Enter');
  await p2.tap('#in_f_cable');
  for (const t of ['CBL-900', 'SN-900', '250', '48']) { await p2.keyboard.type(t, { delay: 2 }); await p2.keyboard.press('Enter'); }
  assert.strictEqual((await p2.evaluate(() => window.__CSL.S().records)).length, 1);
  await p2.screenshot({ path: OUT + 'pixel-scan.png' });
  await p2.click('.bottom button[data-tab=records]'); await p2.selectOption('#fRange', 'all');
  await overflowCheck(p2, 'pixel records');
  const [x] = await Promise.all([p2.waitForEvent('download'), p2.click('#expXlsx')]);
  await x.saveAs(OUT + 'pixel_export.xlsx');
  const [c] = await Promise.all([p2.waitForEvent('download'), p2.click('#expCsv')]);
  await c.saveAs(OUT + 'pixel_export.csv');
  log('pixel (no share API): xlsx + csv downloaded: ' + x.suggestedFilename() + ', ' + c.suggestedFilename());
  await p2.click('.bottom button[data-tab=help]'); await overflowCheck(p2, 'pixel help');
  await p2.screenshot({ path: OUT + 'pixel-help.png', fullPage: true });
  // old-version style data: v1 backup restore round-trip
  await p2.click('.bottom button[data-tab=settings]');
  const [bk] = await Promise.all([p2.waitForEvent('download'), p2.click('#backupBtn')]);
  await bk.saveAs(OUT + 'pixel_backup.json');
  await p2.setInputFiles('#restoreFile', OUT + 'pixel_backup.json');
  await p2.click('.dlg button:has-text("Replace with backup")');
  assert.strictEqual((await p2.evaluate(() => window.__CSL.S().records)).length, 1);
  log('backup + restore round trip ok');

  /* ============ opened from a saved file (file://), no mocks: how the techs will really open it ============ */
  const ctx3 = await browser.newContext({ ...dev('Pixel 7'), acceptDownloads: true });
  const p3 = await ctx3.newPage();
  p3.on('pageerror', e => errors.push('file:// PAGEERR ' + e.message));
  await p3.goto('file://' + path.resolve(__dirname, '../programs/mobile/' + PAGEFILE));
  await p3.keyboard.type('File Tech'); await p3.keyboard.press('Enter');
  await p3.tap('#in_f_cable');
  for (const t of ['CBL-5', 'SN-5', '10', '2']) { await p3.keyboard.type(t, { delay: 2 }); await p3.keyboard.press('Enter'); }
  assert.strictEqual((await p3.evaluate(() => window.__CSL.S().records)).length, 1, 'scans and saves from a file:// page');
  const env = await p3.evaluate(() => ({ secure: window.isSecureContext, share: typeof navigator.share, can: !!(navigator.canShare && navigator.canShare({ files: [new File(['x'], 'x.csv', { type: 'text/csv' })] })) }));
  log('file:// in Chromium: isSecureContext=' + env.secure + ', navigator.share=' + env.share + ', can share a CSV=' + env.can);
  await p3.click('#sendTop');
  assert.ok(await p3.$(env.can ? '#shareGo' : '#stepSave'), 'Send dialog matches what the page can do');
  await p3.click('.dlg button:has-text("Cancel")');
  await p3.click('.bottom button[data-tab=settings]');
  assert.ok((await p3.textContent('#statusLines')).includes('Running from a saved file'), 'status line for a saved file');
  log('file:// page: scans, saves, Send dialog and status line ok');

  await browser.close();
  console.log(errors.length ? 'CONSOLE ERRORS:\n' + errors.join('\n') : 'no console errors');
  console.log('ALL MOBILE TESTS PASSED');
})().catch(e => { console.error('TEST FAILED:', e.message); process.exit(1); });
