/* ===== Duplicate Finder: the screen, the search, the report and the move ===== */
/*tt:js*/
const TT={
rf:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12a8 8 0 1 1-2.7-6"/><path d="M20 4v5h-5"/></svg>',
/* a Refresh button; onclick is what it does */
btn(onclick,label,title){const b=document.createElement('button');b.type='button';b.className='tt-refresh';b.innerHTML=TT.rf+'<span>'+(label||'Refresh')+'</span>';if(title)b.title=title;b.onclick=onclick;return b},
/* asks a question in a box on top of the page; resolves true for the OK button, false for Cancel, Esc or a click outside */
ask(title,msg,ok){return new Promise(res=>{const d=document.createElement('div');d.className='tt-ask';d.innerHTML='<div class="box" role="alertdialog" aria-modal="true"><h3></h3><p></p><div class="row"><button type="button" class="c">Cancel</button><button type="button" class="pri o"></button></div></div>';
d.querySelector('h3').textContent=title;d.querySelector('p').textContent=msg;const o=d.querySelector('.o');o.textContent=ok||'OK';
const kd=e=>{if(e.key==='Escape'){e.preventDefault();e.stopPropagation();done(false)}},done=v=>{document.removeEventListener('keydown',kd,true);d.remove();res(v)};
d.querySelector('.c').onclick=()=>done(false);o.onclick=()=>done(true);d.onclick=e=>{if(e.target===d)done(false)};
document.addEventListener('keydown',kd,true);document.body.append(d);d.querySelector('.c').focus()})},
/* waits (up to ms) until isBusy() says the job has really stopped */
async stopped(isBusy,ms){for(let t=0;t<(ms||15000)/50&&isBusy();t++)await new Promise(r=>setTimeout(r,50))}
};
/*/tt:js*/
const S={dir:null,files:[],sets:[],near:[],lost:[],stats:null,opts:null,cache:new Map(),shown:100};
const root=$('#main');
root.innerHTML=`<div class="card"><b>1. Choose the folder to check</b><span class="mut small">Everything inside it, including all sub-folders, is looked at.</span>
<div class="row"><button class="pick">Choose folder…</button><span class="dirName path">nothing chosen yet</span></div>
<div class="grid">
<label>Which copy stays where it is<select class="kp"><option value="clean">Cleanest name (no “(2)” or “Copy”), then shortest</option><option value="path">First by folder and name (A to Z)</option><option value="old">The oldest</option><option value="new">The newest</option></select></label>
<label>Move the extra copies into this folder (made inside the one you chose)<input class="tf" value="Duplicates"></label>
<label>Only look at these file types (leave empty to look at every file)<input class="ex" placeholder="for example: trc, sor, pdf"></label>
<label class="ck" style="align-self:end"><input type="checkbox" class="ne" checked> Ignore empty (0 byte) files</label></div></div>
<div class="card"><b>2. Find the duplicates</b><span class="mut small">This only reads. Nothing is changed, moved or deleted.</span>
<div class="row"><button class="pri go" data-act>Find duplicates</button><button class="mv" data-act>Move the extra copies</button><label class="sv">Save the list as <select class="sf"><option value="x">Excel (.xlsx)</option><option value="c">CSV (.csv)</option><option value="t">Text (.txt)</option></select></label><button class="dx">Download list</button></div></div>
<div class="card"><div class="row"><progress value="0" max="1"></progress><button class="stop">Stop</button><span class="stat mut"></span></div><div class="log" role="log"></div></div>
<div class="res"></div>`;
const P={rec:[],stop:0,busy:0,t0:0,pt:0};
P.log=(m,c='')=>{const d=q(root,'.log'),p=document.createElement('div');p.className=c;p.textContent=m;d.append(p);while(d.childElementCount>600)d.firstChild.remove();d.scrollTop=d.scrollHeight};
P.phase=()=>{P.t0=performance.now();P.pt=0};
P.prog=(v,max,t)=>{const now=performance.now();if(v>0&&v<(max||1)&&now-P.pt<120)return;P.pt=now;v=Math.min(v,max||1);const p=q(root,'progress');p.max=max||1;p.value=v;
  let e='';if(max>1&&v>0&&v<max){e=' · '+Math.floor(v/max*100)+'%';if(P.t0&&max>300&&v>=40)e+=' · '+left((now-P.t0)/v*(max-v)/1000)}q(root,'.stat').textContent=(t||'')+e};
