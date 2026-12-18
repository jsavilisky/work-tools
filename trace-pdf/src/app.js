/* ===== The program: choose folders, make a PDF next to every .sor and .trc file ===== */
const VER='%%VER%%',TITLE='%%TITLE%%';
const $=s=>document.querySelector(s),q=(e,s)=>e.querySelector(s),qa=(e,s)=>[...e.querySelectorAll(s)];
const COLL=new Intl.Collator(undefined,{numeric:true,sensitivity:'base'}),coll=(a,b)=>COLL.compare(a,b);
const esc=s=>String(s).replace(/[&<>"]/g,c=>'&#'+c.charCodeAt(0)+';');
const clean=s=>s.replace(/[\\/:*?"<>|\x00-\x1f]/g,'_').replace(/[ .]+$/,'').replace(/^ +/,'');
const extOf=n=>{const i=n.lastIndexOf('.');return i>0?n.slice(i):''};
const baseOf=n=>{const i=n.lastIndexOf('.');return i>0?n.slice(0,i):n};
const lsGet=(k,d)=>{try{const v=JSON.parse(localStorage.getItem(k));return v==null?d:v}catch{return d}},lsSet=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch{}};
/* give the page a chance to repaint, at most every 25 ms (a message channel, because timers are slowed right down in a background tab) */
const yld=(()=>{let last=performance.now();return async()=>{if(performance.now()-last<25)return;await new Promise(r=>{const c=new MessageChannel();c.port1.onmessage=()=>{c.port1.close();r()};c.port2.postMessage(0)});last=performance.now()}})();
async function pool(list,n,fn,P){let i=0;const run=async()=>{for(;;){if(P&&P.stop)return;const k=i++;if(k>=list.length)return;await fn(list[k],k)}};await Promise.all(Array.from({length:Math.max(1,Math.min(n,list.length))},run))}
const pl=(n,w,w2)=>`${n.toLocaleString('en-US')} ${n===1?w:(w2||w+'s')}`;
const dl=(n,t,type)=>{const a=document.createElement('a');a.href=URL.createObjectURL(t instanceof Blob?t:new Blob([t],{type:type||(n.endsWith('.csv')?'text/csv':'text/plain')}));a.download=n;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),20000)};
const left=s=>{s=Math.round(s);return s<90?`about ${s} s left`:s<5400?`about ${Math.round(s/60)} min left`:`about ${Math.floor(s/3600)} h ${Math.round(s%3600/60)} min left`};
const b64=id=>{const t=atob($('#'+id).textContent.trim()),u=new Uint8Array(t.length);for(let i=0;i<t.length;i++)u[i]=t.charCodeAt(i);return new Blob([u],{type:'text/javascript'})};
let PJ,PWK;async function pdfjs(){if(!PJ){PJ=await import(URL.createObjectURL(b64('pl')));PJ.GlobalWorkerOptions.workerSrc=URL.createObjectURL(b64('pw'));try{PWK=new PJ.PDFWorker()}catch{PWK=null}}return PJ}
async function pdflib(){if(!window.PDFLib)await new Promise((r,j)=>{const e=document.createElement('script');e.src=URL.createObjectURL(b64('pf'));e.onload=r;e.onerror=j;document.head.append(e)});return PDFLib}

/* every trace file under a folder: {d (its folder), n (name), h (file handle), p (path inside the chosen folder), e (sor or trc)} */
async function scan(root,exts){const out=[];let other=0;
  const w=async(d,p)=>{for await(const[n,h]of d.entries()){if(h.kind==='directory')await w(h,p+n+'/');
    else{const e=extOf(n).slice(1).toLowerCase();if(exts.has(e))out.push({d,n,h,p,e});else other++}}};
  await w(root,'');out.sort((a,b)=>coll(a.p+a.n,b.p+b.n));return{files:out,other}}

/* ---- remembered settings ---- */
const KEY='tpdf.exfo.set';   /* the same name the EXFO Look 1.0 used, so what you had set there is kept */
const DEF={sor:true,trc:true,inc:{general:true,locations:true,results:true,graph:true,markers:true,events:true,limits:true,params:true},
 mode:'file',use:{SpliceLoss:true,ConnectorLoss:true,SpanOrl:true,Reflectance:false,SpanLoss:false},own:{SpliceLoss:'0.15',ConnectorLoss:'0.5',SpanOrl:'15',Reflectance:'',SpanLoss:''},
 name:'same',exist:'skip',log:true};
const SET=(()=>{const s=lsGet(KEY,{});return{...DEF,...s,inc:{...DEF.inc,...(s.inc||{})},use:{...DEF.use,...(s.use||{})},own:{...DEF.own,...(s.own||{})}}})();
const keep=()=>lsSet(KEY,SET);
const INC=[['general','General information (names, dates, IDs)'],['locations','Locations and the instrument'],['results','Results (span length, loss, ORL)'],['graph','The graph'],['markers','Markers'],['events','The event table'],['limits','Pass/Fail limits'],['params','Test parameters and settings']];
const LIMS=[['SpliceLoss','Splice loss','dB'],['ConnectorLoss','Connector loss','dB'],['SpanOrl','Span ORL','dB'],['Reflectance','Reflectance','dB'],['SpanLoss','Span loss','dB']];

/* ---- the page ---- */
const RUN={stop:0,busy:0};let srcs=[],ROWS=[],RINFO=null,cur='set',PV=null;
const main=$('#main'),tabsEl=$('#tabs');
main.innerHTML=`
<section id="pSet" class="pane" role="tabpanel" aria-labelledby="tabset">
 <div class="tt-panelhead"><div class="lead" style="margin:0"><h2>Settings</h2><p>Add the folders with your trace files, check the choices (they already have sensible defaults) and make the PDFs. Each PDF is saved next to its trace file. The answers show on the <b>Results</b> tab.</p></div><span class="rfhost"></span></div>
 <div class="card"><div class="chead"><h3>Folders with trace files</h3></div>
  <p class="hint">Add every folder that holds .sor or .trc files. The folders inside them are searched too. A trace file is only read, never changed. Chrome or Edge will ask you to allow changes to the folder, because the PDFs are saved in it.</p>
  <div class="row"><button class="pri addSrc">Add a folder…</button><button class="clrSrc">Remove all</button></div><div class="srcList"></div><p class="mut found" role="status"></p></div>
 <div class="card"><div class="chead"><h3>Trace files to use</h3></div>
  <div class="fl"><label class="ck"><input type="checkbox" class="tSor"> .sor files</label><label class="ck"><input type="checkbox" class="tTrc"> .trc files</label></div></div>
 <div class="card"><div class="chead"><h3>What goes in each PDF</h3></div>
  <div class="fl incList"></div><p class="help hint" style="margin-top:8px">A trace file that holds more than one trace gets pages for each trace.</p></div>
 <div class="card"><div class="chead"><h3>Pass or Fail</h3></div>
  <div class="fields">
   <div class="fld"><label class="lab" for="fMode">Which limits to use</label><select id="fMode" class="mode"><option value="file">The limits stored in each trace file</option><option value="own">My own limits (typed below)</option><option value="none">Do not judge Pass or Fail</option></select></div>
   <div class="fld lmwrap"><label class="lab">Judge by these limits</label><div class="lims limgrid"></div><p class="help limHelp"></p><p class="err limErr" hidden></p></div>
  </div></div>
 <div class="card"><div class="chead"><h3>The PDFs</h3></div>
  <div class="fields">
   <div class="fld"><label class="lab" for="fName">Name of each PDF</label><select id="fName" class="pname"><option value="same">Same as the trace file (report.sor becomes report.pdf)</option><option value="type">Keep the file type (report.sor becomes report.sor.pdf)</option></select><p class="help">If a .sor and a .trc file in one folder share a name, both PDFs keep the file type so neither is lost.</p></div>
   <div class="fld"><label class="lab" for="fExist">If a PDF with that name is already there</label><select id="fExist" class="pexist"><option value="skip">Leave it alone and list it</option><option value="number">Keep both: add (2), (3)… to the new name</option></select><p class="help">A PDF that is already there is never replaced.</p></div>
  </div></div>
 <div class="card"><div class="chead"><h3>Saved files</h3></div>
  <div class="nmhost"></div>
  <div class="row"><label class="ck"><input type="checkbox" class="logck"> Also save a log file when the PDFs are made</label></div></div>
 <div class="go"><button class="pri big goBtn">Make the PDFs</button><button class="pvBtn">Preview the first PDF</button><button class="stop" hidden>Stop</button><div class="prog"><progress value="0" max="1" hidden></progress><div class="stat" role="status"></div></div></div>
 <div class="card pvcard" hidden><div class="chead"><h3>Preview</h3></div><p class="pv-cap pvCap"></p><div class="pvbox"><canvas class="pvCanvas" role="img" aria-label="The first page of the PDF"></canvas></div><div class="pvnav"><button class="pvPrev">Previous page</button><span class="pvPg"></span><button class="pvNext">Next page</button></div></div>
 <details class="dt"><summary>Details of what the program did</summary><div class="log" role="log"></div></details>
</section>
<section id="pRes" class="pane" role="tabpanel" aria-labelledby="tabres" hidden></section>`;
const TABS=[['set','Settings'],['res','Results']];
tabsEl.setAttribute('role','tablist');
TABS.forEach(([id,name],i)=>{const b=document.createElement('button');b.type='button';b.id='tab'+id;b.dataset.t=id;b.setAttribute('role','tab');b.innerHTML=`<span class="n">${i+1}</span><span class="tl">${name}</span>${id==='res'?'<span class="dot" hidden title="Results are ready"></span>':''}`;b.onclick=()=>show(id);
  b.onkeydown=e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();const o=TABS[(i+1)%2][0];show(o);$('#tab'+o).focus()}};tabsEl.append(b)});
