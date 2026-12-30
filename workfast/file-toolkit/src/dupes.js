/* ===== Duplicate Finder tab (v2.2): same size, then the SHA-256 of the whole file, then every extra copy compared with the copy that stays, byte for byte.
   The engine is the same one as in the standalone Duplicate Finder program. build.py puts this file into the page where the DUPES marker is. ===== */
const DUP=(()=>{
const extOf=n=>{const i=n.lastIndexOf('.');return i>0?n.slice(i):''};
async function pool(list,n,fn,P){let i=0;const run=async()=>{for(;;){if(P&&P.stop)return;const k=i++;if(k>=list.length)return;await fn(list[k],k)}};await Promise.all(Array.from({length:Math.max(1,Math.min(n,list.length))},run))}
const hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
/* settings that the tests can change (nothing here is shown to the person) */
const CFG={BIG:33554432,   // files bigger than this are fingerprinted piece by piece instead of in one go (to save memory)
  CH:4194304,              // piece size, in bytes, for fingerprinting big files and for comparing bytes
  noMove:false};           // true = do not use the browser's own "move" (the tests use it to check the copy-and-check route)

/* ---- SHA-256, written out so a file of any size can be fingerprinted piece by piece (the browser's own function needs the whole file in memory at once) ---- */
const K256=new Uint32Array([0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2]);
class Sha256{
  constructor(){this.h=new Uint32Array([0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]);this.w=new Uint32Array(64);this.buf=new Uint8Array(64);this.n=0;this.len=0}
  blk(b,o){const w=this.w,h=this.h;
    for(let i=0;i<16;i++,o+=4)w[i]=(b[o]<<24)|(b[o+1]<<16)|(b[o+2]<<8)|b[o+3];
    for(let i=16;i<64;i++){const x=w[i-15],y=w[i-2];w[i]=(((y>>>17)|(y<<15))^((y>>>19)|(y<<13))^(y>>>10))+w[i-7]+(((x>>>7)|(x<<25))^((x>>>18)|(x<<14))^(x>>>3))+w[i-16]|0}
    let a=h[0],b1=h[1],c=h[2],d=h[3],e=h[4],f=h[5],g=h[6],hh=h[7];
    for(let i=0;i<64;i++){const t1=hh+(((e>>>6)|(e<<26))^((e>>>11)|(e<<21))^((e>>>25)|(e<<7)))+((e&f)^(~e&g))+K256[i]+w[i]|0,t2=(((a>>>2)|(a<<30))^((a>>>13)|(a<<19))^((a>>>22)|(a<<10)))+((a&b1)^(a&c)^(b1&c))|0;
      hh=g;g=f;f=e;e=d+t1|0;d=c;c=b1;b1=a;a=t1+t2|0}
    h[0]+=a;h[1]+=b1;h[2]+=c;h[3]+=d;h[4]+=e;h[5]+=f;h[6]+=g;h[7]+=hh}
  update(u){let i=0;const L=u.length;this.len+=L;
    if(this.n){const k=Math.min(64-this.n,L);this.buf.set(u.subarray(0,k),this.n);this.n+=k;i=k;if(this.n===64){this.blk(this.buf,0);this.n=0}}
    for(;i+64<=L;i+=64)this.blk(u,i);
    if(i<L){this.buf.set(u.subarray(i),0);this.n=L-i}return this}
  hex(){const bits=this.len*8,pad=new Uint8Array((this.n<56?56:120)-this.n+8);pad[0]=0x80;const dv=new DataView(pad.buffer);dv.setUint32(pad.length-8,Math.floor(bits/4294967296));dv.setUint32(pad.length-4,bits>>>0);
    const keep=this.len;this.update(pad);this.len=keep;return[...this.h].map(x=>(x>>>0).toString(16).padStart(8,'0')).join('')}}
/* the whole-file fingerprint of one file (a File object). onBytes(n) is told how many bytes were just read. */
async function sha256File(f,onBytes){
  if(f.size<=CFG.BIG){const b=await f.arrayBuffer();onBytes&&onBytes(b.byteLength);return hex(await crypto.subtle.digest('SHA-256',b))}
  const s=new Sha256();for(let o=0;o<f.size;o+=CFG.CH){const u=new Uint8Array(await f.slice(o,Math.min(f.size,o+CFG.CH)).arrayBuffer());s.update(u);onBytes&&onBytes(u.length)}
  return s.hex()}

/* ---- byte-for-byte comparison ---- */
function eqBytes(a,b){const n=a.length;if(n!==b.length)return false;const w=n>>2;
  if(!((a.byteOffset|b.byteOffset)&3)){const x=new Uint32Array(a.buffer,a.byteOffset,w),y=new Uint32Array(b.buffer,b.byteOffset,w);for(let i=0;i<w;i++)if(x[i]!==y[i])return false;for(let i=w<<2;i<n;i++)if(a[i]!==b[i])return false;return true}
  for(let i=0;i<n;i++)if(a[i]!==b[i])return false;return true}
/* are two File objects identical, every byte? (reads both in pieces; stops at the first difference) */
async function sameFile(f,g){if(f.size!==g.size)return false;for(let o=0;o<f.size;o+=CFG.CH){const e=Math.min(f.size,o+CFG.CH),[a,b]=await Promise.all([f.slice(o,e).arrayBuffer(),g.slice(o,e).arrayBuffer()]);if(!eqBytes(new Uint8Array(a),new Uint8Array(b)))return false}return true}
/* Takes files of the same size that have the same fingerprint (each with .f, a File object, and .rk, its order of preference; onBytes(n) is told how many bytes were just read) and sorts them into
   groups whose bytes are really identical. The first file of each group is the one that stays; every other file in the group has been compared with it, byte for byte.
   Returns {classes:[[keep,extra,extra…],…], lost:[{x,why}]} */
async function groupIdentical(files,onBytes){const classes=[],lost=new Map();let pend=files.slice();
  while(pend.length){const Kp=pend[0];let rest=pend.slice(1);const diff=[];
    if(!rest.length){classes.push([Kp]);break}
    try{for(let off=0;off<Kp.size&&rest.length;off+=CFG.CH){const end=Math.min(Kp.size,off+CFG.CH),kb=new Uint8Array(await Kp.f.slice(off,end).arrayBuffer()),gone=new Set();onBytes&&onBytes(kb.length);
        await pool(rest,4,async x=>{try{const xb=new Uint8Array(await x.f.slice(off,end).arrayBuffer());onBytes&&onBytes(xb.length);if(!eqBytes(kb,xb)){diff.push(x);gone.add(x)}}catch(e){lost.set(x,e.message||String(e));gone.add(x)}},null);
        if(gone.size)rest=rest.filter(x=>!gone.has(x))}}
    catch(e){lost.set(Kp,e.message||String(e));pend=pend.slice(1);continue}   // the reference file could not be read: the next one takes its place
    classes.push([Kp,...rest]);pend=diff.sort((a,b)=>a.rk-b.rk)}
  return{classes,lost:[...lost].map(([x,why])=>({x,why}))}}

/* ---- which copy stays ---- */
const MARKS=[/\s\(\d+\)/g,/\s-\sCopy\b/ig,/\bcopy of\b/ig,/[\s_-]copy\b/ig];
const marks=n=>{const b=n.slice(0,n.length-extOf(n).length);let k=0;for(const r of MARKS)k+=(b.match(r)||[]).length;return k};
const RANK={clean:(a,b)=>(a.mk??(a.mk=marks(a.n)))-(b.mk??(b.mk=marks(b.n)))||a.n.length-b.n.length||a.t-b.t||coll(a.p+a.n,b.p+b.n),
  path:(a,b)=>coll(a.p+a.n,b.p+b.n),old:(a,b)=>a.t-b.t||coll(a.p+a.n,b.p+b.n),new:(a,b)=>b.t-a.t||coll(a.p+a.n,b.p+b.n)};
/* a file name with the "(2)", "- Copy" and "copy of" bits taken out, to spot files that look like copies of each other */
const baseName=n=>{const e=extOf(n);return(n.slice(0,n.length-e.length).replace(/\s\(\d+\)/g,'').replace(/\s-\sCopy\b/ig,'').replace(/^copy of\s+/i,'').replace(/[\s_-]copy$/i,'').trim()+e).toLowerCase()};

/* ---- files and folders ---- */
async function fileOf(d,n){try{return await d.getFileHandle(n)}catch{return null}}
async function exists(d,n){if(await fileOf(d,n))return true;try{await d.getDirectoryHandle(n);return true}catch{return false}}
const numbered=(n,k)=>{if(k<2)return n;const e=extOf(n),b=n.slice(0,n.length-e.length);return`${b} (${k})${e}`};
async function uniqName(d,n){for(let k=1;;k++){const m=numbered(n,k);if(!await exists(d,m))return m}}
/* copy one file into dir, then check the copy byte for byte; if it does not match, the copy is deleted and the original is left alone */
async function copyChecked(h,dir,name){const f=await h.getFile(),fh=await dir.getFileHandle(name,{create:true}),w=await fh.createWritable();
  try{await f.stream().pipeTo(w)}catch(e){try{await dir.removeEntry(name)}catch{}throw e}
  const g=await fh.getFile();if(!await sameFile(f,g)){try{await dir.removeEntry(name)}catch{}throw Error('the copy did not match the original, so the copy was deleted and the original was left alone')}}
return{CFG,Sha256,sha256File,eqBytes,sameFile,groupIdentical,marks,baseName,RANK,pool,fileOf,exists,uniqName,copyChecked,extOf}})();
window.__dup=DUP;   // the tests use this to change the settings in CFG