q(root,'.stop').onclick=()=>P.stop=1;
/* Refresh: the whole program starts over, the way it was when it opened (your saved settings come back) */
{const h=document.createElement('div'),t=document.createElement('h2');h.className='tt-panelhead';t.textContent='Find duplicates';
h.append(t,TT.btn(async()=>{if(P.busy){if(!await TT.ask('Stop and start over?','The search is still working. Refresh stops it. Nothing is changed by a search, and files already moved stay moved.','Stop and refresh'))return;P.stop=1;await TT.stopped(()=>P.busy)}location.reload()},'Refresh','Start this program over, the way it was when you opened it.'));root.prepend(h)}
P.act=(sel,fn)=>q(root,sel).onclick=async()=>{if(P.busy)return;P.busy=1;P.stop=0;P.rec=[];P.phase();let wl=null;qa(root,'button[data-act]').forEach(b=>b.disabled=true);
  try{try{wl=await navigator.wakeLock.request('screen')}catch{}await fn()}catch(e){P.log(e.message||String(e),'bad')}finally{try{wl&&await wl.release()}catch{}P.busy=0;P.t0=0;P.prog(0,1,'');qa(root,'button[data-act]').forEach(b=>b.disabled=false)}};

if(!window.showDirectoryPicker){const w=$('#warn');w.hidden=false;w.textContent='This program needs Chrome or Edge on a computer. This browser cannot open folders.'}
/* the fingerprint code checks itself against the browser's own on every start */
(async()=>{let ok=false;try{const buf=new Uint8Array(200003).map((_,i)=>(i*7+(i*i>>3))&255),a=new Sha256().update(buf.subarray(0,777)).update(buf.subarray(777)).hex();
  ok=new Sha256().update(new TextEncoder().encode('abc')).hex()==='ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'&&a===hex(await crypto.subtle.digest('SHA-256',buf))}catch{}
  if(!ok){const w=$('#warn');w.hidden=false;w.textContent='The self-check of the fingerprint code failed in this browser, so files over '+fmt(CFG.BIG)+' cannot be trusted. Do not use this program here.'}})();

/* ---- settings ---- */
const saved=lsGet('dupfinder.settings',{});
if(saved.kp)q(root,'.kp').value=saved.kp;if(saved.tf)q(root,'.tf').value=saved.tf;if(saved.ex!=null)q(root,'.ex').value=saved.ex;if(saved.ne!=null)q(root,'.ne').checked=saved.ne;
const opts=()=>{const ex=q(root,'.ex').value.split(/[\s,;]+/).map(s=>s.replace(/^[.*]+/,'').toLowerCase()).filter(Boolean);
  return{kp:q(root,'.kp').value,tf:clean(q(root,'.tf').value.trim())||'Duplicates',ex:ex.length?new Set(ex):null,exText:ex.join(', '),ne:q(root,'.ne').checked}};
qa(root,'.kp,.tf,.ex,.ne').forEach(c=>c.onchange=()=>{const o=opts();lsSet('dupfinder.settings',{kp:o.kp,tf:q(root,'.tf').value,ex:q(root,'.ex').value,ne:o.ne});if(S.sets.length||S.near.length){S.sets=[];S.near=[];S.stats=null;q(root,'.res').innerHTML='';P.log('A setting changed, so the list was cleared. Click “Find duplicates” again.')}});
q(root,'.pick').onclick=async()=>{try{const d=await showDirectoryPicker({mode:'readwrite'});S.dir=d;S.sets=[];S.near=[];S.stats=null;S.cache.clear();q(root,'.res').innerHTML='';q(root,'.dirName').textContent=d.name;P.log('Folder: '+d.name)}catch(e){if(e.name!=='AbortError')P.log(e.message,'bad')}};

/* ---- finding ---- */
async function walk(skipTop,exts){const out=[];let n=0;
  const w=async(d,p)=>{for await(const[name,h]of d.entries()){if(P.stop)return;
    if(h.kind==='directory'){if(!p&&name.toLowerCase()===skipTop.toLowerCase())continue;await w(h,p+name+'/')}
    else{if(exts&&!exts.has(extOf(name).slice(1).toLowerCase()))continue;out.push({d,n:name,h,p});if(++n%200===0){P.prog(0,1,'Step 1 of 4: listing the files… '+n.toLocaleString('en-US'));await yld()}}}};
  await w(S.dir,'');return out}
