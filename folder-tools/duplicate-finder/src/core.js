/* ===== Duplicate Finder: the parts that read and compare bytes ===== */
const VER='__VER__';
const $=s=>document.querySelector(s),q=(e,s)=>e.querySelector(s),qa=(e,s)=>[...e.querySelectorAll(s)];
const COLL=new Intl.Collator(undefined,{numeric:true,sensitivity:'base'}),coll=(a,b)=>COLL.compare(a,b);
const esc=s=>String(s).replace(/[&<>"]/g,c=>'&#'+c.charCodeAt(0)+';');
const clean=s=>s.replace(/[\\/:*?"<>|\x00-\x1f]/g,'_').replace(/[ .]+$/,'').replace(/^ +/,'');
const extOf=n=>{const i=n.lastIndexOf('.');return i>0?n.slice(i):''};
const lsGet=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))||d}catch{return d}},lsSet=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch{}};
/* give the page a chance to repaint, at most every 25 ms (a message channel, because timers are slowed right down in a background tab) */
const yld=(()=>{let last=performance.now();return async()=>{if(performance.now()-last<25)return;await new Promise(r=>{const c=new MessageChannel();c.port1.onmessage=()=>{c.port1.close();r()};c.port2.postMessage(0)});last=performance.now()}})();
async function pool(list,n,fn,P){let i=0;const run=async()=>{for(;;){if(P&&P.stop)return;const k=i++;if(k>=list.length)return;await fn(list[k],k)}};await Promise.all(Array.from({length:Math.max(1,Math.min(n,list.length))},run))}
const pl=(n,w,w2)=>`${n.toLocaleString('en-US')} ${n===1?w:(w2||w+'s')}`;
const fmt=n=>n<1024?n+' B':n<1048576?(n/1024).toFixed(1)+' KB':n<1073741824?(n/1048576).toFixed(1)+' MB':(n/1073741824).toFixed(2)+' GB';
const dl=(n,t,type)=>{const a=document.createElement('a');a.href=URL.createObjectURL(t instanceof Blob?t:new Blob([t],{type:type||(n.endsWith('.csv')?'text/csv':'text/plain')}));a.download=n;document.body.append(a);a.click();a.remove()};
const stamp=()=>{const d=new Date(),z=n=>String(n).padStart(2,'0');return`${d.getFullYear()}-${z(d.getMonth()+1)}-${z(d.getDate())}_${z(d.getHours())}${z(d.getMinutes())}${z(d.getSeconds())}`};
const when=t=>{const d=new Date(t),z=n=>String(n).padStart(2,'0');return`${d.getFullYear()}-${z(d.getMonth()+1)}-${z(d.getDate())} ${z(d.getHours())}:${z(d.getMinutes())}`};
const left=s=>{s=Math.round(s);return s<90?`about ${s} s left`:s<5400?`about ${Math.round(s/60)} min left`:`about ${Math.floor(s/3600)} h ${Math.round(s%3600/60)} min left`};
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
