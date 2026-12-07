/* Cable Scan Log Mobile - camera scanning test (Playwright + Chromium's fake camera).
   Needs the test media first:  python3 cable-scan-log/tests/make_barcodes.py      (writes labels.y4m, a video of four labels, to the temp folder)
   Run:                         node cable-scan-log/tests/t_camera.js [folder holding labels.y4m]
   The page is opened straight from its file (file://), the way it will be used with no hosting.
   Chromium plays labels.y4m as if it were the phone camera, so this proves the camera path end to end
   (permission, live video, reading, filling the boxes, saving). It is not a real phone camera: focus, glare,
   motion blur and iOS Safari are not covered. */
const { chromium, devices } = require('playwright');
const assert = require('assert');
const path = require('path');
const os = require('os'), fs = require('fs');
const PAGEFILE = fs.readdirSync(path.resolve(__dirname, '../programs/mobile')).filter(f => /^Cable_Scan_Log_Mobile_v[\d.]+\.html$/.test(f))[0];   // whichever version is in the folder
const PAGE = 'file://' + path.resolve(__dirname, '../programs/mobile', PAGEFILE);
const VIDEO = path.resolve(process.argv[2] || path.join(os.tmpdir(), 'csl-barcodes'), 'labels.y4m');
const dev = (n) => { const d = Object.assign({}, devices[n]); delete d.defaultBrowserType; return d; };
const log = (m) => console.log(m);
const errors = [];

async function fresh(browser, name, init) {
  const ctx = await browser.newContext({ ...dev(name) });
  if (init) await ctx.addInitScript(init);
  const page = await ctx.newPage();
  page.on('pageerror', e => errors.push('PAGEERR ' + e.message));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errors.push('console: ' + m.text()); });
  await page.goto(PAGE);
  await page.keyboard.type('Cam Tech'); await page.keyboard.press('Enter');
  return page;
}
const recs = (p) => p.evaluate(() => window.__CSL.S().records);
const val = (p, id) => p.$eval('#in_' + id, e => e.value);
async function enableCamera(p) {
  await p.click('.bottom button[data-tab=settings]');
  await p.check('#optCam');
  await p.click('.bottom button[data-tab=scan]');
}

