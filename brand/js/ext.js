/* Tabby Technologies helpers added in Round 2: light/dark look, file names, column order, drag and drop. Every program EXCEPT the Cable Scan Logs. Edit here, then run: python3 tools/brand.py apply */
(function(){
const S={get(k,d){try{const v=localStorage.getItem('tt.'+k);return v==null?d:JSON.parse(v)}catch(e){return d}},set(k,v){try{localStorage.setItem('tt.'+k,JSON.stringify(v))}catch(e){}},del(k){try{localStorage.removeItem('tt.'+k)}catch(e){}}};
const prog=()=>(document.title||'program').replace(/\s*v?\d+(\.\d+)*\s*$/,'').trim()||'program';
const el=(t,c,h)=>{const e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e};
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
TT.store=S;TT.prog=prog;

/* ================= light / dark look: follows the computer unless the person picks one ================= */
const L={mode:S.get('theme',null),btns:[]};
if(L.mode!=='light'&&L.mode!=='dark')L.mode=null;
const lbl=()=>L.mode==='light'?'Light':L.mode==='dark'?'Dark':'Auto';
function paint(){const r=document.documentElement;if(L.mode)r.setAttribute('data-theme',L.mode);else r.removeAttribute('data-theme');
 L.btns.forEach(b=>{b.querySelector('span').textContent='Look: '+lbl();b.title=L.mode?'Showing the '+lbl().toLowerCase()+' look. Click to change it.':'Following this computer’s light or dark setting. Click to change it.'})}
TT.theme={
 get mode(){return L.mode},
 set(m,save){L.mode=(m==='light'||m==='dark')?m:null;if(save!==false){if(L.mode)S.set('theme',L.mode);else S.del('theme')}paint();(TT.theme.onSet||[]).forEach(f=>{try{f(L.mode)}catch(e){}})},
 next(){TT.theme.set(L.mode===null?'light':L.mode==='light'?'dark':null)},
 /* a button that changes the look; put it where you like */
 button(){const b=el('button','tt-theme','<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M12 3.5v17A8.5 8.5 0 0 0 12 3.5z" fill="currentColor"/></svg><span></span>');b.type='button';b.onclick=()=>TT.theme.next();L.btns.push(b);paint();return b},
 onSet:[]
};
paint();
window.addEventListener('storage',e=>{if(e.key==='tt.theme'){let v=null;try{v=JSON.parse(e.newValue)}catch(x){}L.mode=(v==='light'||v==='dark')?v:null;paint()}});
function mountTheme(){if(document.querySelector('.tt-theme'))return;const h=document.querySelector('header.tt-head');if(!h||h.hasAttribute('data-no-theme'))return;h.append(TT.theme.button())}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',mountTheme);else mountTheme();

/* ================= file names: a box with a standard name, remembered ================= */
const pad=n=>String(n).padStart(2,'0');
const KNOWN=/\.(xlsx|xlsm|csv|txt|pdf|json|zip|log|html)$/i;
TT.name={
 /* turns what is in the box into a safe file name. {date} = 2026-12-14, {time} = 1350, {stamp} = 20261214_135001, {file} = the name of the file that was opened. The extension is added. */
 resolve(pat,o){o=o||{};const d=new Date(),ymd=d.getFullYear()+pad(d.getMonth()+1)+pad(d.getDate()),hms=pad(d.getHours())+pad(d.getMinutes())+pad(d.getSeconds());
  let s=String(pat==null?'':pat).replace(/\{date\}/gi,d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())).replace(/\{time\}/gi,hms.slice(0,4)).replace(/\{stamp\}/gi,ymd+'_'+hms).replace(/\{datetime\}/gi,d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())+'_'+hms).replace(/\{file\}/gi,String(o.file||'file').replace(/\.[^./\\]+$/,''));
  if(o.tokens)for(const k in o.tokens)s=s.split('{'+k+'}').join(String(o.tokens[k]==null?'':o.tokens[k]));
  s=s.replace(/[\\/:*?"<>|\u0000-\u001f]/g,'_').replace(/\s+/g,' ').trim().replace(/^\.+|[. ]+$/g,'');
  const ext=o.ext||'';if(ext){s=s.replace(KNOWN,'');if(!s)s='File';s=s.slice(0,150)+ext}else if(!s)s='File';return s},
 /* o = {key, def (the standard name: text, or a function that gives it; may hold {date} {time} {stamp} {file}), ext, file:()=>name of the opened file, plain:true (only remember, no "Saves as" line)}
    Turns an existing text box into one that remembers what the person typed. Returns {get(ext), setExt(ext), refresh()}. */
 attach(inp,o){
  const key='name.'+prog()+'.'+o.key;let ext=o.ext||'';
  const defv=()=>String(typeof o.def==='function'?o.def():o.def);
  let custom=S.get(key,null);if(typeof custom!=='string'||custom==='')custom=null;
  const pv=el('span','tt-pv'),rs=el('button','tt-rs','Use the standard name'),wrap=el('span','tt-nm');rs.type='button';wrap.append(pv,' ',rs);
  if(!o.plain){const host=inp.closest('label');(host||inp).insertAdjacentElement(host?'beforeend':'afterend',wrap)}else{wrap.append();inp.insertAdjacentElement('afterend',wrap);pv.hidden=true}
  const full=e=>TT.name.resolve(inp.value||defv(),{file:o.file&&o.file(),tokens:o.tokens&&o.tokens(),ext:e===undefined?ext:e});
  const upd=()=>{if(!o.plain)pv.textContent='Saves as '+full()+(/\{(date|time|stamp|datetime)\}/i.test(inp.value)?'  ({date} and {time} are filled in when you save)':'');rs.hidden=custom===null};
  inp.value=custom!==null?custom:defv();
  inp.addEventListener('input',()=>{if(inp.value===defv()){custom=null;S.del(key)}else{custom=inp.value;S.set(key,custom)}upd()});
  rs.onclick=()=>{custom=null;S.del(key);inp.value=defv();upd();inp.dispatchEvent(new Event('change',{bubbles:true}))};
  upd();
  return{input:inp,get:full,name:full,setExt(e){ext=e||'';upd()},refresh(){if(custom===null)inp.value=defv();upd()},wrap}},
 /* a complete "File name" box: put .el next to the Save button */
 /* o.tick:'Save a log file' adds a tick above the name. Unticked = the program saves no such file (ask nb.on()). The choice is remembered, one per program (o.tickKey: 'run' or 'skip'), and every tick of that kind on the page follows it. */
 box(o){const wrap=el('div','tt-name'),lab=el('label','',(o.label||'File name')+' '),inp=el('input');inp.type='text';inp.spellcheck=false;inp.setAttribute('aria-label',o.label||'File name');lab.append(inp);
  let tk=null;if(o.tick){tk=el('label','tt-logon');const c=el('input');c.type='checkbox';tk.append(c,' '+o.tick);wrap.append(tk);
   const k='logon.'+prog()+'.'+(o.tickKey||'run');c.checked=S.get(k,true)!==false;
   const show=()=>{lab.hidden=!c.checked;wrap.dispatchEvent(new Event('tt-logon'))};show();
   const all=(TICKS[k]=TICKS[k]||[]);all.push({c,show});
   c.addEventListener('change',()=>{S.set(k,c.checked);all.forEach(t=>{if(t.c!==c)t.c.checked=c.checked;t.show()})})}
  wrap.append(lab);
  const nb=TT.name.attach(inp,o);nb.el=wrap;nb.on=()=>!tk||tk.querySelector('input').checked;return nb}
};
const TICKS={};

/* ================= column order, and which columns to keep, for Excel and CSV downloads ================= */
const hkeys=H=>{const seen={};return H.map(h=>{const b=String(h==null?'':h);seen[b]=(seen[b]||0)+1;return seen[b]>1?b+'#'+seen[b]:b})};
TT.cols={
 /* the saved order, as a list of positions in H (new headings not in the saved list go last, in their own order) */
 order(key,H){const k=hkeys(H),sv=S.get('cols.'+prog()+'.'+key,null),out=[];if(Array.isArray(sv))for(const n of sv){const i=k.indexOf(n);if(i>=0&&!out.includes(i))out.push(i)}for(let i=0;i<H.length;i++)if(!out.includes(i))out.push(i);return out},
 /* the positions in H the person unticked in the Columns box ("left out") */
 off(key,H){const k=hkeys(H),sv=S.get('hide.'+prog()+'.'+key,null);return Array.isArray(sv)?k.map((n,i)=>sv.includes(n)?i:-1).filter(i=>i>=0):[]},
 /* the positions to keep, in the saved order, without the columns that were left out. Never empty: if every column was left out, all are kept. */
 show(key,H){const o=TT.cols.order(key,H),f=TT.cols.off(key,H),s=o.filter(i=>f.indexOf(i)<0);return s.length?s:o},
 /* {H, R} in the saved order and without the columns that were left out. Rows may be arrays. */
 apply(key,H,R){const o=TT.cols.show(key,H);if(o.length===H.length&&o.every((v,i)=>v===i))return{H,R};return{H:o.map(i=>H[i]),R:R.map(r=>o.map(i=>r[i]))}},
 /* the "Columns" button: o = {key, headers:()=>[...], onChange}. Its text says how many columns are left out. */
 button(o){const b=el('button',(o.cls?o.cls+' ':'')+'tt-cols','Columns…');b.type='button';b.title='Choose the order of the columns in the saved file, and leave out the ones you do not need';
  const lab=()=>{let n=0;try{const H=o.headers().map(h=>String(h==null?'':h)),K=typeof o.key==='function'?o.key():o.key;n=H.length-TT.cols.show(K,H).length}catch(e){}b.textContent=n>0?'Columns… ('+n+' left out)':'Columns…'};
  b.onclick=()=>TT.cols.dialog({...o,onChange:()=>{lab();o.onChange&&o.onChange()}});b.addEventListener('pointerenter',lab);b.addEventListener('focus',lab);lab();return b},
 dialog(o){const KEY=typeof o.key==='function'?o.key():o.key,H=o.headers().map(h=>String(h==null?'':h)),k=hkeys(H);let ord=TT.cols.order(KEY,o.headers());const gone=new Set(TT.cols.off(KEY,o.headers()));
  const d=el('div','tt-ask'),box=el('div','box tt-colbox','<h3>Columns</h3><p>Tick the columns you want. Drag a column to where you want it, or use the arrows. The saved file follows this order. Columns you untick are left out of the saved file, and out of the table on the screen where one is shown.</p><div class="tt-collist"></div><p class="tt-colnote" role="status"></p><div class="row"><button type="button" class="rs">Standard columns</button><button type="button" class="pri ok">Done</button></div>');
  box.setAttribute('role','dialog');box.setAttribute('aria-modal','true');d.append(box);const list=box.querySelector('.tt-collist');
  const note=()=>{const n=ord.length-gone.size;box.querySelector('.tt-colnote').textContent=n?(n===ord.length?'All '+n+' columns will be saved.':n+' of '+ord.length+' columns will be saved. '+(ord.length-n)+' left out.'):'Tick at least one column.';box.querySelector('.ok').disabled=!n};
  const draw=()=>{list.innerHTML='';ord.forEach((i,p)=>{const r=el('div','tt-colrow'+(gone.has(i)?' off':'')),nm=el('span','nm'),gr=el('span','grip','⋮⋮');nm.textContent=H[i]===''?'(no title)':H[i];gr.setAttribute('aria-hidden','true');r.title='Drag to move this column, or use the arrows';
   const kp=el('input','on');kp.type='checkbox';kp.checked=!gone.has(i);kp.setAttribute('aria-label','Save the column '+nm.textContent);kp.onchange=()=>{if(kp.checked)gone.delete(i);else gone.add(i);r.classList.toggle('off',!kp.checked);note()};
   const up=el('button','small','▲'),dn=el('button','small','▼');up.type=dn.type='button';up.title='Move up';dn.title='Move down';up.setAttribute('aria-label','Move '+nm.textContent+' up');dn.setAttribute('aria-label','Move '+nm.textContent+' down');up.disabled=p===0;dn.disabled=p===ord.length-1;
   up.onclick=()=>{[ord[p-1],ord[p]]=[ord[p],ord[p-1]];draw();list.children[p-1].querySelector('.small').focus()};dn.onclick=()=>{[ord[p+1],ord[p]]=[ord[p],ord[p+1]];draw();list.children[p+1].querySelector('.small:last-child').focus()};
   r.append(gr,el('span','n',String(p+1)),kp,nm,up,dn);r.addEventListener('pointerdown',e=>drag(e,p,r));list.append(r)});note()};
  /* drag and drop: grab a row (the dots on a touch screen) and drop it where it belongs; the arrows still work */
  const drag=(e,p,row)=>{if(e.button>0||e.target.closest('button,input'))return;if(e.pointerType==='touch'&&!e.target.closest('.grip'))return;
   const rows=[...list.children],top=rows.map(r=>r.offsetTop),h=row.offsetHeight,y0=e.clientY,sc0=list.scrollTop,id=e.pointerId;let on=false,to=p,last=e.clientY;
   const place=()=>{const dy=last-y0+(list.scrollTop-sc0),mid=top[p]+h/2+dy;let t=0;rows.forEach((r,i)=>{if(i!==p&&top[i]+r.offsetHeight/2<mid)t++});to=t;
    row.style.transform='translateY('+dy+'px)';rows.forEach((r,i)=>{if(i===p)return;const sh=(to<p&&i>=to&&i<p)?h:(to>p&&i>p&&i<=to)?-h:0;r.style.transform=sh?'translateY('+sh+'px)':''})};
   let timer=0;const auto=()=>{if(!on)return;const b=list.getBoundingClientRect();let st=0;if(last<b.top+22)st=-12;else if(last>b.bottom-22)st=12;if(st){list.scrollTop+=st;place()}timer=requestAnimationFrame(auto)};
   const mv=ev=>{if(ev.pointerId!==id)return;last=ev.clientY;if(!on){if(Math.abs(last-y0)<4)return;on=true;row.classList.add('tt-dragging');list.classList.add('tt-sorting');try{row.setPointerCapture(id)}catch(x){}timer=requestAnimationFrame(auto)}ev.preventDefault();place()};
   const end=ev=>{if(ev.pointerId!==id)return;window.removeEventListener('pointermove',mv);window.removeEventListener('pointerup',end);window.removeEventListener('pointercancel',end);cancelAnimationFrame(timer);
    if(!on)return;try{row.releasePointerCapture(id)}catch(x){}const ok=ev.type==='pointerup'&&to!==p;if(ok){const[m]=ord.splice(p,1);ord.splice(to,0,m)}draw();if(ok){const b=list.children[to];b&&b.classList.add('tt-dropped');setTimeout(()=>b&&b.classList.remove('tt-dropped'),600)}};
   window.addEventListener('pointermove',mv);window.addEventListener('pointerup',end);window.addEventListener('pointercancel',end)};
  const close=()=>{document.removeEventListener('keydown',kd,true);d.remove()},kd=e=>{if(e.key==='Escape'){e.preventDefault();e.stopPropagation();close()}};
  box.querySelector('.rs').onclick=()=>{ord=H.map((_,i)=>i);gone.clear();draw()};
  box.querySelector('.ok').onclick=()=>{if(gone.size>=ord.length)return;const names=ord.map(i=>k[i]),hide=ord.filter(i=>gone.has(i)).map(i=>k[i]);if(ord.every((v,i)=>v===i))S.del('cols.'+prog()+'.'+KEY);else S.set('cols.'+prog()+'.'+KEY,names);if(hide.length)S.set('hide.'+prog()+'.'+KEY,hide);else S.del('hide.'+prog()+'.'+KEY);close();o.onChange&&o.onChange()};
  d.onclick=e=>{if(e.target===d)close()};document.addEventListener('keydown',kd,true);draw();document.body.append(d);box.querySelector('.ok').focus()}
};

/* ================= tabs: two or more views of one result, with the totals kept above them ================= */
let tabSeq=0;
TT.tabs={
 /* tabs = [{label, node}] (node may be one element or a list). Each node is moved into its own panel, so the code that fills it keeps working.
    o = {label (what a screen reader calls the group), start (the tab open first, default 0), onSelect(i)}.
    Returns {el, select(i), name(i,text), hide(i,yes), at()}. Put .el where the first node was. */
 make(tabs,o){o=o||{};const id='tt-tabs-'+(++tabSeq),root=el('div','tt-tabs'),bar=el('div','tt-tabbar'),bt=[],pn=[];let cur=-1;
  bar.setAttribute('role','tablist');if(o.label)bar.setAttribute('aria-label',o.label);
  const vis=()=>bt.map((b,i)=>i).filter(i=>!bt[i].hidden);
  const sel=(i,focus)=>{if(!vis().length)return;if(bt[i]==null||bt[i].hidden)i=vis()[0];cur=i;bt.forEach((b,j)=>{const on=j===i;b.setAttribute('aria-selected',on?'true':'false');b.tabIndex=on?0:-1;b.classList.toggle('on',on);pn[j].hidden=!on});if(focus)bt[i].focus();o.onSelect&&o.onSelect(i)};
  tabs.forEach((t,i)=>{const b=el('button','tt-tab'),p=el('div','tt-pane');b.type='button';b.id=id+'-t'+i;p.id=id+'-p'+i;b.setAttribute('role','tab');b.setAttribute('aria-controls',p.id);p.setAttribute('role','tabpanel');p.setAttribute('aria-labelledby',b.id);b.textContent=t.label;
   [].concat(t.node).forEach(n=>n&&p.append(n));
   b.onclick=()=>sel(i);
   b.onkeydown=e=>{const v=vis(),at=v.indexOf(i);let to=-1;if(e.key==='ArrowRight'||e.key==='ArrowDown')to=v[(at+1)%v.length];else if(e.key==='ArrowLeft'||e.key==='ArrowUp')to=v[(at-1+v.length)%v.length];else if(e.key==='Home')to=v[0];else if(e.key==='End')to=v[v.length-1];if(to>=0){e.preventDefault();sel(to,true)}};
   bt.push(b);pn.push(p);bar.append(b)});
  root.append(bar);pn.forEach(p=>root.append(p));sel(o.start||0);bar.hidden=vis().length<2;
  return{el:root,select:i=>sel(i),at:()=>cur,name(i,text){bt[i].textContent=text},hide(i,yes){bt[i].hidden=!!yes;if(yes&&cur===i)sel(0);else if(cur<0||bt[cur].hidden)sel(0);bar.hidden=vis().length<2}}}
};

/* ================= an Excel file with no outside library (used for the skipped-files log) ================= */
const CRC=(()=>{const t=new Uint32Array(256);for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;t[n]=c>>>0}return t})();
const crc32=u=>{let c=~0;for(let i=0;i<u.length;i++)c=CRC[(c^u[i])&255]^(c>>>8);return(~c)>>>0};
function zipStore(files){const enc=new TextEncoder(),parts=[],cen=[];let off=0;const d=new Date(),dt=((d.getFullYear()-1980)<<9)|((d.getMonth()+1)<<5)|d.getDate(),tm=(d.getHours()<<11)|(d.getMinutes()<<5)|(d.getSeconds()>>1);
 for(const f of files){const nm=enc.encode(f.name),u=enc.encode(f.text),c=crc32(u),h=new DataView(new ArrayBuffer(30));h.setUint32(0,0x04034b50,true);h.setUint16(4,20,true);h.setUint16(6,0x0800,true);h.setUint16(8,0,true);h.setUint16(10,tm,true);h.setUint16(12,dt,true);h.setUint32(14,c,true);h.setUint32(18,u.length,true);h.setUint32(22,u.length,true);h.setUint16(26,nm.length,true);h.setUint16(28,0,true);
  parts.push(new Uint8Array(h.buffer),nm,u);const g=new DataView(new ArrayBuffer(46));g.setUint32(0,0x02014b50,true);g.setUint16(4,20,true);g.setUint16(6,20,true);g.setUint16(8,0x0800,true);g.setUint16(10,0,true);g.setUint16(12,tm,true);g.setUint16(14,dt,true);g.setUint32(16,c,true);g.setUint32(20,u.length,true);g.setUint32(24,u.length,true);g.setUint16(28,nm.length,true);g.setUint32(42,off,true);cen.push(new Uint8Array(g.buffer),nm);off+=30+nm.length+u.length}
 const cl=cen.reduce((a,x)=>a+x.length,0),e=new DataView(new ArrayBuffer(22));e.setUint32(0,0x06054b50,true);e.setUint16(8,files.length,true);e.setUint16(10,files.length,true);e.setUint32(12,cl,true);e.setUint32(16,off,true);
 return new Blob([...parts,...cen,new Uint8Array(e.buffer)],{type:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'})}
TT.xlsx={
 /* sheets = [{name, H:[headings], R:[[cells]], w:[column widths]}] -> a Blob. Headings are bold and the top row is frozen. */
 blob(sheets){const X='<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',NS='http://schemas.openxmlformats.org/spreadsheetml/2006/main',x=s=>String(s==null?'':s).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g,'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'),
  col=n=>{let s='';for(n++;n>0;n=((n-1)/26)|0)s=String.fromCharCode(65+(n-1)%26)+s;return s},
  cell=(v,r,c,st)=>typeof v==='number'&&isFinite(v)?`<c r="${col(c)}${r}"${st?' s="1"':''}><v>${v}</v></c>`:`<c r="${col(c)}${r}" t="inlineStr"${st?' s="1"':' s="2"'}><is><t xml:space="preserve">${x(v)}</t></is></c>`,
  nm=(s,i)=>x(String(s||'Sheet'+(i+1)).replace(/[\[\]:*?\/\\]/g,'_').slice(0,31)),
  sh=sheets.map(s=>{const H=s.H||[],R=s.R||[],w=s.w||H.map(()=>22);return X+`<worksheet xmlns="${NS}"><sheetViews><sheetView workbookViewId="0">${H.length?'<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>':''}</sheetView></sheetViews><cols>${w.map((v,i)=>`<col min="${i+1}" max="${i+1}" width="${v}" customWidth="1"/>`).join('')}</cols><sheetData>${H.length?`<row r="1">${H.map((h,c)=>cell(h,1,c,1)).join('')}</row>`:''}${R.map((r,i)=>`<row r="${i+(H.length?2:1)}">${r.map((v,c)=>cell(v,i+(H.length?2:1),c,0)).join('')}</row>`).join('')}</sheetData></worksheet>`});
  return zipStore([
   {name:'[Content_Types].xml',text:X+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'+sheets.map((s,i)=>`<Override PartName="/xl/worksheets/sheet${i+1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`).join('')+'</Types>'},
   {name:'_rels/.rels',text:X+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>'},
   {name:'xl/workbook.xml',text:X+`<workbook xmlns="${NS}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>${sheets.map((s,i)=>`<sheet name="${nm(s.name,i)}" sheetId="${i+1}" r:id="rId${i+1}"/>`).join('')}</sheets></workbook>`},
   {name:'xl/_rels/workbook.xml.rels',text:X+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+sheets.map((s,i)=>`<Relationship Id="rId${i+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet${i+1}.xml"/>`).join('')+`<Relationship Id="rId${sheets.length+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>`},
   {name:'xl/styles.xml',text:X+`<styleSheet xmlns="${NS}"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="3"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/><xf numFmtId="49" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>`},
   ...sh.map((t,i)=>({name:`xl/worksheets/sheet${i+1}.xml`,text:t}))])}
};

/* ================= skipped files: the person decides what happens to them, and a log says why ================= */
const SKN=/[\\/:*?"<>|\u0000-\u001f]/g;
const hasEntry=async(d,n)=>{try{await d.getFileHandle(n);return true}catch(e){}try{await d.getDirectoryHandle(n);return true}catch(e){}return false};
const freeName=async(d,n)=>{if(!await hasEntry(d,n))return n;const i=n.lastIndexOf('.'),b=i>0?n.slice(0,i):n,x=i>0?n.slice(i):'';for(let k=2;;k++){const m=`${b} (${k})${x}`;if(!await hasEntry(d,m))return m}};
const sameBytes=async(a,b)=>{if(a.size!==b.size)return false;const st=4194304;for(let o=0;o<a.size;o+=st){const[p,q]=await Promise.all([a.slice(o,o+st).arrayBuffer(),b.slice(o,o+st).arrayBuffer()]),u=new Uint8Array(p),v=new Uint8Array(q);for(let i=0;i<u.length;i++)if(u[i]!==v[i])return false}return true};
const sdl=(n,b)=>{const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=n;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),4000)};
TT.skip={
 /* o = {key, host (element the row is added to, optional), moves:()=>true when the program moves files, false when it only copies, dflt:'leave'|'put', folder:'Skipped', logOnly:true when there is no file to move (only the log), logNote}
    returns C: C.el (the row), C.mode(), C.folder(), C.refresh(), C.list(), C.finish(list, {root, tool, from, tick}) */
 box(o){o=o||{};const key='skip.'+prog()+'.'+(o.key||'main'),sv=S.get(key,null)||{};
  const w=el('div','tt-skip'),md=el('select'),fn=el('input'),note=el('div','tt-skipnote');
  md.innerHTML='<option value="leave">Leave them where they are<option value="put">Put them in a folder</option>';md.value=o.logOnly?'leave':sv.md==='put'||sv.md==='leave'?sv.md:(o.dflt||'leave');
  fn.type='text';fn.spellcheck=false;fn.value=typeof sv.fn==='string'&&sv.fn?sv.fn:(o.folder||'Skipped');fn.setAttribute('aria-label','Name of the folder for skipped files');md.setAttribute('aria-label','What to do with skipped files');
  const l1=el('label','','Files the program skips '),l2=el('label','tt-skfl','Folder name ');l1.append(md);l2.append(fn);if(o.logOnly)l1.hidden=true;
  const nb=TT.name.box({key:'skiplog.'+(o.key||'main'),label:'Name of the skipped-files log',def:'Skipped_files_{stamp}',ext:'.xlsx',tick:'Save a skipped-files log',tickKey:'skip'});
  w.append(l1,l2,nb.el,note);
  const C={el:w,nb,
   mode:()=>md.value,
   folder:()=>{let s=fn.value.replace(SKN,'_').replace(/\s+/g,' ').trim().replace(/^\.+|[. ]+$/g,'');return s||'Skipped'},
   moves:()=>o.moves?!!o.moves():true,
   refresh(){const mv=C.moves(),f=C.folder();md.options[1].textContent=mv?'Move them into a folder':'Copy them into a folder (the originals stay)';l2.hidden=md.value!=='put';
    const on=nb.on(),off=' The skipped-files log is switched off, so none is saved; the message on the screen still says how many were skipped.';
    note.textContent=md.value==='put'?(mv?`Each skipped file is copied into “${f}”, checked to be identical, and only then removed from where it was. Nothing is deleted.`:`Each skipped file is copied into “${f}” and the original stays where it is.`)+(on?' The log is saved in that folder too.':off):(o.logOnly?(o.logNote||'A list of what was skipped, and why, downloads as an Excel file.'):'Nothing in your folders changes. The log of what was skipped, and why, downloads as an Excel file.')+(on?'':off)},
   list(){const items=[];return{items,add(e){items.push(e)},get n(){return items.length}}},
   /* does everything for the skipped files, then writes the log (f.handled:true = the program already moved them and set .did and .now; only the log is written). Returns null when nothing was skipped, else {n,moved,failed,msg,bad,logName,where}. f.H can replace the five column headings, f.noun ('folder', 'cell') the word used in the message; an item can set .did itself (for example 'Not written').
      Each item: {n:name, p:'sub/folder/' it was in, why, d:folder handle, h:file handle}. Items without d and h are only listed in the log. */
   async finish(list,f){const E=list.items;if(!E.length)return null;f=f||{};const mv=f.moves!==undefined?!!f.moves:C.moves(),put=md.value==='put'&&!!f.root,folder=C.folder();
    let dir=null,moved=0,failed=0,notMovable=0,msg='';
    if(put){try{dir=await f.root.getDirectoryHandle(folder,{create:true})}catch(e){failed=E.length;E.forEach(x=>x.did='Could not move: '+(e.message||e));msg='Could not make the folder “'+folder+'”: '+(e.message||e)}}
    let i=0;
    for(const x of E){x.did=x.did||'Left where it is';x.now=x.now||'';i++;
     if(f.handled){}
     else if(put&&dir&&x.d&&x.h){try{let d=dir;for(const s of String(x.p||'').split('/').filter(Boolean))d=await d.getDirectoryHandle(s,{create:true});const name=await freeName(d,x.n),src=await x.h.getFile(),out=await(await d.getFileHandle(name,{create:true})).createWritable();await src.stream().pipeTo(out);
       const back=await(await d.getFileHandle(name)).getFile();if(!await sameBytes(src,back)){try{await d.removeEntry(name)}catch(e){}throw Error('the copy did not match the original, so it was deleted and the original was left alone')}
       if(mv){try{await x.d.removeEntry(x.n);x.did='Moved'}catch(e){x.did='Copied, but the original could not be removed: '+(e.message||e)}}else x.did='Copied (the original stays)';
       x.now=folder+'/'+String(x.p||'')+name;moved++}catch(e){failed++;x.did='Could not move: '+(e.message||e)}}
     else if(put&&dir)notMovable++;
     if(f.tick&&(i%20===0||i===E.length))await f.tick(i,E.length);}
    if(f.handled){moved=E.filter(x=>/^(Moved|Copied)/.test(x.did)).length;failed=E.filter(x=>/^Could not/.test(x.did)).length;notMovable=0}
    const root=f.rootName||(f.root&&f.root.name)||'';
    const rows=E.map(x=>[x.n,(root?root+(x.p?'/':''):'')+String(x.p||'').replace(/\/$/,''),x.why||'',x.did,x.now]);
    const when=new Date(),stamp=when.toLocaleString();
    const info=[['Program',prog()],['Tool',f.tool||''],['Date',stamp],['Folder',root],['What to do with skipped files',put?(mv?'Move them into “'+folder+'”':'Copy them into “'+folder+'” (originals stay)'):'Leave them where they are'],['Files skipped',E.length],['Moved or copied into the folder',moved],['Could not be moved',failed],['Only listed (nothing to move)',put?notMovable:0]];
    const blob=TT.xlsx.blob([{name:'Skipped files',H:f.H||['File','Folder it was in','Why it was skipped','What was done','Now in'],R:rows,w:[40,36,64,30,48]},{name:'About this run',H:['Item','Value'],R:info,w:[34,60]}]),logName=nb.get('.xlsx');
    let where='';
    if(!nb.on())where='not saved (you switched it off)';
    else if(put&&dir){try{const nm=await freeName(dir,logName),w=await(await dir.getFileHandle(nm,{create:true})).createWritable();await w.write(blob);await w.close();where='saved in “'+folder+'” as '+nm}catch(e){sdl(logName,blob);where='downloaded as '+logName+' (it could not be saved in the folder: '+(e.message||e)+')'}}
    else{sdl(logName,blob);where='downloaded as '+logName}
    const bad=failed>0;
    const noun=f.noun||'file';msg=msg||`${E.length} ${noun}${E.length==1?'':'s'} skipped. ${put?`${moved} ${mv?'moved':'copied'} into “${folder}”${failed?`, ${failed} could not be moved (see the log)`:''}.`:f.noun?'':'Left where they are.'} Log ${where}.`.replace('  ',' ');
    return{n:E.length,moved,failed,bad,msg,logName,where,rows}}
  };
  nb.el.addEventListener('tt-logon',()=>C.refresh());md.onchange=()=>{S.set(key,{md:md.value,fn:fn.value});C.refresh()};fn.oninput=()=>{S.set(key,{md:md.value,fn:fn.value});C.refresh()};C.refresh();
  if(o.host)o.host.append(w);return C}
};

/* ================= drag and drop of files and folders ================= */
let pend=null;
function patchPickers(){if(patchPickers.done)return;patchPickers.done=1;
 if(window.showDirectoryPicker){const o=window.showDirectoryPicker.bind(window);window.showDirectoryPicker=function(op){if(pend&&pend.kind==='directory'){const h=pend;pend=null;return Promise.resolve(h)}return o(op)}}
 if(window.showOpenFilePicker){const o=window.showOpenFilePicker.bind(window);window.showOpenFilePicker=function(op){if(pend&&pend.kind==='file'){const h=pend;pend=null;return Promise.resolve([h])}return o(op)}}}
const hasFiles=e=>{const t=e.dataTransfer&&e.dataTransfer.types;return !!t&&(t.indexOf?t.indexOf('Files')>=0:[].includes.call(t,'Files'))};
/* a safety net: a file dropped outside a drop area must not make the browser open it and leave the program */
function guard(){if(guard.done)return;guard.done=1;
 window.addEventListener('dragover',e=>{if(hasFiles(e)&&!(e.target.closest&&e.target.closest('input[type=file]')))e.preventDefault()});
 window.addEventListener('drop',e=>{if(hasFiles(e)&&!(e.target.closest&&e.target.closest('input[type=file]')))e.preventDefault()})}
async function perm(h){try{if(h.requestPermission&&await h.queryPermission({mode:'readwrite'})!=='granted')await h.requestPermission({mode:'readwrite'})}catch(e){}}
/* what was dropped: {files:[File], handles:[FileSystemHandle]}. Must be called inside the drop event, before any await. */
function gather(e){const dt=e.dataTransfer,files=[...(dt.files||[])],items=[...(dt.items||[])].filter(i=>i.kind==='file'),ps=items.map(i=>{try{return i.getAsFileSystemHandle?i.getAsFileSystemHandle().catch(()=>null):Promise.resolve(null)}catch(x){return Promise.resolve(null)}});
 return Promise.all(ps).then(hs=>({files,handles:hs.filter(Boolean)}))}
function msg(zone,text){let m=zone.querySelector(':scope>.tt-dropmsg');if(!m){m=el('div','tt-dropmsg');m.setAttribute('role','status');zone.prepend(m)}m.textContent=text;clearTimeout(m._t);m._t=setTimeout(()=>m.remove(),5000)}
TT.drop={
 gather,perm,msg,
 /* every file inside a dropped folder, as File objects that remember their path (webkitRelativePath), like the folder picker gives */
 async walk(dir,path,out){path=path||dir.name;out=out||[];for await(const h of dir.values()){if(h.kind==='directory')await TT.drop.walk(h,path+'/'+h.name,out);else{const f=await h.getFile();try{Object.defineProperty(f,'webkitRelativePath',{value:path+'/'+f.name})}catch(e){}out.push(f)}}return out},
 /* zone: an element that accepts drops. o = {folder(handle), files(files, handles), hint, say} */
 on(zone,o){guard();zone.classList.add('tt-zone');let n=0;
  zone.addEventListener('dragenter',e=>{if(hasFiles(e)){e.stopPropagation();n++;zone.classList.add('tt-over')}});
  zone.addEventListener('dragover',e=>{if(hasFiles(e)){e.preventDefault();e.stopPropagation();e.dataTransfer.dropEffect='copy'}});
  zone.addEventListener('dragleave',e=>{if(hasFiles(e))e.stopPropagation();n=Math.max(0,n-1);if(!n)zone.classList.remove('tt-over')});
  zone.addEventListener('drop',e=>{if(!hasFiles(e))return;e.preventDefault();e.stopPropagation();n=0;zone.classList.remove('tt-over');const g=gather(e);
   g.then(async r=>{try{const dir=r.handles.find(h=>h.kind==='directory');
    if(dir&&o.folder){await perm(dir);o.folder(dir,r)}
    else if(r.files.length&&o.files)o.files(r.files,r.handles);
    else msg(zone,o.say||(o.folder&&!o.files?'Drop a folder here.':'Drop a file here.'))}catch(x){msg(zone,x&&x.message||String(x))}})});
  if(o.hint!==false){const b=zone.querySelector(o.hintAfter||'button');if(b&&!zone.querySelector('.tt-hint')){const s=el('span','muted tt-hint',o.hint||'or drop here');b.insertAdjacentElement('afterend',s)}}},
 /* drop on `zone` = the same as choosing in the program's own folder / file picker: `btn` is the program's button, kind 'folder' or 'file' */
 pick(zone,btn,kind,label){patchPickers();const word=kind==='file'?'file':'folder';
  TT.drop.on(zone,{hint:label||('or drop a '+word+' here'),hintAfter:null,say:'Drop a '+word+' here.',
   folder:kind==='folder'?h=>{pend=h;btn.click();setTimeout(()=>{pend=null},100)}:null,
   files:kind==='file'?(fs,hs)=>{const h=hs.find(x=>x.kind==='file');if(!h)return msg(zone,'This browser did not hand over the file for editing. Click the button and choose it instead.');pend=h;btn.click();setTimeout(()=>{pend=null},100)}:null});
  if(!zone.querySelector('.tt-hint')){const s=el('span','muted tt-hint',label||('or drop a '+word+' here'));btn.insertAdjacentElement('afterend',s)}},
 /* drop files onto `zone` and feed them to a normal <input type=file> as if they were chosen there */
 input(zone,inp,hint){TT.drop.on(zone,{hint:hint||false,files:fs=>{const dt=new DataTransfer();const ok=[...fs].filter(f=>!inp.accept||inp.accept.split(',').some(a=>{a=a.trim().toLowerCase();return a[0]==='.'?f.name.toLowerCase().endsWith(a):f.type===a}));(inp.multiple?ok:ok.slice(0,1)).forEach(f=>dt.items.add(f));if(!dt.files.length)return msg(zone,'That file type is not accepted here ('+inp.accept+').');inp.files=dt.files;inp.dispatchEvent(new Event('change',{bubbles:true}))}})}
};

/* ================= the "i" explanation buttons (Round 13) =================
   TT.info.rules({'Label text':'what it does', 'Other label':['Heading of the box','paragraph','paragraph'], 'Not needed':false})
   finds every label, heading, summary and table heading whose text matches (case, colon, ... and a (count) do not matter), now and whenever the page changes,
   and puts a round "i" button next to it. A tap, click or Enter opens one small box; Esc, a tap outside, scrolling or resizing closes it.
   TT.info.missing() lists the labels and table headings that still have no rule (used by the tests). */
const IN={map:new Map(),pre:[],fb:[],pop:null,cur:null,timer:null,SEL:'label,legend,h2,h3,h4,summary,th,.lab'};
const ink=t=>String(t||'').toLowerCase().replace(/\s+/g,' ').replace(/\(\s*[\d,.]+[^)]*\)/g,' ').replace(/[\u2026:]|\.{3}/g,' ').replace(/\s+/g,' ').trim();
const own=e=>{const c=e.cloneNode(true);c.querySelectorAll('select,input,textarea,option,button,script,style,.tt-i,.ti,.tt-hint,.tt-nm,.muted,small').forEach(x=>x.remove());return c.textContent.replace(/\s+/g,' ').trim()};
const popClose=()=>{if(IN.pop){IN.pop.remove();IN.pop=null}if(IN.cur){IN.cur.setAttribute('aria-expanded','false');IN.cur=null}};
const popOpen=(b,title,paras)=>{
  if(IN.cur===b){popClose();return}
  popClose();const p=el('div','tt-pop');p.setAttribute('role','dialog');p.setAttribute('aria-label',title);
  p.innerHTML='<b class="tt-pt">'+esc(title)+'</b>'+paras.map(x=>'<p>'+x+'</p>').join('');
  document.body.appendChild(p);IN.pop=p;IN.cur=b;b.setAttribute('aria-expanded','true');
  const r=b.getBoundingClientRect(),W=window.innerWidth,H=window.innerHeight,w=Math.min(360,W-20);p.style.width=w+'px';
  let x=Math.max(10,Math.min(r.left+r.width/2-w/2,W-w-10)),y=r.bottom+8;const ph=p.offsetHeight;
  if(y+ph>H-8&&r.top-8-ph>8)y=r.top-8-ph;else if(y+ph>H-8)y=Math.max(8,H-8-ph);
  p.style.left=x+'px';p.style.top=y+'px'};
document.addEventListener('click',e=>{if(IN.pop&&!e.target.closest('.tt-pop,.tt-i'))popClose()},true);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&IN.pop){const b=IN.cur;popClose();if(b)b.focus()}});
window.addEventListener('resize',popClose);window.addEventListener('scroll',e=>{if(IN.pop&&!(e.target&&e.target.closest&&e.target.closest('.tt-pop')))popClose()},true);
const mk=(title,v)=>{const paras=(Array.isArray(v)?v:[v]).map(String);let t=title;
  /* an array is [heading, paragraph, paragraph…]: the first entry is the heading of the box (a leading = is allowed and ignored) */
  if(Array.isArray(v)&&v.length>1){t=paras.shift().replace(/^=/,'')}
  const b=el('button','tt-i');b.type='button';b.setAttribute('aria-haspopup','dialog');b.setAttribute('aria-expanded','false');b.setAttribute('aria-label','What is '+t+'?');b.title='What is this?';
  b.addEventListener('click',e=>{e.preventDefault();e.stopPropagation();popOpen(b,t,paras)});
  b.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.stopPropagation()}});return b};