const stopped=()=>P.log('Stopped. Nothing was changed. Click “Find duplicates” to start again: files that were already read are remembered and are not read a second time.','bad');
async function find(){
  if(!S.dir)return P.log('Choose the folder first.','bad');
  const o=opts();S.opts=o;S.sets=[];S.near=[];S.lost=[];S.stats=null;S.shown=100;q(root,'.res').innerHTML='';q(root,'.log').textContent='';
  P.log(`Duplicate Finder v${VER}: looking in “${S.dir.name}”.`);
  P.log('Step 1 of 4: listing the files…');const files=await walk(o.tf,o.ex);if(P.stop)return stopped();
  P.log(`${pl(files.length,'file')} found${o.ex?` (only ${o.exText})`:''}.`);
  /* sizes */
  P.log('Step 2 of 4: reading the file sizes…');P.phase();let k=0;const bad=[];
  await pool(files,6,async x=>{try{const f=await x.h.getFile();x.size=f.size;x.t=f.lastModified}catch(e){x.err=e.message||String(e);bad.push(x)}if(++k%100===0||k===files.length){P.prog(k,files.length,`Step 2 of 4: ${k.toLocaleString('en-US')} of ${files.length.toLocaleString('en-US')} files`);await yld()}},P);
  if(P.stop)return stopped();
  const bySize=new Map();let empty=0;for(const x of files){if(x.err)continue;if(x.size===0&&o.ne){empty++;continue}(bySize.get(x.size)||bySize.set(x.size,[]).get(x.size)).push(x)}
  const cand=[...bySize.values()].filter(g=>g.length>1),fp=cand.flat(),totBytes=fp.reduce((a,x)=>a+x.size,0);
  P.log(`${pl(fp.length,'file')} share a size with at least one other file (${fmt(totBytes)} to read). The rest cannot have a twin and are not read at all.`);
  /* fingerprints */
  P.log('Step 3 of 4: fingerprinting (SHA-256 of the whole file, however big)…');P.phase();let nb=0,nf=0,fresh=0;
  await pool(fp,6,async x=>{try{const key=x.p+x.n,c=S.cache.get(key);
      if(c&&c.size===x.size&&c.t===x.t){x.hash=c.hash;nb+=x.size}
      else{const f=await x.h.getFile();if(f.size!==x.size||f.lastModified!==x.t)throw Error('the file changed while the program was working');
        x.hash=await sha256File(f,n=>{nb+=n;P.prog(nb,totBytes,`Step 3 of 4: ${nf.toLocaleString('en-US')} of ${fp.length.toLocaleString('en-US')} files, ${fmt(nb)} of ${fmt(totBytes)}`)});S.cache.set(key,{size:x.size,t:x.t,hash:x.hash});fresh++}}
    catch(e){x.err=e.message||String(e);bad.push(x)}
    nf++;P.prog(nb,totBytes,`Step 3 of 4: ${nf.toLocaleString('en-US')} of ${fp.length.toLocaleString('en-US')} files, ${fmt(nb)} of ${fmt(totBytes)}`);await yld()},P);
  if(P.stop)return stopped();
  const byHash=new Map();for(const x of fp){if(x.err)continue;const key=x.size+'|'+x.hash;(byHash.get(key)||byHash.set(key,[]).get(key)).push(x)}
  const HG=[...byHash.values()].filter(g=>g.length>1),uniqueContent=[...byHash.values()].filter(g=>g.length===1).length;
  /* byte-for-byte */
  const cmpBytes=HG.reduce((a,g)=>a+g.reduce((b,x)=>b+x.size,0),0);
  P.log(`Step 4 of 4: comparing every extra copy with the copy that stays, byte for byte (${pl(HG.length,'candidate set')}, ${fmt(cmpBytes)})…`);P.phase();let cb=0,cs=0;const sets=[],collide=[];
  await pool(HG,4,async g=>{g.sort(RANK[o.kp]);const ok=[];
    for(const x of g){try{const f=await x.h.getFile();if(f.size!==x.size||f.lastModified!==x.t){x.err='the file changed while the program was working';bad.push(x);continue}x.f=f;ok.push(x)}catch(e){x.err=e.message||String(e);bad.push(x)}}
    ok.forEach((x,i)=>x.rk=i);
    if(ok.length>1){const r=await groupIdentical(ok,n=>{cb+=n;P.prog(cb,cmpBytes,`Step 4 of 4: ${cs.toLocaleString('en-US')} of ${HG.length.toLocaleString('en-US')} sets, ${fmt(cb)} of ${fmt(cmpBytes)}`)});
      for(const c of r.classes){if(c.length>1)sets.push({files:c,hash:c[0].hash,size:c[0].size});else if(ok.length>1&&r.classes.length>1)collide.push(c[0])}
      for(const l of r.lost){l.x.err=l.why;bad.push(l.x)}}
    for(const x of g)x.f=null;
    cs++;P.prog(cb,cmpBytes,`Step 4 of 4: ${cs.toLocaleString('en-US')} of ${HG.length.toLocaleString('en-US')} sets, ${fmt(cb)} of ${fmt(cmpBytes)}`);await yld()},P);
  if(P.stop)return stopped();
  sets.sort((a,b)=>coll(a.files[0].p+a.files[0].n,b.files[0].p+b.files[0].n));sets.forEach((s,i)=>s.n=i+1);S.sets=sets;
  /* files that look like copies of each other (same name apart from "(2)" and the like, same size) but are not */
  const nm=new Map();for(const x of fp){if(x.err||!x.hash)continue;const key=baseName(x.n)+'|'+x.size;(nm.get(key)||nm.set(key,[]).get(key)).push(x)}
  S.near=[...nm.values()].filter(g=>new Set(g.map(x=>x.hash)).size>1).map(g=>g.sort((a,b)=>coll(a.p+a.n,b.p+b.n))).sort((a,b)=>coll(a[0].p+a[0].n,b[0].p+b[0].n));
  S.lost=[...new Set(bad)];
  const extra=sets.reduce((a,s)=>a+s.files.length-1,0),waste=sets.reduce((a,s)=>a+s.size*(s.files.length-1),0);
  S.stats={looked:files.length,empty,sameSize:fp.length,readBytes:totBytes,freshFiles:fresh,sets:sets.length,extra,waste,uniqueContent,collide:collide.length,near:S.near.length,problems:S.lost.length,when:new Date()};
  P.log(`${pl(sets.length,'set')} of identical files, ${pl(extra,'extra copy','extra copies')}, ${fmt(waste)} that could be freed. Every extra copy was compared with the copy that stays, byte for byte.`,sets.length?'bad':'ok');
  if(S.near.length)P.log(`${pl(S.near.length,'group')} of files look like copies of each other (same name apart from “(2)” and the like, same size) but their bytes differ, so they are NOT duplicates. They are listed below.`);
  if(collide.length)P.log(`${pl(collide.length,'file')} had the same fingerprint as another file but different bytes. They were kept apart.`,'bad');
  if(S.lost.length)P.log(`${pl(S.lost.length,'file')} could not be read or changed while the program was working. They are left out (see the list below).`,'bad');
  render()}