(async () => {
  const browser = await chromium.launch({
    executablePath: '/usr/bin/google-chrome', headless: true,
    args: ['--no-sandbox', '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-video-capture=' + VIDEO]
  });

  /* ---- A. off by default; the real thing: fake camera video, page opened as a saved file ---- */
  let p = await fresh(browser, 'Pixel 7');
  assert.ok(await p.$eval('#camRow', e => e.hidden), 'camera button hidden by default');
  assert.strictEqual(await p.evaluate(() => window.__CSL.S().settings.camera), false, 'setting is off by default');
  await p.click('.bottom button[data-tab=settings]');
  assert.ok(!(await p.$eval('#optCam', e => e.checked)), 'checkbox off by default');
  log('camera is OFF by default (button hidden, setting false)');
  await p.check('#optCam');
  const support = await p.textContent('#camSupport');
  log('settings text: ' + support.trim());
  assert.ok(support.includes('Code 128'), 'settings says what it reads');
  assert.strictEqual(await p.evaluate(() => window.__CSL.S().settings.camera), true);
  await p.click('.bottom button[data-tab=scan]');
  assert.ok(!(await p.$eval('#camRow', e => e.hidden)), 'camera button shows once enabled');
  await p.screenshot({ path: os.tmpdir() + '/cam-button.png' });

  await p.click('#camBtn');
  assert.ok(!(await p.$eval('#camView', e => e.hidden)), 'camera view opens');
  assert.strictEqual((await p.textContent('#camPrompt')).trim(), 'Scan Cable ID');
  await p.waitForFunction(() => { const v = document.getElementById('camVideo'); return v.readyState >= 2 && v.videoWidth > 0; }, null, { timeout: 15000 });
  log('live video running ' + await p.evaluate(() => document.getElementById('camVideo').videoWidth + 'x' + document.getElementById('camVideo').videoHeight));
  await p.screenshot({ path: os.tmpdir() + '/cam-open.png' });
  const seen = [];
  const t0 = Date.now();
  while (Date.now() - t0 < 45000 && (await recs(p)).length < 1) {
    const pr = (await p.textContent('#camPrompt')).trim(); if (!seen.length || seen[seen.length - 1] !== pr) { seen.push(pr); await p.screenshot({ path: os.tmpdir() + '/cam-' + seen.length + '.png' }); }
    await p.waitForTimeout(150);
  }
  log('camera prompts seen in order: ' + seen.join(' > '));
  let r = await recs(p);
  assert.strictEqual(r.length, 1, 'a record was saved from the camera alone');
  assert.deepStrictEqual(r[0].values, { f_cable: 'CBL-0001', f_sn: 'SN-100', f_len: '1500', f_cnt: '12' });
  assert.strictEqual(r[0].operator, 'Cam Tech');
  log('camera -> saved record: ' + JSON.stringify(r[0].values) + ' (took ' + ((Date.now() - t0) / 1000).toFixed(1) + ' s)');
  assert.ok(await p.$eval('#camView', e => e.hidden), 'camera closes after the last box');
  assert.notStrictEqual(await p.evaluate(() => document.activeElement.tagName), 'INPUT', 'no box focused (keyboard stays down)');
  assert.strictEqual(await p.evaluate(() => document.getElementById('camVideo').srcObject), null, 'camera released');
  assert.ok((await p.textContent('#lastBody')).includes('CBL-0001'));
  log('camera closed, released, boxes cleared, keyboard not forced up');

  /* Close button releases the camera */
  await p.click('#camBtn');
  await p.waitForFunction(() => { const v = document.getElementById('camVideo'); return v.srcObject && v.readyState >= 2; }, null, { timeout: 15000 });
  const tracks = await p.evaluate(() => { window.__tr = document.getElementById('camVideo').srcObject.getTracks(); return window.__tr.length; });
  await p.click('#camClose');
  assert.ok(await p.$eval('#camView', e => e.hidden));
  assert.ok(await p.evaluate(() => window.__tr.every(t => t.readyState === 'ended')), 'tracks stopped on close');
  log('Close camera stops the camera (' + tracks + ' track ended)');
  await p.context().close();

  /* ---- B. Android-style BarcodeDetector (mocked): QR text, number check, same-label-once, look-away re-arm ---- */
  const MOCK = `
    window.__cur = null;
    window.BarcodeDetector = class { static async getSupportedFormats(){ return ['code_128','code_39','qr_code','ean_13']; }
      constructor(o){ this.o=o; } async detect(){ return window.__cur ? [{rawValue: window.__cur, boundingBox:{x:500,y:300,width:200,height:80}}] : []; } };`;
  p = await fresh(browser, 'Pixel 7', MOCK);
  await enableCamera(p);
  assert.ok((await p.textContent('.bottom') , true));
  await p.click('.bottom button[data-tab=settings]');
  await p.waitForFunction(() => document.getElementById('camSupport').textContent.includes('also read'), null, { timeout: 5000 });
  log('settings with a detector: ' + (await p.textContent('#camSupport')).trim());
  await p.click('.bottom button[data-tab=scan]');
  await p.click('#camBtn');
  await p.waitForFunction(() => document.getElementById('camVideo').readyState >= 2, null, { timeout: 15000 });
  const setCur = (v) => p.evaluate((x) => { window.__cur = x; }, v);
  const waitVal = (id, v) => p.waitForFunction(([i, x]) => document.getElementById('in_' + i).value === x, [id, v], { timeout: 8000 });
  await setCur('https://example.com/cable?id=77'); await waitVal('f_cable', 'https://example.com/cable?id=77');
  log('QR-style text read into Cable ID');
  await p.waitForTimeout(1800);                       // same label stays in view for ~2 s
  assert.strictEqual(await val(p, 'f_sn'), '', 'the same label is taken once, not into the next box');
  assert.strictEqual((await p.textContent('#camPrompt')).trim(), 'Scan S/N');
  await setCur(null); await p.waitForTimeout(1100);   // camera looks away...
  await setCur('https://example.com/cable?id=77');    // ...then sees an identical label
  await waitVal('f_sn', 'https://example.com/cable?id=77');
  log('same label once while in view; read again after looking away');
  await setCur(null); await p.waitForTimeout(1100);
  await setCur('abc');                                 // not a number for Fiber length
  await p.waitForFunction(() => /must be a number/.test(document.getElementById('camMsg').textContent), null, { timeout: 5000 });
  assert.strictEqual(await val(p, 'f_len'), '', 'bad value is not kept');
  assert.strictEqual((await p.textContent('#camPrompt')).trim(), 'Scan Fiber length', 'stays on the same box');
  log('non-number rejected with a message, still waiting on Fiber length');
  await setCur(null); await p.waitForTimeout(1100);
  await setCur('250'); await waitVal('f_len', '250'); await setCur(null); await p.waitForTimeout(1100);
  await setCur('6');
  await p.waitForFunction(() => window.__CSL.S().records.length === 1, null, { timeout: 8000 });
  r = await recs(p);
  assert.deepStrictEqual(r[0].values, { f_cable: 'https://example.com/cable?id=77', f_sn: 'https://example.com/cable?id=77', f_len: '250', f_cnt: '6' });
  log('detector path: four boxes filled and saved');
  await p.context().close();

  /* ---- C. camera blocked ---- */
  p = await fresh(browser, 'Pixel 7', `navigator.mediaDevices.getUserMedia = () => Promise.reject(new DOMException('no','NotAllowedError'));`);
  await enableCamera(p); await p.click('#camBtn');
  await p.waitForSelector('.dlg:has-text("Camera not available")');
  assert.ok((await p.textContent('.dlg')).includes('blocked'));
  assert.ok(await p.$eval('#camView', e => e.hidden), 'camera view closed after an error');
  log('permission refused: clear message, camera view closed');
  await p.click('.dlg button:has-text("OK")');
  await p.context().close();

  /* ---- D. browser offers no camera at all ---- */
  p = await fresh(browser, 'Pixel 7', `Object.defineProperty(navigator,'mediaDevices',{value:undefined,configurable:true});`);
  await p.click('.bottom button[data-tab=settings]'); await p.check('#optCam');
  assert.ok((await p.textContent('#camSupport')).includes('not offering the camera'), 'settings explains');
  await p.click('.bottom button[data-tab=scan]'); await p.click('#camBtn');
  await p.waitForSelector('.dlg:has-text("Camera not available")');
  assert.ok((await p.textContent('.dlg')).includes('https'));
  log('no camera API: settings and dialog explain the https limit');
  await p.context().close();

  /* ---- E. iPhone-sized screen looks right ---- */
  p = await fresh(browser, 'iPhone 13');
  await enableCamera(p); await p.click('#camBtn');
  await p.waitForFunction(() => document.getElementById('camVideo').readyState >= 2, null, { timeout: 15000 });
  await p.screenshot({ path: os.tmpdir() + '/cam-iphone.png' });
  const o = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, iw: innerWidth }));
  assert.ok(o.sw <= o.iw + 1, 'no sideways scroll with the camera open');
  await p.click('#camClose');
  await p.context().close();

  await browser.close();
  console.log(errors.length ? 'ERRORS:\n' + errors.join('\n') : 'no page errors');
  if (errors.length) process.exit(1);
  console.log('ALL CAMERA TESTS PASSED');
})().catch(e => { console.error('TEST FAILED:', e.message); process.exit(1); });
