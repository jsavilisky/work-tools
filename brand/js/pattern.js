/* TTPAT: find and replace by pattern. One copy of this file is put into Excel Cleanup and into File Toolkit (Bulk Renamer) when they are built,
   so both behave the same. Source: brand/js/pattern.js. Nothing here touches the page; it only turns a Find and a Replace into a function.

   Simple patterns (the default):   # = any one digit   @ = any one letter   ? = any one character   * = any amount of text (even none)
     \ before a symbol means the symbol itself (\# is a real #). Everything else is matched exactly as typed.
     In the Replace, each # @ ? * takes the next thing the same symbol found in the Find, in order.
       R###C####  =>  R###-C####      turns R131C0026 into R131-C0026
   Advanced (regular expressions): the Find is a regular expression, the Replace may use $1 $2 (groups), $& (the whole match) and $$ (a real $).
   Options: cs (match upper/lower case exactly), whole (only a complete ID: not stuck to more letters or digits), rx (regular expressions). */
const TTPAT = (() => {
  const KIND = { '#': ['[0-9]', 'digit', 'digits'], '@': ['[A-Za-z]', 'letter', 'letters'], '?': ['[\\s\\S]', 'character', 'characters'], '*': ['[\\s\\S]*?', 'piece of text', 'pieces of text'] };
  const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const edge = (src) => '(?<![A-Za-z0-9])(?:' + src + ')(?![A-Za-z0-9])';
  function readFind(f) {            // the Find in simple mode -> regular expression text plus the order of the symbols
    let src = '', kinds = [];
    for (let i = 0; i < f.length; i++) {
      const c = f[i];
      if (c === '\\' && i + 1 < f.length) src += esc(f[++i]);
      else if (KIND[c]) { src += '(' + KIND[c][0] + ')'; kinds.push(c); }
      else src += esc(c);
    }
    return { src, kinds };
  }
  function readRepl(r) {            // the Replace in simple mode -> a list of pieces: {t:'text'} or {k:'#'}
    const out = []; let buf = '';
    for (let i = 0; i < r.length; i++) {
      const c = r[i];
      if (c === '\\' && i + 1 < r.length) buf += r[++i];
      else if (KIND[c]) { if (buf) { out.push({ t: buf }); buf = ''; } out.push({ k: c }); }
      else buf += c;
    }
    if (buf) out.push({ t: buf });
    return out;
  }
  const count = (arr, k) => arr.filter(x => x === k).length;
  /* compile(find, repl, {rx, cs, whole}) -> { apply(text) -> new text, hit(text) -> true if the pattern is in the text }.  Throws Error with a plain-English message. */
  function compile(find, repl, o) {
    o = o || {};
    if (!find) throw new Error('Type the pattern to find.');
    const flags = 'g' + (o.cs ? '' : 'i');
    let re, fn;
    if (o.rx) {
      try { re = new RegExp(o.whole ? edge(find) : find, flags); }
      catch (e) { throw new Error('The Find is not a valid regular expression (' + e.message.replace(/^Invalid regular expression: .*?: /, '') + ').'); }
      fn = repl;            // $1 $2 $& $$ work as in the legend
    } else {
      const F = readFind(find), R = readRepl(repl || '');
      const used = R.filter(x => x.k).map(x => x.k);
      for (const k of Object.keys(KIND)) {
        const nf = count(F.kinds, k), nr = count(used, k);
        if (nr && nr !== nf) {
          const u = KIND[k];
          throw new Error(nr > nf
            ? 'The Replace has ' + nr + ' ' + k + ' but the Find has only ' + nf + ', so there are not enough ' + u[2] + ' to fill in. Use the same number of ' + k + ' in both. (If you meant a real ' + k + ' and not a ' + u[1] + ', type \\' + k + ' instead.)'
            : 'The Find has ' + nf + ' ' + k + ' but the Replace has only ' + nr + ', so a ' + u[1] + ' would be lost. Use the same number of ' + k + ' in both. (To drop some on purpose, tick Advanced options and use regular expressions.)');
        }
      }
      try { re = new RegExp(o.whole ? edge(F.src) : F.src, flags); }
      catch (e) { throw new Error('That pattern could not be read (' + e.message.replace(/^Invalid regular expression: .*?: /, '') + ').'); }
      fn = (...a) => {
        const got = {}; F.kinds.forEach((k, i) => (got[k] = got[k] || []).push(a[1 + i]));
        const seen = {};
        return R.map(x => { if (x.t != null) return x.t; const i = seen[x.k] = (seen[x.k] || 0); seen[x.k]++; return got[x.k][i]; }).join('');
      };
    }
    return {
      apply: s => s.replace(re, fn),
      hit: s => { re.lastIndex = 0; const r = s.search(re) >= 0; re.lastIndex = 0; return r; },
    };
  }
  return { compile };
})();