function show(id){cur=id;qa(tabsEl,'button').forEach(b=>{const on=b.dataset.t===id;b.classList.toggle('on',on);b.setAttribute('aria-selected',on?'true':'false');b.tabIndex=on?0:-1});$('#pSet').hidden=id!=='set';$('#pRes').hidden=id!=='res';window.scrollTo(0,0)}
const S=s=>q($('#pSet'),s);

/* ---- saved-file names ---- */
const nbTable=TT.name.box({key:'table',label:'Name for the saved results',def:'TraceToPDF_{datetime}',ext:'.xlsx'});
const nbLog=TT.name.box({key:'log',label:'Name for the log file',def:'TraceToPDF_{datetime}',ext:'.log.txt'});
S('.nmhost').append(nbTable.el,nbLog.el);
const logLine=(m,c='')=>{const d=S('.log'),p=document.createElement('div');p.className=c;p.textContent=m;d.append(p);while(d.childElementCount>600)d.firstChild.remove();d.scrollTop=d.scrollHeight};
const setProg=(v,max,t,t0)=>{const p=S('progress');p.hidden=false;p.max=max||1;p.value=v;let e='';if(max>1&&v>0&&v<max){e=' · '+Math.floor(v/max*100)+'%';if(t0&&max>40&&v>=10)e+=' · '+left((performance.now()-t0)/v*(max-v)/1000)}S('.stat').textContent=(t||'')+e};

