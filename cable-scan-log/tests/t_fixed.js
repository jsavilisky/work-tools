/* Cable Scan Log Mobile - the fixed address (Playwright + Chromium, real service worker over http://localhost).
   Run:  node cable-scan-log/tests/t_fixed.js
   What it proves:
     - the folder address opens the app, works offline after one visit, and the manifest starts at that address
     - a new version put at the same address reaches a phone that already has the app, with its records kept,
       even when the server tells browsers to keep files for 10 minutes (as GitHub Pages does)
     - a page changed without a new version number still arrives (the stamp in sw.js changes with the page)
     - an older address with a version in its name opens the newest app once the offline copy is there, and shares the same records
     - tools/make_downloads.py makes index.html and sw.js match the newest page (1.10 counts as newer than 1.9),
       --check notices when they do not, and the real repository passes --check
   Not covered: a real phone, GitHub Pages itself, how soon a real browser checks for a new sw.js on its own (the test asks it to). */
const { chromium, devices } = require('playwright');
const assert = require('assert');
const http = require('http');
const path = require('path'), os = require('os'), fs = require('fs');
const { spawnSync } = require('child_process');
const REPO = path.resolve(__dirname, '../..');
const MOB = path.join(REPO, 'cable-scan-log', 'programs', 'mobile');
const PAGE_NAME = fs.readdirSync(MOB).filter(f => /^Cable_Scan_Log_Mobile_v[\d.]+\.html$/.test(f))[0];
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'csl-fixed-'));
const SITE = path.join(TMP, 'site');
const dev = (n) => { const d = Object.assign({}, devices[n]); delete d.defaultBrowserType; return d; };
const errors = [];
const log = (m) => console.log(m);

function copyDir(a, b) { fs.mkdirSync(b, { recursive: true }); for (const f of fs.readdirSync(a)) { const s = path.join(a, f), d = path.join(b, f); fs.statSync(s).isDirectory() ? copyDir(s, d) : fs.copyFileSync(s, d); } }
copyDir(MOB, SITE);
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.png': 'image/png', '.md': 'text/plain' };
let down = false;
const server = http.createServer((req, res) => {
  if (down) { req.socket.destroy(); return; }
  let p = decodeURIComponent(req.url.split('?')[0]);
  if (p.endsWith('/')) p += 'index.html';
  const f = path.join(SITE, p);
  if (!f.startsWith(SITE) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end('not found'); return; }
  /* like GitHub Pages: every file may be kept by the browser for 10 minutes */
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'public, max-age=600' });
  fs.createReadStream(f).pipe(res);
});

const rd = (f) => fs.readFileSync(path.join(SITE, f), 'utf8');
const wr = (f, t) => fs.writeFileSync(path.join(SITE, f), t);
const ST = (p) => p.evaluate(() => JSON.parse(JSON.stringify(window.__CSL.S())));
async function open(ctx, url, name) {
  const page = await ctx.newPage();
  page.on('pageerror', e => errors.push('PAGEERR ' + e.message));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|net::ERR/.test(m.text())) errors.push('console: ' + m.text()); });
  await page.goto(url);
  if (name) { await page.keyboard.type(name); await page.keyboard.press('Enter'); await page.waitForSelector('#overlay', { state: 'hidden' }); }
  return page;
}
async function scan(page, vals) {
  await page.click('.bottom button[data-tab=scan]');
  await page.click('#in_' + (await page.evaluate(() => window.__CSL.S().settings.fields[0].id)));
  for (const v of vals) { await page.keyboard.type(v, { delay: 2 }); await page.keyboard.press('Enter'); }
}
async function settingsText(page) { await page.click('.bottom button[data-tab=settings]'); return (await page.textContent('#statusLines')).replace(/\s+/g, ' '); }
async function controlled(page) { await page.waitForFunction(() => navigator.serviceWorker.ready.then(() => true)); if (!(await page.evaluate(() => !!navigator.serviceWorker.controller))) await page.reload(); await page.waitForFunction(() => !!navigator.serviceWorker.controller); }
const cacheNames = (p) => p.evaluate(() => caches.keys());
const cachedPage = (p) => p.evaluate(async () => { const r = await caches.match('index.html'); return r ? await r.text() : null; });
async function waitFor(fn, what, ms) { const t0 = Date.now(); while (Date.now() - t0 < (ms || 10000)) { if (await fn()) return; await new Promise(r => setTimeout(r, 100)); } throw new Error('timed out waiting for ' + what); }

