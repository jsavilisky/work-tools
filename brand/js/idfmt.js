/* TTFMT: Cable ID formats. One copy of this file is put into OTDR Trace Tools and Test Times by Fiber Count when they are built (placeholder IDFMT in the source),
   so both read a Cable ID the same way and share one saved setting. Source: brand/js/idfmt.js. Edit here, then rebuild those programs.

   Off (the default): every Cable ID is read the way the program always has.
   On: only a Cable ID that matches a ticked standard format, a ticked shared format or a line you typed is used; every other one is left out and listed.
   A format is a pattern for the WHOLE Cable ID:  # = one digit   @ = one letter   ? = any one character   * = any amount of text
     {serial} = the serial number (9 or more digits)   {digits} = one or more digits   {letters} = one or more letters   \ before a symbol = the symbol itself
     spaces match any run of spaces; capital or small letters do not matter.
   An ID with no {serial} is named by its own text (MSG 2 to MSG 1 is the cable "MSG 2 to MSG 1"). */
const TTFMT = (() => {
  const KEY = 'idfmt';
  const STD = [
    { id: 'rc', name: 'Serial + R###-C####', ex: '39260002224-R133-C0022', kind: 'std' },
    { id: 'serial', name: 'Serial number only', ex: '39260002224', kind: 'std' },
    { id: 'msg', name: 'MSG # to MSG #', ex: 'MSG 2 to MSG 1', pat: 'MSG {digits} to MSG {digits}', kind: 'pat' }
  ];
  const RC = /R\d+-?C\d+/i;
  const S = (typeof TT !== 'undefined' && TT.store) || { get: (k, d) => d, set() {} };
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const reEsc = c => c.replace(/[.*+?^${}()|[\]\\\/]/g, '\\$&');
  const clean = s => String(s == null ? '' : s).replace(/\s+/g, ' ').trim().replace(/[-_ .]+$/, '');
  const safe = s => s.replace(/[\\\/:*?"<>|]/g, '_').replace(/[. ]+$/, '');
  const shape = s => s.replace(/\d+/g, m => '9'.repeat(Math.min(m.length, 4))).replace(/[A-Za-z]+/g, m => 'A'.repeat(Math.min(m.length, 2)));
  let cfg = null, shared = [], sharedMsg = '', base = null, shapeFn = null, subs = [];
  const fresh = () => ({ on: false, std: { rc: true, serial: true, msg: true }, shared: {}, custom: '' });
  const load = () => {
    const c = S.get(KEY, null), d = fresh();
    if (c && typeof c === 'object') { d.on = !!c.on; if (c.std) for (const k of Object.keys(d.std)) if (k in c.std) d.std[k] = !!c.std[k]; if (c.shared && typeof c.shared === 'object') for (const k of Object.keys(c.shared)) if (typeof c.shared[k] === 'string') d.shared[k] = c.shared[k]; if (typeof c.custom === 'string') d.custom = c.custom }
    return d
  };
  const get = () => cfg || (cfg = load());
  const save = () => { S.set(KEY, cfg); build(); subs.forEach(f => { try { f() } catch (e) {} }) };
  window.addEventListener('storage', e => { if (e.key === 'tt.' + KEY) { cfg = null; build(); subs.forEach(f => { try { f() } catch (x) {} }) } });

  /* a pattern -> a regular expression for the whole ID */
  function compile(line) {
    const L = String(line).trim(); if (!L) return null;
    let src = '^', i = 0, hasSerial = false;
    while (i < L.length) {
      const c = L[i];
      if (c === '\\' && i + 1 < L.length) { src += reEsc(L[i + 1]); i += 2; continue }
      if (L.startsWith('{serial}', i)) { if (hasSerial) return { err: 'only one {serial} is allowed' }; src += '(\\d{9,})'; hasSerial = true; i += 8; continue }
      if (L.startsWith('{digits}', i)) { src += '\\d+'; i += 8; continue }
      if (L.startsWith('{letters}', i)) { src += '[A-Za-z]+'; i += 9; continue }
      if (c === '#') { src += '\\d'; i++; continue }
      if (c === '@') { src += '[A-Za-z]'; i++; continue }
      if (c === '?') { src += '[^]'; i++; continue }
      if (c === '*') { src += '[^]*?'; i++; continue }
      if (/\s/.test(c)) { while (i < L.length && /\s/.test(L[i])) i++; src += '\\s+'; continue }
      src += reEsc(c); i++
    }
    try { return { re: new RegExp(src + '$', 'i'), hasSerial } } catch (e) { return { err: 'not a valid pattern' } }
  }
  const lines = () => get().custom.split(/\r?\n/).map(s => s.trim()).filter(Boolean);

  /* the formats in use: whole-ID patterns (typed, shared, MSG) and the two serial-based standard ones */
  let act = null;
  function build() {
    const c = get(), pats = [];
    for (const s of STD) if (s.kind === 'pat' && c.std[s.id]) { const k = compile(s.pat); if (k && k.re) pats.push({ name: s.name, ...k }) }
    for (const n of Object.keys(c.shared)) { const k = compile(c.shared[n]); if (k && k.re) pats.push({ name: n, ...k }) }      /* a ticked shared format keeps its pattern here, so it works without the web address */
    for (const l of lines()) { const k = compile(l); if (k && k.re) pats.push({ name: l, ...k }) }
    act = { pats, rc: !!c.std.rc, serial: !!c.std.serial };
    act.any = pats.length > 0 || act.rc || act.serial
  }
  const on = () => { const c = get(); if (!act) build(); return c.on && act.any };
  /* the main entry: used by the program's ID reader in place of its own parse. `strict` is true for IDs cut out of a file name. */
  function read(raw, strict, own) {
    if (!on()) return own(raw, strict);
    const s = clean(raw);
    if (!s) return own(raw, strict);
    if (!strict) for (const f of act.pats) {
      const m = f.re.exec(s); if (!m) continue;
      if (f.hasSerial) {
        const serial = m[1], rest = s.slice(s.indexOf(serial) + serial.length).replace(/^[-_ /\\.,:;]+/, '').trim();
        return { ok: true, raw: s, serial, cable: rest, conn: '', bundle: '', nf: '', nm: '', codes: [], extra: [], shape: (shapeFn || shape)(s), key: serial + (rest ? '-' + rest : ''), kind: 'format: ' + f.name, fmt: f.name }
      }
      const t = safe(s);
      return { ok: true, raw: s, serial: t, cable: '', conn: '', bundle: '', nf: '', nm: '', codes: [], extra: [], shape: (shapeFn || shape)(s), key: t, kind: 'format: ' + f.name, fmt: f.name, noSerial: true }
    }
    const b = own(raw, strict);
    if (b.ok) {
      if (act.rc && RC.test(b.cable || '')) { b.fmt = STD[0].name; return b }
      if (act.serial && !b.cable) { b.fmt = STD[1].name; return b }
    }
    return { ok: false, raw: s, why: 'format' }
  }
  /* which format an ID matches, for the "Try an ID" box (as if the formats were on) */
  function which(text) {
    if (!act) build();
    const s = clean(text); if (!s) return null;
    for (const f of act.pats) if (f.re.exec(s)) return f.name;
    if (base) { const b = base(text, false); if (b && b.ok) { if (act.rc && RC.test(b.cable || '')) return STD[0].name; if (act.serial && !b.cable) return STD[1].name } }
    return null
  }
  const describe = () => {
    const c = get(); if (!on()) return 'off';
    const names = [...STD.filter(s => c.std[s.id]).map(s => s.name), ...Object.keys(c.shared), ...lines().map(l => 'your own: ' + l)];
    return 'on (' + names.join('; ') + ')'
  };
  const label = () => { const c = get(); if (!on()) return 'Cable ID formats: off'; const n = STD.filter(s => c.std[s.id]).length + Object.keys(c.shared).length + lines().length; return 'Cable ID formats: on (' + n + ')' };

  /* ---- the shared list on the web address (like the Cable Scan Log templates): formats/index.json next to the program ---- */
  async function loadShared() {
    const base0 = document.baseURI, m = /^(https?:\/\/[^?#]*?\/work-tools\/)/i.exec(base0), cand = [];
    if (m) cand.push(m[1] + 'formats/');
    for (const t of ['../formats/', '../../formats/', 'formats/']) try { const u = new URL(t, base0).href; if (!cand.includes(u)) cand.push(u) } catch (e) {}
    const tries = cand;
    sharedMsg = 'Loading the shared list…'; paintShared();
    for (const t of tries) {
      let url; try { url = new URL('index.json', t).href } catch (e) { continue }
      if (!/^https?:/.test(url)) { sharedMsg = 'The shared list loads only when the program is opened from its web address. From a saved file, use Import formats file.'; shared = []; paintShared(); return }
      try {
        const r = await fetch(url, { cache: 'no-cache' }); if (!r.ok) continue;
        const idx = await r.json(), names = Array.isArray(idx.formats) ? idx.formats : [], out = [], bad = [];
        for (const n of names) {
          if (typeof n !== 'string' || /[\\\/]|^\./.test(n)) { bad.push(String(n)); continue }
          try { const j = await (await fetch(new URL(n, t).href, { cache: 'no-cache' })).json();
            if (!j || typeof j.pattern !== 'string' || !j.pattern.trim()) throw 0;
            const k = compile(j.pattern); if (!k || k.err) throw 0;
            out.push({ name: String(j.name || j.pattern), ex: String(j.example || ''), pattern: j.pattern, note: String(j.note || '') })
          } catch (e) { bad.push(n) }
        }
        shared = out; { const c = get(); let ch = false; for (const f of out) if (c.shared[f.name] != null && c.shared[f.name] !== f.pattern) { c.shared[f.name] = f.pattern; ch = true } if (ch) { S.set(KEY, c) } } sharedMsg = out.length ? out.length + ' shared format' + (out.length === 1 ? '' : 's') + ' loaded.' : 'The shared list is empty.';
        if (bad.length) sharedMsg += ' Could not read: ' + bad.join(', ') + '.';
        build(); paintShared(); subs.forEach(f => { try { f() } catch (e) {} }); return
      } catch (e) { continue }
    }
    shared = []; sharedMsg = 'Could not load the shared list (no connection, or none has been published yet). The standard formats still work, and Import formats file loads a file.'; build(); paintShared()
  }

  /* ---- the dialog ---- */
  let dlg = null;
  const css = '.tt-fmback{position:fixed;inset:0;z-index:9000;background:rgba(15,25,32,.55);display:flex;align-items:flex-start;justify-content:center;overflow:auto;padding:4vh 10px}' +
    '.tt-fm{box-sizing:border-box;width:min(640px,100%);background:var(--t-card,#fff);color:var(--t-ink,#222);border:1.5px solid var(--t-mocha,#8A6A4F);border-top-width:6px;border-radius:12px;padding:16px 18px 14px;box-shadow:0 16px 48px rgba(0,0,0,.35);font:400 14px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}' +
    '.tt-fm h3{margin:0 0 6px;font-size:18px}.tt-fm h4{margin:16px 0 6px;font-size:14.5px}.tt-fm p{margin:4px 0}' +
    '.tt-fm .fmck{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:4px 0;font-weight:600}.tt-fm .fmck input{width:18px;height:18px;margin:0}.tt-fm small{font-weight:400;color:var(--t-mut,#666);font-size:12.5px}' +
    '.tt-fm .fmhelp{color:var(--t-mut,#666);font-size:13px}.tt-fm textarea,.tt-fm input[type=text]{box-sizing:border-box;width:100%;padding:7px 9px;font:13.5px/1.4 ui-monospace,Consolas,monospace;border:1.5px solid var(--t-line,#ccc);border-radius:8px;background:var(--t-field,#fff);color:inherit}' +
    '.tt-fm .fmrow{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0}.tt-fm button.fmb{min-height:34px;padding:0 12px;border-radius:8px;border:1.5px solid var(--t-line,#bbb);background:var(--t-btn,#f3f3f3);color:inherit;font:600 13.5px system-ui,sans-serif;cursor:pointer}' +
    '.tt-fm button.fmdone{background:var(--t-teal,#0E7C8C);color:#fff;border-color:var(--t-teal,#0E7C8C)}.tt-fm .fmres{margin:6px 0 0;font-weight:600}.tt-fm .fmok{color:var(--t-ok,#1c7c3a)}.tt-fm .fmno{color:var(--t-bad,#b3261e)}.tt-fm code{font-size:12.5px;background:var(--t-code,#EEE8DA);padding:0 3px;border-radius:3px}' +
    '.tt-fmbtn{display:inline-flex;align-items:center;gap:6px;min-height:32px;padding:0 12px;border-radius:8px;border:1.5px solid var(--t-mocha,#8A6A4F);background:var(--t-cream-l,#FBF6EE);color:var(--t-mocha-d,#5A432F);font:600 13px system-ui,sans-serif;cursor:pointer}.tt-fmbtn:hover{background:var(--t-mocha,#8A6A4F);color:#fff}' +
    'header.tt-head .tt-fmbtn{margin-left:auto;border-color:#4A5E69;background:transparent;color:#fff}header.tt-head .tt-fmbtn:hover{border-color:var(--t-aqua,#6CE0E8);background:rgba(255,255,255,.08)}label>.fmhost{display:block;margin-top:4px}header.tt-head .tt-fmbtn~.tt-theme{margin-left:0}@media print{.tt-fmback{display:none}}';
  function ensureCss() { if (!document.getElementById('tt-fmcss')) { const s = document.createElement('style'); s.id = 'tt-fmcss'; s.textContent = css; document.head.appendChild(s) } }
  const q = (s) => dlg && dlg.querySelector(s);
  let shownShared = [];
  function sharedAll() {
    const c = get(), out = shared.map(f => ({ name: f.name, ex: f.ex, pattern: f.pattern, note: f.note }));
    for (const n of Object.keys(c.shared)) if (!out.some(f => f.name === n)) out.push({ name: n, ex: '', pattern: c.shared[n], note: 'Saved on this computer (not in the shared list now).' });
    return out
  }
  function paintShared() {
    if (!dlg) return; const c = get(), box = q('.fmshared'); if (!box) return;
    shownShared = sharedAll();
    box.innerHTML = shownShared.map((f, i) => `<label class="fmck"><input type="checkbox" data-sh="${i}"${c.shared[f.name] != null ? ' checked' : ''}> ${esc(f.name)} <small>${esc(f.ex)}</small></label>${f.note ? `<p class="fmhelp">${esc(f.note)}</p>` : ''}`).join('') || '<p class="fmhelp">No shared formats yet.</p>';
    q('.fmsmsg').textContent = sharedMsg
  }
  function paintTry() {
    if (!dlg) return; const t = q('.fmtry').value, r = q('.fmres'); if (!t.trim()) { r.textContent = ''; r.className = 'fmres'; return }
    const w = which(t);
    if (w) { r.className = 'fmres fmok'; r.textContent = 'Matches: ' + w } else { r.className = 'fmres fmno'; r.textContent = 'Matches none of the ticked or typed formats.' }
  }
  function paintCustom() {
    if (!dlg) return; const bad = []; for (const l of lines()) { const k = compile(l); if (!k || k.err) bad.push(l + ' (' + ((k && k.err) || 'empty') + ')') }
    q('.fmcerr').textContent = bad.length ? 'Not a usable format: ' + bad.join('; ') : ''
  }
  function open(onChange) {
    ensureCss(); get(); if (!act) build(); if (onChange && !subs.includes(onChange)) subs.push(onChange);
    const wrap = document.createElement('div'); wrap.className = 'tt-fmback';
    const c = get();
    wrap.innerHTML = `<div class="tt-fm" role="dialog" aria-modal="true" aria-label="Cable ID formats"><h3>Cable ID formats</h3>
<label class="fmck"><input type="checkbox" class="fmon"${c.on ? ' checked' : ''}> Only use Cable IDs that match these formats</label>
<p class="fmhelp">Off: every Cable ID is read the way the program always has. On: a Cable ID that matches none of the formats below is left out and listed with the reason.</p>
<h4>Standard formats</h4>${STD.map(s => `<label class="fmck"><input type="checkbox" data-std="${s.id}"${c.std[s.id] ? ' checked' : ''}> ${esc(s.name)} <small>${esc(s.ex)}</small></label>`).join('')}
<h4>Shared formats</h4><div class="fmshared"></div><p class="fmhelp fmsmsg"></p><div class="fmrow"><button type="button" class="fmb fmreload">Reload the shared list</button></div>
<h4>Your own formats</h4>
<label class="fmck" style="display:block">One format per line<textarea class="fmcustom" rows="4" spellcheck="false" placeholder="MSG # to MSG #">${esc(c.custom)}</textarea></label>
<p class="fmhelp fmcerr fmno"></p>
<p class="fmhelp"><code>#</code> one digit · <code>@</code> one letter · <code>?</code> any one character · <code>*</code> any amount of text · <code>{serial}</code> the serial number (9 or more digits) · <code>{digits}</code> one or more digits · <code>{letters}</code> one or more letters · a space matches any spaces · capital or small letters do not matter. The format describes the whole Cable ID. An ID with no <code>{serial}</code> is named by its own text.</p>
<div class="fmrow"><button type="button" class="fmb fmimp">Import formats file…</button><button type="button" class="fmb fmexp">Export my formats</button><input type="file" accept=".json,application/json" class="fmfile" hidden></div>
<h4>Try an ID</h4><label class="fmck" style="display:block">Type an ID<input type="text" class="fmtry" placeholder="39260002224-R133-C0022" spellcheck="false"></label><p class="fmres"></p>
<div class="fmrow"><button type="button" class="fmb fmdone">Done</button></div></div>`;
    document.body.appendChild(wrap); dlg = wrap;
    const done = () => { wrap.remove(); dlg = null; document.removeEventListener('keydown', esc2, true) };
    const esc2 = e => { if (e.key === 'Escape' && !document.querySelector('.tt-pop')) { e.stopPropagation(); done() } };
    document.addEventListener('keydown', esc2, true);
    wrap.addEventListener('mousedown', e => { if (e.target === wrap) done() });
    q('.fmdone').onclick = done;
    q('.fmon').onchange = e => { get().on = e.target.checked; save() };
    wrap.querySelectorAll('[data-std]').forEach(b => b.onchange = () => { get().std[b.dataset.std] = b.checked; save(); paintTry() });
    wrap.addEventListener('change', e => { const b = e.target; if (b.dataset && b.dataset.sh != null) { const f = shownShared[+b.dataset.sh], c = get(); if (b.checked) c.shared[f.name] = f.pattern; else delete c.shared[f.name]; save(); paintTry() } });
    let tm = null; q('.fmcustom').oninput = e => { get().custom = e.target.value; clearTimeout(tm); tm = setTimeout(() => { save(); paintCustom(); paintTry() }, 250) };
    q('.fmtry').oninput = paintTry; q('.fmreload').onclick = loadShared;
    q('.fmexp').onclick = () => {
      const ls = lines(); if (!ls.length) { q('.fmcerr').textContent = 'Type a format first, then export.'; return }
      const blob = new Blob([JSON.stringify({ format: 'cable-id-formats', version: 1, formats: ls.map(p => ({ name: p, pattern: p, example: '' })) }, null, 2)], { type: 'application/json' });
      const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'Cable_ID_formats.json'; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove() }, 500)
    };
    q('.fmimp').onclick = () => q('.fmfile').click();
    q('.fmfile').onchange = async e => {
      const f = e.target.files[0]; e.target.value = ''; if (!f) return;
      try {
        const j = JSON.parse(await f.text()), arr = Array.isArray(j.formats) ? j.formats : (j && typeof j.pattern === 'string' ? [j] : null);
        if (!arr) throw 0; const add = [];
        for (const x of arr) { if (!x || typeof x.pattern !== 'string') continue; const k = compile(x.pattern); if (k && !k.err) add.push(x.pattern.trim()) }
        if (!add.length) throw 0;
        const have = new Set(lines()); const fresh2 = add.filter(a => !have.has(a)); const c2 = get();
        if (fresh2.length) { c2.custom = (c2.custom.trim() ? c2.custom.trim() + '\n' : '') + fresh2.join('\n'); q('.fmcustom').value = c2.custom; save(); paintCustom(); paintTry() }
        q('.fmcerr').className = 'fmhelp fmcerr fmok'; q('.fmcerr').textContent = 'Added ' + fresh2.length + ' format' + (fresh2.length === 1 ? '' : 's') + ' from the file' + (add.length > fresh2.length ? ' (' + (add.length - fresh2.length) + ' already there)' : '') + '.'
      } catch (err) { q('.fmcerr').className = 'fmhelp fmcerr fmno'; q('.fmcerr').textContent = 'That file is not a Cable ID formats file.' }
    };
    paintShared(); paintCustom(); paintTry(); loadShared();
    q('.fmon').focus();
    return wrap
  }
  /* a button that opens the dialog; its text says whether the formats are on */
  function button(onChange, cls) {
    ensureCss(); const b = document.createElement('button'); b.type = 'button'; b.className = 'tt-fmbtn' + (cls ? ' ' + cls : ''); b.textContent = label();
    b.onclick = () => open(onChange); subs.push(() => { b.textContent = label() }); return b
  }
  if (typeof TT !== 'undefined' && TT.info) TT.info.rules({
    'Which Cable IDs to use': ['Which Cable IDs to use', 'Choose which Cable IDs the program may use. <b>Off</b> (the default): every Cable ID is read the way the program always has. <b>On</b>: only a Cable ID that matches a format you ticked or typed is used; every other one is left out and listed with the reason.', 'A file whose Cable ID is there but matches no format is <b>not</b> rescued from its file name. The file-name setting beside this one only helps files that have <i>no</i> Cable ID inside.', 'Press the button to choose. The setting is shared by every tab and remembered on this computer. In <b>Read fields</b> it only changes the columns worked out from the Cable ID (serial number, cable ID part, bundle, connector); no row is left out there.'],
    'Only use Cable IDs that match these formats': ['Only use the Cable IDs you list', 'Off (the default): every Cable ID is read the way the program always has. On: only a Cable ID that matches a ticked or typed format below is used. Every other one is <b>left out</b> and listed with the reason.', 'If you turn it on but tick and type nothing, the program reads IDs the usual way, so an empty list never throws everything out.'],
    'Serial + R###-C####': 'A serial number, then R, digits, an optional dash, C and digits. For example <code>39260002224-R133-C0022</code> or <code>39260002224-R133C0022</code>. Capital or small letters do not matter.',
    'Serial number only': 'A Cable ID that is only a serial number, like <code>39260002224</code>: an old report with no cable ID.',
    'MSG # to MSG #': 'A Cable ID with no serial number, like <code>MSG 2 to MSG 1</code>. The ID text names the cable, so <code>MSG 2 to MSG 1</code> and <code>MSG 3 to MSG 4</code> are two cables.',
    'One format per line': 'Type what a Cable ID looks like, one format per line. <code>#</code> is one digit, <code>@</code> one letter, <code>?</code> any one character, <code>*</code> any amount of text. Write <code>{serial}</code> for the serial number (9 or more digits), <code>{digits}</code> for one or more digits. The format describes the <b>whole</b> Cable ID. Example: <code>MSG # to MSG #</code>.',
    'Type an ID': 'Type or paste a Cable ID to see which ticked or typed format matches it, and which does not. This only tests; nothing is read or changed.'
  });
  cfg = load(); build();
  return { read, which, on, describe, label, open, button, loadShared, compile, get, STD, subscribe: f => subs.push(f), setBase: (f, sh) => { base = f; shapeFn = sh || null } }
})();
