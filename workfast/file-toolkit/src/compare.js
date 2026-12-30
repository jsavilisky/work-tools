/* ===== Compare two folders (Round 19). One engine, used by BOTH the Duplicate Finder program and the Duplicate Finder tab of File Toolkit.
   build.py of each program puts this file into the page. It needs the byte-for-byte engine of the program it sits in (D, see below) and knows nothing about the screen (ui).
   What it does: looks at every file in folder 1 and folder 2 (sub-folders too) and sorts them into
     - files that are IN BOTH (the same bytes exist on the other side, whatever the name), and
     - files that are ONLY IN ONE folder.
   Then it can copy the files that are only in one folder into a third folder, keeping each file's sub-folder path. Round 20: the person chooses which of the two sets is copied (only in folder 1, only in folder 2, or both).
   Nothing is ever moved or deleted. Folders 1 and 2 are only read.
   D  = {pool, sha256File, groupIdentical, sameFile, fileOf, exists, copyChecked, extOf}   (the program's own byte-for-byte functions)
   ui = {get stop(), log(msg,cls), phase(), prog(v,max,text), yld(), rec(line), skipped(item)}  ===== */
const CMPF=(()=>{
const num=n=>n.toLocaleString('en-US'),pl=(n,w,w2)=>`${num(n)} ${n===1?w:(w2||w+'s')}`;
const fmt=n=>n<1024?n+' B':n<1048576?(n/1024).toFixed(1)+' KB':n<1073741824?(n/1048576).toFixed(1)+' MB':(n/1073741824).toFixed(2)+' GB';
const COLL=new Intl.Collator(undefined,{numeric:true,sensitivity:'base'}),coll=(a,b)=>COLL.compare(a,b);
const path=x=>x.p+x.n,dirOf=x=>x.p.replace(/\/$/,'')||'(main folder)';
const numbered=(D,n,k)=>{if(k<2)return n;const e=D.extOf(n),b=n.slice(0,n.length-e.length);return`${b} (${k})${e}`};

/* ---- step 1 to 4: what is in both, what is only in one ---- */
async function compare(D,dirs,o,ui){
  const all=[],bad=[];
  ui.log('Step 1 of 4: listing the files…');
  for(let s=0;s<2;s++){let n=0;const w=async(d,p)=>{for await(const[name,h]of d.entries()){if(ui.stop)return;
      if(h.kind==='directory')await w(h,p+name+'/');
      else{if(o.ex&&!o.ex.has(D.extOf(name).slice(1).toLowerCase()))continue;all.push({d,n:name,h,p,side:s+1});if(++n%200===0){ui.prog(0,1,`Step 1 of 4: listing the files… ${num(all.length)}`);await ui.yld()}}}};
    await w(dirs[s],'');if(ui.stop)return null}
  const looked=[all.filter(x=>x.side===1).length,all.filter(x=>x.side===2).length];
  ui.log(`${pl(looked[0],'file')} in folder 1 and ${pl(looked[1],'file')} in folder 2${o.ex?` (only ${o.exText})`:''}.`);
  /* sizes */
  ui.log('Step 2 of 4: reading the file sizes…');ui.phase();let k=0;
  await D.pool(all,6,async x=>{try{const f=await x.h.getFile();x.size=f.size;x.t=f.lastModified}catch(e){x.err=e.message||String(e);bad.push(x)}if(++k%100===0||k===all.length){ui.prog(k,all.length,`Step 2 of 4: ${num(k)} of ${num(all.length)} files`);await ui.yld()}},ui);
  if(ui.stop)return null;
  /* a file can only have a twin if the OTHER folder has a file of the same size: the rest are not read at all */
  const by=new Map();let empty=0;
  for(const x of all){if(x.err)continue;if(x.size===0&&o.ne){empty++;x.ignored=true;continue}
    let g=by.get(x.size);if(!g)by.set(x.size,g=[[],[]]);g[x.side-1].push(x)}
  const cand=[];for(const g of by.values())if(g[0].length&&g[1].length)cand.push(...g[0],...g[1]);
  const candSet=new Set(cand),tot=cand.reduce((a,x)=>a+x.size,0);
  ui.log(`${pl(cand.length,'file')} have a size that also occurs in the other folder (${fmt(tot)} to read). The rest cannot have a twin in the other folder and are not read at all.`);
  /* fingerprints of the whole file */
  ui.log('Step 3 of 4: fingerprinting (SHA-256 of the whole file, however big)…');ui.phase();let nb=0,nf=0,fresh=0;
  const t3=()=>`Step 3 of 4: ${num(nf)} of ${num(cand.length)} files, ${fmt(nb)} of ${fmt(tot)}`;
  await D.pool(cand,6,async x=>{try{const key=x.side+'|'+x.p+x.n,c=o.cache&&o.cache.get(key);
      if(c&&c.size===x.size&&c.t===x.t){x.hash=c.hash;nb+=x.size}
      else{const f=await x.h.getFile();if(f.size!==x.size||f.lastModified!==x.t)throw Error('the file changed while the program was working');
        x.hash=await D.sha256File(f,n=>{nb+=n;ui.prog(nb,tot,t3())});o.cache&&o.cache.set(key,{size:x.size,t:x.t,hash:x.hash});fresh++}}
    catch(e){x.err=e.message||String(e);bad.push(x)}
    nf++;ui.prog(nb,tot,t3());await ui.yld()},ui);
  if(ui.stop)return null;
  const bh=new Map();for(const x of cand){if(x.err)continue;const key=x.size+'|'+x.hash;(bh.get(key)||bh.set(key,[]).get(key)).push(x)}
  const HG=[...bh.values()].filter(g=>g.some(x=>x.side===1)&&g.some(x=>x.side===2));
  /* every file that looks the same is compared with the first one of its group, byte for byte */
  const cmp=HG.reduce((a,g)=>a+g.reduce((b,x)=>b+x.size,0),0);
  ui.log(`Step 4 of 4: comparing the files that look the same, byte for byte (${pl(HG.length,'candidate set')}, ${fmt(cmp)})…`);ui.phase();
  let cb=0,cs=0;const both=[],collide=[],inBoth=new Set(),t4=()=>`Step 4 of 4: ${num(cs)} of ${num(HG.length)} sets, ${fmt(cb)} of ${fmt(cmp)}`;
  await D.pool(HG,4,async g=>{g.sort((a,b)=>a.side-b.side||coll(path(a),path(b)));const ok=[];
    for(const x of g){try{const f=await x.h.getFile();if(f.size!==x.size||f.lastModified!==x.t){x.err='the file changed while the program was working';bad.push(x);continue}x.f=f;ok.push(x)}catch(e){x.err=e.message||String(e);bad.push(x)}}
    ok.forEach((x,i)=>x.rk=i);
    if(ok.length>1){const r=await D.groupIdentical(ok,n=>{cb+=n;ui.prog(cb,cmp,t4())});
      for(const c of r.classes){if(c.some(x=>x.side===1)&&c.some(x=>x.side===2)){both.push({files:c,hash:c[0].hash,size:c[0].size});c.forEach(x=>inBoth.add(x))}else if(r.classes.length>1)collide.push(c[0])}
      for(const l of r.lost){l.x.err=l.why;bad.push(l.x)}}
    for(const x of g)x.f=null;
    cs++;ui.prog(cb,cmp,t4());await ui.yld()},ui);
  if(ui.stop)return null;
  both.sort((a,b)=>coll(path(a.files[0]),path(b.files[0])));both.forEach((s,i)=>s.n=i+1);
  const lostSet=new Set(bad),only=[[],[]];
  for(const x of all){if(x.ignored||lostSet.has(x)||x.err||inBoth.has(x))continue;
    if(!candSet.has(x))x.how='No file of this size in the other folder';
    else{const g=bh.get(x.size+'|'+x.hash)||[];x.how=g.some(y=>y.side!==x.side)?'Same size and SHA-256 as a file in the other folder, but the bytes are not identical':'Same size as a file in the other folder, but a different SHA-256'}
    only[x.side-1].push(x)}
  only.forEach(a=>a.sort((a,b)=>coll(path(a),path(b))));
  for(const s of both)s.files.forEach(x=>{const o2=s.files.find(y=>y.side!==x.side);x.how='Identical, byte for byte, to '+(o2?`“${path(o2)}” in folder ${o2.side}`:'a file in the other folder')});
  const lost=[...lostSet].sort((a,b)=>a.side-b.side||coll(path(a),path(b)));
  const sum=a=>a.reduce((t,x)=>t+x.size,0);
  const stats={names:[dirs[0].name,dirs[1].name],looked,empty,cand:cand.length,readBytes:tot,fresh,sets:both.length,bothFiles:inBoth.size,
    only1:only[0].length,only2:only[1].length,only1Bytes:sum(only[0]),only2Bytes:sum(only[1]),collide:collide.length,problems:lost.length,when:new Date()};
  return{only,both,lost,stats}}

/* ---- copying the files that are only in one folder into a third folder ---- */
async function copy(D,list,dest,o,ui){
  /* the name each file will get is worked out first, in a fixed order, so the result does not depend on which copy finishes first */
  const keyOf=(x,k)=>(x.p+numbered(D,x.n,k)).toLowerCase(),taken=new Set();
  const jobs=list.slice().sort((a,b)=>coll(path(a),path(b))||a.side-b.side);
  for(const x of jobs){let k=1;while(taken.has(keyOf(x,k)))k++;taken.add(keyOf(x,k));x.k=k}
  const dirs=new Map(),dirFor=p=>{let r=dirs.get(p);if(!r){r=(async()=>{let d=dest,pp='';for(const s of p.split('/').filter(Boolean)){d=o.j?await o.j.dir(pp,d,s):await d.getDirectoryHandle(s,{create:true});pp+=s+'/'}return d})();dirs.set(p,r)}return r};
  const dn=o.destName,side=x=>`folder ${x.side}`;
  let n=0,copied=0,there=0,renamed=0,changed=0,fail=0,bytes=0;
  ui.log(`Copying ${pl(jobs.length,'file')}…`);ui.phase();
  await D.pool(jobs,4,async x=>{const was=`${side(x)}: ${path(x)}`;
    try{const f0=await x.h.getFile();
      if(f0.size!==x.size||f0.lastModified!==x.t){changed++;x.res='Not copied: the file changed after the comparison';ui.rec(`SKIPPED  ${was}  (the file changed after the comparison; compare again)`);ui.skipped({n:x.n,p:x.p,d:x.d,h:x.h,why:'the file changed after the comparison, so it was not copied'});return}
      const dir=await dirFor(x.p);let k=x.k,name,already=false;
      for(;;){name=numbered(D,x.n,k);const eh=await D.fileOf(dir,name);
        if(!eh){if(!await D.exists(dir,name))break}                                   /* free (a folder with that name counts as taken) */
        else if(await D.sameFile(f0,await eh.getFile())){already=true;break}          /* the very same bytes are already there */
        k++;while(taken.has(keyOf(x,k)))k++;taken.add(keyOf(x,k))}                    /* taken by something else: the next number */
      const to=`${dn}/${x.p}${name}`;
      if(already){there++;x.res=`Not copied: an identical file is already in ${to}`;ui.rec(`ALREADY  ${was}  →  ${to}  (an identical file was already there)`);return}
      if(o.j)await o.j.op({o:'cp',r2:'C',d2:x.p,b:name,s:x.size});
      await D.copyChecked(x.h,dir,name);
      copied++;bytes+=x.size;const clash=name!==x.n;if(clash)renamed++;
      x.res=`Copied to ${to}`+(clash?' (the name was already used, so a number was added)':'');ui.rec(`COPIED   ${was}  →  ${to}${clash?'  (name already used, saved as '+name+')':''}`)}
    catch(e){fail++;x.res='FAILED: '+(e.message||e);ui.log(`Problem with ${was}: ${e.message||e}`,'bad');ui.rec(`FAILED   ${was}  – ${e.message||e}`)}
    finally{ui.prog(++n,jobs.length,`${num(n)} of ${num(jobs.length)} files`);await ui.yld()}},ui);
  return{total:jobs.length,copied,there,renamed,changed,fail,bytes}}

/* ---- which files get copied (Round 20): the files only in folder 1, the files only in folder 2, or both. The comparison always shows everything; only the copy is limited ---- */
const WHICH=[['both','Both: the files only in folder 1 and in folder 2'],['1','Only the files that are only in folder 1'],['2','Only the files that are only in folder 2']];
const whichSides=w=>w==='1'?[1]:w==='2'?[2]:[1,2];
const whichText=w=>(WHICH.find(x=>x[0]===w)||WHICH[0])[1];
const DONE=/^(Copied|Not copied: an identical)/;
/* what is still to copy for this choice: the chosen side(s), without the files that were already copied (or already there) in an earlier run */
function toCopy(R,w){const s=whichSides(w),list=[];let found=0;
  [0,1].forEach(i=>{if(!s.includes(i+1))return;found+=R.only[i].length;list.push(...R.only[i].filter(x=>!DONE.test(x.res||'')))});
  return{list,found,sides:s}}
/* the line of the question before copying that says which files these are (N = the two folder names) */
const whichNote=(w,N)=>w==='1'?`These are the files that are only in folder 1 (“${N[0]}”), as chosen in “Copy which files”. The files that are only in folder 2 and the files that are in both folders are not copied.`
  :w==='2'?`These are the files that are only in folder 2 (“${N[1]}”), as chosen in “Copy which files”. The files that are only in folder 1 and the files that are in both folders are not copied.`
  :`These are the files that are only in folder 1 (“${N[0]}”) or only in folder 2 (“${N[1]}”). Files that are in both folders are not copied.`;
/* the files of the side that was not chosen are marked, so the saved list says why they were not copied; a later copy with another choice copies them */
function markLeft(R,w){const s=whichSides(w);let n=0;
  [0,1].forEach(i=>{if(s.includes(i+1))return;R.only[i].forEach(x=>{if(!DONE.test(x.res||'')){x.res=`Not copied: you chose to copy only the files that are only in folder ${w}`;n++}})});return n}

/* ---- the lists that can be saved (all of them, however many show on screen) ---- */
const H=['Where','Set','Folder','File name','Size (bytes)','Modified','SHA-256 (whole file)','How it was decided','What happened'];
function rows(R,when){const r=(where,x,set)=>[where,set||'',dirOf(x),x.n,x.size==null?'':x.size,x.t?when(x.t):'',x.hash||'',x.how||'',x.res||''];
  return{only1:R.only[0].map(x=>r('Only in folder 1',x)),only2:R.only[1].map(x=>r('Only in folder 2',x)),
    both:R.both.flatMap(s=>s.files.map(x=>r(`In both (folder ${x.side})`,x,s.n))),
    lost:R.lost.map(x=>{const y=r(`Could not be read (folder ${x.side})`,x);y[7]=x.err||'';return y})}}
function sumRows(R,o){const t=R.stats;return[['Program',o.program],['Date',new Date(t.when).toLocaleString()],['Folder 1',t.names[0]],['Folder 2',t.names[1]],['Folder for the copies',o.dest||'(not chosen)'],['File types',o.ex?o.exText:'all'],['Empty files',o.ne?'ignored':'included'],
  ['Files looked at in folder 1',t.looked[0]],['Files looked at in folder 2',t.looked[1]],['Empty files ignored',t.empty],['Files with a size that also occurs in the other folder (read in full)',t.cand],['Bytes read',t.readBytes],
  ['Files only in folder 1',t.only1],['Bytes only in folder 1',t.only1Bytes],['Files only in folder 2',t.only2],['Bytes only in folder 2',t.only2Bytes],['Files in both folders',t.bothFiles],['Sets of identical files that are in both',t.sets],['Files that could not be read',t.problems],
  ['How they were compared','A file is in both when a file with exactly the same bytes is in the other folder, whatever its name. Same size, then SHA-256 of the whole file, then every byte compared']]}
function text(R,o,when){const t=R.stats,L=[o.program.toUpperCase()+' – folder comparison','Folder 1: '+t.names[0],'Folder 2: '+t.names[1],'Date: '+new Date(t.when).toLocaleString(),
  `${pl(t.only1,'file')} only in folder 1 (${fmt(t.only1Bytes)}), ${pl(t.only2,'file')} only in folder 2 (${fmt(t.only2Bytes)}), ${pl(t.bothFiles,'file')} in both.`,'A file is in both when a file with exactly the same bytes (compared byte for byte) is in the other folder, whatever its name.',''];
  const sec=(title,a)=>{if(!a.length)return;L.push(title+' ('+a.length+')');a.forEach(x=>L.push(`   ${path(x)}  (${fmt(x.size)}, ${when(x.t)})${x.res?'  – '+x.res:''}`));L.push('')};
  sec('ONLY IN FOLDER 1',R.only[0]);sec('ONLY IN FOLDER 2',R.only[1]);
  if(R.both.length){L.push('IN BOTH ('+R.both.length+' sets)','');R.both.forEach(s=>{L.push(`Set ${s.n}  (${fmt(s.size)} each, SHA-256 ${s.hash})`);s.files.forEach(x=>L.push(`   folder ${x.side}  ${path(x)}  (${when(x.t)})`));L.push('')})}
  if(R.lost.length){L.push('COULD NOT BE READ ('+R.lost.length+')');R.lost.forEach(x=>L.push(`   folder ${x.side}  ${path(x)}  – ${x.err}`));L.push('')}
  return L}
return{compare,copy,WHICH,whichSides,whichText,whichNote,toCopy,markLeft,H,rows,sumRows,text,dirOf,path,pl,fmt,coll}})();