/* ---- settings fields ---- */
S('.tSor').checked=!!SET.sor;S('.tTrc').checked=!!SET.trc;
S('.mode').value=SET.mode;S('.pname').value=SET.name;S('.pexist').value=SET.exist;S('.logck').checked=SET.log!==false;
{const h=S('.incList');for(const[k,t]of INC){const l=document.createElement('label');l.className='ck';l.innerHTML=`<input type="checkbox" data-k="${k}"> ${esc(t)}`;const c=l.querySelector('input');c.checked=!!SET.inc[k];c.onchange=()=>{SET.inc[k]=c.checked;keep()};h.append(l)}}
{const g=S('.limgrid');for(const[k,t,u]of LIMS){const l=document.createElement('label');l.className='ck';l.innerHTML=`<input type="checkbox" data-k="${k}"> ${esc(t)}`;const c=l.querySelector('input');c.checked=!!SET.use[k];c.onchange=()=>{SET.use[k]=c.checked;keep();limCheck()};
  const n=document.createElement('input');n.type='number';n.step='any';n.className='own';n.dataset.k=k;n.value=SET.own[k];n.setAttribute('aria-label',t+' limit ('+u+')');n.placeholder='limit ('+u+')';n.oninput=()=>{SET.own[k]=n.value;keep();limCheck()};g.append(l,n)}}
function limUi(){const own=S('.mode').value==='own',none=S('.mode').value==='none';S('.lmwrap').hidden=none;qa(S('.limgrid'),'input.own').forEach(n=>n.hidden=!own);S('.limgrid').style.gridTemplateColumns=own?'':'1fr';
  S('.limHelp').textContent=own?'A trace fails when one of the ticked limits is broken. Leave a number empty to skip that limit.':'The limit for each is read from the trace file. A trace file that has none for a ticked item is not judged on it. Pass means none of the ticked limits is broken.';limCheck()}
function limCheck(){const own=S('.mode').value==='own';let bad='';if(own)for(const[k,t]of LIMS){const v=S('.own[data-k='+k+']').value.trim();if(SET.use[k]&&v!==''&&!isFinite(+v))bad=t+': type a number, like 0.5.'}
  S('.limErr').hidden=!bad;S('.limErr').textContent=bad;return!bad}
S('.mode').onchange=()=>{SET.mode=S('.mode').value;keep();limUi()};limUi();
S('.pname').onchange=()=>{SET.name=S('.pname').value;keep()};S('.pexist').onchange=()=>{SET.exist=S('.pexist').value;keep()};
S('.logck').onchange=()=>{SET.log=S('.logck').checked;keep()};
S('.tSor').onchange=S('.tTrc').onchange=()=>{SET.sor=S('.tSor').checked;SET.trc=S('.tTrc').checked;keep();drawFound()};
const exts=()=>new Set([SET.sor&&'sor',SET.trc&&'trc'].filter(Boolean));
const limits=()=>({mode:SET.mode,use:{...SET.use},own:{...SET.own}});
const include=()=>({...SET.inc});

