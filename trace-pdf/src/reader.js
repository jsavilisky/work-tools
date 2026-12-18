/* ===== Trace reader for the PDF programs (Round 14) =====
   Builds on the OTDR file reader (OTDR) that is put in front of this file when the program is built. For every trace in a .sor or .trc file it gives:
   the IDs and test details, the curve (dB at every sample), the event table, the markers, the results, the pass/fail limits, the test parameters and the instrument.
   Anything that is not stored in the file is left empty, and `from` says which blocks were used. Nothing is written. */
const TRACE=(()=>{
const C=299792458;
const {val,sorStd}=OTDR._t;
const kid=(n,name)=>n&&n.k?n.k.find(c=>c.n===name):undefined;
const at=(n,p)=>p.split('/').reduce((a,s)=>a&&kid(a,s),n);
const num=(n,p)=>{const c=at(n,p);let v=c?val(c):undefined;if(Array.isArray(v))v=v[0];return typeof v==='number'&&isFinite(v)?v:null};
const str=(n,p)=>{const c=at(n,p),v=c?val(c):undefined;return typeof v==='string'?v.trim():''};
const rd=(x,d)=>x==null||!isFinite(x)?null:Math.round(x*10**d)/10**d;
const TD=new TextDecoder('windows-1252');
const cstr=(u,p,end)=>{let e=p;while(e<end&&u[e]!==0)e++;return[TD.decode(u.subarray(p,e)).trim(),e+1]};
const LIMITS=[['SpliceLoss','Splice loss (dB)'],['ConnectorLoss','Connector loss (dB)'],['SpanOrl','Span ORL (dB)'],['Reflectance','Reflectance (dB)'],['SpanLoss','Span loss (dB)'],['FiberSectionAttenuation','Fiber section attenuation (dB/km)']];

/* ---- the record tree of the EXFO data: find the containers again (OTDR.read gives only the values) ---- */
async function nativeRoot(u,ext,stdBlocks){
  const {containers,tree}=OTDR._t;let start=-1;
  const magic=p=>{const M='AppReg Format Ex';if(p<0||p+16>u.length)return false;for(let i=0;i<16;i++)if(u[p+i]!==M.charCodeAt(i))return false;return true};
  const find=(from,to)=>{for(let p=from;p+16<=Math.min(to,u.length);p++)if(u[p]===65&&magic(p))return p;return -1};
  if(ext==='trc')start=magic(0)?0:-1;
  else{const b=stdBlocks&&stdBlocks.find(b=>/^ExfoNewProprietaryBlock/.test(b.name));start=b?find(b.off,b.off+b.size):find(0,u.length)}
  if(start<0)return null;
  const cs=await containers(u,start);let last=null;
  for(const c of cs.sort((a,b)=>b.b.length-a.b.length)){try{const t=tree(c.b);if(t&&t.n==='OtdrFile')return t}catch(e){last=e}}
  return null}

/* ---- the standard SOR blocks again, for the curve and the event codes ---- */
function stdParts(u,std){
  const dv=new DataView(u.buffer,u.byteOffset,u.byteLength),B=n=>std.blocks.find(b=>b.name===n),out={};
  const dp=B('DataPts');
  if(dp){try{let p=dp.off+dp.name.length+1;const end=dp.off+dp.size;p+=4;const m=dv.getUint16(p,true);p+=2;if(m>=1){const np=dv.getUint32(p,true);p+=4+2;
    if(np>0&&p+2*np<=end){const v=new Uint16Array(np);let mx=0;for(let i=0;i<np;i++){v[i]=dv.getUint16(p+2*i,true);if(v[i]>mx)mx=v[i]}out.raw=v;out.max=mx}}}catch(e){}}
  const fx=B('FxdParams');
  if(fx){try{let p=fx.off+fx.name.length+1;p+=4+2+2+8;const npw=dv.getUint16(p,true);p+=2;p+=2*npw;out.spacing=dv.getUint32(p,true);p+=4*npw;p+=4*npw;out.ior=dv.getUint32(p,true)/1e5;
    p+=4+2;out.avgs=dv.getUint32(p,true);p+=4;out.avgTime=dv.getUint16(p,true);p+=2;out.range=dv.getUint32(p,true)}catch(e){}}
  const ke=B('KeyEvents');
  if(ke&&std.ior){try{let p=ke.off+ke.name.length+1;const n=dv.getUint16(p,true);p+=2;const ev=[],m=t=>t*1e-4*299.792458/std.ior;
    for(let i=0;i<n;i++){const tot=dv.getUint32(p+2,true),att=dv.getInt16(p+6,true)/1000,loss=dv.getInt16(p+8,true)/1000,refl=dv.getInt32(p+10,true)/1000,code=TD.decode(u.subarray(p+14,p+20));p+=42;const[,e]=cstr(u,p,ke.off+ke.size);p=e;
      ev.push({pos:m(tot),att,loss,refl,code})}
    out.events=ev;out.spanLoss=dv.getInt32(p,true)/1000;out.spanEnd=m(dv.getUint32(p+8,true));out.orl=dv.getUint16(p+12,true)/1000}catch(e){}}
  return out}

/* ---- the event table ---- */
const lab=(first,e)=>first?'First Connector':e.refl!=null?'Reflective':(e.loss!=null&&e.loss<0)?'Positive':'Non-reflective';
function finishEvents(pts,secs){
  /* cumulative loss = the fibre between the start and the event, plus the loss of every event up to and including this one */
  let no=0,run=0;const out=[];
  pts.forEach((e,i)=>{
    const sec=secs.filter(s=>s.b<=e.pos+0.05).reduce((a,s)=>a+(s.loss||0),0),ev=pts.slice(0,i+1).reduce((a,x)=>a+(x.loss||0),0);
    out.push({type:lab(i===0&&e.pos<=1&&e.refl!=null,e),no:null,pos:e.pos,loss:e.loss,refl:e.refl,cum:i===0&&e.pos<=1?0:sec+ev,end:!!e.end});run=0});
  out.forEach(e=>{if(e.type!=='Positive')e.no=++no});
  return out}

/* ---- numbers worked out from the curve ---- */
const yAt=(c,pos)=>{if(!c||pos==null)return null;const x=pos/c.dx,i=Math.floor(x);if(i<0||i>=c.y.length-1)return i===c.y.length-1?c.y[i]:null;const f=x-i;return c.y[i]*(1-f)+c.y[i+1]*f};
function lsa(c,a,b){
  if(!c||a==null||b==null||b<=a)return null;const i0=Math.max(0,Math.ceil(a/c.dx)),i1=Math.min(c.y.length-1,Math.floor(b/c.dx));if(i1-i0<2)return null;
  let n=0,sx=0,sy=0,sxx=0,sxy=0;for(let i=i0;i<=i1;i++){const x=i*c.dx,y=c.y[i];n++;sx+=x;sy+=y;sxx+=x*x;sxy+=x*y}
  const d=n*sxx-sx*sx;if(!d)return null;const m=(n*sxy-sx*sy)/d;return{att:-m*1000,loss:-m*(b-a)}}

/* ---- one trace ---- */
function build(base,nat,fib,tr,sp,fileName){
  const T={file:fileName,from:'',general:{},locations:{},results:{},params:{},settings:{},limits:[],events:[],markers:null,marks:null,curve:null,notes:[]};
  const g=T.general;
  g.fileName=fileName;g.customer=base['Customer']||'';g.company=base['Company']||'';g.cableId=base['Cable ID']||'';g.fiberId=base['Fiber ID']||'';g.jobId=base['Job ID']||'';g.comments=base['Comments']||'';
  g.date=base['Test date']||'';g.time=base['Test time']||'';
  const L=T.locations;L.a=base['Location A']||'';L.b=base['Location B']||'';L.operatorA=base['Operator A']||'';L.operatorB=base['Operator B']||'';
  L.model=base['Instrument model']||'';L.serial=base['Instrument serial number']||'';L.calDate=base['Instrument calibration date']||'';
  const P=T.params,S=T.settings,R=T.results;
  P.wavelength=base['Wavelength (nm)']===''?null:+base['Wavelength (nm)'];P.range=base['Range (m)']===''||base['Range (m)']==null?null:+base['Range (m)'];
  P.pulse=base['Pulse (ns)']===''||base['Pulse (ns)']==null?null:+base['Pulse (ns)'];P.duration=base['Duration (s)']===''||base['Duration (s)']==null?null:+base['Duration (s)'];
  const f=k=>base[k]===''||base[k]==null?null:+base[k];
  S.ior=f('IOR');S.backscatter=f('Backscatter (dB)');S.helix=f('Helix factor (%)');S.spliceThr=f('Splice loss detection threshold (dB)');S.reflThr=f('Reflectance detection threshold (dB)');S.eofThr=f('End-of-fiber detection threshold (dB)');
  R.spanLength=f('Span length (m)');R.spanLoss=f('Span loss (dB)');R.spanOrl=f('Span ORL (dB)');R.injection=f('Injection level (dB)');
  let fiberCode=null;
  if(tr){
    T.from='EXFO data';
    fiberCode=num(tr,'Thresholds/FiberCode');if(fiberCode==null)fiberCode=num(tr,'ModuleInformation/FiberCode');
    /* exact (unrounded) values for the arithmetic below */
    const sl=num(tr,'SpansLength'),ls=num(tr,'SpansLoss'),orl=num(tr,'TotalOrl');R.spanLengthX=sl;R.spanLossX=ls;
    if(orl!=null)R.spanOrl=rd(Math.abs(orl),2);
    S.ior=rd(num(tr,'FiberSectionCharacteristics/Section0/Ior'),6)??S.ior;S.backscatter=rd(num(tr,'FiberSectionCharacteristics/Section0/Rbs'),2)??S.backscatter;
    /* the curve */
    const rs=at(tr,'RawSamples'),dt=num(tr,'SamplingPeriod'),sf=num(tr,'ScaleFactor')||1024,ior=num(tr,'FiberSectionCharacteristics/Section0/Ior');
    if(rs&&rs.t===2&&dt&&ior&&rs.sz>=4){const n=rs.sz>>1,y=new Float32Array(n),dv=rs.c.dv;for(let i=0;i<n;i++)y[i]=dv.getUint16(rs.vo+2*i,true)/sf;T.curve={dx:C/2/ior*dt,y,n}}
    /* the events (a record with a Type is an event; one without is the stretch of fibre before it) */
    const pts=[],secs=[],et=at(tr,'EventTable');
    for(const e of et&&et.k?et.k:[])if(/^Event\d+$/.test(e.n)){
      if(kid(e,'Type'))pts.push({pos:num(e,'Position')||0,loss:num(e,'Loss'),refl:num(e,'Reflectance')});
      else secs.push({a:num(e,'CursorAPosition')||0,b:num(e,'CursorBPosition')||0,loss:num(e,'Loss')})}
    T.events=finishEvents(pts,secs);if(T.events.length)T.events[T.events.length-1].end=true;
    /* the markers a, A, B, b */
    const ca=num(tr,'SoftwareContext/SubCursorA'),cA=num(tr,'SoftwareContext/CursorA'),cB=num(tr,'SoftwareContext/CursorB'),cb=num(tr,'SoftwareContext/SubCursorB');
    if(ca!=null&&cA!=null&&cB!=null&&cb!=null&&(cA||cB)&&T.curve)T.markers=[['a',ca],['A',cA],['B',cB],['b',cb]].map(([k,p])=>({k,pos:p,val:yAt(T.curve,p)}));
    /* the limits */
    for(const[k,name]of LIMITS){const a=num(tr,`Thresholds/${k}/Applicable`),fl=num(tr,`Thresholds/${k}/Fail`);if(a===1&&fl!=null)T.limits.push({key:k,name,fail:fl,warn:num(tr,`Thresholds/${k}/Warning`)})}
    L.calDate=base['Instrument calibration date']||'';
  }
  else if(sp){
    T.from='standard SOR blocks only';
    if(sp.raw&&sp.spacing&&sp.ior){const n=sp.raw.length,y=new Float32Array(n);for(let i=0;i<n;i++)y[i]=(sp.max-sp.raw[i])/1000;T.curve={dx:sp.spacing*1e-14*C/sp.ior,y,n}}
    if(sp.events){const pts=sp.events.map(e=>({pos:e.pos,loss:e.loss||null,refl:e.refl||null,end:/^.E/.test(e.code),sat:/^2/.test(e.code)}));
      let sec=0,prev=0,run=0;const out=[];
      pts.forEach((e,i)=>{const att=sp.events[i].att||0;sec+=att*(e.pos-prev)/1000;prev=e.pos;run+=e.loss||0;out.push({type:lab(i===0&&e.pos<=1&&e.refl!=null,e),pos:e.pos,loss:e.loss,refl:e.refl,cum:i===0&&e.pos<=1?0:sec+run,end:e.end,sat:e.sat})});
      let no=0;out.forEach(e=>{if(e.type!=='Positive')e.no=++no});T.events=out}
    if(sp.range&&sp.ior)P.range=rd(sp.range*1e-4*299.792458/sp.ior,1);
    if(sp.avgTime!=null)P.duration=sp.avgTime;
  }
  /* what is worked out from the numbers above */
  const sl=R.spanLengthX!=null?R.spanLengthX:R.spanLength,ls=R.spanLossX!=null?R.spanLossX:R.spanLoss;
  R.avgLoss=sl>0&&ls!=null?rd(ls/(sl/1000),3):null;
  const sp2=T.events.filter(e=>e.type==='Non-reflective'&&e.loss!=null).map(e=>e.loss);
  R.avgSplice=sp2.length?rd(sp2.reduce((a,b)=>a+b,0)/sp2.length,3):null;R.maxSplice=sp2.length?rd(Math.max(...sp2),3):null;
  if(T.markers){const A=T.markers[1],B=T.markers[2],l=lsa(T.curve,A.pos,B.pos);
    T.marks={lsaAtt:l?rd(l.att,3):null,lsaLoss:l?rd(l.loss,3):null,avgLoss:A.val!=null&&B.val!=null&&B.pos>A.pos?rd((A.val-B.val)/((B.pos-A.pos)/1000),3):null}}
  /* the title: 1310 nm (9 um) */
  T.waveLabel=P.wavelength?P.wavelength+' nm'+(fiberCode===0?' (9 \u00b5m)':''):'';
  T.fiberCode=fiberCode;
  return T}

/* ---- read one file: every trace in it ---- */
async function read(buf,name){
  const u=new Uint8Array(buf),ext=((/\.([^.]+)$/.exec(name)||[])[1]||'').toLowerCase();
  const base=await OTDR.read(buf,name),res={type:ext,traces:[],notes:base.notes.slice(),from:base.from};
  let std=null;if(ext==='sor'){try{std=sorStd(u)}catch(e){}}
  let root=null;if(base.from==='EXFO data'){try{root=await nativeRoot(u,ext,std&&std.blocks)}catch(e){}}
  const trs=[];
  if(root){const fibs=at(root,'OtdrData/Fibers');for(const fb of fibs?fibs.k:[])if(/^Fiber\d+$/.test(fb.n)){const ts=kid(fb,'Traces');if(ts)for(const tr of ts.k)if(/^Trace\d+$/.test(tr.n))trs.push([fb,tr])}}
  const sp=std?stdParts(u,std):null;
  base.traces.forEach((b,i)=>{const pair=trs[i];res.traces.push(build(b,!!pair,pair&&pair[0],pair&&pair[1],i===0?sp:null,name))});
  if(res.traces.length>1)res.notes.push(res.traces.length+' traces in this file, each with its own pages');
  return res}

/* ---- pass or fail ----
   lim = {mode:'file'|'own'|'none', own:{SpliceLoss,ConnectorLoss,SpanOrl,Reflectance,SpanLoss}, use:{SpliceLoss:true,...}}
   A limit counts when its box is ticked (use) and, with the file's own limits, the file marks it as applicable. A trace with no limit to check is not judged. */
function judge(T,lim){
  const out={state:null,reasons:[],checked:[],used:{},mode:lim?lim.mode:'none',rows:[]};if(!lim||lim.mode==='none')return out;
  const val={};
  if(lim.mode==='own'){for(const[k,v]of Object.entries(lim.own||{}))if(v!==''&&v!=null&&isFinite(+v))val[k]=+v}
  else for(const l of T.limits)val[l.key]=l.fail;
  const use=lim.use||{},on=k=>val[k]!=null&&use[k]!==false&&(k in use?use[k]:true);
  const fail=m=>out.reasons.push(m),f=(x,d)=>x.toFixed(d);
  const ev=T.events;
  if(on('SpliceLoss')){out.checked.push('Splice loss');for(const e of ev)if(e.type==='Non-reflective'&&e.loss!=null&&e.loss>val.SpliceLoss)fail(`splice loss ${f(e.loss,3)} dB at ${f(e.pos,1)} m is above ${f(val.SpliceLoss,3)} dB`)}
  if(on('ConnectorLoss')){out.checked.push('Connector loss');for(const e of ev)if((e.type==='Reflective'||e.type==='First Connector')&&e.loss!=null&&e.loss>val.ConnectorLoss)fail(`connector loss ${f(e.loss,3)} dB at ${f(e.pos,1)} m is above ${f(val.ConnectorLoss,3)} dB`)}
  if(on('SpanOrl')&&T.results.spanOrl!=null){out.checked.push('Span ORL');if(T.results.spanOrl<val.SpanOrl)fail(`span ORL ${f(T.results.spanOrl,2)} dB is below ${f(val.SpanOrl,2)} dB`)}
  if(on('Reflectance')){out.checked.push('Reflectance');for(const e of ev)if(e.refl!=null&&e.refl>val.Reflectance)fail(`reflectance ${f(e.refl,1)} dB at ${f(e.pos,1)} m is above ${f(val.Reflectance,1)} dB`)}
  if(on('SpanLoss')&&T.results.spanLoss!=null){out.checked.push('Span loss');if(T.results.spanLoss>val.SpanLoss)fail(`span loss ${f(T.results.spanLoss,3)} dB is above ${f(val.SpanLoss,3)} dB`)}
  const FMT={SpliceLoss:3,ConnectorLoss:3,SpanOrl:2,Reflectance:1,SpanLoss:3};
  for(const[k,name]of LIMITS)if(on(k)&&k!=='FiberSectionAttenuation'){out.used[k]=val[k];out.rows.push({key:k,name,fail:val[k]})}
  if(!out.checked.length)return out;
  out.state=out.reasons.length?'Fail':'Pass';return out}

/* ---- text helpers shared by the two layouts ---- */
const num0=(x,d)=>x==null?'---':x.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
const dateUS=s=>{const m=/^(\d{4})-(\d\d)-(\d\d)$/.exec(s||'');return m?`${+m[2]}/${+m[3]}/${m[1]}`:(s||'')};
const timeUS=s=>{const m=/^(\d\d):(\d\d):(\d\d)$/.exec(s||'');if(!m)return s||'';let h=+m[1];const ap=h>=12?'PM':'AM';h=h%12||12;return `${h}:${m[2]}:${m[3]} ${ap}`};
const api={read,judge,num0,dateUS,timeUS,yAt,lsa,LIMITS};
if(typeof module!=='undefined')module.exports=api;
return api})();
