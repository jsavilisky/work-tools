'use strict';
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
/*/tt:js*/
/* ====================== basic helpers ====================== */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
function h(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  if (attrs) for (const [k, v] of Object.entries(attrs)) {
    if (v === false || v == null) continue;
    if (k === 'class') e.className = v;
    else if (k === 'html') e.innerHTML = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (v === true) e.setAttribute(k, '');
    else e.setAttribute(k, v);
  }
  for (const c of kids.flat(3)) { if (c == null || c === false) continue; e.append(c.nodeType ? c : document.createTextNode(String(c))); }
  return e;
}
function esc(s) { return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); }
const tick = () => new Promise(r => setTimeout(r, 0));
const pad2 = n => String(n).padStart(2, '0');
function stamp(d = new Date()) { return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()) + ' ' + pad2(d.getHours()) + ':' + pad2(d.getMinutes()) + ':' + pad2(d.getSeconds()); }
function fileStamp(d = new Date()) { return d.getFullYear() + pad2(d.getMonth() + 1) + pad2(d.getDate()) + '_' + pad2(d.getHours()) + pad2(d.getMinutes()) + pad2(d.getSeconds()); }
function fmtBytes(n) { if (n < 1024) return n + ' B'; if (n < 1048576) return (n / 1024).toFixed(1) + ' KB'; if (n < 1073741824) return (n / 1048576).toFixed(1) + ' MB'; return (n / 1073741824).toFixed(2) + ' GB'; }
function plural(n, w, p) { return n + ' ' + (n === 1 ? w : (p || w + 's')); }
function stripExt(name) { return name.replace(/\.[^./\\]+$/, ''); }
function extOf(name) { const m = /\.([^./\\]+)$/.exec(name); return m ? m[1].toLowerCase() : ''; }
function naturalCompare(a, b) { return String(a).localeCompare(String(b), undefined, { numeric: true, sensitivity: 'base' }); }
const WIN_RESERVED = /^(con|prn|aux|nul|com[1-9]|lpt[1-9])$/i;
function safeFileName(s, fallback = 'file') {
  s = String(s).replace(/[\\/:*?"<>|\u0000-\u001f]/g, '_').replace(/\s+/g, ' ').trim().replace(/[. ]+$/, '');
  if (s.length > 100) s = s.slice(0, 100).trim();
  if (!s) s = fallback;
  if (WIN_RESERVED.test(s)) s = '_' + s;
  return s;
}
function uniqueName(name, used, sep = '_') { // used: Set of lower-case names
  let n = name, i = 2; const m = /^(.*?)(\.[^.]+)?$/.exec(name); const base = m[1], ext = m[2] || '';
  while (used.has(n.toLowerCase())) { n = base + sep + i + ext; i++; }
  used.add(n.toLowerCase()); return n;
}

/* ====================== columns ====================== */
function colLetter(i) { let s = '', n = i + 1; while (n > 0) { const m = (n - 1) % 26; s = String.fromCharCode(65 + m) + s; n = Math.floor((n - 1) / 26); } return s; }
function colIndex(L) { L = String(L).trim().toUpperCase(); if (!/^[A-Z]{1,3}$/.test(L)) return -1; let n = 0; for (const ch of L) n = n * 26 + (ch.charCodeAt(0) - 64); return n - 1; }
function parseColList(str) { // "A,C,E-G" -> [0,2,4,5,6]
  const out = [];
  for (const part of String(str).split(/[,;\s]+/).filter(Boolean)) {
    const m = part.split('-');
    if (m.length === 2) { const a = colIndex(m[0]), b = colIndex(m[1]); if (a < 0 || b < 0) throw new Error('Bad column range: ' + part); for (let i = Math.min(a, b); i <= Math.max(a, b); i++) out.push(i); }
    else { const a = colIndex(part); if (a < 0) throw new Error('Bad column: "' + part + '" (use letters like A, C, E-G)'); out.push(a); }
  }
  return [...new Set(out)];
}

/* ====================== value formatting ====================== */
function fmtDate(d) {
  const y = d.getUTCFullYear(), H = d.getUTCHours(), M = d.getUTCMinutes(), S = d.getUTCSeconds();
  if (y === 1899) return pad2(H) + ':' + pad2(M) + ':' + pad2(S);
  return y + '-' + pad2(d.getUTCMonth() + 1) + '-' + pad2(d.getUTCDate()) + ((H || M || S) ? ' ' + pad2(H) + ':' + pad2(M) + ':' + pad2(S) : '');
}
function numText(n) { if (!isFinite(n)) return String(n); return String(Number(n.toPrecision(15))); }
function cellText(v) { if (v == null) return ''; if (v instanceof Date) return fmtDate(v); if (typeof v === 'number') return numText(v); if (typeof v === 'boolean') return v ? 'TRUE' : 'FALSE'; return String(v); }
function isBlank(v) { return v == null || (typeof v === 'string' && v.trim() === ''); }
function makeNormalizer(o) { // {trim, ci, seps, zeros}
  return v => {
    let s = cellText(v);
    if (o.trim !== false) s = s.replace(/[\u00A0\u2007\u202F]/g, ' ').replace(/[\u200B-\u200D\uFEFF]/g, '').replace(/\s+/g, ' ').trim();
    if (o.seps) s = s.replace(/[\s\-_.\/\\]+/g, '-');
    if (o.zeros) s = s.replace(/^0+(?=\d)/, '');
    if (o.ci !== false) s = s.toLowerCase();
    return s;
  };
}

/* ====================== messages / errors ====================== */
function showError(e) {
  const msg = (e && e.message) ? e.message : String(e);
  console.error(e);
  let bar = $('#errbar'); if (!bar) return alert(msg);
  bar.hidden = false; bar.className = 'errbar'; bar.innerHTML = ''; bar.append(h('button', { class: 'small', onclick: () => { bar.hidden = true; } }, 'Close'), '⚠ ' + msg);
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
function showNote(msg) { // a calm message (not an error), in the same bar
  const bar = $('#errbar'); if (!bar) return;
  bar.hidden = false; bar.className = 'errbar note'; bar.innerHTML = ''; bar.append(h('button', { class: 'small', onclick: () => { bar.hidden = true; } }, 'Close'), msg);
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
function clearError() { const bar = $('#errbar'); if (bar) bar.hidden = true; }
window.addEventListener('error', ev => showError(ev.error || ev.message));
window.addEventListener('unhandledrejection', ev => showError(ev.reason));
function safe(fn) { return async (...a) => { try { clearError(); return await fn(...a); } catch (e) { Progress.reset(); if (e instanceof Stopped) showNote(e.message); else showError(e); } }; }

/* ====================== downloads & log ====================== */
function downloadBlob(blob, name) {
  const a = document.createElement('a'); const url = URL.createObjectURL(blob);
  a.href = url; a.download = name; document.body.appendChild(a); a.click();
  setTimeout(() => { a.remove(); URL.revokeObjectURL(url); }, 5000);
}
class RunLog {
  constructor(tool, ver) {
    this.lines = []; this.tool = tool; this.ver = ver;
    this.add('='.repeat(64)); this.add(tool + ' v' + ver + ' - run log'); this.add('Run started: ' + stamp()); this.add('='.repeat(64));
  }
  add(s = '') { this.lines.push(String(s)); return this; }
  head(s) { this.add(''); this.add('--- ' + s + ' ---'); return this; }
  text() { return this.lines.join('\r\n') + '\r\n'; }
  blob() { return new Blob(['\uFEFF' + this.text()], { type: 'text/plain;charset=utf-8' }); }
}
function logBox(root) { // adds the auto-log checkbox + manual log button; returns controller
  const chk = h('input', { type: 'checkbox', id: 'autoLog' }), LK = 'logon.' + TT.prog() + '.run'; chk.checked = TT.store.get(LK, true) !== false; chk.addEventListener('change', () => TT.store.set(LK, chk.checked));
  const btn = h('button', { class: 'small' }, 'Download log of last run');
  const ctl = { lastLog: null, lastName: 'run', chk, btn };
  btn.disabled = true;
  btn.addEventListener('click', () => { if (ctl.lastLog) downloadBlob(ctl.lastLog.blob(), ctl.lastName + '_log_' + fileStamp() + '.txt'); });
  root.append(h('div', { class: 'logbox' }, h('label', { class: 'chk' }, chk, ' Also download a change log (.txt) every time I download results'), ' ', btn,
    h('div', { class: 'muted' }, 'The log lists what was read, which options were used, and what was changed.')));
  ctl.set = (log, name) => { ctl.lastLog = log; ctl.lastName = name || 'run'; btn.disabled = false; };
  return ctl;
}
function saveWithLog(blob, name, ctl) {
  downloadBlob(blob, name);
  if (ctl && ctl.lastLog && ctl.chk.checked) setTimeout(() => downloadBlob(ctl.lastLog.blob(), stripExt(name) + '_log.txt'), 500);
}
async function copyText(text) {
  try { await navigator.clipboard.writeText(text); }
  catch (e) { const t = h('textarea', { style: 'position:fixed;left:-999px' }); t.value = text; document.body.append(t); t.select(); document.execCommand('copy'); t.remove(); }
}
/* Progress: bar + "x of y" text + percent + time left + Stop button; keeps the screen awake while it runs.
   Stop works by making the next set() throw Stopped; safe() catches it and says nothing was saved. */
class Stopped extends Error { constructor() { super('Stopped. Nothing was saved or changed.'); this.name = 'Stopped'; } }
function fmtLeft(s) { s = Math.round(s); return s < 90 ? 'about ' + s + ' s left' : s < 5400 ? 'about ' + Math.round(s / 60) + ' min left' : 'about ' + Math.floor(s / 3600) + ' h ' + Math.round(s % 3600 / 60) + ' min left'; }
class Progress {
  constructor(root) {
    this.txt = h('div', { class: 'muted pg-text' }); this.bar = h('div', { class: 'bar' }, h('i'));
    this.stopBtn = h('button', { class: 'small pg-stop', type: 'button' }, 'Stop');
    this.el = h('div', { class: 'pg', hidden: true }, this.txt, h('div', { class: 'pg-row' }, this.bar, this.stopBtn));
    this.stopped = false; this.t0 = 0; this.wl = null; this.base = '';
    this.stopBtn.addEventListener('click', () => { this.stopped = true; this.stopBtn.disabled = true; this.txt.textContent = 'Stopping ...'; });
    root.append(this.el); Progress.all.push(this);
  }
  set(frac, text) {
    if (this.stopped) throw new Stopped();
    const now = performance.now();
    if (this.el.hidden) { this.el.hidden = false; this.t0 = now; this.stopBtn.disabled = false; this.hold(); }
    frac = Math.max(0, Math.min(1, frac)); this.bar.firstChild.style.width = Math.round(frac * 100) + '%';
    if (text != null) this.base = String(text).replace(/\s*\.{3}$/, '');
    let t = this.base;
    if (frac > 0 && frac < 1) { t += ' · ' + Math.floor(frac * 100) + '%'; const el = now - this.t0; if (frac >= 0.02 && el >= 2000) t += ' · ' + fmtLeft(el / frac * (1 - frac) / 1000); }
    this.txt.textContent = t;
  }
  done() { this.el.hidden = true; this.stopped = false; this.release(); }
  hold() { try { navigator.wakeLock.request('screen').then(l => { if (this.el.hidden) l.release().catch(() => { }); else this.wl = l; }).catch(() => { }); } catch (e) { } }
  release() { try { this.wl && this.wl.release().catch(() => { }); } catch (e) { } this.wl = null; }
}
Progress.all = [];
Progress.reset = () => Progress.all.forEach(p => p.done());
function makeTabs(root, defs, onSwitch) {
  const bar = h('div', { class: 'tabs' }); const btns = {};
  defs.forEach(d => { const b = h('button', { onclick: () => sw(d.id) }, d.label); btns[d.id] = b; bar.append(b); });
  function sw(id) { for (const k in btns) btns[k].classList.toggle('on', k === id); onSwitch(id); }
  root.prepend(bar); sw(defs[0].id); return { sw };
}
function makeDrop({ text, accept, multiple, onFiles, folder }) {
  const input = h('input', { type: 'file', hidden: true }); if (accept) input.accept = accept; if (multiple) input.multiple = true;
  if (folder) { input.setAttribute('webkitdirectory', ''); input.multiple = true; }
  const el = h('div', { class: 'drop' }, h('b', null, text || 'Drop files here'), h('div', { class: 'muted' }, folder ? 'or drop a folder here' : 'or click to choose'));
  el.addEventListener('click', () => input.click());
  el.addEventListener('dragover', e => { e.preventDefault(); el.classList.add('over'); });
  el.addEventListener('dragleave', () => el.classList.remove('over'));
  el.addEventListener('drop', e => {
    e.preventDefault(); el.classList.remove('over');
    if (folder) { // a dropped folder: read every file inside it (paths are kept, like the folder picker does)
      TT.drop.gather(e).then(async r => {
        try {
          const dirs = r.handles.filter(x => x.kind === 'directory');
          if (!dirs.length) { if (r.files.length) onFiles(r.files); else showError(new Error('Drop a folder here, or click the box and choose one.')); return; }
          showNote('Reading the folder...'); const all = [];
          for (const d of dirs) await TT.drop.walk(d, d.name, all);
          clearError(); if (all.length) onFiles(all); else showError(new Error('That folder has no files in it.'));
        } catch (err) { showError(err); }
      });
      return;
    }
    const fs = Array.from(e.dataTransfer.files); if (fs.length) onFiles(multiple ? fs : [fs[0]]);
  });
  input.addEventListener('change', () => { const fs = Array.from(input.files); input.value = ''; if (fs.length) onFiles(fs); });
  el.append(input);
  return { el, input };
}
/* The saved table is the WHOLE table (every row), not only the rows shown on screen. */
function textTable(headers, rows, title) {
  const cl = v => cellText(v).replace(/[\r\n\t]+/g, ' ');
  const w = headers.map(x => cl(x).length);
  for (const r of rows) for (let c = 0; c < w.length; c++) { const n = cl(r[c]).length; if (n > w[c]) w[c] = Math.min(n, 60); }
  const ln = r => headers.map((_, c) => cl(r[c]).padEnd(w[c])).join('  ').trimEnd();
  return [title, 'Date: ' + stamp(), plural(rows.length, 'row') + '.', '', ln(headers), w.map(n => '-'.repeat(n)).join('  '), ...rows.map(ln)].join('\r\n') + '\r\n';
}
/* column order and the columns left out: the person's choice for a table (see the Columns button). rows start with the headings: reorderRows(key, [headings, ...rows]) */
function reorderRows(key, rows) {
  if (!rows.length) return rows;
  const o = TT.cols.show(key, rows[0]);
  return o.length === rows[0].length && o.every((v, i) => v === i) ? rows : rows.map(r => o.map(i => r[i]));
}
function saveBar(headers, rows, name, onChange) {
  if (!rows.length) return null;
  const sel = h('select', { 'aria-label': 'File type' }, h('option', { value: 'xlsx' }, 'Excel (.xlsx)'), h('option', { value: 'csv' }, 'CSV (.csv)'), h('option', { value: 'txt' }, 'Text (.txt)'));
  const note = h('span', { class: 'muted' });
  const btn = h('button', { class: 'small', type: 'button' }, 'Download');
  const colsBtn = TT.cols.button({ key: 't.' + name, headers: () => headers, cls: 'small', onChange });
  const nb = TT.name.box({ key: 't.' + name, def: APP.name.replace(/\s+/g, '_') + '_' + name.replace(/\s+/g, '_') + '_{stamp}', ext: '.xlsx' });
  sel.addEventListener('change', () => nb.setExt('.' + sel.value));
  btn.addEventListener('click', safe(async () => {
    const f = sel.value; btn.disabled = true;
    const rr = reorderRows('t.' + name, [headers, ...rows]), H = rr[0], R = rr.slice(1);
    try {
      if (f === 'xlsx') downloadBlob(await writeXlsx([{ name, rows: rr, header: true, freeze: true, filter: true }]), nb.get('.xlsx'));
      else if (f === 'csv') downloadBlob(csvBlob(rr), nb.get('.csv'));
      else downloadBlob(new Blob(['\uFEFF' + textTable(H, R, APP.name + ' v' + APP.ver + ' - ' + name)], { type: 'text/plain;charset=utf-8' }), nb.get('.txt'));
    } finally { btn.disabled = false; }
    note.textContent = 'Saved ' + plural(rows.length, 'row') + ' as ' + nb.get('.' + f) + '. Nothing was changed.';
  }));
  return h('div', { class: 'savebar' }, h('label', null, 'Save this table as ', sel), btn, colsBtn, nb.el, note);
}
function renderTable(root, headers, rows, opts = {}) { // opts.save = false (no save bar) or {headers, rows, name} to save something other than what is shown
  const max = opts.max || 1000; const cls = opts.classes || {};
  const shown = rows.slice(0, max);
  /* columns the person left out in the Columns box are not shown either (they match the saved table by position) */
  const sv0 = opts.save === false ? null : (opts.save || { headers, rows, name: opts.name || 'Table' });
  let keep = headers.map((_, i) => i);
  if (sv0 && sv0.headers.length >= headers.length) { const k = TT.cols.show('t.' + sv0.name, sv0.headers); keep = keep.filter(i => k.indexOf(i) >= 0); }
  let html = '<div class="tbl-wrap"><table class="t"><thead><tr>' + keep.map(i => '<th>' + esc(headers[i]) + '</th>').join('') + '</tr></thead><tbody>';
  for (const r of shown) html += '<tr>' + keep.map(i => { const c = r[i]; const k = cls[i] ? cls[i](c, r) : ''; return '<td' + (k ? ' class="' + k + '"' : '') + '>' + esc(cellText(c)) + '</td>'; }).join('') + '</tr>';
  html += '</tbody></table></div>';
  if (rows.length > max) html += '<div class="muted">Showing the first ' + max.toLocaleString() + ' of ' + rows.length.toLocaleString() + ' rows - the download has everything.</div>';
  if (!rows.length) html = '<div class="muted">Nothing to show.</div>';
  root.innerHTML = html;
  if (sv0) { const bar = saveBar(sv0.headers, sv0.rows, sv0.name, () => renderTable(root, headers, rows, opts)); if (bar) root.prepend(bar); }
}

/* ====================== CSV ====================== */
function parseCSV(text, delim) {
  if (text.charCodeAt(0) === 0xFEFF) text = text.slice(1);
  if (!delim) {
    const first = text.split(/\r?\n/, 1)[0] || ''; let best = ',', bc = 0;
    for (const d of [',', ';', '\t', '|']) { const c = first.split(d).length - 1; if (c > bc) { bc = c; best = d; } }
    delim = best;
  }
  const rows = []; let row = [], field = '', inQ = false, i = 0; const n = text.length;
  const pushField = () => { row.push(field === '' ? null : field); field = ''; };
  while (i < n) {
    const ch = text[i];
    if (inQ) { if (ch === '"') { if (text[i + 1] === '"') { field += '"'; i += 2; continue; } inQ = false; i++; continue; } field += ch; i++; continue; }
    if (ch === '"' && field === '') { inQ = true; i++; continue; }
    if (ch === delim) { pushField(); i++; continue; }
    if (ch === '\r') { if (text[i + 1] === '\n') i++; pushField(); rows.push(row); row = []; i++; continue; }
    if (ch === '\n') { pushField(); rows.push(row); row = []; i++; continue; }
    field += ch; i++;
  }
  if (field !== '' || row.length) { pushField(); rows.push(row); }
  return rows;
}
function toCSV(rows, delim = ',') {
  const q = v => { const s = cellText(v); return (s.includes(delim) || s.includes('"') || s.includes('\n') || s.includes('\r')) ? '"' + s.replace(/"/g, '""') + '"' : s; };
  return rows.map(r => r.map(q).join(delim)).join('\r\n') + '\r\n';
}
function csvBlob(rows) { return new Blob(['\uFEFF' + toCSV(rows)], { type: 'text/csv;charset=utf-8' }); }

/* ====================== XLSX reader (no external library besides JSZip) ====================== */
const BUILTIN_DATE_FMT = new Set([14, 15, 16, 17, 18, 19, 20, 21, 22, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 45, 46, 47, 50, 51, 52, 53, 54, 55, 56, 57, 58]);
function isDateFormatCode(code) {
  if (!code) return false;
  let c = code.replace(/"[^"]*"/g, '').replace(/\[[^\]]*\]/g, '').replace(/\\./g, '').replace(/_./g, '').split(';')[0];
  if (/^\s*general\s*$/i.test(c)) return false;
  return /[ydhsm]/i.test(c);
}
function serialToDate(serial, date1904) {
  if (date1904) serial += 1462;
  const ms = Math.round((serial - 25569) * 86400000 / 1000) * 1000;
  return new Date(ms);
}
function dateToSerial(d) { return Math.round((d.getTime() / 86400000 + 25569) * 1e9) / 1e9; }
function siText(si) {
  let s = '';
  for (const ch of si.children) {
    const n = ch.localName;
    if (n === 't') s += ch.textContent;
    else if (n === 'r') for (const t of ch.children) if (t.localName === 't') s += t.textContent;
  }
  return s;
}
function childNamed(el, name) { for (const c of el.children) if (c.localName === name) return c; return null; }
async function readXlsx(ab) {
  let zip;
  try { zip = await JSZip.loadAsync(ab); } catch (e) { throw new Error('That file is not a valid .xlsx workbook (it could be damaged, password protected, or an old .xls file).'); }
  const getXml = async p => { const f = zip.file(p); if (!f) return null; return new DOMParser().parseFromString(await f.async('string'), 'application/xml'); };
  const wb = await getXml('xl/workbook.xml');
  if (!wb) throw new Error('That file does not look like an Excel workbook (xl/workbook.xml is missing).');
  const rels = await getXml('xl/_rels/workbook.xml.rels');
  const relMap = {};
  if (rels) for (const r of rels.getElementsByTagNameNS('*', 'Relationship')) relMap[r.getAttribute('Id')] = r.getAttribute('Target');
  const wbPr = wb.getElementsByTagNameNS('*', 'workbookPr')[0];
  const date1904 = !!(wbPr && /^(1|true)$/i.test(wbPr.getAttribute('date1904') || ''));
  const shared = []; const ssx = await getXml('xl/sharedStrings.xml');
  if (ssx) for (const si of ssx.getElementsByTagNameNS('*', 'si')) shared.push(siText(si));
  const dateXf = []; const stx = await getXml('xl/styles.xml');
  if (stx) {
    const fmts = {};
    for (const nf of stx.getElementsByTagNameNS('*', 'numFmt')) fmts[nf.getAttribute('numFmtId')] = nf.getAttribute('formatCode');
    const cx = stx.getElementsByTagNameNS('*', 'cellXfs')[0];
    if (cx) for (const xf of cx.children) { const id = parseInt(xf.getAttribute('numFmtId') || '0', 10); dateXf.push(BUILTIN_DATE_FMT.has(id) || isDateFormatCode(fmts[id])); }
  }
  const RNS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships';
  const sheets = [];
  for (const sh of wb.getElementsByTagNameNS('*', 'sheet')) {
    const name = sh.getAttribute('name'); const rid = sh.getAttributeNS(RNS, 'id') || sh.getAttribute('r:id');
    let target = relMap[rid]; if (!target) continue;
    const path = target.startsWith('/') ? target.slice(1) : 'xl/' + target.replace(/^\.\//, '');
    const sx = await getXml(path); if (!sx || !sx.getElementsByTagNameNS('*', 'sheetData')[0]) continue;
    const rows = []; let maxC = 0;
    for (const rowEl of sx.getElementsByTagNameNS('*', 'row')) {
      const rAttr = rowEl.getAttribute('r'); const rIdx = rAttr ? parseInt(rAttr, 10) - 1 : rows.length; let auto = 0;
      for (const c of rowEl.children) {
        if (c.localName !== 'c') continue;
        const ref = c.getAttribute('r'); let ci;
        if (ref) { const m = /^([A-Z]+)/.exec(ref); ci = colIndex(m[1]); } else ci = auto;
        auto = ci + 1;
        const t = c.getAttribute('t'), s = c.getAttribute('s'); let v = null;
        if (t === 'inlineStr') { const is = childNamed(c, 'is'); v = is ? siText(is) : ''; }
        else {
          const vEl = childNamed(c, 'v');
          if (vEl) {
            const raw = vEl.textContent;
            if (t === 's') v = shared[parseInt(raw, 10)];
            else if (t === 'str' || t === 'e') v = raw;
            else if (t === 'b') v = raw === '1';
            else { const n = parseFloat(raw); v = isNaN(n) ? raw : ((s != null && dateXf[+s]) ? serialToDate(n, date1904) : n); }
          }
        }
        if (v === null || v === undefined || v === '') continue;
        (rows[rIdx] || (rows[rIdx] = []))[ci] = v; if (ci + 1 > maxC) maxC = ci + 1;
      }
    }
    let last = rows.length - 1; while (last >= 0 && !rows[last]) last--; rows.length = last + 1;
    for (let i = 0; i < rows.length; i++) { const r = rows[i] || []; const o = new Array(maxC); for (let j = 0; j < maxC; j++) o[j] = r[j] === undefined ? null : r[j]; rows[i] = o; }
    sheets.push({ name, rows, width: maxC, hidden: /hidden/i.test(sh.getAttribute('state') || '') });
  }
  if (!sheets.length) throw new Error('No worksheets could be read from that workbook.');
  return { sheets };
}
async function loadTable(file) {
  const ext = extOf(file.name);
  if (ext === 'xls') throw new Error('"' + file.name + '" is an old .xls file. Open it in Excel, choose Save As > Excel Workbook (.xlsx), then load the new file.');
  if (['xlsx', 'xlsm', 'xltx', 'xltm'].includes(ext)) { const wb = await readXlsx(await file.arrayBuffer()); return { name: file.name, kind: 'xlsx', sheets: wb.sheets }; }
  const text = await file.text(); let rows;
  if (ext === 'txt') rows = text.replace(/^\uFEFF/, '').split(/\r?\n/).map(l => l.includes('\t') ? l.split('\t').map(x => x === '' ? null : x) : [l === '' ? null : l]);
  else rows = parseCSV(text, ext === 'tsv' ? '\t' : null);
  let last = rows.length - 1; while (last >= 0 && rows[last].every(x => x == null)) last--; rows.length = last + 1;
  const width = rows.reduce((m, r) => Math.max(m, r.length), 0);
  for (const r of rows) while (r.length < width) r.push(null);
  return { name: file.name, kind: 'csv', sheets: [{ name: stripExt(file.name), rows, width }] };
}

/* ====================== XLSX writer ====================== */
function xmlEsc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function xmlClean(s) { return s.replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\uFFFE\uFFFF]/g, ''); }
function safeSheetName(name, used) {
  let n = String(name == null ? 'Sheet' : name).replace(/[\[\]:*?\/\\]/g, '_').replace(/^'+|'+$/g, '').trim() || 'Sheet';
  n = n.slice(0, 31); let base = n, i = 2;
  while (used.has(n.toLowerCase())) { const suf = ' (' + i + ')'; n = base.slice(0, 31 - suf.length) + suf; i++; }
  used.add(n.toLowerCase()); return n;
}
const STYLE_IDX = { hdr: 1, date: 2, datetime: 3, time: 4, warn: 5, bad: 6, ok: 7 };
function stylesXml() {
  return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">' +
    '<numFmts count="3"><numFmt numFmtId="164" formatCode="yyyy\\-mm\\-dd"/><numFmt numFmtId="165" formatCode="yyyy\\-mm\\-dd\\ hh:mm:ss"/><numFmt numFmtId="166" formatCode="hh:mm:ss"/></numFmts>' +
    '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts>' +
    '<fills count="6"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>' +
    '<fill><patternFill patternType="solid"><fgColor rgb="FFFFD9B0"/><bgColor indexed="64"/></patternFill></fill>' +
    '<fill><patternFill patternType="solid"><fgColor rgb="FFFFF2CC"/><bgColor indexed="64"/></patternFill></fill>' +
    '<fill><patternFill patternType="solid"><fgColor rgb="FFFFC7CE"/><bgColor indexed="64"/></patternFill></fill>' +
    '<fill><patternFill patternType="solid"><fgColor rgb="FFC6EFCE"/><bgColor indexed="64"/></patternFill></fill></fills>' +
    '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>' +
    '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>' +
    '<cellXfs count="8"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>' +
    '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>' +
    '<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>' +
    '<xf numFmtId="165" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>' +
    '<xf numFmtId="166" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>' +
    '<xf numFmtId="0" fontId="0" fillId="3" borderId="0" xfId="0" applyFill="1"/>' +
    '<xf numFmtId="0" fontId="0" fillId="4" borderId="0" xfId="0" applyFill="1"/>' +
    '<xf numFmtId="0" fontId="0" fillId="5" borderId="0" xfId="0" applyFill="1"/></cellXfs>' +
    '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>';
}
function sheetXml(sh) {
  const rows = sh.rows; const nR = rows.length; let nC = 0;
  for (const r of rows) if (r.length > nC) nC = r.length;
  if (nR > 1048576) throw new Error('Too many rows for one Excel sheet (' + nR.toLocaleString() + '). Excel allows 1,048,576. Choose CSV output instead.');
  if (nC > 16384) throw new Error('Too many columns for one Excel sheet (' + nC + ').');
  const widths = sh.widths || (() => {
    const w = new Array(nC).fill(8); const lim = Math.min(nR, 300);
    for (let i = 0; i < lim; i++) { const r = rows[i]; for (let j = 0; j < r.length; j++) { let v = r[j]; if (v && typeof v === 'object' && !(v instanceof Date)) v = v.v; const len = cellText(v).split('\n').reduce((m, x) => Math.max(m, x.length), 0) + 2; if (len > w[j]) w[j] = len; } }
    return w.map(x => Math.min(60, x));
  })();
  let x = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">';
  x += '<dimension ref="A1:' + colLetter(Math.max(nC, 1) - 1) + Math.max(nR, 1) + '"/>';
  x += '<sheetViews><sheetView workbookViewId="0"' + (sh.tabSelected ? ' tabSelected="1"' : '') + '>' + (sh.freeze ? '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>' : '') + '</sheetView></sheetViews>';
  x += '<sheetFormatPr defaultRowHeight="15"/>';
  if (nC) x += '<cols>' + widths.map((w, i) => '<col min="' + (i + 1) + '" max="' + (i + 1) + '" width="' + w + '" customWidth="1"/>').join('') + '</cols>';
  x += '<sheetData>';
  for (let i = 0; i < nR; i++) {
    const r = rows[i]; let rx = '';
    for (let j = 0; j < r.length; j++) {
      let v = r[j], st = (sh.header && i === 0) ? 1 : 0;
      if (v && typeof v === 'object' && !(v instanceof Date)) { if (v.s && STYLE_IDX[v.s]) st = STYLE_IDX[v.s]; v = v.v; }
      if (v == null || v === '') { if (st) rx += '<c r="' + colLetter(j) + (i + 1) + '" s="' + st + '"/>'; continue; }
      const ref = colLetter(j) + (i + 1);
      if (v instanceof Date) { const ser = dateToSerial(v); const sty = st || (v.getUTCFullYear() === 1899 ? 4 : ((v.getUTCHours() || v.getUTCMinutes() || v.getUTCSeconds()) ? 3 : 2)); rx += '<c r="' + ref + '" s="' + sty + '"><v>' + ser + '</v></c>'; }
      else if (typeof v === 'number') { if (isFinite(v)) rx += '<c r="' + ref + '"' + (st ? ' s="' + st + '"' : '') + '><v>' + v + '</v></c>'; else rx += '<c r="' + ref + '" t="inlineStr"><is><t>' + String(v) + '</t></is></c>'; }
      else if (typeof v === 'boolean') rx += '<c r="' + ref + '" t="b"' + (st ? ' s="' + st + '"' : '') + '><v>' + (v ? 1 : 0) + '</v></c>';
      else { let s = xmlClean(String(v)); if (s.length > 32767) s = s.slice(0, 32767); rx += '<c r="' + ref + '" t="inlineStr"' + (st ? ' s="' + st + '"' : '') + '><is><t xml:space="preserve">' + xmlEsc(s) + '</t></is></c>'; }
    }
    x += '<row r="' + (i + 1) + '">' + rx + '</row>';
  }
  x += '</sheetData>';
  if (sh.filter && nR > 0 && nC > 0) x += '<autoFilter ref="A1:' + colLetter(nC - 1) + nR + '"/>';
  x += '</worksheet>';
  return x;
}
async function writeXlsx(sheets) { // sheets: [{name, rows, header, freeze, filter, widths}]
  const zip = new JSZip(); const used = new Set(); const names = [];
  sheets.forEach((s, i) => { names.push(safeSheetName(s.name, used)); if (i === 0) s.tabSelected = true; });
  zip.file('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>' + sheets.map((_, i) => '<Override PartName="/xl/worksheets/sheet' + (i + 1) + '.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>').join('') + '</Types>');
  zip.file('_rels/.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>');
  zip.file('xl/workbook.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><bookViews><workbookView/></bookViews><sheets>' + names.map((n, i) => '<sheet name="' + xmlEsc(n) + '" sheetId="' + (i + 1) + '" r:id="rId' + (i + 1) + '"/>').join('') + '</sheets></workbook>');
  zip.file('xl/_rels/workbook.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + sheets.map((_, i) => '<Relationship Id="rId' + (i + 1) + '" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet' + (i + 1) + '.xml"/>').join('') + '<Relationship Id="rId' + (sheets.length + 1) + '" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>');
  zip.file('xl/styles.xml', stylesXml());
  sheets.forEach((s, i) => zip.file('xl/worksheets/sheet' + (i + 1) + '.xml', sheetXml(s)));
  return zip.generateAsync({ type: 'blob', compression: 'DEFLATE', mimeType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
}

/* ====================== TableSource: load a workbook, pick sheet + columns ====================== */
class TableSource {
  constructor(root, o) {
    this.o = Object.assign({ cols: [], headerDefault: true, onChange() { }, accept: '.xlsx,.xlsm,.csv,.tsv,.txt', dropText: 'Drop an Excel or CSV file here' }, o);
    this.root = root; this.tbl = null; this.sheetIdx = 0; this.colSel = {}; this.colTxt = {};
    root.classList.add('tsrc');
    this.drop = makeDrop({ text: this.o.dropText, accept: this.o.accept, onFiles: fs => this.load(fs[0]) });
    this.info = h('div', { class: 'muted' });
    this.sheetSel = h('select', { onchange: () => { this.sheetIdx = +this.sheetSel.value; this.buildCols(); this.updateInfo(); this.o.onChange(this); } });
    this.hdrChk = h('input', { type: 'checkbox' }); this.hdrChk.checked = this.o.headerDefault;
    this.hdrChk.addEventListener('change', () => { this.buildCols(); this.o.onChange(this); });
    this.ctl = h('div', { class: 'row', hidden: true }, h('label', null, 'Sheet: ', this.sheetSel), h('label', { class: 'chk' }, this.hdrChk, ' First row is a header'));
    this.colBox = h('div', { class: 'cols' });
    root.append(this.drop.el, this.info, this.ctl, this.colBox);
  }
  async load(file) {
    this.info.textContent = 'Reading ' + file.name + ' ...';
    try {
      const tbl = await loadTable(file); this.tbl = tbl; this.file = file;
      this.sheetSel.innerHTML = '';
      tbl.sheets.forEach((s, i) => this.sheetSel.append(h('option', { value: i }, s.name + ' (' + s.rows.length.toLocaleString() + ' rows)')));
      let first = tbl.sheets.findIndex(s => s.rows.length > 0); if (first < 0) first = 0;
      this.sheetIdx = first; this.sheetSel.value = String(first);
      this.ctl.hidden = false; this.buildCols(); this.updateInfo(); this.o.onChange(this);
    } catch (e) { this.info.textContent = ''; showError(e); }
  }
  updateInfo() { const s = this.sheet; this.info.textContent = s ? this.tbl.name + ' - sheet "' + s.name + '": ' + s.rows.length.toLocaleString() + ' rows x ' + s.width + ' columns' : ''; }
  get sheet() { return this.tbl && this.tbl.sheets[this.sheetIdx]; }
  get loaded() { return !!this.tbl; }
  get hasHeader() { return this.hdrChk.checked; }
  get header() { return (this.hasHeader && this.sheet) ? (this.sheet.rows[0] || []) : []; }
  get dataStart() { return this.hasHeader ? 1 : 0; }
  idx(key) { const s = this.colSel[key]; return (!s || s.value === '') ? -1 : +s.value; }
  buildCols() {
    const s = this.sheet; const old = {}; for (const k in this.colSel) old[k] = this.colSel[k].value;
    this.colBox.innerHTML = ''; this.colSel = {}; this.colTxt = {};
    if (!s) return;
    this.o.cols.forEach((cd, n) => {
      const sel = h('select'); const txt = h('input', { type: 'text', class: 'letter', maxlength: 3, placeholder: 'A' });
      if (cd.optional) sel.append(h('option', { value: '' }, '(none)'));
      for (let j = 0; j < Math.max(s.width, 1); j++) {
        const hd = this.hasHeader ? cellText((s.rows[0] || [])[j]) : cellText((s.rows[0] || [])[j]);
        sel.append(h('option', { value: j }, colLetter(j) + ' - ' + (hd.length > 28 ? hd.slice(0, 28) + '...' : hd || '(empty)')));
      }
      let want = old[cd.key] !== undefined && old[cd.key] !== '' && +old[cd.key] < s.width ? old[cd.key] : (cd.def != null ? String(Math.min(cd.def, s.width - 1)) : (cd.optional ? '' : String(Math.min(n, s.width - 1))));
      if (old[cd.key] === '' && cd.optional) want = '';
      sel.value = want; txt.value = want === '' ? '' : colLetter(+want);
      sel.addEventListener('change', () => { txt.value = sel.value === '' ? '' : colLetter(+sel.value); this.o.onChange(this); });
      txt.addEventListener('input', () => { const i = colIndex(txt.value); if (i >= 0 && i < s.width) { sel.value = String(i); this.o.onChange(this); } });
      this.colSel[cd.key] = sel; this.colTxt[cd.key] = txt;
      this.colBox.append(h('div', { class: 'colpick' }, h('b', { class: 'lab' }, cd.label), h('div', { class: 'inl' }, sel, h('span', { class: 'muted' }, 'or type'), txt)));
    });
  }
}

/* ====================== ListInput: paste a list OR take a column from a file ====================== */
class ListInput {
  constructor(root, { label }) {
    this.mode = 'paste';
    this.ta = h('textarea', { rows: 7, placeholder: 'One item per line - paste straight from Excel or a document' });
    this.pasteBox = h('div', null, this.ta);
    this.fileBox = h('div'); this.ts = new TableSource(this.fileBox, { cols: [{ key: 'v', label: 'Column to use', def: 0 }] });
    root.append(this.pasteBox, this.fileBox);
    makeTabs(root, [{ id: 'paste', label: 'Paste a list' }, { id: 'file', label: 'From an Excel / CSV file' }], id => { this.mode = id; this.pasteBox.hidden = id !== 'paste'; this.fileBox.hidden = id !== 'file'; });
  }
  items() { // [{raw, loc}]
    const out = [];
    if (this.mode === 'paste') { this.ta.value.split(/\r?\n/).forEach((l, i) => { if (l.trim() !== '') out.push({ raw: l.trim(), loc: 'line ' + (i + 1) }); }); }
    else {
      if (!this.ts.loaded) throw new Error('Load a file for this list first (or switch to the Paste tab).');
      const c = this.ts.idx('v'); const rows = this.ts.sheet.rows;
      for (let i = this.ts.dataStart; i < rows.length; i++) { const v = rows[i][c]; if (!isBlank(v)) out.push({ raw: v, loc: 'row ' + (i + 1) }); }
    }
    return out;
  }
  describe() { return this.mode === 'paste' ? 'pasted list' : (this.ts.loaded ? this.ts.tbl.name + ' / sheet "' + this.ts.sheet.name + '" / column ' + colLetter(this.ts.idx('v')) : 'no file'); }
}

/* ====================== page boot ====================== */
/* ---- Refresh ---- */
const ttBusy = list => (list || Progress.all).some(p => !p.el.hidden);
const ttStopAll = list => (list || Progress.all).forEach(p => { if (!p.el.hidden) p.stopBtn.click(); });
const ttASK = ['Stop and start over?', 'This screen is still working. Refresh stops the job. What it has already done stays done, and everything you picked here is cleared.', 'Stop and refresh'];
/* a program with one screen: Refresh starts the program over, the way it was when it opened */
function ttScreen(title) {
  const host = $('#ttHead'); if (!host) return;
  host.append(h('h2', null, title), TT.btn(async () => {
    if (ttBusy()) { if (!await TT.ask(...ttASK)) return; ttStopAll(); await TT.stopped(() => ttBusy()); }
    location.reload();
  }, 'Refresh', 'Start this program over, the way it was when you opened it.'));
}
/* a tab with its own Refresh: host holds the tab's markup, init() wires it up; Refresh rebuilds only this tab */
function ttTab(host, name, init) {
  const tpl = host.innerHTML, body = h('div', { class: 'tt-body' }); let mine = [];
  const build = () => { const n0 = Progress.all.length; body.innerHTML = tpl; init(); mine = Progress.all.slice(n0); };
  host.innerHTML = '';
  host.append(h('div', { class: 'tt-panelhead' }, h('h2', null, name), TT.btn(async () => {
    if (ttBusy(mine)) { if (!await TT.ask(...ttASK)) return; ttStopAll(mine); await TT.stopped(() => ttBusy(mine)); }
    mine.forEach(p => { const i = Progress.all.indexOf(p); if (i >= 0) Progress.all.splice(i, 1); p.release(); });
    clearError(); build();
  }, 'Refresh', 'Start this tab over. The other tab is not touched.')), body);
  build();
}
function bootCommon() {
  const h1 = $('header.top h1'); if (h1) document.title = h1.textContent + ' v' + (APP && APP.ver);
  if (APP && APP.screen) ttScreen(APP.screen);
}