/* ---- the folders to look in ---- */
const COUNT=new Map();   // folder name + index -> {sor,trc}
const reset=()=>{ROWS=[];RINFO=null;renderRes();qa(tabsEl,'.dot').forEach(d=>d.hidden=true)};
function drawFound(){const f=S('.found');if(!srcs.length){f.textContent='';return}let s=0,t=0,pend=false;for(const d of srcs){const c=COUNT.get(d);if(!c){pend=true;continue}s+=c.sor;t+=c.trc}
  const parts=[];if(SET.sor)parts.push(pl(s,'.sor file'));if(SET.trc)parts.push(pl(t,'.trc file'));f.textContent=(pend?'Counting the trace files… ':'')+(parts.length?'Found '+parts.join(' and ')+'.':'Tick .sor or .trc above to choose which files to use.')}
async function countSrc(d){try{const r=await scan(d,new Set(['sor','trc']));COUNT.set(d,{sor:r.files.filter(x=>x.e==='sor').length,trc:r.files.filter(x=>x.e==='trc').length})}catch(e){COUNT.set(d,{sor:0,trc:0})}drawFound()}
const drawSrc=()=>{const l=S('.srcList');l.innerHTML='';if(!srcs.length){l.innerHTML='<p class="mut srcNone">No folder added yet. Tap <b>Add a folder…</b>, or drag a folder here.</p>';drawFound();return}
  srcs.forEach((d,i)=>{const r=document.createElement('div');r.className='srcRow';const s=document.createElement('span');s.className='path';s.textContent=d.name;const b=document.createElement('button');b.textContent='Remove';b.className='srcX';b.setAttribute('aria-label','Remove '+d.name);
    b.onclick=()=>{if(RUN.busy)return;srcs.splice(i,1);COUNT.delete(d);reset();drawSrc();logLine('Removed folder: '+d.name)};r.append(s,b);l.append(r)});drawFound()};
const addSrc=S('.addSrc');
addSrc.onclick=async()=>{try{const d=await showDirectoryPicker({mode:'readwrite'});
  for(const s of srcs){if(await s.isSameEntry(d)){logLine(`“${d.name}” is already in the list.`);return}
    if(await s.resolve(d)){logLine(`“${d.name}” is inside “${s.name}”, which is already in the list, so it is searched already.`,'bad');return}
    if(await d.resolve(s)){logLine(`“${s.name}” is inside “${d.name}”. Remove “${s.name}” first, then add “${d.name}”, so no trace file is used twice.`,'bad');return}}
  srcs.push(d);reset();drawSrc();logLine('Added folder: '+d.name);countSrc(d)}catch(e){if(e.name!=='AbortError')logLine(e.message,'bad')}};
TT.drop.pick(addSrc.closest('.card'),addSrc,'folder');
S('.clrSrc').onclick=()=>{if(RUN.busy)return;srcs=[];COUNT.clear();reset();drawSrc();logLine('Removed all folders.')};
drawSrc();

/* ---- what one trace file turns into ---- */
const sayRead=r=>{const n=(r&&r.notes&&r.notes.length)?r.notes.join(' '):'';return n||'This is not a trace file this program can read, or it holds no curve.'};
async function readTrace(x){const f=await x.h.getFile(),buf=await f.arrayBuffer(),r=await TRACE.read(buf,x.n);return r}
function judgeAll(traces){const lim=limits();return traces.map(T=>({T,pf:TRACE.judge(T,lim)}))}
const overall=items=>items.some(i=>i.pf.state==='Fail')?'Fail':items.some(i=>i.pf.state==='Pass')?'Pass':'';
const whyOf=items=>{const out=[];for(const i of items)for(const r of i.pf.reasons)if(out.length<4)out.push(r);const n=items.reduce((a,i)=>a+i.pf.reasons.length,0);return out.join('; ')+(n>out.length?'; and '+(n-out.length)+' more':'')};
async function makePdf(items){const L=await pdflib();return await PDFMAKE.make(L,items,{include:include(),version:VER,program:TITLE})}
const rowOf=(x,o)=>({file:x.n,folder:(srcs.length>1?x.root+'/':'')+x.p.replace(/\/$/,''),pdf:o.pdf||'',res:o.res||'',why:o.why||'',cable:o.cable||'',fiber:o.fiber||'',date:o.date||'',time:o.time||'',span:o.span==null?'':o.span,loss:o.loss==null?'':o.loss,orl:o.orl==null?'':o.orl,events:o.events==null?'':o.events,status:o.status,note:o.note||''});
function infoOf(items){const T=items[0].T,g=T.general,R=T.results;return{cable:g.cableId,fiber:g.fiberId,date:TRACE.dateUS(g.date),time:TRACE.timeUS(g.time),span:R.spanLength==null?'':Math.round(R.spanLength*10)/10,loss:R.spanLoss==null?'':Math.round(R.spanLoss*1000)/1000,orl:R.spanOrl==null?'':Math.round(R.spanOrl*100)/100,events:T.events.length}}