/* ---- the list on screen ---- */
const dirOf=x=>x.p.replace(/\/$/,'')||'(main folder)';
const mvNote=()=>{const m=S.sets.reduce((a,s)=>a+s.files.slice(1).filter(x=>/^(Moved|Copied)/.test(x.res||'')).length,0);return m?`<p style="margin:6px 0"><b>${pl(m,'file')} moved.</b> The list below shows what was found before the move. Click “Find duplicates” again to see what is left.</p>`:''};
function render(){const r=q(root,'.res'),st=S.stats;if(!st){r.innerHTML='';return}
  let h=`<div class="card"><b>Result</b><p style="margin:4px 0"><b>${pl(st.sets,'set')} of identical files, ${pl(st.extra,'extra copy','extra copies')}, ${fmt(st.waste)} that could be freed.</b></p>
<p class="mut small" style="margin:2px 0">${pl(st.looked,'file')} looked at${st.empty?` (${pl(st.empty,'empty file')} ignored)`:''}; ${pl(st.sameSize,'file')} shared a size with another file and were read in full (${fmt(st.readBytes)}). Each extra copy below was compared with its KEEP copy byte for byte.${st.sets?' The first file in each set stays.':''}</p>${mvNote()}</div>`;
  if(S.sets.length){h+=`<div class="card"><b>Sets of identical files</b><div class="rep" style="max-height:520px"><table class="wide"><tr><th>Set<th><th>Folder<th>File name<th class="r">Size<th>Modified<th>What happened`;
    for(const s of S.sets.slice(0,S.shown))s.files.forEach((x,j)=>{h+=`<tr><td>${j?'':s.n}<td>${j?'extra':'<span class="tag">KEEP</span>'}<td title="${esc(x.p)}">${esc(dirOf(x))}<td title="${esc(x.n)}">${esc(x.n)}<td class="r">${fmt(x.size)}<td>${when(x.t)}<td>${esc(x.res||'')}`});
    h+=`</table></div>`;if(S.sets.length>S.shown)h+=`<div class="row"><button class="more">Show the next 100 sets</button><span class="mut small">${S.shown} of ${S.sets.length.toLocaleString('en-US')} sets shown. The downloaded list has all of them.</span></div>`;h+='</div>'}
  if(S.near.length){h+=`<div class="card"><b>Look alike, but NOT duplicates (${S.near.length.toLocaleString('en-US')} ${S.near.length===1?'group':'groups'})</b><span class="mut small">Same name apart from “(2)” and the like, and the same size, but different bytes. These are left alone. ${S.near.length>20?'The first 20 groups are shown; the downloaded list has all of them.':''}</span><div class="rep" style="max-height:320px"><table class="wide"><tr><th>Group<th>Version<th>Folder<th>File name<th class="r">Size<th>Fingerprint (start)`;
    S.near.slice(0,20).forEach((g,i)=>{const L=new Map();g.forEach(x=>{if(!L.has(x.hash))L.set(x.hash,String.fromCharCode(65+L.size%26))});g.forEach((x,j)=>{h+=`<tr><td>${j?'':i+1}<td>${L.get(x.hash)}<td>${esc(dirOf(x))}<td>${esc(x.n)}<td class="r">${fmt(x.size)}<td>${x.hash.slice(0,12)}`})});h+='</table></div></div>'}
  if(S.lost.length){h+=`<div class="card"><b>Could not be read (${S.lost.length.toLocaleString('en-US')})</b><div class="rep" style="max-height:200px"><table class="pb"><tr><th>File<th>Why`+S.lost.slice(0,100).map(x=>`<tr><td>${esc(x.p+x.n)}<td>${esc(x.err)}`).join('')+'</table></div></div>'}
  r.innerHTML=h;const m=q(r,'.more');if(m)m.onclick=()=>{S.shown+=100;render()}}