const place=(e,b)=>{
  if(e.tagName==='LABEL'){const c=e.querySelector('select,input:not([type=checkbox]):not([type=radio]),textarea,.fmhost'),lead=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());
    if(c&&lead&&c.parentNode===e){e.insertBefore(b,c);return}}
  e.appendChild(b)};
function apply(){IN.timer=null;
  for(const e of document.querySelectorAll(IN.SEL)){if(e.dataset.tti||e.hasAttribute('data-noi')||e.closest('aside,.tt-panelhead,[data-noi]'))continue;
    const t=own(e),k=ink(t);if(!k)continue;let v=IN.map.get(k);if(v===undefined)for(const[pf,pv]of IN.pre)if(k.startsWith(pf)){v=pv;break}if(v===undefined)for(const[sl,fn]of IN.fb)if(e.matches(sl)){v=fn(t);break}if(v===undefined)continue;e.dataset.tti='1';if(v===false)continue;
    place(e,mk(t.replace(/[:\u2026]+$|\.{3}$/,'').trim(),v))}}
const sched=()=>{if(IN.timer==null)IN.timer=setTimeout(apply,120)};
let obs=null;
TT.info={
  rules(o){for(const k of Object.keys(o)){if(/\*$/.test(k))IN.pre.push([ink(k.slice(0,-1)),o[k]]);else IN.map.set(ink(k),o[k])}sched();
    if(!obs&&document.body){obs=new MutationObserver(ms=>{if(ms.some(m=>[...m.addedNodes].some(n=>!(n.classList&&(n.classList.contains('tt-i')||n.classList.contains('tt-pop'))))))sched()});obs.observe(document.body,{childList:true,subtree:true})}},
  /* for elements whose text comes from the person's own data (PDF field names, column names): fallback(selector, text => [title, paragraph…]) */
  fallback(sel,fn){IN.fb.push([sel,fn]);sched()},
  /* one-off: put an "i" at the end of any element */
  add(e,title,text){if(!e||e.querySelector(':scope>.tt-i'))return;e.appendChild(mk(title,text))},
  apply,
  /* the labels and table headings that have no rule yet (a rule of false means "no i needed") */
  missing(all){const out=[];for(const e of document.querySelectorAll(all?IN.SEL:'label,th')){if(e.hasAttribute('data-noi')||e.closest('aside,.tt-panelhead,[data-noi]')||e.querySelector('.tt-i')||e.dataset.tti)continue;const t=own(e);if(!ink(t))continue;out.push(t)}return[...new Set(out)]},
  close:popClose};
TT.info.rules({
 'Save a log file':['Save a log file','Ticked (the usual): every time this tool changes, copies, renames, saves or exports something, it also saves a text log of what it did: the settings used, every change and any problems.','Unticked: no log file is saved. The messages on the screen still show what happened. A preview never makes a log either way.','Your choice is remembered on this computer, and it applies to every tool in this program.'],
 'Save a skipped-files log':['Save a skipped-files log','Ticked (the usual): when files or folders are skipped, an Excel list of what was skipped, why, and where each one ended up is saved.','Unticked: no skipped-files log is saved. Skipped files are still left alone or moved the way you chose above, and the message on the screen still says how many were skipped. Without the list, the only record of where they went is the folder they were put in.','Your choice is remembered on this computer.']});
if(document.readyState!=='loading')sched();else document.addEventListener('DOMContentLoaded',sched);
})();