/* ---- the tab ---- */
function dupes(el){const D=DUP,CFG=D.CFG,pl=(n,w,w2)=>`${num(n)} ${n===1?w:(w2||w+'s')}`,
  wh=t=>{const d=new Date(t),z=n=>String(n).padStart(2,'0');return`${d.getFullYear()}-${z(d.getMonth()+1)}-${z(d.getDate())} ${z(d.getHours())}:${z(d.getMinutes())}`},
  KP={clean:'Cleanest name, then shortest name',path:'First by folder and name (A to Z)',old:'Oldest',new:'Newest'},
  fresh=()=>({sets:[],near:[],lost:[],stats:null,opts:null}),cache=new Map();
let S=fresh(),M='one';
const tf=()=>clean(q(el,'.tf').value.trim())||'Duplicates',
  opts=()=>{const ex=q(el,'.ex').value.split(/[\s,;]+/).map(s=>s.replace(/^[.*]+/,'').toLowerCase()).filter(Boolean);return{kp:q(el,'.kp').value,tf:tf(),sk:SK.mode()=='put'?SK.folder():null,ex:ex.length?new Set(ex):null,exText:ex.join(', '),ne:q(el,'.ne').checked}},
  dirOf=x=>x.p.replace(/\/$/,'')||'(main folder)',
  lab=g=>{const L=new Map();g.forEach(x=>{if(!L.has(x.hash))L.set(x.hash,String.fromCharCode(65+L.size%26))});return L};
/* the lists that can be saved (all of them, however many show on screen) */
const HD=['Set','Role','Folder','File name','Size (bytes)','Modified','SHA-256 (whole file)','Compared byte for byte','What happened'],HN=['Group','Version','Folder','File name','Size (bytes)','Modified','SHA-256 (whole file)'],
  dupRows=()=>S.sets.flatMap(s=>s.files.map((x,j)=>[s.n,j?'extra copy':'KEEP (stays)',dirOf(x),x.n,x.size,wh(x.t),s.hash,j?'Yes: identical to the KEEP copy':'This is the copy the others were compared with',x.res||''])),
  nearRows=()=>S.near.slice(0,5000).flatMap((g,i)=>{const L=lab(g);return g.map(x=>[i+1,'Version '+L.get(x.hash),dirOf(x),x.n,x.size,wh(x.t),x.hash])}),
  sumRows=()=>{const t=S.stats,o=S.opts;return[['Program','File Toolkit v'+VER+' – Duplicate Finder'],['Date',new Date(t.when).toLocaleString()],['Folder',el.fd.name],['Which copy stays',KP[o.kp]],['File types',o.ex?o.exText:'all'],['Empty files',o.ne?'ignored':'included'],
    ['Files looked at',t.looked],['Empty files ignored',t.empty],['Files that share a size with another file (read in full)',t.sameSize],['Bytes read',t.readBytes],['Sets of identical files',t.sets],['Extra copies',t.extra],['Space that could be freed (bytes)',t.waste],['Groups that look alike but are different',t.near],['Files that could not be read',t.problems],
    ['How they were compared','Same size, then SHA-256 of the whole file, then every extra copy compared with the KEEP copy byte for byte']]},
  textList=()=>{const t=S.stats,o=S.opts,L=['FILE TOOLKIT v'+VER+' – Duplicate Finder – list of duplicates','Folder: '+el.fd.name,'Date: '+new Date(t.when).toLocaleString(),`${pl(t.sets,'set')} of identical files, ${pl(t.extra,'extra copy','extra copies')}, ${fmt(t.waste)} that could be freed.`,'Every extra copy was compared with its KEEP copy byte for byte.','Which copy stays: '+KP[o.kp].toLowerCase(),''];
    for(const s of S.sets){L.push(`Set ${s.n}  (${fmt(s.size)} each, SHA-256 ${s.hash})`);s.files.forEach((x,j)=>L.push(`   ${j?'extra':'KEEP '}  ${x.p}${x.n}  (${wh(x.t)})${x.res?'  – '+x.res:''}`));L.push('')}
    if(S.near.length){L.push('LOOK ALIKE, BUT NOT DUPLICATES (same name apart from “(2)” and the like, same size, different bytes)','');S.near.slice(0,5000).forEach((g,i)=>{const M=lab(g);L.push('Group '+(i+1));g.forEach(x=>L.push(`   Version ${M.get(x.hash)}  ${x.p}${x.n}  (${fmt(x.size)})`));L.push('')})}
    return new Blob(['﻿'+L.join('\r\n')+'\r\n'],{type:'text/plain'})};
const offer=()=>{if(!S.stats||!S.sets.length&&!S.near.length)return noPrev(el);
  setPrev(el,'Duplicates',HD,dupRows(),{sheets:()=>[{name:'Duplicates',H:HD,R:dupRows()},...(S.near.length?[{name:'Look alike but different',H:HN,R:nearRows()}]:[]),{name:'Summary',H:['Item','Value'],R:sumRows()}],text:textList})};
const find=async()=>{clr(el);const o=opts();S=fresh();S.opts=o;noPrev(el);log(el,`Looking in “${el.fd.name}”.`);
  const files=[];let n=0;phase(el);
  const w=async(d,p)=>{for await(const[name,h]of d.entries()){if(el.stop)throw new Stop();
    if(h.kind==='directory'){if(!p&&(name.toLowerCase()===o.tf.toLowerCase()||o.sk&&name.toLowerCase()===o.sk.toLowerCase()))continue;await w(h,p+name+'/')}
    else{if(o.ex&&!o.ex.has(D.extOf(name).slice(1).toLowerCase()))continue;files.push({d,n:name,h,p});if(++n%200===0){busy(el,'Step 1 of 4: listing the files… '+num(n));await yld()}}}};
  await w(el.fd,'');log(el,`${pl(files.length,'file')} found${o.ex?` (only ${o.exText})`:''}.`);
  /* step 2: sizes */
  phase(el);let k=0;const bad=[];
  await D.pool(files,6,async x=>{try{const f=await x.h.getFile();x.size=f.size;x.t=f.lastModified}catch(e){x.err=e.message||String(e);bad.push(x)}if(++k%100===0||k===files.length){pg(el,k,files.length,`Step 2 of 4: reading the file sizes, ${num(k)} of ${num(files.length)} files`);await yld()}},el);
  if(el.stop)throw new Stop();
  const bySize=new Map();let empty=0;for(const x of files){if(x.err)continue;if(x.size===0&&o.ne){empty++;continue}(bySize.get(x.size)||bySize.set(x.size,[]).get(x.size)).push(x)}
  const cand=[...bySize.values()].filter(g=>g.length>1),fp=cand.flat(),totBytes=fp.reduce((a,x)=>a+x.size,0);
  log(el,`${pl(fp.length,'file')} share a size with at least one other file (${fmt(totBytes)} to read). The rest cannot have a twin and are not read at all.`);
  /* step 3: fingerprints of the whole file */
  phase(el);let nb=0,nf=0;const t3=()=>`Step 3 of 4: fingerprinting, ${num(nf)} of ${num(fp.length)} files, ${fmt(nb)} of ${fmt(totBytes)}`;
  await D.pool(fp,6,async x=>{try{const key=x.p+x.n,c=cache.get(key);
      if(c&&c.size===x.size&&c.t===x.t){x.hash=c.hash;nb+=x.size}
      else{const f=await x.h.getFile();if(f.size!==x.size||f.lastModified!==x.t)throw Error('the file changed while the program was working');x.hash=await D.sha256File(f,m=>{nb+=m;pg(el,nb,totBytes,t3())});cache.set(key,{size:x.size,t:x.t,hash:x.hash})}}
    catch(e){x.err=e.message||String(e);bad.push(x)}
    nf++;pg(el,nb,totBytes,t3());await yld()},el);
  if(el.stop)throw new Stop();
  const byHash=new Map();for(const x of fp){if(x.err)continue;const key=x.size+'|'+x.hash;(byHash.get(key)||byHash.set(key,[]).get(key)).push(x)}
  const HG=[...byHash.values()].filter(g=>g.length>1);
  /* step 4: every extra copy against the copy that stays, byte for byte */
  const cmpBytes=HG.reduce((a,g)=>a+g.reduce((b,x)=>b+x.size,0),0);phase(el);let cb=0,cs=0;const sets=[],collide=[],t4=()=>`Step 4 of 4: comparing byte for byte, ${num(cs)} of ${num(HG.length)} sets, ${fmt(cb)} of ${fmt(cmpBytes)}`;
  await D.pool(HG,4,async g=>{g.sort(D.RANK[o.kp]);const ok=[];
    for(const x of g){try{const f=await x.h.getFile();if(f.size!==x.size||f.lastModified!==x.t){x.err='the file changed while the program was working';bad.push(x);continue}x.f=f;ok.push(x)}catch(e){x.err=e.message||String(e);bad.push(x)}}
    ok.forEach((x,i)=>x.rk=i);
    if(ok.length>1){const r=await D.groupIdentical(ok,m=>{cb+=m;pg(el,cb,cmpBytes,t4())});
      for(const c of r.classes){if(c.length>1)sets.push({files:c,hash:c[0].hash,size:c[0].size});else if(r.classes.length>1)collide.push(c[0])}
      for(const l of r.lost){l.x.err=l.why;bad.push(l.x)}}
    for(const x of g)x.f=null;
    cs++;pg(el,cb,cmpBytes,t4());await yld()},el);
  if(el.stop)throw new Stop();
  sets.sort((a,b)=>coll(a.files[0].p+a.files[0].n,b.files[0].p+b.files[0].n));sets.forEach((s,i)=>s.n=i+1);S.sets=sets;
  /* files that look like copies of each other (same name apart from "(2)" and the like, same size) but are not */
  const nm=new Map();for(const x of fp){if(x.err||!x.hash)continue;const key=D.baseName(x.n)+'|'+x.size;(nm.get(key)||nm.set(key,[]).get(key)).push(x)}
  S.near=[...nm.values()].filter(g=>new Set(g.map(x=>x.hash)).size>1).map(g=>g.sort((a,b)=>coll(a.p+a.n,b.p+b.n))).sort((a,b)=>coll(a[0].p+a[0].n,b[0].p+b[0].n));
  S.lost=[...new Set(bad)];
  const extra=sets.reduce((a,s)=>a+s.files.length-1,0),waste=sets.reduce((a,s)=>a+s.size*(s.files.length-1),0);
  S.stats={looked:files.length,empty,sameSize:fp.length,readBytes:totBytes,sets:sets.length,extra,waste,near:S.near.length,problems:S.lost.length,when:new Date()};
  log(el,`${pl(sets.length,'set')} of identical files, ${pl(extra,'extra copy','extra copies')}, ${fmt(waste)} that could be freed. Every extra copy was compared with the copy that stays, byte for byte.`,sets.length?'bad':'ok');
  sets.slice(0,100).forEach(s=>{log(el,`Set ${s.n}:`);s.files.forEach((x,j)=>log(el,`   ${j?'extra':'KEEP '} ${x.p}${x.n} (${fmt(x.size)})`))});if(sets.length>100)log(el,`…and ${num(sets.length-100)} more sets (all are in the saved list).`);
  if(S.near.length)log(el,`${pl(S.near.length,'group')} of files look like copies of each other (same name apart from “(2)” and the like, same size) but their bytes differ, so they are NOT duplicates and are left alone. They are in the saved list.`);
  if(collide.length)log(el,`${pl(collide.length,'file')} had the same fingerprint as another file but different bytes. They were kept apart.`,'bad');
  if(S.lost.length){log(el,`${pl(S.lost.length,'file')} could not be read or changed while the program was working. They are left out:`,'bad');S.lost.slice(0,50).forEach(x=>log(el,`   ${x.p}${x.n} – ${x.err}`,'bad'));if(S.lost.length>50)log(el,`   …and ${num(S.lost.length-50)} more.`,'bad')}
  offer()};
/* moving the extra copies: nothing is ever deleted; each one goes into the Duplicates folder and keeps its folder path */
const move=async()=>{if(!S.sets.length)return log(el,'Click “Find duplicates” first. There is nothing to move yet.','bad');
  const t=S.opts.tf,jobs=[],SL=SK.list();for(const s of S.sets){s.ok=null;for(const x of s.files.slice(1))if(!/^(Moved|Copied)/.test(x.res||''))jobs.push({x,s})}
  if(!jobs.length)return log(el,'Nothing left to move. Click “Find duplicates” again to check.','ok');const bytes=jobs.reduce((a,j)=>a+j.x.size,0);
  if(!confirm(`Move ${pl(jobs.length,'extra copy','extra copies')} (${fmt(bytes)}) into the folder “${t}” inside “${el.fd.name}”?\n\n• In each set the KEEP copy stays where it is.\n• Each file keeps its folder path inside “${t}”, so it is easy to put back.\n• Nothing is deleted. A file is skipped if it changed after the comparison.`+(SK.mode()=='put'?`\n• A skipped file is moved into “${SK.folder()}”, with a log of why.`:'')))return log(el,'Cancelled. Nothing was changed.');
  if(!await jstart(el))return;el.real=1;
  const keepOK=s=>s.ok||(s.ok=(async()=>{try{const k=s.files[0],f=await k.h.getFile();return f.size===k.size&&f.lastModified===k.t}catch{return false}})());
  const dirs=new Map(),dirFor=p=>{let r=dirs.get(p);if(!r){r=(async()=>{let d=await jdir(el,'A','',el.fd,t),pp=t+'/';for(const s of p.split('/').filter(Boolean)){d=await jdir(el,'A',pp,d,s);pp+=s+'/'}return d})();dirs.set(p,r)}return r};
  let n=0,moved=0,there=0,changed=0,keepBad=0,fail=0,mb=0;log(el,`Moving ${pl(jobs.length,'file')}…`);phase(el);
  await D.pool(jobs,4,async({x,s})=>{const was=x.p+x.n;
    try{if(!await keepOK(s)){keepBad++;x.res='Not moved: the KEEP copy changed or is missing';el.rec.push(`SKIPPED  ${was}  (the KEEP copy ${s.files[0].p}${s.files[0].n} changed or is missing)`);SL.add({n:x.n,p:x.p,d:x.d,h:x.h,why:`the KEEP copy (${s.files[0].p}${s.files[0].n}) changed or is missing, so this copy was not treated as a duplicate`});return}
      const f0=await x.h.getFile();if(f0.size!==x.size||f0.lastModified!==x.t){changed++;x.res='Not moved: the file changed after the comparison';el.rec.push(`SKIPPED  ${was}  (the file changed after the comparison; run Find again)`);SL.add({n:x.n,p:x.p,d:x.d,h:x.h,why:'the file changed after the comparison, so it was not moved as a duplicate'});return}
      const dir=await dirFor(x.p);let name=x.n,note='';const eh=await D.fileOf(dir,name);
      if(eh){if(await D.sameFile(f0,await eh.getFile())){await jop(el,{o:'rm',r:'A',d:x.p,a:x.n,r2:'A',d2:t+'/'+x.p,b:name,s:x.size});await x.d.removeEntry(x.n);there++;mb+=x.size;x.res=`Moved: an identical file was already in ${t}/${x.p}${name}, so only the original was removed`;el.rec.push(`MOVED    ${was}  →  ${t}/${x.p}${name}  (an identical file was already there, so only the original was removed)  [set ${s.n}, same as ${s.files[0].p}${s.files[0].n}]`);return}name=await D.uniqName(dir,x.n);note=`  (name already used, saved as ${name})`}
      else if(await D.exists(dir,name)){name=await D.uniqName(dir,x.n);note=`  (name already used, saved as ${name})`}
      let tail='';await jop(el,{o:'mv',r:'A',d:x.p,a:x.n,r2:'A',d2:t+'/'+x.p,b:name,s:x.size});
      try{if(CFG.noMove||typeof x.h.move!=='function')throw 0;await x.h.move(dir,name)}
      catch{await D.copyChecked(x.h,dir,name);try{await x.d.removeEntry(x.n)}catch(e){tail='  – COPIED, but the original could not be removed: '+(e.message||e);fail++;log(el,was+tail,'bad')}}
      moved++;mb+=x.size;x.res=(tail?'Copied, original NOT removed: ':'Moved to ')+`${t}/${x.p}${name}`;el.rec.push(`${tail?'COPIED  ':'MOVED   '} ${was}  →  ${t}/${x.p}${name}${note}  [set ${s.n}, same as ${s.files[0].p}${s.files[0].n}]${tail}`)}
    catch(e){fail++;x.res='FAILED: '+(e.message||e);log(el,`Problem with ${was}: ${e.message||e}`,'bad');el.rec.push(`FAILED   ${was}  – ${e.message||e}`)}
    finally{pg(el,++n,jobs.length,`Moving file ${num(n)} of ${num(jobs.length)}`);await yld()}},el);
  await skipEnd(el,SK,SL,{root:el.fd,moves:true});
  log(el,`${pl(moved+there,'file')} moved into “${t}” (${fmt(mb)})${there?`, ${there} of them were already there`:''}.${changed?` ${changed} skipped because they changed.`:''}${keepBad?` ${keepBad} skipped because the KEEP copy changed or is missing.`:''}${fail?` ${fail} had problems (see the log).`:''}`,fail?'bad':'ok');
  if(el.stop){log(el,'Stopped. What was already moved stays moved. Click “Find duplicates” again to see what is left.','bad');el.rec.push('STOPPED by the user')}
  else log(el,'Click “Find duplicates” again to check that nothing is left.');
  offer()};
mk(el,`<div class="card"><b>Settings</b><div class="grid"><label class="one">Which copy stays where it is<select class="kp"><option value="clean">Cleanest name (no “(2)” or “Copy”), then shortest<option value="path">First by folder and name (A to Z)<option value="old">The oldest<option value="new">The newest</select></label><label class="one">Move the extra copies into this folder<input class="tf" value="Duplicates"></label><label>Only look at these file types (empty = every file)<input class="ex" placeholder="for example: trc, sor, pdf"></label><label class="ck"><input type="checkbox" class="ne" checked> Ignore empty (0 byte) files</label></div></div>`,
  `<button data-a="sc" class="pri one">Find duplicates</button><button data-a="mv" class="one">Move the extra copies</button><button data-a="c2" class="pri tw" hidden>Compare the folders</button><label class="sv cwl tw" hidden>Copy which files <select class="cw"></select></label><button data-a="k2" class="tw" hidden>Copy the files that are not in both</button>`,{sc:find,mv:move,c2:()=>cmp2(),k2:()=>cpy2()});
jbox(el);
q(el,'.cw').innerHTML=CMPF.WHICH.map(x=>`<option value="${x[0]}">${x[1]}</option>`).join('');   /* starts on Both every time the tab opens; the choice is not remembered */
const SK=skipBox(el,'dupes',{moves:()=>M!=='two'});
el.onfolder=()=>{S=fresh();cache.clear();noPrev(el)};
el.querySelectorAll('.kp,.tf,.ex,.ne').forEach(c=>c.onchange=()=>{if(M==='two'){if(R2){clearR2();log(el,'A setting changed, so the list was cleared. Click “Compare the folders” again.')}}else if(S.stats){S=fresh();noPrev(el);log(el,'A setting changed, so the list was cleared. Click “Find duplicates” again.')}});

/* ===== Task: compare two folders and copy what is not in both (Round 19). The engine is CMPF (compare.js, shared with the Duplicate Finder program); this part is the screen. ===== */
const DE={pool:D.pool,sha256File:D.sha256File,groupIdentical:D.groupIdentical,sameFile:D.sameFile,fileOf:D.fileOf,exists:D.exists,copyChecked:D.copyChecked,extOf:D.extOf};
const D2=[null,null,null],ONE={fd:null},C2=new Map(),KEY2='filetoolkit.dupes';
let R2=null,O2=null,SL2=null,shown=200,tab2=0;
const ui={get stop(){return el.stop},log:(m,c)=>log(el,m,c),phase:()=>phase(el),prog:(v,m,t)=>pg(el,v,m,t),yld,rec:l=>el.rec.push(l),skipped:e=>{SL2&&SL2.add(e)}};
const opts2=()=>{const ex=q(el,'.ex').value.split(/[\s,;]+/).map(s=>s.replace(/^[.*]+/,'').toLowerCase()).filter(Boolean);return{ex:ex.length?new Set(ex):null,exText:ex.join(', '),ne:q(el,'.ne').checked}};
const FOLDER=['Folder 1','Folder 2','The folder for the copies'];
const nest2=async(a,b)=>{try{return !!(await a.resolve(b)||await b.resolve(a))}catch{return false}};
/* the three folders must be separate: not the same, and none inside another (the copies must never be searched, and nothing may be compared with itself) */
async function badPlaces(){const[a,b,c]=D2;
  if(a&&b&&await nest2(a,b))return 'Folder 1 and folder 2 are the same folder, or one is inside the other. Choose two separate folders.';
  for(const[x,w]of[[a,'folder 1'],[b,'folder 2']])if(x&&c&&await nest2(x,c))return `The folder for the copies is the same as ${w}, or one is inside the other. Choose a folder that is outside both.`;
  return ''}
const clearR2=()=>{R2=null;O2=null;shown=200;tab2=0;q(el,'.res2').innerHTML='';noPrev(el)};
q(el,'.pk').closest('.card').insertAdjacentHTML('afterend',`<div class="card tw" hidden><b>Folder 2</b><div class="row"><button class="pk2">Choose folder 2…</button><span class="path2">No folder chosen</span></div></div><div class="card tw" hidden><b>Folder for the copies</b><div class="row"><button class="pk3">Choose the folder for the copies…</button><span class="path3">No folder chosen</span></div><p class="mut small" style="margin:6px 0 0">The files that are only in one folder are copied here. It must be outside folder 1 and folder 2. Folders 1 and 2 are only read.</p></div>`);
el.insertAdjacentHTML('afterbegin',`<div class="card"><div class="row" style="margin-top:0"><label>Task <select class="dmode"><option value="one">Find duplicates inside one folder</option><option value="two">Compare two folders and copy what is not in both</option></select></label></div></div>`);
el.append(Object.assign(document.createElement('div'),{className:'res2'}));
const titleOf=()=>q(el,'.pk').closest('.card').firstElementChild;
const paths=()=>{q(el,'.path').textContent=el.fd?el.fd.name:'No folder chosen';[2,3].forEach(n=>{const d=D2[n-1];q(el,'.path'+n).textContent=d?d.name:'No folder chosen'})};
async function pickN(n){try{const d=await showDirectoryPicker({mode:n===3?'readwrite':'read'}),prev=D2[n-1];D2[n-1]=d;const bad=await badPlaces();
    if(bad){D2[n-1]=prev;return log(el,bad,'bad')}
    if(n===1)el.fd=d;if(n===2)el.f2=d;paths();log(el,FOLDER[n-1]+': '+d.name);C2.clear();if(M==='two')clearR2()}catch(e){if(e.name!=='AbortError')log(el,e.message,'bad')}}
q(el,'.pk').onclick=()=>M==='two'?pickN(1):pick(el);
q(el,'.pk2').onclick=()=>pickN(2);q(el,'.pk3').onclick=()=>pickN(3);
TT.drop.pick(q(el,'.pk2').closest('.card'),q(el,'.pk2'),'folder');TT.drop.pick(q(el,'.pk3').closest('.card'),q(el,'.pk3'),'folder');
/* the two new buttons need only the folders of this task, so they have their own click handler */
['c2','k2'].forEach(k=>{const b=q(el,`[data-a=${k}]`);b.onclick=async()=>{if(!D2[0]||!D2[1])return log(el,'Choose folder 1 and folder 2 first.','bad');el.rec=[];el.real=0;el.jdone=0;el.jr=null;el.act=b.textContent;await guarded(el,()=>(k==='c2'?cmp2:cpy2)());await jend(el);if(el.real)endLog(el)}});
function showMode(){el.querySelectorAll('.one').forEach(c=>c.hidden=M==='two');el.querySelectorAll('.tw').forEach(c=>c.hidden=M!=='two');titleOf().textContent=M==='two'?'Folder 1':'Folder';SK.refresh();paths()}
function setMode(m){if(m===M)return;if(M==='one')ONE.fd=el.fd;M=m;el.fd=m==='two'?D2[0]:ONE.fd;el.f2=m==='two'?D2[1]:null;noPrev(el);showMode();if(m==='two')offer2();else{q(el,'.res2').innerHTML='';offer()};lsSet(KEY2,{...lsGet(KEY2,{}),mode:m})}
q(el,'.dmode').onchange=()=>{const v=q(el,'.dmode').value;if(el.run){q(el,'.dmode').value=M;return log(el,'Wait until the job has finished (or click Stop) before you change the task.','bad')}setMode(v)};
{const m=lsGet(KEY2,{}).mode;if(m==='two'){q(el,'.dmode').value='two';M='two';el.fd=null;showMode()}else showMode()}
async function cmp2(){const[a,b]=D2;
  if(!a||!b)return log(el,'Choose folder 1 and folder 2 first.','bad');
  const bad=await badPlaces();if(bad)return log(el,bad,'bad');
  const o=opts2();clearR2();O2=o;q(el,'.log').textContent='';
  log(el,`Duplicate Finder: comparing “${a.name}” (folder 1) with “${b.name}” (folder 2).`);
  const r=await CMPF.compare(DE,[a,b],{...o,cache:C2},ui);if(!r)throw new Stop();
  R2=r;const st=r.stats;
  log(el,`${pl(st.only1,'file')} only in folder 1 (${fmt(st.only1Bytes)}), ${pl(st.only2,'file')} only in folder 2 (${fmt(st.only2Bytes)}), ${pl(st.bothFiles,'file')} in both.`,st.only1+st.only2?'':'ok');
  if(st.sets)log(el,`${pl(st.sets,'set')} of identical files are in both folders. Each file in a set was compared with the first one, byte for byte.`);
  if(!st.only1&&!st.only2)log(el,'Nothing to copy: every file is in both folders.','ok');
  if(st.collide)log(el,`${pl(st.collide,'file')} had the same fingerprint as a file in the other folder but different bytes. They were kept apart, so they count as only in their own folder.`,'bad');
  if(st.problems)log(el,`${pl(st.problems,'file')} could not be read or changed while the program was working. They are left out (see the list below).`,'bad');
  render2();offer2()}
function render2(){const r=q(el,'.res2'),R=R2;if(!R){r.innerHTML='';return}
  const st=R.stats,N=st.names,all=[...R.only[0],...R.only[1]],done=all.filter(x=>/^Copied/.test(x.res||'')).length;
  r.innerHTML=`<div class="card"><b>Result</b><p style="margin:4px 0"><b>${pl(st.only1,'file')} only in folder 1, ${pl(st.only2,'file')} only in folder 2, ${pl(st.bothFiles,'file')} in both.</b></p>
<p class="mut small" style="margin:2px 0">Folder 1 is “${esc(N[0])}” (${pl(st.looked[0],'file')}) and folder 2 is “${esc(N[1])}” (${pl(st.looked[1],'file')})${st.empty?`; ${pl(st.empty,'empty file')} ignored`:''}. ${pl(st.cand,'file')} had a size that also occurs in the other folder and were read in full (${fmt(st.readBytes)}). Every file found in both was compared byte for byte. Which of the files that are only in one folder get copied is set in “Copy which files”.</p>${done?`<p style="margin:6px 0"><b>${pl(done,'file')} copied.</b> The lists below show what was found before the copy. Click “Compare the folders” again to check.</p>`:''}</div>`;
  const secs=[],more=(total,n)=>total>n?`<div class="row"><button class="more2">Show the next 200</button><span class="mut small">${num(n)} of ${num(total)} shown. The downloaded list has all of them.</span></div>`:'';
  [0,1].forEach(i=>{const a=R.only[i];if(!a.length)return;
    let h=`<span class="mut small">Only in folder ${i+1}, “${esc(N[i])}”: no file with the same bytes is in the other folder.</span><div><table class="cmpt"><tr><th>Folder<th>File name<th class="r">Size<th>Modified<th>What happened`;
    for(const x of a.slice(0,shown))h+=`<tr><td title="${esc(x.p)}">${esc(CMPF.dirOf(x))}<td title="${esc(x.n)}">${esc(x.n)}<td class="r">${fmt(x.size)}<td>${wh(x.t)}<td style="white-space:normal">${esc(x.res||'')}`;
    secs.push({label:`Only in folder ${i+1} (${num(a.length)})`,html:h+'</table></div>'+more(a.length,Math.min(shown,a.length))})});
  if(R.both.length){let h=`<span class="mut small">A file with exactly the same bytes is in the other folder (the name can be different). These files are not copied.</span><div><table class="cmpt"><tr><th>Set<th>Where<th>Folder<th>File name<th class="r">Size<th>Modified`;
    for(const s of R.both.slice(0,shown))s.files.forEach((x,j)=>{h+=`<tr><td>${j?'':s.n}<td>Folder ${x.side}<td title="${esc(x.p)}">${esc(CMPF.dirOf(x))}<td title="${esc(x.n)}">${esc(x.n)}<td class="r">${fmt(x.size)}<td>${wh(x.t)}`});
    secs.push({label:`In both (${num(st.bothFiles)})`,html:h+'</table></div>'+more(R.both.length,Math.min(shown,R.both.length))})}
  if(R.lost.length)secs.push({label:`Could not be read (${num(R.lost.length)})`,html:`<div><table class="cmpt"><tr><th>File<th>Why`+R.lost.slice(0,100).map(x=>`<tr><td>folder ${x.side}: ${esc(CMPF.path(x))}<td style="white-space:normal">${esc(x.err)}`).join('')+'</table></div>'});
  if(secs.length){const card=document.createElement('div');card.className='card rep tt-has-tabs';r.append(card);
    const nodes=secs.map(x=>{const d=document.createElement('div');d.innerHTML=x.html;return d});
    const T=TT.tabs.make(secs.map((x,i)=>({label:x.label,node:nodes[i]})),{label:'Result lists',start:Math.min(tab2||0,secs.length-1),onSelect:i=>{tab2=i}});card.append(T.el)}
  r.querySelectorAll('.more2').forEach(m=>m.onclick=()=>{shown+=200;render2()})}
/* the list that can be saved from the progress card (all of it, however many rows show on screen) */
const sumO=()=>({program:'File Toolkit v'+VER+' – Duplicate Finder',dest:D2[2]?D2[2].name:'',ex:O2.ex,exText:O2.exText,ne:O2.ne});
function offer2(){if(M!=='two'||!R2)return;const R=R2,rw=CMPF.rows(R,wh),all=[...rw.only1,...rw.only2,...rw.both,...rw.lost];
  setPrev(el,'Comparison',CMPF.H,all,{sheets:()=>{const rr=CMPF.rows(R2||R,wh),ap=a=>TT.cols.apply(prevKey(el,{H:CMPF.H}),CMPF.H,a);
      return[...[['Only in folder 1',rr.only1],['Only in folder 2',rr.only2],['In both',rr.both],['Could not be read',rr.lost]].filter(x=>x[1].length).map(([name,a])=>{const oc=ap(a);return{name,H:oc.H,R:oc.R}}),{name:'Summary',H:['Item','Value'],R:CMPF.sumRows(R2||R,sumO())}]},
    text:()=>new Blob(['﻿'+CMPF.text(R2||R,sumO(),wh).join('\r\n')+'\r\n'],{type:'text/plain'})})}
/* copying: folders 1 and 2 are only read; every file that is only in one of them is copied, with its folder path, into the third folder */
async function cpy2(){const R=R2;if(!R)return log(el,'Click “Compare the folders” first.','bad');const[a,b,c]=D2;
  if(!c)return log(el,'Choose the folder for the copies first.','bad');
  const bad=await badPlaces();if(bad)return log(el,bad,'bad');
  const w=q(el,'.cw').value,T=CMPF.toCopy(R,w),list=T.list,other=w==='1'?1:0;
  if(!list.length)return log(el,!T.found?(w==='both'?'Nothing to copy: every file is in both folders.':`Nothing to copy: no file is only in folder ${w}.`+(R.only[other].length?` The ${pl(R.only[other].length,'file')} only in folder ${other+1} ${R.only[other].length===1?'is':'are'} not copied because of your choice in “Copy which files”.`:'')):'Nothing left to copy. Click “Compare the folders” again to check.','ok');
  const bytes=list.reduce((t,x)=>t+x.size,0);
  if(!confirm(`Copy ${pl(list.length,'file')} (${fmt(bytes)}) into the folder “${c.name}”?\n\n• ${CMPF.whichNote(w,[a.name,b.name])}\n• Each file keeps its folder path inside “${c.name}”. If a name is already used there by a file with different contents, (2), (3)… is added.\n• The originals stay where they are and nothing is deleted. Each copy is checked byte for byte.`+(SK.mode()=='put'?`\n• A skipped file is copied into “${SK.folder()}” inside “${c.name}”, with a log of why.`:'')))return log(el,'Cancelled. Nothing was copied.');
  if(!await jstart(el,{C:c}))return;el.real=1;el.rec.push(`Folder for the copies: ${c.name}`,`Copy which files: ${CMPF.whichText(w)}`);
  const left=CMPF.markLeft(R,w);log(el,`Copy which files: ${CMPF.whichText(w)}.`);
  const SL=SK.list();SL2=SL;let r;
  try{r=await CMPF.copy(DE,list,c,{destName:c.name,j:el.jr?{op:op=>jop(el,op),dir:(pp,d,n)=>jdir(el,'C',pp,d,n)}:null},ui)}finally{SL2=null}
  await skipEnd(el,SK,SL,{root:c,moves:false});
  log(el,`${pl(r.copied,'file')} copied into “${c.name}” (${fmt(r.bytes)})${r.there?`; ${r.there} not copied because an identical file was already there`:''}${r.renamed?`; ${r.renamed} got a number added because the name was already used`:''}.${r.changed?` ${r.changed} skipped because they changed.`:''}${r.fail?` ${r.fail} had problems (see the log).`:''}${left?` ${pl(left,'file')} that are only in folder ${w==='1'?2:1} ${left===1?'was':'were'} left alone, as you chose.`:''}`,r.fail?'bad':'ok');
  if(el.stop){log(el,'Stopped. What was already copied stays copied. Click “Compare the folders” again to see what is left.','bad');el.rec.push('STOPPED by the user')}
  else log(el,'Click “Compare the folders” again to check what is left.');
  render2();offer2()}}