/* ---- the lists to download ---- */
const HD=['Set','Role','Folder','File name','Size (bytes)','Modified','SHA-256 (whole file)','Compared byte for byte','What happened'];
const dupRows=()=>S.sets.flatMap(s=>s.files.map((x,j)=>[s.n,j?'extra copy':'KEEP (stays)',dirOf(x),x.n,x.size,when(x.t),s.hash,j?'Yes: identical to the KEEP copy':'This is the copy the others were compared with',x.res||'']));
const HN=['Group','Version','Folder','File name','Size (bytes)','Modified','SHA-256 (whole file)'];
const nearRows=()=>S.near.slice(0,5000).flatMap((g,i)=>{const L=new Map();g.forEach(x=>{if(!L.has(x.hash))L.set(x.hash,String.fromCharCode(65+L.size%26))});return g.map(x=>[i+1,'Version '+L.get(x.hash),dirOf(x),x.n,x.size,when(x.t),x.hash])});
const sumRows=()=>{const t=S.stats,o=S.opts;return[['Program','Duplicate Finder v'+VER],['Date',new Date(t.when).toLocaleString()],['Folder',S.dir.name],['Which copy stays',{clean:'Cleanest name, then shortest name',path:'First by folder and name (A to Z)',old:'Oldest',new:'Newest'}[o.kp]],['File types',o.ex?o.exText:'all'],['Empty files',o.ne?'ignored':'included'],
  ['Files looked at',t.looked],['Empty files ignored',t.empty],['Files that share a size with another file (read in full)',t.sameSize],['Bytes read',t.readBytes],['Sets of identical files',t.sets],['Extra copies',t.extra],['Space that could be freed (bytes)',t.waste],['Groups that look alike but are different',t.near],['Files that could not be read',t.problems],
  ['How they were compared','Same size, then SHA-256 of the whole file, then every extra copy compared with the KEEP copy byte for byte']]};