(async () => {
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const BASE = 'http://localhost:' + server.address().port + '/';
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox'] });
  try {
    const VER = (rd(PAGE_NAME).match(/var VERSION='([\d.]+)'/) || [])[1];
    assert.ok(VER, 'found the app version');
    assert.strictEqual(fs.readFileSync(path.join(SITE, 'index.html'), 'utf8'), fs.readFileSync(path.join(SITE, PAGE_NAME), 'utf8'), 'index.html is a copy of ' + PAGE_NAME);

    /* ---- 1. the folder address ---- */
    let ctx = await browser.newContext({ ...dev('iPhone 13') });
    let page = await open(ctx, BASE, 'Pat Phone');
    assert.ok((await page.title()).includes('Mobile v' + VER), await page.title());
    await controlled(page);
    let t = await settingsText(page); assert.ok(t.includes('Offline mode: ready') && t.includes('Version: Mobile v' + VER), t);
    assert.deepStrictEqual((await cacheNames(page)).filter(k => k.startsWith('csl-mobile-')), ['csl-mobile-v' + VER]);
    const man = await (await ctx.request.get(BASE + 'manifest.webmanifest')).json();
    assert.strictEqual(man.start_url, './'); assert.strictEqual(man.id, './'); assert.strictEqual(man.scope, './');
    assert.strictEqual(new URL(man.start_url, BASE + 'manifest.webmanifest').href, BASE, 'the Home screen icon starts at the folder address');
    assert.ok(await page.$('link[rel=manifest]'));
    log('1: the folder address opens v' + VER + ', offline copy ready, manifest starts at that address');

    /* ---- 2. offline after one visit; the other ways in ---- */
    await scan(page, ['CBL-001', 'SN-1', '50', '2']);
    await page.waitForFunction(() => window.__CSL.S().records.length === 1);
    down = true;
    await page.reload(); assert.ok((await page.title()).includes('v' + VER), 'folder address offline');
    assert.strictEqual((await ST(page)).records.length, 1, 'record kept');
    await scan(page, ['CBL-002', 'SN-2', '60', '4']); await page.waitForFunction(() => window.__CSL.S().records.length === 2);
    await page.goto(BASE + 'index.html'); assert.ok((await page.title()).includes('v' + VER), 'index.html offline');
    await page.goto(BASE + PAGE_NAME); assert.ok((await page.title()).includes('v' + VER), 'versioned address offline');
    assert.strictEqual((await ST(page)).records.length, 2, 'same records through every address');
    down = false;
    log('2: offline after one visit through the folder address, index.html and the versioned address; scanning works; same records everywhere');

    /* ---- 3. a new version arrives at the same address, records kept, in spite of a 10-minute browser cache ---- */
    const oldIdx = rd('index.html'), oldSw = rd('sw.js');
    wr('index.html', oldIdx.replace("var VERSION='" + VER + "'", "var VERSION='9.9'").replace(/<title>[^<]*<\/title>/, '<title>Cable Scan Log Mobile v9.9</title>'));
    wr('sw.js', oldSw.replace("var CACHE='csl-mobile-v" + VER + "'", "var CACHE='csl-mobile-v9.9'").replace(/var BUILD='[0-9a-f]{8}'/, "var BUILD='abcdef12'"));
    await page.evaluate(async () => { const r = await navigator.serviceWorker.getRegistration(); await r.update(); });
    await waitFor(async () => (await cacheNames(page)).includes('csl-mobile-v9.9') && !(await cacheNames(page)).includes('csl-mobile-v' + VER), 'the new version to take over');
    await page.reload();
    t = await settingsText(page); assert.ok(t.includes('Version: Mobile v9.9') && t.includes('Records on this phone: 2'), t);
    log('3: v9.9 put at the same address arrived on a phone that had v' + VER + ' (server said keep for 10 minutes); the 2 records are still there');

    /* ---- 4. a page changed with no new version number still arrives ---- */
    const cur = rd('index.html'), curSw = rd('sw.js');
    wr('index.html', cur.replace('</body>', '<!-- patched same-version page --></body>'));
    wr('sw.js', curSw.replace("var BUILD='abcdef12'", "var BUILD='12345678'"));
    await page.evaluate(async () => { const r = await navigator.serviceWorker.getRegistration(); await r.update(); });
    await waitFor(async () => ((await cachedPage(page)) || '').includes('patched same-version page'), 'the patched page');
    await page.reload(); assert.ok((await page.content()).includes('patched same-version page') || (await cachedPage(page)).includes('patched'), 'patched page served');
    log('4: a changed page with the same version number arrives too (the stamp in sw.js changed with it)');

    /* control: if the page changed but sw.js did not, a phone keeps the old page (this is why make_downloads.py sets the stamp) */
    wr('index.html', rd('index.html').replace('</body>', '<!-- second patch --></body>'));
    await page.evaluate(async () => { const r = await navigator.serviceWorker.getRegistration(); await r.update(); });
    await page.waitForTimeout(1200); await page.reload();
    assert.ok(!((await cachedPage(page)) || '').includes('second patch'), 'without a new sw.js the phone keeps its copy');
    log('4: (control) page changed without the stamp: phone keeps its copy, which is why the release step always sets the stamp');

    /* ---- 5. an old versioned address opens the newest app once the offline copy is there ---- */
    await page.goto(BASE + PAGE_NAME);
    t = await settingsText(page); assert.ok(t.includes('Version: Mobile v9.9'), 'old address now opens the newest: ' + t);
    down = true; await page.goto(BASE + PAGE_NAME); assert.ok((await page.title()).includes('v9.9')); down = false;
    await ctx.close();
    log('5: the versioned address opens the newest app on a phone that has the offline copy (online and offline)');

    /* ---- 6. someone who only ever opened the versioned address (no offline copy yet) sees the same records at the folder address ---- */
    wr('index.html', oldIdx); wr('sw.js', oldSw);
    ctx = await browser.newContext({ ...dev('Pixel 7'), serviceWorkers: 'block' });
    page = await open(ctx, BASE + PAGE_NAME, 'Sam Phone');
    await scan(page, ['OLD-1', 'S-1', '5', '1']); await page.waitForFunction(() => window.__CSL.S().records.length === 1);
    await page.goto(BASE); assert.strictEqual((await ST(page)).records.length, 1, 'folder address shows the record scanned at the versioned address');
    assert.strictEqual((await ST(page)).records[0].operator, 'Sam Phone');
    await ctx.close();
    log('6: records scanned at the versioned address are there at the folder address (same browser storage)');

    /* ---- 7. the release step ---- */
    const R = path.join(TMP, 'repo');
    fs.mkdirSync(path.join(R, 'tools'), { recursive: true });
    fs.copyFileSync(path.join(REPO, 'tools', 'make_downloads.py'), path.join(R, 'tools', 'make_downloads.py'));
    const RM = path.join(R, 'cable-scan-log', 'programs', 'mobile');
    copyDir(MOB, RM);
    const run = (args) => spawnSync('python3', [path.join(R, 'tools', 'make_downloads.py')].concat(args), { cwd: R, encoding: 'utf8' });
    for (const [v, tag] of [['1.9', 'nine'], ['1.10', 'ten']]) {
      const html = fs.readFileSync(path.join(RM, PAGE_NAME), 'utf8').replace("var VERSION='" + VER + "'", "var VERSION='" + v + "'").replace('</body>', '<!-- ' + tag + ' --></body>');
      fs.writeFileSync(path.join(RM, 'Cable_Scan_Log_Mobile_v' + v + '.html'), html);
    }
    let r = run(['--fixed-only']); assert.strictEqual(r.status, 0, r.stderr);
    const idx = fs.readFileSync(path.join(RM, 'index.html'), 'utf8');
    assert.ok(idx.includes('<!-- ten -->') && !idx.includes('<!-- nine -->'), '1.10 is newer than 1.9, so index.html is a copy of v1.10');
    const sw = fs.readFileSync(path.join(RM, 'sw.js'), 'utf8');
    assert.ok(sw.includes("var CACHE='csl-mobile-v1.10';"), sw.split('\n').slice(0, 5).join(' | '));
    const stamp = require('crypto').createHash('sha256').update(fs.readFileSync(path.join(RM, 'Cable_Scan_Log_Mobile_v1.10.html'))).digest('hex').slice(0, 8);
    assert.ok(sw.includes("var BUILD='" + stamp + "';"), 'stamp is the page’s content stamp');
    r = run(['--check']); assert.strictEqual(r.status, 0, r.stderr); assert.ok(/Fixed address OK/.test(r.stdout), r.stdout);
    const sw2 = sw; r = run(['--fixed-only']); assert.strictEqual(fs.readFileSync(path.join(RM, 'sw.js'), 'utf8'), sw2, 'running it again changes nothing');
    fs.appendFileSync(path.join(RM, 'index.html'), '\n<!-- edited by hand -->');
    r = run(['--check']); assert.notStrictEqual(r.status, 0); assert.ok(/index\.html is not a copy/.test(r.stderr), r.stderr);
    run(['--fixed-only']);
    fs.writeFileSync(path.join(RM, 'manifest.webmanifest'), fs.readFileSync(path.join(RM, 'manifest.webmanifest'), 'utf8').replace('"start_url": "./"', '"start_url": "Cable_Scan_Log_Mobile_v1.10.html"'));
    r = run(['--check']); assert.notStrictEqual(r.status, 0); assert.ok(/start_url/.test(r.stderr), r.stderr);
    log('7: release step: picks 1.10 over 1.9, sets version and stamp, is repeatable, --check catches a hand-edited index.html and a wrong start_url');

    /* ---- 8. the real repository is in step, and the zips are right ---- */
    r = spawnSync('python3', [path.join(REPO, 'tools', 'make_downloads.py'), '--check'], { cwd: REPO, encoding: 'utf8' });
    assert.strictEqual(r.status, 0, r.stdout + r.stderr); log('8: ' + r.stdout.trim());
    const zips = fs.readdirSync(path.join(REPO, 'downloads', 'single')).filter(f => /index/i.test(f));
    assert.deepStrictEqual(zips, [], 'no download is made from index.html');
    const folderZip = fs.readdirSync(path.join(REPO, 'downloads')).filter(f => /^Cable-Scan-Log-Mobile_v[\d.]+\.zip$/.test(f));
    assert.strictEqual(folderZip.length, 1, 'one folder zip');
    assert.ok(folderZip[0].includes('_v' + VER + '.zip'), folderZip[0]);
    log('8: real repository passes --check; no zip is made from index.html; folder zip ' + folderZip[0] + ' carries index.html');
  } finally {
    await browser.close(); server.close(); fs.rmSync(TMP, { recursive: true, force: true });
  }
  if (errors.length) { console.log('PAGE ERRORS:\n' + errors.join('\n')); process.exit(1); }
  console.log('no page errors');
  console.log('ALL FIXED-ADDRESS TESTS PASSED');
})().catch(e => { console.error('\nFAILED:', e && e.stack ? e.stack.split('\n').slice(0, 6).join('\n') : e); try { fs.rmSync(TMP, { recursive: true, force: true }); } catch (_) {} process.exit(1); });