/* ---- Preview: the first trace file, drawn on the page; nothing is saved ---- */
async function preview(){
  if(RUN.busy)return;if(!srcs.length){logLine('Add a folder first.','bad');S('.stat').textContent='Add a folder with trace files first.';S('.addSrc').focus();return}
  if(!exts().size){S('.stat').textContent='Tick .sor or .trc first.';return}if(!limCheck())return;
  RUN.busy=1;S('.pvBtn').disabled=true;S('.goBtn').disabled=true;S('.stat').textContent='Making the preview…';
  try{let x=null;for(const d of srcs){const sc=await scan(d,exts());if(sc.files.length){x=sc.files[0];x.root=d.name;break}}
    if(!x){S('.stat').textContent='There are no trace files in the folders to preview.';return}
    const r=await readTrace(x);if(!r||!r.traces.length){S('.stat').textContent=x.n+': '+sayRead(r);logLine(x.n+': '+sayRead(r),'bad');return}
    const bytes=await makePdf(judgeAll(r.traces)),P=await pdfjs(),doc=await P.getDocument(PWK?{data:bytes.slice(),worker:PWK}:{data:bytes.slice()}).promise;
    if(PV&&PV.doc)try{PV.doc.destroy()}catch{}
    PV={doc,n:doc.numPages,p:1,name:x.n};S('.pvcard').hidden=false;await drawPage();S('.stat').textContent='This is how the PDF for '+x.n+' looks. Nothing was saved.';S('.pvcard').scrollIntoView({block:'nearest',behavior:'smooth'})}
  catch(e){logLine(e.message||String(e),'bad');S('.stat').textContent='Something went wrong: '+(e.message||e)}
  finally{RUN.busy=0;S('.pvBtn').disabled=false;S('.goBtn').disabled=false}}
async function drawPage(){if(!PV)return;const pg=await PV.doc.getPage(PV.p),c=S('.pvCanvas'),dpr=Math.min(2,window.devicePixelRatio||1),vp=pg.getViewport({scale:1.5*dpr});c.width=vp.width;c.height=vp.height;c.style.width=Math.min(612*1.5,vp.width/dpr)+'px';
  await pg.render({canvasContext:c.getContext('2d'),viewport:vp}).promise;S('.pvPg').textContent='Page '+PV.p+' of '+PV.n;S('.pvPrev').disabled=PV.p<=1;S('.pvNext').disabled=PV.p>=PV.n;S('.pvCap').textContent='Made from '+PV.name+' with the settings above.';c.setAttribute('aria-label','Page '+PV.p+' of the PDF made from '+PV.name)}
S('.pvBtn').onclick=preview;S('.pvPrev').onclick=()=>{if(PV&&PV.p>1){PV.p--;drawPage()}};S('.pvNext').onclick=()=>{if(PV&&PV.p<PV.n){PV.p++;drawPage()}};

