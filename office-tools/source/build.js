// Assembles each program into one self-contained .html file.
const fs = require('fs'), path = require('path');
const S = p => path.join(__dirname, 'src', p), L = p => path.join(__dirname, 'lib', p);
const OUT = path.join(__dirname, '..', 'programs');
const rd = p => fs.readFileSync(p, 'utf8');
const safeJs = s => s.replace(/<\/script/gi, '<\\/script');
// literal invisible characters in source files are turned back into \uXXXX escapes so regex literals stay valid
const LIT = [0xA0,0x2007,0x202F,0x200B,0x200C,0x200D,0xFEFF,0x2060,0x2028,0x2029,0xFFFE,0xFFFF];
const fixLit = s => Array.from(s).map(ch => LIT.includes(ch.codePointAt(0)) ? '\\u' + ch.codePointAt(0).toString(16).toUpperCase().padStart(4,'0') : ch).join('');

// ---- bundle the QR library (MIT, Kazuhiko Arase) from the CommonJS modules in lib/qrcode ----
function bundleQR() {
  const dir = path.join(__dirname, 'lib', 'qrcode');
  const names = fs.readdirSync(dir).filter(f => f.endsWith('.js')).map(f => f.replace(/\.js$/, ''));
  let out = '/* QRCode for JavaScript - Copyright (c) 2009 Kazuhiko Arase - MIT license (http://www.opensource.org/licenses/mit-license.php). "QR Code" is a registered trademark of DENSO WAVE INCORPORATED. */\n';
  out += 'var QRLib=(function(){var defs={},cache={};function req(n){n=n.replace("./","");if(cache[n])return cache[n].exports;var m={exports:{}};cache[n]=m;defs[n](m,m.exports,req);return m.exports;}\n';
  for (const n of names) out += 'defs[' + JSON.stringify(n) + ']=function(module,exports,require){\n' + rd(path.join(dir, n + '.js')) + '\n};\n';
  out += 'return {QRCode:req("index"),ECL:req("QRErrorCorrectLevel")};})();\n';
  return out;
}

const LIBS = {
  jszip: () => rd(L('jszip.min.js')),
  pdflib: () => rd(L('pdf-lib.min.js')),
  qr: () => bundleQR(),
};

function build(cfg) {
  const css = rd(S('common.css'));
  const common = fixLit(rd(S('common.js')));
  const main = rd(S(cfg.id + '.main.html'));
  const howto = rd(S(cfg.id + '.howto.html'));
  const js = fixLit(rd(S(cfg.id + '.js')));
  const libs = (cfg.libs || []).map(k => '/* ---- library: ' + k + ' ---- */\n' + safeJs(LIBS[k]())).join('\n');
  const html = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${cfg.title} v${cfg.ver}</title>
<style>${css}</style></head>
<body>
<header class="top"><h1>${cfg.title}</h1><span class="ver">v${cfg.ver}</span><span class="sub">${cfg.tagline}</span></header>
<div id="errbar" class="errbar" hidden></div>
<div class="layout"><main id="main">
${main}
</main><aside class="howto card"><h2>How to use</h2>
${howto}
</aside></div>
<script>${libs}</script>
<script>${safeJs(common)}</script>
<script>const APP={name:${JSON.stringify(cfg.title)},ver:${JSON.stringify(cfg.ver)}};
${safeJs(js)}
bootCommon();</script>
</body></html>`;
  const fn = cfg.title.replace(/[^A-Za-z0-9]+/g, '_').replace(/^_|_$/g, '') + '_v' + cfg.ver + '.html';
  fs.mkdirSync(OUT, { recursive: true });
  fs.writeFileSync(path.join(OUT, fn), html);
  console.log('built', fn, (html.length / 1024).toFixed(0) + ' KB');
}

const PROGRAMS = require('./programs.json');
const only = process.argv.slice(2);
for (const p of PROGRAMS) if ((!only.length || only.includes(p.id)) && fs.existsSync(S(p.id + '.js'))) build(p);
