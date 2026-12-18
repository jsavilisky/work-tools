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
  const js = fixLit(rd(S(cfg.id + '.js')).replace('/*PATTERN*/', () => rd(path.join(__dirname, '..', '..', 'brand', 'js', 'pattern.js'))).replace('/*PICKCOLS*/', () => rd(S('pickcols.js'))));
  /* the "i" texts: the ones every office program shares, then this program's own */
  const info = fixLit(rd(S('common.info.js')) + (fs.existsSync(S(cfg.id + '.info.js')) ? '\n' + rd(S(cfg.id + '.info.js')) : ''));
  const libs = (cfg.libs || []).map(k => '/* ---- library: ' + k + ' ---- */\n' + safeJs(LIBS[k]())).join('\n');
  const html = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${cfg.title} v${cfg.ver}</title>
<!--tt:icon--><link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyMDAgMjAwIiByb2xlPSJpbWciIGFyaWEtbGFiZWw9IlRhYmJ5IFRlY2hub2xvZ2llcyI+PGRlZnM+PGNsaXBQYXRoIGlkPSJodG1vY2hhbCI+PHBhdGggZD0iTTUwLDc1LjMgTDQwLDIyIEw4OCw1MS4yIEE2Miw2MiAwIDAgMSAxMTIsNTEuMiBMMTYwLDIyIEwxNTAsNzUuMyBBNjIsNjIgMCAxIDEgNTAsNzUuMyBaIi8+PC9jbGlwUGF0aD48L2RlZnM+CjxyZWN0IHdpZHRoPSIyMDAiIGhlaWdodD0iMjAwIiByeD0iNDYiIGZpbGw9IiMxRTJCMzMiLz4KPGcgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMjQgMjIpIHNjYWxlKC43NikiPgo8cGF0aCBkPSJNNTAsNzUuMyBMNDAsMjIgTDg4LDUxLjIgQTYyLDYyIDAgMCAxIDExMiw1MS4yIEwxNjAsMjIgTDE1MCw3NS4zIEE2Miw2MiAwIDEgMSA1MCw3NS4zIFoiIGZpbGw9IiM4QzZFNTUiLz4KPHBhdGggZD0iTTU3LDY4IEw0OCwzNyBMNzksNTYgWiBNMTQzLDY4IEwxNTIsMzcgTDEyMSw1NiBaIiBmaWxsPSIjRDhCNEE2Ii8+CjxnIGNsaXAtcGF0aD0idXJsKCNodG1vY2hhbCkiIHN0cm9rZT0iIzJGMjExOCIgc3Ryb2tlLXdpZHRoPSI4IiBzdHJva2UtbGluZWNhcD0icm91bmQiIGZpbGw9Im5vbmUiPjxwYXRoIGQ9Ik0xMDAsNTAgVjc4IE04NCw1MiBMODgsNzggTTExNiw1MiBMMTEyLDc4Ii8+PHBhdGggZD0iTTI4LDExMiBMNTYsMTE2IE0yOCwxMzAgTDU0LDEyOSBNMTcyLDExMiBMMTQ0LDExNiBNMTcyLDEzMCBMMTQ2LDEyOSIvPjwvZz4KPGVsbGlwc2UgY3g9IjEwMCIgY3k9IjEzNyIgcng9IjIzIiByeT0iMTUiIGZpbGw9IiNFOURDQ0IiLz4KPGVsbGlwc2UgY3g9Ijc0IiBjeT0iMTA2IiByeD0iMTEuNSIgcnk9IjEyLjUiIGZpbGw9IiMxN0EyQjgiLz48ZWxsaXBzZSBjeD0iMTI2IiBjeT0iMTA2IiByeD0iMTEuNSIgcnk9IjEyLjUiIGZpbGw9IiMxN0EyQjgiLz4KPGVsbGlwc2UgY3g9Ijc0IiBjeT0iMTA2IiByeD0iMy40IiByeT0iOS41IiBmaWxsPSIjMUUyQjMzIi8+PGVsbGlwc2UgY3g9IjEyNiIgY3k9IjEwNiIgcng9IjMuNCIgcnk9IjkuNSIgZmlsbD0iIzFFMkIzMyIvPgo8Y2lyY2xlIGN4PSI3MSIgY3k9IjEwMSIgcj0iMi42IiBmaWxsPSIjZmZmIi8+PGNpcmNsZSBjeD0iMTIzIiBjeT0iMTAxIiByPSIyLjYiIGZpbGw9IiNmZmYiLz4KPHBhdGggZD0iTTkyLDEyOSBMMTA4LDEyOSBMMTAwLDEzOSBaIiBmaWxsPSIjMkYyMTE4Ii8+CjxwYXRoIGQ9Ik0xMDAsMTM5IFYxNDQgTTEwMCwxNDQgUTk0LDE1MCA4OCwxNDUgTTEwMCwxNDQgUTEwNiwxNTAgMTEyLDE0NSIgc3Ryb2tlPSIjMkYyMTE4IiBzdHJva2Utd2lkdGg9IjIuOCIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBmaWxsPSJub25lIi8+PC9nPjwvc3ZnPg=="><meta name="color-scheme" content="light dark"><script>try{var t=JSON.parse(localStorage.getItem("tt.theme"));if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}catch(e){}</script><!--/tt:icon-->
<style>${css}</style></head>
<body>
<header class="top tt-head"><!--tt:logo--><svg class="tt-logo" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" role="img" aria-label="Tabby Technologies"><defs><clipPath id="httt"><path d="M50,75.3 L40,22 L88,51.2 A62,62 0 0 1 112,51.2 L160,22 L150,75.3 A62,62 0 1 1 50,75.3 Z"/></clipPath></defs>
<rect width="200" height="200" rx="46" fill="#2C3E49"/>
<g transform="translate(24 22) scale(.76)">
<path d="M50,75.3 L40,22 L88,51.2 A62,62 0 0 1 112,51.2 L160,22 L150,75.3 A62,62 0 1 1 50,75.3 Z" fill="#8C6E55"/>
<path d="M57,68 L48,37 L79,56 Z M143,68 L152,37 L121,56 Z" fill="#D8B4A6"/>
<g clip-path="url(#httt)" stroke="#2F2118" stroke-width="8" stroke-linecap="round" fill="none"><path d="M100,50 V78 M84,52 L88,78 M116,52 L112,78"/><path d="M28,112 L56,116 M28,130 L54,129 M172,112 L144,116 M172,130 L146,129"/></g>
<ellipse cx="100" cy="137" rx="23" ry="15" fill="#E9DCCB"/>
<ellipse cx="74" cy="106" rx="11.5" ry="12.5" fill="#17A2B8"/><ellipse cx="126" cy="106" rx="11.5" ry="12.5" fill="#17A2B8"/>
<ellipse cx="74" cy="106" rx="3.4" ry="9.5" fill="#1E2B33"/><ellipse cx="126" cy="106" rx="3.4" ry="9.5" fill="#1E2B33"/>
<circle cx="71" cy="101" r="2.6" fill="#fff"/><circle cx="123" cy="101" r="2.6" fill="#fff"/>
<path d="M92,129 L108,129 L100,139 Z" fill="#2F2118"/>
<path d="M100,139 V144 M100,144 Q94,150 88,145 M100,144 Q106,150 112,145" stroke="#2F2118" stroke-width="2.8" stroke-linecap="round" fill="none"/></g></svg><!--/tt:logo--><h1>${cfg.title}</h1><span class="ver">v${cfg.ver}</span><span class="tt-sub">${cfg.tagline}</span><span class="tt-by">Tabby Technologies</span></header>
<div id="errbar" class="errbar" hidden></div>
<div class="layout"><main id="main">
${cfg.screen ? '<div class="tt-panelhead" id="ttHead"></div>' : ''}
${main}
</main><aside class="howto card"><h2>How to use</h2>
${howto}
</aside></div>
<script>${libs}</script>
<script>${safeJs(common)}</script>
<script>${safeJs(info)}</script>
<script>const APP={name:${JSON.stringify(cfg.title)},ver:${JSON.stringify(cfg.ver)},screen:${JSON.stringify(cfg.screen || '')}};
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