/* ---- Make the PDFs ---- */
async function run(){
  if(RUN.busy)return;
  if(!srcs.length){logLine('Add at least one folder with trace files first.','bad');S('.stat').textContent='Add at least one folder with trace files first.';S('.addSrc').focus();return}
  if(!exts().size){S('.stat').textContent='Tick .sor or .trc first.';logLine('Tick .sor or .trc first.','bad');return}
  if(!Object.values(SET.inc).some(Boolean)){S('.stat').textContent='Tick at least one thing to put in the PDF.';return}
  if(!limCheck())return;
  RUN.busy=1;RUN.stop=0;S('.goBtn').disabled=true;S('.pvBtn').disabled=true;S('.stop').hidden=false;S('.log').textContent='';S('.stat').textContent='';reset();let wl=null;
  const t0=performance.now(),rows=[];const taken=new Set();let nWriteErr=0,fatal='';
  try{try{wl=await navigator.wakeLock.request('screen')}catch{}
    logLine('Looking through the folders…');const items=[];let other=0;
    for(const d of srcs){const sc=await scan(d,exts());other+=sc.other;for(const x of sc.files){x.root=d.name;items.push(x)}}
    if(!items.length){S('.stat').textContent='There are no trace files in the folders.';logLine('There are no .sor or .trc files in the folders.','bad');return}
    logLine(`${pl(items.length,'trace file')} found. ${pl(other,'other file')} will be left alone.`);
    /* a .sor and a .trc with the same name in one folder would want the same PDF name: both then keep their file type */
    const grp=new Map();for(const x of items){const k=x.root+'/'+x.p+baseOf(x.n).toLowerCase();grp.set(k,(grp.get(k)||0)+1);x.gk=k}
    for(const x of items)x.keepType=SET.name==='type'||grp.get(x.gk)>1;
    let done=0;setProg(0,items.length,'Starting…',t0);
    const exists=async(x,name)=>{try{await x.d.getFileHandle(name);return true}catch(e){if(e.name==='NotFoundError')return false;throw e}};
    await pool(items,3,async x=>{
      if(fatal)return;
      try{
        const base=clean(x.keepType?x.n:baseOf(x.n));let name=base+'.pdf';const tk=n=>x.root+'/'+x.p+n.toLowerCase();
        /* pick a name that is not taken yet; an existing PDF is never replaced */
        let skip=false;
        if(SET.exist==='number'){let k=1;for(;;){const cand=k===1?base+'.pdf':`${base} (${k}).pdf`;if(!taken.has(tk(cand))){taken.add(tk(cand));if(!await exists(x,cand)){name=cand;break}}k++;if(k>999){skip=true;break}}}
        else{if(taken.has(tk(name))||await exists(x,name))skip=true;else taken.add(tk(name))}
        if(skip){rows.push(rowOf(x,{pdf:name,status:'Skipped',note:'a PDF with this name is already there, so it was left alone'}));logLine('SKIPPED   '+x.p+x.n+'  - '+name+' is already there','bad')}
        else{
          let r,why='';try{r=await readTrace(x)}catch(e){r=null;why=e.message||String(e)}
          if(!r||!r.traces.length){const w=why||sayRead(r);rows.push(rowOf(x,{status:'Not readable',note:w}));logLine('UNREADABLE '+x.p+x.n+'  - '+w,'bad')}
          else{
            const its=judgeAll(r.traces),bytes=await makePdf(its),res=overall(its),inf=infoOf(its);let saved=false,werr='';
            try{const fh=await x.d.getFileHandle(name,{create:true}),w=await fh.createWritable();await w.write(bytes);await w.close();saved=true}
            catch(e){nWriteErr++;werr=(e.name==='NotAllowedError'||e.name==='SecurityError')?'the browser did not allow writing in this folder':(e.message||String(e));
              if(e.name==='NotAllowedError'||e.name==='SecurityError'){fatal='The browser does not allow the program to save PDFs in “'+x.root+'”. Remove the folder, add it again and choose Allow when Chrome or Edge asks.';RUN.stop=1}}
            if(saved){rows.push(rowOf(x,{...inf,pdf:name,res,why:whyOf(its),status:'Made',note:its.length>1?pl(its.length,'trace')+' in this file, with pages for each':''}));logLine('MADE      '+x.p+name+(res?'  - '+res:''),res==='Fail'?'bad':'ok')}
            else{rows.push(rowOf(x,{...inf,pdf:name,res,why:whyOf(its),status:'Not saved',note:werr}));logLine('NOT SAVED '+x.p+name+'  - '+werr,'bad')}
          }}
      }catch(e){rows.push(rowOf(x,{status:'Not readable',note:e.message||String(e)}));logLine('ERROR     '+x.p+x.n+'  - '+(e.message||e),'bad')}
      done++;setProg(done,items.length,'Making the PDFs… '+done.toLocaleString('en-US')+' of '+items.length.toLocaleString('en-US'),t0);await yld()},RUN);
    rows.sort((a,b)=>coll(a.folder+'/'+a.file,b.folder+'/'+b.file));
    ROWS=rows;
    RINFO={folders:srcs.map(s=>s.name),types:[...exts()].map(e=>'.'+e),total:items.length,stopped:RUN.stop&&!fatal,fatal,when:new Date(),secs:(performance.now()-t0)/1000,mode:SET.mode,use:{...SET.use},own:{...SET.own},inc:{...SET.inc},naming:SET.name,exist:SET.exist};
    const c=counts(),msg=(fatal?fatal+' ':'')+(RUN.stop&&!fatal?'Stopped. ':'')+`${pl(c.made,'PDF')} made${c.skipped?`, ${c.skipped} left alone (already there)`:''}${c.bad?`, ${c.bad} could not be made`:''}.${c.made?` ${c.pass} Pass, ${c.fail} Fail${c.nj?`, ${c.nj} not judged`:''}.`:''} No trace file was changed.`;
    logLine(msg,fatal||c.bad?'bad':'ok');S('.stat').textContent=msg;renderRes();show('res');
    if(SET.log!==false&&ROWS.length)saveLogFile('Make the PDFs')}
  catch(e){logLine(e.message||String(e),'bad');S('.stat').textContent='Something went wrong: '+(e.message||e)}
  finally{try{wl&&await wl.release()}catch{}RUN.busy=0;S('.goBtn').disabled=false;S('.pvBtn').disabled=false;S('.stop').hidden=true;S('progress').hidden=true}}
S('.goBtn').onclick=run;S('.stop').onclick=()=>{RUN.stop=1;S('.stat').textContent='Stopping after the files being made now…'};
const counts=()=>{const c={made:0,skipped:0,bad:0,pass:0,fail:0,nj:0};for(const r of ROWS){if(r.status==='Made'){c.made++;if(r.res==='Pass')c.pass++;else if(r.res==='Fail')c.fail++;else c.nj++}else if(r.status==='Skipped')c.skipped++;else c.bad++}return c};

