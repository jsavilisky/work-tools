/* Cable Scan Log: the Refresh buttons (desktop and phone) - Playwright + Chromium.
   Run:  node cable-scan-log/tests/t_refresh.js
   Rule being tested: Refresh clears the boxes that were typed into and draws the screen again. It NEVER deletes a saved record,
   a name, a setting or the activity log. */
const { chromium, devices } = require('playwright');
const assert = require('assert');
const path = require('path'), fs = require('fs');
const ROOT = path.resolve(__dirname, '../programs');
const newest = (dir, re) => fs.readdirSync(dir).filter(f => re.test(f)).sort((a, b) => a.localeCompare(b, undefined, { numeric: true })).pop();
const DESK = 'file://' + path.join(ROOT, newest(ROOT, /^Cable_Scan_Log_v[\d.]+\.html$/));
const MOB = 'file://' + path.join(ROOT, 'mobile', newest(path.join(ROOT, 'mobile'), /^Cable_Scan_Log_Mobile_v[\d.]+\.html$/));
const dev = (n) => { const d = Object.assign({}, devices[n]); delete d.defaultBrowserType; return d; };
let fails = 0; const errors = [];
const check = (name, ok, extra) => { console.log((ok ? 'PASS ' : 'FAIL ') + name + (ok ? '' : ' | ' + String(extra || '').slice(0, 300))); if (!ok) fails++; };
const S = (page) => page.evaluate(() => { const s = window.__CSL.S(); return { records: s.records.length, all: JSON.stringify({ records: s.records, settings: s.settings, log: s.log || s.activity || null }) }; });
const typed = (page) => page.evaluate(() => [...document.querySelectorAll('#fieldsGrid input')].map(i => i.value));

(async () => {
  const browser = await chromium.launch({ executablePath: fs.existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : undefined, args: ['--no-sandbox'] });
  // ---------------------------------------------------------------- desktop
  {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, acceptDownloads: true });
    const page = await ctx.newPage(); page.on('pageerror', e => errors.push(String(e)));
    await page.goto(DESK);
    check('desktop: Scan, Records and Settings each have a Refresh button', (await page.locator('.tt-refresh').count()) === 3);
    await page.click('#opAdd'); await page.fill('#opNew', 'Desk Op'); await page.press('#opNew', 'Enter');
    const scan = async (vals) => { for (const v of vals) { await page.keyboard.type(v, { delay: 2 }); await page.keyboard.press('Enter'); } };
    await scan(['CBL-1', 'SN-1', '10', '2']); await page.waitForFunction(() => window.__CSL.S().records.length === 1);
    await scan(['CBL-2', 'SN-2']);
    const before = await S(page);
    check('desktop: two boxes are filled in before Refresh', (await typed(page)).filter(Boolean).length === 2, await typed(page));
    await page.click('#tab-scan .tt-refresh'); await page.waitForTimeout(200);
    check('desktop Scan: every box is empty after Refresh', (await typed(page)).every(v => v === ''), await typed(page));
    const after = await S(page);
    check('desktop Scan: saved records, people and settings are exactly as before', after.all === before.all, [before.all, after.all]);
    check('desktop Scan: the cursor is back in the first box', await page.evaluate(() => document.activeElement && document.activeElement.closest('#fieldsGrid') && document.activeElement === document.querySelector('#fieldsGrid input')));
    await scan(['CBL-3', 'SN-3', '5', '1']); await page.waitForFunction(() => window.__CSL.S().records.length === 2);
    check('desktop Scan: scanning works normally after Refresh', true);
    // Records tab: filters go back to today, the records stay
    await page.click('button[data-tab=records]');
    await page.selectOption('#fRange', 'all'); await page.fill('#fSearch', 'zzz'); await page.waitForTimeout(150);
    check('desktop Records: search "zzz" shows nothing', /^0 record/.test(await page.textContent('#recSummary')), await page.textContent('#recSummary'));
    const preRec = await S(page);
    await page.click('#tab-records .tt-refresh'); await page.waitForTimeout(200);
    check('desktop Records: filters are back to Today and the search is empty', (await page.inputValue('#fRange')) === 'today' && (await page.inputValue('#fSearch')) === '');
    check('desktop Records: the records are still all there', (await S(page)).all === preRec.all && (await S(page)).records === 2 && /^2 record/.test(await page.textContent('#recSummary')), await page.textContent('#recSummary'));
    // Settings tab: an unsaved name is cleared, the people list is untouched
    await page.click('button[data-tab=settings]'); const preSet = await S(page); await page.fill('#setPerson', 'Typed but not added'); await page.click('#tab-settings .tt-refresh'); await page.waitForTimeout(150);
    check('desktop Settings: the unsaved name is cleared, nobody was added or removed', (await page.inputValue('#setPerson')) === '' && (await S(page)).all === preSet.all);
    check('desktop: records survive a reload too (they live in this browser)', await (async () => { await page.reload(); return (await S(page)).records === 2; })());
    await ctx.close();
  }
  // ---------------------------------------------------------------- phone
  {
    const ctx = await browser.newContext({ ...dev('iPhone 13'), serviceWorkers: 'block' });
    const page = await ctx.newPage(); page.on('pageerror', e => errors.push(String(e)));
    await page.goto(MOB);
    await page.waitForSelector('.dlg input'); await page.fill('.dlg input', 'Phone Op'); await page.click('.dlg button.primary'); await page.waitForSelector('#overlay', { state: 'hidden' });
    check('phone: one Refresh icon in the header, next to Send', (await page.locator('header .tt-refresh').count()) === 1 && (await page.locator('header .tt-refresh').getAttribute('title')).length > 10);
    const id0 = await page.evaluate(() => window.__CSL.S().settings.fields[0].id);
    const scan = async (vals) => { for (const v of vals) { await page.keyboard.type(v, { delay: 2 }); await page.keyboard.press('Enter'); } };
    await page.click('#in_' + id0); await scan(['CBL-1', 'SN-1', '10', '2']); await page.waitForFunction(() => window.__CSL.S().records.length === 1);
    await page.click('#in_' + id0); await scan(['CBL-2', 'SN-2']);
    const before = await S(page);
    await page.click('header .tt-refresh'); await page.waitForTimeout(250);
    check('phone Scan: every box is empty after Refresh', (await typed(page)).every(v => v === ''), await typed(page));
    check('phone Scan: saved records and people are exactly as before', (await S(page)).all === before.all, [before.all, (await S(page)).all]);
    check('phone Scan: a message says the records are untouched', /untouched/.test(await page.textContent('#toast')), await page.textContent('#toast'));
    await page.click('.bottom button[data-tab=records]'); await page.selectOption('#fRange', 'all'); await page.fill('#fSearch', 'zzz'); await page.waitForTimeout(150);
    const preRec = await S(page);
    await page.click('header .tt-refresh'); await page.waitForTimeout(200);
    check('phone Records: filters back to Today, search empty, record still there', (await page.inputValue('#fRange')) === 'today' && (await page.inputValue('#fSearch')) === '' && (await S(page)).all === preRec.all && (await S(page)).records === 1);
    await page.click('.bottom button[data-tab=settings]'); const preSet = await S(page); await page.click('header .tt-refresh'); await page.waitForTimeout(150);
    check('phone Settings: nothing changed', (await S(page)).records === 1 && (await S(page)).all === preSet.all);
    await ctx.close();
  }
  check('no page errors', errors.length === 0, errors);
  await browser.close();
  console.log(fails ? '\nFAILED: ' + fails : '\nALL PASS'); process.exit(fails ? 1 : 0);
})();
