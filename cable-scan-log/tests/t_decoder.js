/* Decoder test: feeds generated barcode pictures to the page's own reader (the same code the camera uses).
   python3 cable-scan-log/tests/make_barcodes.py [folder]   then   node cable-scan-log/tests/t_decoder.js [folder]
   Also works on the folders made by stress_random.py (300 harder barcodes) and stress_negative.py (200 pictures that must read as nothing). */
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), os = require('os');
const DIR = process.argv[2] || path.join(os.tmpdir(), 'csl-barcodes');
const PAGE = process.argv[3] || 'file://' + path.resolve(__dirname, '../programs/mobile', fs.readdirSync(path.resolve(__dirname, '../programs/mobile')).filter(f => /^Cable_Scan_Log_Mobile_v[\d.]+\.html$/.test(f))[0]);
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox'] });
  const page = await (await browser.newContext()).newPage();
  const errs = []; page.on('pageerror', e => errs.push(e.message));
  await page.goto(PAGE);
  const cases = JSON.parse(fs.readFileSync(path.join(DIR, 'cases.json'), 'utf8'));
  let bad = 0;
  for (const c of cases) {
    const b64 = fs.readFileSync(path.join(DIR, c.name + '.png')).toString('base64');
    const t0 = Date.now();
    const r = await page.evaluate(async (b64) => {
      const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
      const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
      const cx = cv.getContext('2d', { willReadFrequently: true }); cx.drawImage(img, 0, 0);
      const t = performance.now(); const res = window.__CSL.decodeImageData(cx.getImageData(0, 0, cv.width, cv.height));
      return { res, ms: performance.now() - t };
    }, b64);
    const got = r.res ? r.res.code : null;
    const ok = got === c.expect;
    if (!ok) bad++;
    console.log((ok ? 'PASS ' : 'FAIL ') + c.name.padEnd(18) + ' expect=' + String(c.expect).padEnd(28) + ' got=' + String(got).padEnd(28) + (r.res ? ' lines=' + r.res.count : '') + '  ' + r.ms.toFixed(0) + 'ms');
  }
  await browser.close();
  console.log(errs.length ? 'PAGE ERRORS: ' + errs.join('; ') : 'no page errors');
  console.log(bad ? bad + ' case(s) failed' : 'ALL DECODER CASES PASSED');
  process.exit(bad ? 1 : 0);
})();