/* ---- the Results tab ---- */
const FH=['Trace file','Folder','PDF','Result','Why it failed','Cable ID','Fiber ID','Test date','Test time','Span length (m)','Span loss (dB)','Span ORL (dB)','Events','What happened'];
const FKEY='main';
const cell=(r,i)=>[r.file,r.folder,r.pdf,r.res||(r.status==='Made'?'Not judged':''),r.why,r.cable,r.fiber,r.date,r.time,r.span,r.loss,r.orl,r.events,r.status+(r.note?': '+r.note:'')][i];
const tableRows=()=>ROWS.map(r=>FH.map((_,i)=>cell(r,i)));
const SHOWMAX=500;
function renderRes(){
  const p=$('#pRes');
  if(!RINFO){p.innerHTML=`<div class="tt-panelhead"><div class="lead" style="margin:0"><h2>Results</h2></div></div><div class="card empty"><h3>No results yet</h3><p>Add the folders with your trace files on the <b>Settings</b> tab, then tap <b>Make the PDFs</b>.</p><button class="pri toSet">Go to Settings</button></div>`;q(p,'.toSet').onclick=()=>show('set');return}
  const c=counts(),N=x=>x.toLocaleString('en-US'),cols=TT.cols.show(FKEY,FH),rows=ROWS.slice(0,SHOWMAX);
  const tile=(label,val,sub,cls)=>`<div class="tile${val===0&&cls==='none'?' none':''}"><div class="tl">${label}</div><div class="num">${N(val)}</div><div class="sub">${esc(sub)}</div></div>`;
  const td=(r,i)=>{const v=cell(r,i);if(i===3)return`<td class="l ${v==='Pass'?'res-ok':v==='Fail'?'res-bad':'res-mut'}">${esc(v)}</td>`;if(i===4||i===13)return`<td class="why">${esc(v)}</td>`;return`<td${i<9?' class="l"':''}>${esc(v==null?'':v)}</td>`};
  p.innerHTML=`<div class="tt-panelhead"><div class="lead" style="margin:0"><h2>Results</h2></div></div>
  <div class="sumline"><span class="big"><b>${pl(c.made,'PDF')}</b> made from <b>${pl(RINFO.total,'trace file')}</b></span>${RINFO.stopped?'<span class="chip">Stopped early</span>':''}<span class="chip">${esc(RINFO.folders.join(', '))}</span></div>
  <div class="tiles">${tile('PDFs made',c.made,RINFO.mode==='none'?'Pass or Fail was not judged':`${N(c.pass)} Pass · ${N(c.fail)} Fail${c.nj?' · '+N(c.nj)+' not judged':''}`)}${tile('Left alone',c.skipped,'a PDF with that name was already there','none')}${tile('Could not be made',c.bad,'not readable or not saved','none')}</div>
  ${RINFO.fatal?`<div class="note bad">${esc(RINFO.fatal)}</div>`:''}
  <div class="card"><div class="chead"><h3>Every trace file</h3><span class="sp"></span><span class="colhost"></span></div>
   <div class="tw"><table class="rt"><thead><tr>${cols.map(i=>`<th scope="col" class="${i<9?'l':''}">${esc(FH[i])}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${cols.map(i=>td(r,i)).join('')}</tr>`).join('')}</tbody></table></div>
   ${ROWS.length>SHOWMAX?`<p class="cut">Showing the first ${N(SHOWMAX)} of ${N(ROWS.length)} trace files. The saved Excel, CSV and Text files have all of them.</p>`:''}</div>
  <div class="card"><div class="chead"><h3>Save these results</h3></div><div class="savebar"><button class="pri sx">Excel</button><button class="sc">CSV</button><button class="st">Text</button><span class="sp"></span></div></div>`;
  q(p,'.colhost').append(TT.cols.button({key:FKEY,headers:()=>FH,onChange:()=>renderRes()}));
  q(p,'.sx').onclick=()=>save('xlsx');q(p,'.sc').onclick=()=>save('csv');q(p,'.st').onclick=()=>save('txt');
  qa(tabsEl,'.dot').forEach(d=>d.hidden=false)}