async function jszip(){if(!window.JSZip)await new Promise((r,j)=>{const t=atob($('#jz').textContent.trim()),u=new Uint8Array(t.length);for(let i=0;i<t.length;i++)u[i]=t.charCodeAt(i);const e=document.createElement('script');e.src=URL.createObjectURL(new Blob([u],{type:'text/javascript'}));e.onload=r;e.onerror=j;document.head.append(e)});return JSZip}
const xmlOk=s=>String(s).replace(/[\x00-\x08\x0b\x0c\x0e-\x1f￾￿]/g,'');
const colL=i=>{let t='';for(i++;i>0;i=Math.floor((i-1)/26))t=String.fromCharCode(65+(i-1)%26)+t;return t};
async function xlsxBook(sheets){const Z=new(await jszip())(),X='<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',N=sheets.length;
  Z.file('[Content_Types].xml',X+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'+sheets.map((_,i)=>`<Override PartName="/xl/worksheets/sheet${i+1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`).join('')+'<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>');
  Z.file('_rels/.rels',X+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>');
  Z.file('xl/workbook.xml',X+`<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>${sheets.map((s,i)=>`<sheet name="${esc(s.name.replace(/[\[\]:*?\/\\]/g,'').slice(0,31))}" sheetId="${i+1}" r:id="rId${i+1}"/>`).join('')}</sheets></workbook>`);
  Z.file('xl/_rels/workbook.xml.rels',X+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+sheets.map((_,i)=>`<Relationship Id="rId${i+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet${i+1}.xml"/>`).join('')+`<Relationship Id="rId${N+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>`);
  Z.file('xl/styles.xml',X+'<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles><dxfs count="0"/></styleSheet>');
  sheets.forEach((sh,si)=>{const{H,R}=sh,w=H.map((h,c)=>Math.min(60,Math.max(8,String(h).length+2,...R.slice(0,200).map(r=>String(r[c]??'').length+1))));
    const cell=(v,r,c,s)=>typeof v==='number'&&isFinite(v)?`<c r="${colL(c)}${r}"${s?` s="${s}"`:''}><v>${v}</v></c>`:v===''||v==null?'':`<c r="${colL(c)}${r}" t="inlineStr"${s?` s="${s}"`:''}><is><t xml:space="preserve">${esc(xmlOk(v))}</t></is></c>`;
    const parts=[X+`<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>${w.map((x,i)=>`<col min="${i+1}" max="${i+1}" width="${x}" customWidth="1"/>`).join('')}</cols><sheetData>`];
    let buf=[];[H,...R].forEach((r,i)=>{buf.push(`<row r="${i+1}">`+r.map((v,c)=>cell(v,i+1,c,i?0:1)).join('')+'</row>');if(buf.length>=2000){parts.push(buf.join(''));buf=[]}});parts.push(buf.join(''));
    parts.push(`</sheetData><autoFilter ref="A1:${colL(H.length-1)}${R.length+1}"/></worksheet>`);Z.file(`xl/worksheets/sheet${si+1}.xml`,new Blob(parts,{type:'application/xml'}))});
  return Z.generateAsync({type:'blob',compression:'DEFLATE',mimeType:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'})}
const csvBlob=(H,R)=>new Blob(['﻿',[H,...R].map(r=>r.map(v=>{const s=String(v??'');return/[",\r\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s}).join(',')).join('\r\n'),'\r\n'],{type:'text/csv'});
const need=()=>{if(!S.stats){P.log('Click “Find duplicates” first.','bad');return false}return true};
/* the list as plain text: easy to read, and it opens in Notepad */
function textList(){const t=S.stats,o=S.opts,L=['DUPLICATE FINDER v'+VER+' – list of duplicates','Folder: '+S.dir.name,'Date: '+new Date(t.when).toLocaleString(),`${pl(t.sets,'set')} of identical files, ${pl(t.extra,'extra copy','extra copies')}, ${fmt(t.waste)} that could be freed.`,'Every extra copy was compared with its KEEP copy byte for byte.','Which copy stays: '+{clean:'cleanest name, then shortest name',path:'first by folder and name (A to Z)',old:'oldest',new:'newest'}[o.kp],''];
  for(const s of S.sets){L.push(`Set ${s.n}  (${fmt(s.size)} each, SHA-256 ${s.hash})`);s.files.forEach((x,j)=>L.push(`   ${j?'extra':'KEEP '}  ${x.p}${x.n}  (${when(x.t)})${x.res?'  – '+x.res:''}`));L.push('')}
  if(S.near.length){L.push('LOOK ALIKE, BUT NOT DUPLICATES (same name apart from “(2)” and the like, same size, different bytes)','');S.near.slice(0,5000).forEach((g,i)=>{const M=new Map();g.forEach(x=>{if(!M.has(x.hash))M.set(x.hash,String.fromCharCode(65+M.size%26))});L.push('Group '+(i+1));g.forEach(x=>L.push(`   Version ${M.get(x.hash)}  ${x.p}${x.n}  (${fmt(x.size)})`));L.push('')})}
  return new Blob(['﻿'+L.join('\r\n')+'\r\n'],{type:'text/plain'})}
q(root,'.dx').onclick=async()=>{if(!need())return;const b=q(root,'.dx'),f=q(root,'.sf').value;b.disabled=true;try{const n=`DuplicateFinder_v${VER}_${stamp()}.${{x:'xlsx',c:'csv',t:'txt'}[f]}`;P.log('Writing '+n+'…');await yld();
  dl(n,f==='x'?await xlsxBook([{name:'Duplicates',H:HD,R:dupRows()},{name:'Look alike but different',H:HN,R:nearRows()},{name:'Summary',H:['Item','Value'],R:sumRows()}]):f==='c'?csvBlob(HD,dupRows()):textList());
  P.log(`Saved ${n}: ${pl(S.sets.length,'set')}${S.near.length?`, ${pl(S.near.length,'look-alike group')}`:''}. Nothing was changed.`,'ok')}catch(e){P.log(e.message||String(e),'bad')}finally{b.disabled=false}};

/* ---- moving the extra copies (nothing is ever deleted: each one is moved into the Duplicates folder, keeping its folder path) ---- */
function saveLog(action,settings){dl(`DuplicateFinder_v${VER}_${stamp()}.log.txt`,new Blob(['﻿'+['DUPLICATE FINDER LOG','Program: Duplicate Finder v'+VER,'Action: '+action,'Date: '+new Date().toLocaleString(),'','Settings:',...settings.map(s=>'  '+s),'','Details ('+P.rec.length+' lines):'].join('\r\n')+'\r\n',P.rec.join('\r\n'),'\r\n\r\nMessages on screen:\r\n'+q(root,'.log').innerText],{type:'text/plain'}))}
async function move(){
  if(!S.sets.length)return P.log('Click “Find duplicates” first. There is nothing to move yet.','bad');
  const tf=S.opts.tf,jobs=[];for(const s of S.sets){s.ok=null;for(const x of s.files.slice(1))if(!/^(Moved|Copied)/.test(x.res||''))jobs.push({x,s})}
  if(!jobs.length)return P.log('Nothing left to move. Click “Find duplicates” again to check.','ok');const bytes=jobs.reduce((a,j)=>a+j.x.size,0);
  if(!confirm(`Move ${pl(jobs.length,'extra copy','extra copies')} (${fmt(bytes)}) into the folder “${tf}” inside “${S.dir.name}”?\n\n• In each set the KEEP copy stays where it is.\n• Each file keeps its folder path inside “${tf}”, so it is easy to put back.\n• Nothing is deleted. A file is skipped if it changed after the comparison.`))return P.log('Cancelled. Nothing was changed.');
  const keepOK=s=>s.ok||(s.ok=(async()=>{try{const k=s.files[0],f=await k.h.getFile();return f.size===k.size&&f.lastModified===k.t}catch{return false}})());
  const dirs=new Map(),dirFor=p=>{let r=dirs.get(p);if(!r){r=(async()=>{let d=await S.dir.getDirectoryHandle(tf,{create:true});for(const s of p.split('/').filter(Boolean))d=await d.getDirectoryHandle(s,{create:true});return d})();dirs.set(p,r)}return r};
  let n=0,moved=0,there=0,changed=0,keepBad=0,fail=0,mb=0;const used=new Set();P.log(`Moving ${pl(jobs.length,'file')}…`);P.phase();
  await pool(jobs,4,async({x,s})=>{const was=x.p+x.n;
    try{if(!await keepOK(s)){keepBad++;x.res='Not moved: the KEEP copy changed or is missing';P.rec.push(`SKIPPED  ${was}  (the KEEP copy ${s.files[0].p}${s.files[0].n} changed or is missing)`);return}
      const f0=await x.h.getFile();if(f0.size!==x.size||f0.lastModified!==x.t){changed++;x.res='Not moved: the file changed after the comparison';P.rec.push(`SKIPPED  ${was}  (the file changed after the comparison; run Find again)`);return}
      const dir=await dirFor(x.p);let name=x.n,note='';const eh=await fileOf(dir,name);
      if(eh){if(await sameFile(f0,await eh.getFile())){await x.d.removeEntry(x.n);there++;mb+=x.size;x.res=`Moved: an identical file was already in ${tf}/${x.p}${name}, so only the original was removed`;P.rec.push(`MOVED    ${was}  →  ${tf}/${x.p}${name}  (an identical file was already there, so only the original was removed)  [set ${s.n}, same as ${s.files[0].p}${s.files[0].n}]`);return}name=await uniqName(dir,x.n);note=`  (name already used, saved as ${name})`}
      else if(await exists(dir,name)){name=await uniqName(dir,x.n);note=`  (name already used, saved as ${name})`}
      let tail='';
      try{if(CFG.noMove||typeof x.h.move!=='function')throw 0;await x.h.move(dir,name)}
      catch{await copyChecked(x.h,dir,name);try{await x.d.removeEntry(x.n)}catch(e){tail='  – COPIED, but the original could not be removed: '+(e.message||e);fail++;P.log(was+tail,'bad')}}
      moved++;mb+=x.size;x.res=(tail?'Copied, original NOT removed: ':'Moved to ')+`${tf}/${x.p}${name}`;P.rec.push(`${tail?'COPIED  ':'MOVED   '} ${was}  →  ${tf}/${x.p}${name}${note}  [set ${s.n}, same as ${s.files[0].p}${s.files[0].n}]${tail}`)}
    catch(e){fail++;x.res='FAILED: '+(e.message||e);P.log(`Problem with ${was}: ${e.message||e}`,'bad');P.rec.push(`FAILED   ${was}  – ${e.message||e}`)}
    finally{P.prog(++n,jobs.length,`${n.toLocaleString('en-US')} of ${jobs.length.toLocaleString('en-US')} files`);await yld()}},P);
  if(P.stop){P.log('Stopped. What was already moved stays moved. Click “Find duplicates” again to see what is left.','bad');P.rec.push('STOPPED by the user')}
  const msg=`${pl(moved+there,'file')} moved into “${tf}” (${fmt(mb)})${there?`, ${there} of them were already there`:''}.${changed?` ${changed} skipped because they changed.`:''}${keepBad?` ${keepBad} skipped because the KEEP copy changed or is missing.`:''}${fail?` ${fail} had problems (see the log).`:''}`;
  P.log(msg,fail?'bad':'ok');P.log('Click “Find duplicates” again to check that nothing is left.');
  const o=S.opts;saveLog('Move the extra copies',[`Folder: ${S.dir.name}`,`Move into: ${tf}`,`Which copy stays: ${{clean:'cleanest name',path:'first by path',old:'oldest',new:'newest'}[o.kp]}`,`File types: ${o.ex?o.exText:'all'}`,`Sets: ${S.sets.length}`,`Extra copies: ${jobs.length}`]);
  render()}
P.act('.go',find);P.act('.mv',move);

/* ---- the help panel ---- */
$('#help').innerHTML=`<h3>How to use it</h3><ol><li>Click <b>Choose folder…</b> and pick the folder to check. Everything inside it, including sub-folders, is looked at.</li><li>Click <b>Find duplicates</b>. This only reads. Nothing is changed.</li><li>Look at the list. Click <b>Download list</b> to keep it: choose Excel, CSV or text first.</li><li>If it looks right, click <b>Move the extra copies</b>. Each extra goes into the <code>Duplicates</code> folder (made inside the folder you chose), keeping its folder path. The KEEP copy in each set stays where it is.</li></ol>
<h4>What “identical” means here</h4><p>Two files are called duplicates only when <b>every byte is the same</b>. The program gets there in three steps: (1) same size; (2) same SHA-256 fingerprint, worked out from the <b>whole</b> file at any size; (3) each extra copy is then <b>compared with the KEEP copy byte for byte</b>. Name and date play no part, so “…connector4 (2).trc” and “…connector4.trc” are called duplicates only if their contents are exactly the same.</p>
<h4>Which copy stays</h4><p>By default the one with the <b>cleanest name</b>: no “(2)”, “- Copy” or “copy of”, then the shortest name, then the oldest. Change it in the first box if you prefer the oldest, the newest, or the first by folder and name.</p>
<h4>Look alike, but not duplicates</h4><p>If files have the same name (apart from “(2)” and the like) and the same size but different bytes, they are <b>not</b> duplicates and are never moved. They are listed so you can see them.</p>
<h4>Check one yourself</h4><p>In a Command Prompt: <code>fc /b "file one" "file two"</code> says “no differences encountered” for identical files, or <code>certutil -hashfile "file" SHA256</code> prints the same fingerprint as the list.</p>
<h4>Good to know</h4><ul><li>Nothing is ever deleted. Files are moved, and each move is written in a log file that downloads when it finishes.</li><li>A file is skipped if it changed after the comparison, or if the KEEP copy changed or went missing.</li><li><b>Stop</b> is safe at any time. Files already read are remembered.</li><li>Empty folders left behind are not removed.</li><li>Big piles take a while: every file that shares its size with another one has to be read in full, then the extras are read a second time for the byte-for-byte check.</li></ul>`;
window.DF={CFG,S,Sha256,sha256File,eqBytes,sameFile,groupIdentical,marks,baseName,RANK,opts};
