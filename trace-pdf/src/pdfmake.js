/* ===== Writing the PDF (Round 14). PDFMAKE.make(PDFLib, traces, options) -> Uint8Array.
   traces = [{T, pf}]  (T from TRACE.read, pf from TRACE.judge).   options = {style:'exfo'|'clean', include:{general,locations,results,graph,markers,events,limits,params}, version, program}
   Fonts are the standard Helvetica ones (nothing is embedded), so only Western characters can be written; anything else becomes "?". ===== */
const PDFMAKE=(()=>{
const PW=612,PH=792;
const N=TRACE.num0;
const HEX=h=>[parseInt(h.slice(1,3),16)/255,parseInt(h.slice(3,5),16)/255,parseInt(h.slice(5,7),16)/255];
const cl=s=>String(s==null?'':s).replace(/[\u2018\u2019]/g,"'").replace(/[\u201c\u201d]/g,'"').replace(/[\u2013\u2014]/g,'-').replace(/\u2192/g,'>').replace(/[^\x20-\x7e\xa0-\xff]/g,'?');
const nice=(raw)=>{const p=Math.pow(10,Math.floor(Math.log10(raw))),f=raw/p;return(f<=1?1:f<=2?2:f<=5?5:10)*p};
const yOf=n=>n==null?'---':N(n,0);

/* ---------- drawing helpers (y is measured from the top of the page) ---------- */
function mk(L,doc,F,B){
  const rgb=(h)=>{const c=HEX(h);return L.rgb(c[0],c[1],c[2])};
  const H={F,B,rgb,L,
    page(){return doc.addPage([PW,PH])},
    text(pg,s,x,y,o={}){s=cl(s);const f=o.bold?B:F,sz=o.size||8;let w=f.widthOfTextAtSize(s,sz);
      if(o.maxW&&w>o.maxW){while(s.length>1&&f.widthOfTextAtSize(s+'...',sz)>o.maxW)s=s.slice(0,-1);s=s+'...';w=f.widthOfTextAtSize(s,sz)}
      const xx=o.align==='r'?x-w:o.align==='c'?x-w/2:x;pg.drawText(s,{x:xx,y:PH-y,size:sz,font:f,color:rgb(o.color||'#000000'),rotate:o.rot?L.degrees(o.rot):undefined});return w},
    width(s,sz,bold){return(bold?B:F).widthOfTextAtSize(cl(s),sz||8)},
    rect(pg,x,y,w,h,o={}){pg.drawRectangle({x,y:PH-y-h,width:w,height:h,color:o.fill?rgb(o.fill):undefined,borderColor:o.line?rgb(o.line):undefined,borderWidth:o.line?(o.lw||0.5):0})},
    line(pg,x1,y1,x2,y2,o={}){pg.drawLine({start:{x:x1,y:PH-y1},end:{x:x2,y:PH-y2},thickness:o.lw||0.5,color:rgb(o.color||'#000000'),dashArray:o.dash,opacity:o.opacity})},
    circle(pg,x,y,r,o={}){pg.drawCircle({x,y:PH-y,size:r,color:o.fill?rgb(o.fill):undefined,borderColor:o.line?rgb(o.line):undefined,borderWidth:o.line?(o.lw||0.5):0})},
    /* a closed or open path through points [[x,y],...] */
    path(pg,pts,o={}){if(pts.length<2)return;const c=o.color?HEX(o.color):[0,0,0],ops=[L.pushGraphicsState(),L.setLineWidth(o.lw||0.5),L.setStrokingColor(L.rgb(c[0],c[1],c[2])),L.setLineJoin(L.LineJoinStyle.Round),L.moveTo(pts[0][0],PH-pts[0][1])];
      for(let i=1;i<pts.length;i++)ops.push(L.lineTo(pts[i][0],PH-pts[i][1]));ops.push(L.stroke(),L.popGraphicsState());pg.pushOperators(...ops)},
    tri(pg,x,y,s,o={}){const c=HEX(o.fill||'#d00000'),ops=[L.pushGraphicsState(),L.setFillingColor(L.rgb(c[0],c[1],c[2])),L.moveTo(x-s,PH-y),L.lineTo(x+s,PH-y),L.lineTo(x,PH-y-(o.up?-1:1)*s*1.6),L.closePath(),L.fill(),L.popGraphicsState()];pg.pushOperators(...ops)}
  };
  return H}

/* ---------- the graph ---------- */
function graph(H,pg,T,box,o){
  const c=T.curve,{x,y,w,h}=box;
  H.rect(pg,x,y,w,h,{fill:o.bg||'#ffffff',line:o.frame||'#000000',lw:o.flw||0.8});
  if(!c||c.n<2){H.text(pg,'The curve is not in this file.',x+w/2,y+h/2,{align:'c',size:9,color:'#666666'});return}
  const px=x+o.padL,py=y+o.padT,pw=w-o.padL-o.padR,ph=h-o.padT-o.padB;
  const full=c.n*c.dx,rng=T.params.range>0?T.params.range:full,xmax=Math.min(full,Math.max(rng,1)),iMax=Math.min(c.n-1,Math.floor(xmax/c.dx));
  let mx=0;for(let i=0;i<=iMax;i++)if(c.y[i]>mx)mx=c.y[i];
  const ys=nice(Math.max(mx,5)/(o.yTicks||6)),ymax=Math.ceil(Math.max(mx,1)/ys)*ys||ys,xs=nice(xmax/(o.xTicks||6));
  const X=m=>px+m/xmax*pw,Y=d=>py+ph-d/ymax*ph;
  const gridC=o.grid||'#c9e4ec';
  for(let d=0;d<=ymax+1e-9;d+=ys){H.line(pg,px,Y(d),px+pw,Y(d),{lw:0.4,color:gridC});H.text(pg,N(d,0),px-3,Y(d)+2.3,{size:o.lsz||6.5,align:'r',color:o.axis||'#000000'})}
  for(let m=0;m<=xmax+1e-9;m+=xs){H.line(pg,X(m),py,X(m),py+ph,{lw:0.4,color:gridC});H.text(pg,N(m,0),X(m),py+ph+(o.lsz||6.5)+3,{size:o.lsz||6.5,align:'c',color:o.axis||'#000000'})}
  H.text(pg,'dB',x+8,py+ph/2,{size:o.lsz||6.5,align:'c',rot:90,color:o.axis||'#000000'});H.text(pg,'m',px+pw+2,py+ph+(o.lsz||6.5)+3,{size:o.lsz||6.5,align:'l',color:o.axis||'#000000'});
  /* the markers a A B b */
  if(o.markers&&T.markers)for(const m of T.markers){if(m.pos>xmax)continue;const big=m.k==='A'||m.k==='B';H.line(pg,X(m.pos),py,X(m.pos),py+ph,{lw:big?0.9:0.6,color:big?(o.mk1||'#333333'):(o.mk2||'#999999'),dash:big?undefined:[3,2]});H.text(pg,m.k,X(m.pos)+2,py+7,{size:6.5,bold:true,color:o.axis||'#000000'})}
  /* the curve: for every column the lowest and highest sample, so no spike is lost */
  const cols=Math.max(50,Math.floor(pw*(o.dens||2))),pts=[];let prev=null;
  for(let k=0;k<cols;k++){const a=Math.floor(k/cols*(iMax+1)),b=Math.max(a,Math.floor((k+1)/cols*(iMax+1))-1);let lo=Infinity,hi=-Infinity;for(let i=a;i<=b&&i<=iMax;i++){const v=c.y[i];if(v<lo)lo=v;if(v>hi)hi=v}
    if(lo===Infinity)continue;const xx=px+(k+0.5)/cols*pw,yl=Y(lo),yh=Y(hi);
    if(prev==null||Math.abs(prev-yh)<=Math.abs(prev-yl)){pts.push([xx,yh]);if(yl!==yh)pts.push([xx,yl]);prev=yl}else{pts.push([xx,yl]);if(yl!==yh)pts.push([xx,yh]);prev=yh}}
  H.path(pg,pts,{lw:o.clw||0.5,color:o.curve||'#000000'});
  /* the events */
  if(o.events)for(const e of T.events){if(e.pos>xmax)continue;const ex=X(e.pos);
    if(o.numbered){H.line(pg,ex,py+9,ex,py+ph,{lw:0.4,color:o.ev||'#d00000',dash:[1.5,2]});H.circle(pg,ex,py+6,4.2,{fill:o.ev||'#d00000'});H.text(pg,e.no==null?'+':String(e.no),ex,py+8.2,{size:5.6,bold:true,align:'c',color:'#ffffff'})}
    else H.tri(pg,ex,py+2,2.4,{fill:o.ev||'#d00000'})}
  if(o.title)H.text(pg,o.title,px+pw/2,py+10,{size:o.tsz||9,align:'c',color:o.axis||'#000000'});
  return{px,py,pw,ph}}

/* ---------- a small table: columns [{w,align,head}], rows of strings, row height rh; returns the y below it ---------- */
function table(H,pg,x,y,cols,rows,o={}){
  const rh=o.rh||12,hh=o.hh||rh,sz=o.size||7.5,pad=3,tw=cols.reduce((a,c)=>a+c.w,0);
  if(o.head){H.rect(pg,x,y,tw,hh,{fill:o.headFill||'#ececec',line:o.line||'#9ad0e0',lw:o.lw||0.5});let cx=x;for(const c of cols){const hd=c.head||'',ay=y+hh/2+sz*0.36,al=c.align==='r'?'r':c.align==='l'?'l':'c';
      if(hd.indexOf('\u2192')>=0){const[a,b]=hd.split('\u2192').map(t=>t.trim()),wa=H.width(a,sz,true),wb=H.width(b,sz,true),tot=wa+wb+16,x0=al==='r'?cx+c.w-pad-tot:al==='l'?cx+pad:cx+c.w/2-tot/2;
        H.text(pg,a,x0,ay,{size:sz,bold:true,color:o.headInk||'#000000'});H.line(pg,x0+wa+3,ay-sz*0.33,x0+wa+11,ay-sz*0.33,{lw:0.9,color:o.headInk||'#000000'});H.path(pg,[[x0+wa+8.5,ay-sz*0.33-2],[x0+wa+11,ay-sz*0.33],[x0+wa+8.5,ay-sz*0.33+2]],{lw:0.9,color:o.headInk||'#000000'});H.text(pg,b,x0+wa+14,ay,{size:sz,bold:true,color:o.headInk||'#000000'})}
      else H.text(pg,hd,al==='r'?cx+c.w-pad:al==='l'?cx+pad:cx+c.w/2,ay,{size:sz,bold:true,align:al,color:o.headInk||'#000000',maxW:c.w-2*pad});cx+=c.w}y+=hh}
  rows.forEach((r,i)=>{const fill=o.zebra&&i%2===0?o.zebra:(o.fill||undefined);H.rect(pg,x,y,tw,rh,{fill,line:o.line||'#9ad0e0',lw:o.lw||0.5});let cx=x;
    cols.forEach((c,k)=>{const col=o.color&&o.color(r,k,i);H.text(pg,r[k]==null?'':String(r[k]),c.align==='r'?cx+c.w-pad:c.align==='c'?cx+c.w/2:cx+pad,y+rh/2+sz*0.36,{size:sz,align:c.align==='r'?'r':c.align==='c'?'c':'l',bold:o.boldCol&&o.boldCol(k),color:col||'#000000',maxW:c.w-2*pad});cx+=c.w});y+=rh});
  if(o.vlines!==false&&rows.length){let cx=x;for(let k=0;k<cols.length-1;k++){cx+=cols[k].w;H.line(pg,cx,y-rows.length*rh,cx,y,{lw:o.lw||0.5,color:o.line||'#9ad0e0'})}}
  return y}

/* ---------- what is written, worked out once for both looks ---------- */
function facts(T,pf,o){
  const g=T.general,L=T.locations,R=T.results,P=T.params,S=T.settings,wl=T.waveLabel||(P.wavelength?P.wavelength+' nm':'');
  const evRows=T.events.map(e=>[e.type,e.no==null?'':String(e.no),N(e.pos,1),e.loss==null?'---':N(e.loss,3),e.refl==null?'---':(e.sat?'>':'')+N(e.refl,1),e.cum==null?'---':N(e.cum,3)]);
  const src=pf&&pf.mode==='own'?pf.rows:T.limits;
  const lim=src.map(l=>[l.name,l.key==='Reflectance'||l.key==='SpanLength'?N(l.fail,1):l.key==='SpanOrl'?N(l.fail,2):N(l.fail,3)]);
  return{g,L,R,P,S,wl,evRows,lim,
    title:'OTDR Report'+(wl?' ('+wl+')':''),
    date:TRACE.dateUS(g.date),time:TRACE.timeUS(g.time),cal:L.calDate?TRACE.dateUS(L.calDate)+' (UTC)':'',
    span:R.spanLength==null?'---':N(R.spanLength,1)+' m',loss:R.spanLoss==null?'---':N(R.spanLoss,3)+' dB',orl:R.spanOrl==null?'---':N(R.spanOrl,2)+' dB',avg:R.avgLoss==null?'---':N(R.avgLoss,3)+' dB/km',inj:R.injection==null?'---':N(R.injection,1)+' dB',
    avgSp:R.avgSplice==null?'---':N(R.avgSplice,3)+' dB',maxSp:R.maxSplice==null?'---':N(R.maxSplice,3)+' dB',pf}}

/* the pass or fail line: the colour of Span ORL tells whether it met its limit */
const GREEN='#1e8a3c',RED='#c0201a';
const pfCol=s=>s==='Pass'?GREEN:RED;

/* =================== the EXFO look: the layout of the instrument's own report =================== */
function exfoPages(H,doc,T,pf,o,out){
  const f=facts(T,pf,o),inc=o.include,X0=12,W=588,pages=[];
  const head=pg=>{H.text(pg,f.title,X0,30,{size:15.5,bold:true});
    if(pf&&pf.state){H.circle(pg,467,22,10,{fill:pfCol(pf.state)});if(pf.state==='Pass')H.path(pg,[[462,22.5],[466,26.5],[473,17.5]],{lw:2.2,color:'#ffffff'});else{H.line(pg,462.5,17.5,471.5,26.5,{lw:2.2,color:'#ffffff'});H.line(pg,471.5,17.5,462.5,26.5,{lw:2.2,color:'#ffffff'})}H.text(pg,pf.state,484,27,{size:13,bold:true,color:pfCol(pf.state)})}};
  const sec=(pg,t,y)=>{H.text(pg,t,X0,y,{size:10.5,bold:true});H.line(pg,X0,y+3,X0+W,y+3,{lw:0.5,color:'#9a9a9a'});return y+10};
  const kv=(pg,k,v,x,y,vx,col)=>{H.text(pg,k,x,y,{size:8});H.text(pg,v,vx,y,{size:8,color:col,maxW:Math.max(40,(x<200?290:210)-(vx-x)-4)})};
  let pg=H.page();pages.push(pg);head(pg);let y=46;
  if(inc.general){y=sec(pg,'General Information',y+6)+7;
    kv(pg,'File name:',f.g.fileName,X0,y,X0+96);y+=12.5;
    kv(pg,'Test date:',f.date,X0,y,X0+96);kv(pg,'Customer:',f.g.customer,305,y,395);y+=12.5;
    kv(pg,'Test time:',f.time,X0,y,X0+96);kv(pg,'Company:',f.g.company,305,y,395);y+=12.5;
    kv(pg,'Cable ID:',f.g.cableId,X0,y,X0+96);kv(pg,'Fiber ID:',f.g.fiberId,305,y,395);y+=12.5;
    kv(pg,'Job ID:',f.g.jobId,X0,y,X0+96);y+=12.5;kv(pg,'Comments:',f.g.comments,X0,y,X0+96);y+=8}
  if(inc.locations){y=sec(pg,'Locations',y+10)+3;
    const cols=[{w:118,align:'l'},{w:124,head:'Location A',align:'l'},{w:124,head:'Location B',align:'l'}];
    y=table(H,pg,X0,y,cols,[['Location',f.L.a,f.L.b],['Operator',f.L.operatorA,f.L.operatorB],['Model',f.L.model,''],['Serial number',f.L.serial,''],['Calibration date',f.cal,'']],{head:true,rh:12.3,size:7.3,lw:0.6})+6}
  if(inc.results){y=sec(pg,'Results',y+10)+8;
    kv(pg,'Span length:',f.span,X0,y,X0+96);kv(pg,'Average loss:',f.avg,222,y,325);kv(pg,'Injection level:',f.inj,430,y,510);y+=12.5;
    kv(pg,'Span loss:',f.loss,X0,y,X0+96);kv(pg,'Average splice loss:',f.avgSp,222,y,325);y+=12.5;
    const orlCol=pf&&pf.used&&pf.used.SpanOrl!=null&&T.results.spanOrl!=null?(T.results.spanOrl>=pf.used.SpanOrl?GREEN:RED):undefined;
    kv(pg,'Span ORL:',f.orl,X0,y,X0+96,orlCol);kv(pg,'Maximum splice loss:',f.maxSp,222,y,325);y+=8}
  if(inc.graph){y=sec(pg,'Graph',y+10)+1;const gh=inc.markers||inc.events?172:200;
    graph(H,pg,T,{x:X0,y,w:W,h:gh},{padL:30,padR:14,padT:6,padB:18,markers:true,events:true,title:f.wl,grid:'#c9e4ec',frame:'#000000',axis:'#000000',curve:'#000000',clw:0.5,yTicks:7,xTicks:6,tsz:9});y+=gh+2}
  if(inc.markers){y=sec(pg,'Markers',y+10)+3;
    if(T.markers){const rows=T.markers.map(m=>[m.k,N(m.pos,1),m.val==null?'---':N(m.val,3)]),y0=y;
      y=table(H,pg,X0,y,[{w:60,head:'Marker',align:'c'},{w:84,head:'Position (m)',align:'r'},{w:68,head:'Value (dB)',align:'r'}],rows,{head:true,rh:11.5,size:7.2,lw:0.6,boldCol:k=>false});
      const m=T.marks||{},lv=(v,d,u)=>v==null?'---':N(v,d)+' '+u;
      kv(pg,'A-B LSA attenuation:',lv(m.lsaAtt,3,'dB/km'),236,y0+9,340);kv(pg,'A-B average loss:',lv(m.avgLoss,3,'dB/km'),420,y0+9,520);
      kv(pg,'A-B LSA loss:',lv(m.lsaLoss,3,'dB'),236,y0+21,340);kv(pg,'A-B ORL:','---',236,y0+33,340);kv(pg,'4-point Event Loss:','---',420,y0+21,520);kv(pg,'Maximum reflectance:',(()=>{const r=T.events.map(e=>e.refl).filter(v=>v!=null);return r.length?N(Math.max(...r),1)+' dB':'---'})(),420,y0+33,520)}
    else{H.text(pg,'The markers are not in this file.',X0,y+8,{size:8,color:'#555555'});y+=14}}
  /* the event table, on as many pages as it needs */
  const evHead=[{w:130,head:'Type',align:'l'},{w:78,head:'No.',align:'c'},{w:96,head:'Position\n(m)',align:'r'},{w:96,head:'Loss\n(dB)',align:'r'},{w:100,head:'Reflectance\n(dB)',align:'r'},{w:88,head:'Cumulative\n(dB)',align:'r'}];
  if(inc.events){const rowsAll=f.evRows;let i=0,first=true;
    for(;;){const top=y+(first?10:8)+10+3+22,room=Math.floor((PH-44-top)/13),n=Math.min(rowsAll.length-i,Math.max(room,first?1:6));
      if(first)y=sec(pg,'Event Table',y+10)+3;else{y=sec(pg,'Event Table (continued)',y+8)+3}
      /* two-line column heads, like the instrument's report */
      H.rect(pg,X0,y,W,22,{fill:'#ececec',line:'#9ad0e0',lw:0.6});let cx=X0;for(const c of evHead){const ls=c.head.split('\n');ls.forEach((t,k)=>H.text(pg,t,c.align==='r'?cx+c.w-3:c.align==='l'?cx+3:cx+c.w/2,y+9+(ls.length>1?(k?9.5:0):4.5),{size:7.4,bold:true,align:c.align==='r'?'r':c.align==='l'?'l':'c'}));cx+=c.w}y+=22;
      y=table(H,pg,X0,y,evHead,rowsAll.slice(i,i+n),{rh:13,size:7.2,zebra:'#e3f0f6',lw:0.6});i+=n;first=false;
      if(i>=rowsAll.length)break;pg=H.page();pages.push(pg);head(pg);y=46}
    if(!rowsAll.length){y=table(H,pg,X0,y,evHead.map(c=>({...c,head:''})),[['The event table is not in this file.','','','','','']],{rh:13,size:7.2,zebra:'#e3f0f6'})}}
  /* page 2: macrobend, limits, parameters, settings */
  if(inc.limits||inc.params){pg=H.page();pages.push(pg);head(pg);y=46;
    if(inc.limits){y=sec(pg,'Macrobend',y+8)+3;y=table(H,pg,X0,y,[{w:150,head:'Position (m)',align:'c'},{w:150,head:'Delta Loss (dB)',align:'c'}],[['','']],{head:true,rh:12,size:7.3,lw:0.6})+2;
      y=sec(pg,'Pass/Fail Thresholds',y+10)+3;y=table(H,pg,X0,y,[{w:200,head:'',align:'l'},{w:112,head:f.wl,align:'r'}],f.lim.length?f.lim:[['(none stored in the file)','']],{head:true,rh:11.8,size:7.3,lw:0.6,headFill:'#ececec'})+2}
    if(inc.params){y=sec(pg,'Test Parameters',y+10)+3;const P=f.P;
      y=table(H,pg,X0,y,[{w:200,head:'',align:'l'},{w:112,head:'A \u2192 B',align:'r'}],[['Wavelength (nm)',f.wl],['Range (m)',N(P.range,1)],['Pulse (ns)',P.pulse==null?'---':String(P.pulse)],['Duration (s)',P.duration==null?'---':String(P.duration)]],{head:true,rh:11.8,size:7.3,lw:0.6})+2;
      y=sec(pg,'Test Settings',y+10)+3;const S=f.S;
      y=table(H,pg,X0,y,[{w:200,head:'',align:'l'},{w:112,head:'A \u2192 B',align:'r'}],[['IOR',S.ior==null?'---':S.ior.toFixed(6)],['Backscatter (dB)',N(S.backscatter,2)],['Helix factor (%)',N(S.helix,2)],['Splice loss detection threshold (dB)',N(S.spliceThr,3)],['Reflectance detection threshold (dB)',N(S.reflThr,1)],['End-of-fiber detection threshold (dB)',N(S.eofThr,3)]],{head:true,rh:11.8,size:7.3,lw:0.6})}
    if(pf&&pf.reasons&&pf.reasons.length){y=sec(pg,'Why it failed',y+10)+8;for(const r of pf.reasons.slice(0,12)){H.text(pg,'- '+r,X0,y,{size:8,color:RED,maxW:W});y+=11}}}
  /* the footer of every page of this trace */
  pages.forEach((p,i)=>{H.text(p,'Signature: _______________________________',100,PH-26+0,{size:8});H.text(p,'Date: '+f.date,355,PH-26,{size:8});H.text(p,`Page ${i+1} of ${pages.length}`,600,PH-26,{size:8,align:'r'});
    H.text(p,'Made by '+o.program+' v'+o.version+' from the trace file '+f.g.fileName,X0,PH-8,{size:5.8,color:'#8a8a8a',maxW:W})});
  out.push(...pages)}

/* =================== the clean look: Tabby Technologies =================== */
const INK='#1E2B33',TEAL='#0E7C8C',MOCHA='#8C6E55',CREAM='#F8F0E0',MUT='#5E6A70',LINE='#DDD7CE',AQUA='#7FD6E3';
function cleanPages(H,doc,T,pf,o,out){
  const f=facts(T,pf,o),inc=o.include,X0=36,W=PW-72,pages=[];
  let pg=H.page();pages.push(pg);
  /* the header band */
  H.rect(pg,0,0,PW,78,{fill:INK});H.rect(pg,0,78,PW,3,{fill:TEAL});
  H.text(pg,'OTDR trace report'+(f.wl?'  -  '+f.wl:''),X0,24,{size:9,color:AQUA,bold:true});
  H.text(pg,f.g.cableId||'(no Cable ID)',X0,50,{size:22,bold:true,color:'#ffffff',maxW:W-130});
  H.text(pg,[f.g.fiberId,f.g.jobId&&('Job '+f.g.jobId)].filter(Boolean).join('   '),X0,68,{size:9.5,color:'#9FB3BC',maxW:W-130});
  if(pf&&pf.state){const c=pf.state==='Pass'?'#1F7A4D':'#B3261E';H.rect(pg,PW-X0-96,22,96,34,{fill:c});H.text(pg,pf.state.toUpperCase(),PW-X0-48,45,{size:18,bold:true,align:'c',color:'#ffffff'})}
  else H.text(pg,'not judged',PW-X0,45,{size:10,align:'r',color:'#9FB3BC'});
  let y=96;
  const small=(t,x,yy,o2={})=>H.text(pg,t,x,yy,{size:7.4,color:MUT,...o2});
  if(pf&&pf.state==='Fail'&&pf.reasons.length){H.rect(pg,X0,y,W,Math.min(4,pf.reasons.length)*11+10,{fill:'#FBE9E7',line:'#E5B7B1'});let yy=y+13;for(const r of pf.reasons.slice(0,4)){H.text(pg,r.charAt(0).toUpperCase()+r.slice(1),X0+8,yy,{size:8,color:'#8C1D18',maxW:W-16});yy+=11}y+=Math.min(4,pf.reasons.length)*11+18}
  if(inc.results){const tiles=[['Span length',f.span],['Span loss',f.loss],['Span ORL',f.orl],['Average loss',f.avg],['Injection level',f.inj]],tw=(W-4*8)/5;
    tiles.forEach((t,i)=>{const x=X0+i*(tw+8);H.rect(pg,x,y,tw,40,{fill:CREAM,line:LINE});small(t[0],x+8,y+14);H.text(pg,t[1],x+8,y+32,{size:12.5,bold:true,color:INK,maxW:tw-12})});y+=52}
  if(inc.graph){const gh=inc.events?190:250;H.rect(pg,X0,y,W,gh,{fill:'#ffffff',line:LINE});
    graph(H,pg,T,{x:X0,y,w:W,h:gh},{padL:34,padR:14,padT:8,padB:20,markers:true,events:true,numbered:T.events.length<=24,grid:'#E6E0D6',frame:LINE,flw:0.6,axis:MUT,curve:TEAL,clw:0.7,yTicks:6,xTicks:7,ev:'#B3261E',mk1:MOCHA,mk2:'#B8B1A6',lsz:6.8,bg:'#ffffff'});y+=gh+12}
  if(inc.events){H.text(pg,'Events',X0,y+8,{size:11,bold:true,color:INK});y+=14;
    const cols=[{w:92,head:'Type',align:'l'},{w:34,head:'No.',align:'c'},{w:92,head:'Position (m)',align:'r'},{w:92,head:'Loss (dB)',align:'r'},{w:104,head:'Reflectance (dB)',align:'r'},{w:W-414,head:'Cumulative (dB)',align:'r'}];
    const rows=f.evRows;let i=0;
    for(;;){const room=Math.floor((PH-y-50)/14.5),n=Math.min(rows.length-i,Math.max(room-1,i?10:1));
      y=table(H,pg,X0,y,cols,rows.slice(i,i+n),{head:true,rh:14.5,hh:15,size:7.8,headFill:INK,headInk:'#ffffff',zebra:CREAM,line:LINE,lw:0.4,vlines:false});i+=n;
      if(i>=rows.length)break;pg=H.page();pages.push(pg);H.text(pg,'Events (continued)  -  '+(f.g.cableId||'')+'  '+(f.g.fiberId||''),X0,40,{size:10,bold:true,color:INK});y=52}
    if(!rows.length)H.text(pg,'The event table is not in this file.',X0,y+10,{size:8,color:MUT})}
  /* the details page */
  const det=inc.general||inc.locations||inc.markers||inc.limits||inc.params;
  if(det){pg=H.page();pages.push(pg);H.rect(pg,0,0,PW,40,{fill:INK});H.rect(pg,0,40,PW,2.5,{fill:TEAL});H.text(pg,'Details  -  '+(f.g.cableId||'')+'  '+(f.g.fiberId||''),X0,26,{size:12,bold:true,color:'#ffffff',maxW:W});y=64;
    const sec=(t)=>{H.text(pg,t,X0,y,{size:10.5,bold:true,color:TEAL});H.line(pg,X0,y+4,X0+W,y+4,{lw:0.6,color:LINE});y+=16};
    const kvs=(pairs,x,wid,y0)=>{let yy=y0==null?y:y0;for(const[k,v]of pairs){H.text(pg,k,x,yy,{size:8,color:MUT});H.text(pg,v||'',x+110,yy,{size:8,color:INK,maxW:wid-116});yy+=12.5}return yy};
    if(inc.general){sec('General information');const e1=kvs([['File name',f.g.fileName],['Test date',f.date],['Test time',f.time],['Job ID',f.g.jobId],['Comments',f.g.comments]],X0,W/2+30);const e2=kvs([['Customer',f.g.customer],['Company',f.g.company],['Cable ID',f.g.cableId],['Fiber ID',f.g.fiberId]],X0+W/2+30,W/2-30);y=Math.max(e1,e2)+6}
    if(inc.locations){sec('Locations and instrument');const e1=kvs([['Location A',f.L.a],['Location B',f.L.b],['Operator A',f.L.operatorA],['Operator B',f.L.operatorB]],X0,W/2+30);const e2=kvs([['Model',f.L.model],['Serial number',f.L.serial],['Calibration date',f.cal]],X0+W/2+30,W/2-30);y=Math.max(e1,e2)+6}
    if(inc.results){sec('Results');const e1=kvs([['Average splice loss',f.avgSp],['Maximum splice loss',f.maxSp]],X0,W/2+30);y=e1+8}
    if(inc.markers){sec('Markers');if(T.markers){const rows=T.markers.map(m=>[m.k,N(m.pos,1),m.val==null?'---':N(m.val,3)]),y0=y-4;
        const yt=table(H,pg,X0,y-4,[{w:60,head:'Marker',align:'c'},{w:90,head:'Position (m)',align:'r'},{w:80,head:'Value (dB)',align:'r'}],rows,{head:true,rh:14,hh:15,size:7.8,headFill:INK,headInk:'#ffffff',zebra:CREAM,line:LINE,lw:0.4,vlines:false});
        const m=T.marks||{},lv=(v,d,u)=>v==null?'---':N(v,d)+' '+u;const ys=kvs([['A-B LSA attenuation',lv(m.lsaAtt,3,'dB/km')],['A-B LSA loss',lv(m.lsaLoss,3,'dB')],['A-B average loss',lv(m.avgLoss,3,'dB/km')]],X0+W/2+10,W/2-10,y0+11);y=Math.max(yt,ys)+16}
      else{H.text(pg,'The markers are not in this file.',X0,y,{size:8,color:MUT});y+=18}}
    if(inc.limits){sec('Pass/Fail limits');if(f.lim.length){y=table(H,pg,X0,y-4,[{w:230,head:'Limit',align:'l'},{w:90,head:'Fails beyond',align:'r'}],f.lim,{head:true,rh:14,hh:15,size:7.8,headFill:INK,headInk:'#ffffff',zebra:CREAM,line:LINE,lw:0.4,vlines:false})+12}
      else{H.text(pg,'No limits are stored in this file.',X0,y,{size:8,color:MUT});y+=18}
      if(pf&&pf.checked.length){H.text(pg,'Judged by: '+pf.checked.join(', ')+'.'+(pf.state==='Pass'?' Every one was met.':''),X0,y,{size:8,color:MUT,maxW:W});y+=16}}
    if(inc.params){sec('Test parameters and settings');const P=f.P,S=f.S;
      const e1=kvs([['Wavelength',f.wl],['Range',P.range==null?'---':N(P.range,1)+' m'],['Pulse',P.pulse==null?'---':P.pulse+' ns'],['Duration',P.duration==null?'---':P.duration+' s']],X0,W/2+30);
      const e2=kvs([['IOR',S.ior==null?'---':S.ior.toFixed(6)],['Backscatter',S.backscatter==null?'---':N(S.backscatter,2)+' dB'],['Helix factor',S.helix==null?'---':N(S.helix,2)+' %'],['Splice loss threshold',S.spliceThr==null?'---':N(S.spliceThr,3)+' dB'],['Reflectance threshold',S.reflThr==null?'---':N(S.reflThr,1)+' dB'],['End-of-fiber threshold',S.eofThr==null?'---':N(S.eofThr,3)+' dB']],X0+W/2+30,W/2-30);y=Math.max(e1,e2)+4}}
  pages.forEach((p,i)=>{H.line(p,X0,PH-34,X0+W,PH-34,{lw:0.5,color:LINE});H.text(p,f.g.fileName+'   '+f.date+' '+f.time,X0,PH-22,{size:7,color:MUT,maxW:W-120});H.text(p,`Page ${i+1} of ${pages.length}`,X0+W,PH-22,{size:7,color:MUT,align:'r'});
    H.text(p,'Made by '+o.program+' v'+o.version,X0,PH-11,{size:6,color:'#9a9a9a'})});
  out.push(...pages)}

async function make(L,items,o){
  const doc=await L.PDFDocument.create(),F=await doc.embedFont(L.StandardFonts.Helvetica),B=await doc.embedFont(L.StandardFonts.HelveticaBold),H=mk(L,doc,F,B);
  const out=[];for(const{T,pf}of items)(o.style==='exfo'?exfoPages:cleanPages)(H,doc,T,pf,o,out);
  try{const t=items[0].T.general;doc.setTitle(cl('OTDR report '+(t.cableId||'')+' '+(t.fiberId||'')).trim());doc.setCreator(o.program+' v'+o.version);doc.setProducer(o.program+' v'+o.version);doc.setSubject(cl(t.fileName))}catch(e){}
  return await doc.save()}
return{make}})();