/* ---- saving the results ---- */
const csvText=(H,R)=>new Blob(['\ufeff',[H,...R].map(r=>r.map(v=>{const s=String(v??'');return/[",\r\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s}).join(',')).join('\r\n'),'\r\n'],{type:'text/csv'});
const judgeText=()=>RINFO.mode==='none'?'not judged':(RINFO.mode==='file'?'limits stored in each trace file':'my own limits')+'; judged by: '+(LIMS.filter(([k])=>RINFO.use[k]).map(([k,t])=>t+(RINFO.mode==='own'&&RINFO.own[k]!==''?' '+RINFO.own[k]+' dB':'')).join(', ')||'nothing');
const aboutRows=()=>{const c=counts();return[['Program',TITLE+' v'+VER],['Date',RINFO.when.toLocaleString()],['Folders searched',RINFO.folders.join(', ')],['File types',RINFO.types.join(', ')],['Trace files found',RINFO.total],['PDFs made',c.made],['Pass',c.pass],['Fail',c.fail],['Not judged',c.nj],['Left alone (PDF already there)',c.skipped],['Could not be made',c.bad],['Pass or Fail',judgeText()],['In each PDF',INC.filter(([k])=>RINFO.inc[k]).map(([,t])=>t).join('; ')||'nothing'],['PDF names',RINFO.naming==='same'?'same as the trace file':'file type kept in the name'],['If a PDF was already there',RINFO.exist==='skip'?'left alone':'both kept, (2) (3)… added'],['Time it took',Math.round(RINFO.secs)+' s'],['Trace files',RINFO.stopped?'The run was stopped early. Trace files are only read, never changed.':'Trace files are only read, never changed.']]};
async function save(fmt){
  if(!RINFO||RUN.busy)return;
  try{const name=nbTable.get('.'+fmt),oc=TT.cols.apply(FKEY,FH,tableRows());let blob;logLine('Writing '+name+'…');
    if(fmt==='xlsx'){const wcol=(H,R)=>H.map((h,c)=>Math.min(60,Math.max(10,String(h).length+2,...R.slice(0,200).map(r=>String(r[c]??'').length+1))));blob=TT.xlsx.blob([{name:'Trace PDFs',H:oc.H,R:oc.R,w:wcol(oc.H,oc.R)},{name:'About this run',H:['Item','Value'],R:aboutRows(),w:[34,80]}])}
    else if(fmt==='csv')blob=csvText(oc.H,oc.R);
    else blob=new Blob(['\ufeff'+[TITLE.toUpperCase()+' RESULTS','',...aboutRows().map(r=>r[0]+': '+r[1]),'',oc.H.join('\t'),...oc.R.map(r=>r.join('\t'))].join('\r\n')+'\r\n'],{type:'text/plain'});
    dl(name,blob);logLine(`Saved ${name}. Nothing in your folders was changed.`,'ok')}
  catch(e){logLine(e.message||String(e),'bad')}}
function saveLogFile(action){
  const lines=[TITLE.toUpperCase()+' LOG','Program: '+TITLE+' v'+VER,'Action: '+action,'Date: '+RINFO.when.toLocaleString(),'','Settings:','  Folders searched: '+RINFO.folders.join(', '),'  File types: '+RINFO.types.join(', '),'  Pass or Fail: '+judgeText(),'  In each PDF: '+(INC.filter(([k])=>RINFO.inc[k]).map(([,t])=>t).join('; ')||'nothing'),'  PDF names: '+(RINFO.naming==='same'?'same as the trace file':'file type kept in the name'),'  If a PDF was already there: '+(RINFO.exist==='skip'?'left alone':'both kept, (2) (3)… added'),'',
    ...aboutRows().filter(r=>/^(Trace files found|PDFs made|Pass|Fail|Not judged|Left alone|Could not)/.test(r[0])).map(r=>'  '+r[0]+': '+r[1]),'',
    ...ROWS.map(r=>`${r.status.toUpperCase().padEnd(13)}${(r.folder?r.folder+'/':'')+r.file}${r.pdf?'  ->  '+r.pdf:''}${r.res?'  ['+r.res+']':''}${r.why?'  '+r.why:''}${r.note?'  - '+r.note:''}`),'','Trace files are only read, never changed.'];
  dl(nbLog.get('.log.txt'),new Blob(['\ufeff'+lines.join('\r\n')+'\r\n'],{type:'text/plain'}))}

/* ---- Refresh: start the program over (the saved settings stay) ---- */
async function refresh(){
  if(RUN.busy){if(!await TT.ask('Stop and start over?','The PDFs are still being made. Refresh stops that. Everything you picked here is cleared.','Stop and refresh'))return;RUN.stop=1;await TT.stopped(()=>RUN.busy)}
  srcs=[];COUNT.clear();reset();drawSrc();S('.log').textContent='';S('.stat').textContent='';S('progress').hidden=true;S('.pvcard').hidden=true;if(PV&&PV.doc)try{PV.doc.destroy()}catch{}PV=null;show('set')}
S('.rfhost').append(TT.btn(refresh,'Refresh','Start over: clears the folders and the results. Your saved settings stay.'));

if(!window.showDirectoryPicker){const w=document.createElement('div');w.className='warn';w.textContent='This program needs Google Chrome or Microsoft Edge on a computer. This browser can’t open folders.';document.body.prepend(w)}
renderRes();show('set');
