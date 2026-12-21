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
const S={dir:null,files:[],sets:[],near:[],lost:[],stats:null,opts:null,cache:new Map(),shown:100};
const root=$('#main');
root.innerHTML=`<div class="card"><b>What do you want to do?</b><div class="row"><label>Task <select class="dmode"><option value="one">Find duplicates inside one folder</option><option value="two">Compare two folders and copy what is not in both</option></select></label></div></div>
<div class="card one"><b>1. Choose the folder to check</b><span class="mut small">Everything inside it, including all sub-folders, is looked at.</span>
<div class="row"><button class="pick">Choose folder…</button><span class="dirName path">nothing chosen yet</span></div>
<div class="grid">
<label>Which copy stays where it is<select class="kp"><option value="clean">Cleanest name (no “(2)” or “Copy”), then shortest</option><option value="path">First by folder and name (A to Z)</option><option value="old">The oldest</option><option value="new">The newest</option></select></label>
<label>Move the extra copies into this folder (made inside the one you chose)<input class="tf" value="Duplicates"></label>
<label>Only look at these file types (leave empty to look at every file)<input class="ex" placeholder="for example: trc, sor, pdf"></label>
<label class="ck" style="align-self:end"><input type="checkbox" class="ne" checked> Ignore empty (0 byte) files</label></div></div>
<div class="card one"><b>2. Find the duplicates</b><span class="mut small">This only reads. Nothing is changed, moved or deleted.</span>
<div class="row"><button class="pri go" data-act>Find duplicates</button><button class="mv" data-act>Move the extra copies</button><label class="sv">Save the list as <select class="sf"><option value="x">Excel (.xlsx)</option><option value="c">CSV (.csv)</option><option value="t">Text (.txt)</option></select></label><button class="dx">Download list</button></div></div>
<div class="card tw" hidden><b>1. Choose the two folders and where the copies go</b><span class="mut small">Everything inside each folder, including all sub-folders, is looked at. Folders 1 and 2 are only read. The copies go into a third folder that is outside both.</span>
<div class="row z1"><button class="pk1">Choose folder 1…</button><span class="d1Name path">nothing chosen yet</span></div>
<div class="row z2"><button class="pk2">Choose folder 2…</button><span class="d2Name path">nothing chosen yet</span></div>
<div class="row z3"><button class="pk3">Choose the folder for the copies…</button><span class="d3Name path">nothing chosen yet</span></div>
<div class="grid">
<label>Only look at these file types (leave empty to look at every file)<input class="ex2" placeholder="for example: trc, sor, pdf"></label>
<label class="ck" style="align-self:end"><input type="checkbox" class="ne2" checked> Ignore empty (0 byte) files</label></div></div>
<div class="card tw" hidden><b>2. Compare the folders</b><span class="mut small">This only reads. Nothing is copied until you click “Copy the files that are not in both”.</span>
<div class="row"><button class="pri go2" data-act>Compare the folders</button><label class="sv cwl">Copy which files <select class="cw"></select></label><button class="cp2" data-act>Copy the files that are not in both</button><label class="sv">Save the list as <select class="sf2"><option value="x">Excel (.xlsx)</option><option value="c">CSV (.csv)</option><option value="t">Text (.txt)</option></select></label><button class="dx2">Download list</button></div></div>
<div class="card"><div class="row"><progress value="0" max="1"></progress><button class="stop">Stop</button><span class="stat mut"></span></div><div class="nmrow"></div><div class="log" role="log"></div></div>
<div class="res"></div>`;
q(root,'.cw').innerHTML=CMPF.WHICH.map(x=>`<option value="${x[0]}">${x[1]}</option>`).join('');   /* starts on Both every time the program opens; the choice is not remembered */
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
const SK=TT.skip.box({key:'main',host:q(root,'.grid').parentNode,moves:()=>true});
const saved=lsGet('dupfinder.settings',{});
if(saved.kp)q(root,'.kp').value=saved.kp;if(saved.tf)q(root,'.tf').value=saved.tf;if(saved.ex!=null)q(root,'.ex').value=saved.ex;if(saved.ne!=null)q(root,'.ne').checked=saved.ne;
const opts=()=>{const ex=q(root,'.ex').value.split(/[\s,;]+/).map(s=>s.replace(/^[.*]+/,'').toLowerCase()).filter(Boolean);
  return{kp:q(root,'.kp').value,tf:clean(q(root,'.tf').value.trim())||'Duplicates',ex:ex.length?new Set(ex):null,exText:ex.join(', '),ne:q(root,'.ne').checked}};
qa(root,'.kp,.tf,.ex,.ne').forEach(c=>c.onchange=()=>{const o=opts();lsSet('dupfinder.settings',{...lsGet('dupfinder.settings',{}),kp:o.kp,tf:q(root,'.tf').value,ex:q(root,'.ex').value,ne:o.ne});if(S.sets.length||S.near.length){S.sets=[];S.near=[];S.stats=null;q(root,'.res').innerHTML='';P.log('A setting changed, so the list was cleared. Click “Find duplicates” again.')}});
q(root,'.pick').onclick=async()=>{try{const d=await showDirectoryPicker({mode:'readwrite'});S.dir=d;S.sets=[];S.near=[];S.stats=null;S.cache.clear();q(root,'.res').innerHTML='';q(root,'.dirName').textContent=d.name;P.log('Folder: '+d.name)}catch(e){if(e.name!=='AbortError')P.log(e.message,'bad')}};
TT.drop.pick(q(root,'.pick').closest('.card'),q(root,'.pick'),'folder');

/* ---- finding ---- */
async function walk(skipTop,exts,skipTop2){const out=[];let n=0;
  const w=async(d,p)=>{for await(const[name,h]of d.entries()){if(P.stop)return;
    if(h.kind==='directory'){if(!p&&(name.toLowerCase()===skipTop.toLowerCase()||skipTop2&&name.toLowerCase()===skipTop2.toLowerCase()))continue;await w(h,p+name+'/')}
    else{if(exts&&!exts.has(extOf(name).slice(1).toLowerCase()))continue;out.push({d,n:name,h,p});if(++n%200===0){P.prog(0,1,'Step 1 of 4: listing the files… '+n.toLocaleString('en-US'));await yld()}}}};
  await w(S.dir,'');return out}
const stopped=()=>P.log('Stopped. Nothing was changed. Click “Find duplicates” to start again: files that were already read are remembered and are not read a second time.','bad');
async function find(){
  if(!S.dir)return P.log('Choose the folder first.','bad');
  const o=opts();S.opts=o;S.sets=[];S.near=[];S.lost=[];S.stats=null;S.shown=100;S.tab=0;q(root,'.res').innerHTML='';q(root,'.log').textContent='';
  P.log(`Duplicate Finder v${VER}: looking in “${S.dir.name}”.`);
  P.log('Step 1 of 4: listing the files…');const files=await walk(o.tf,o.ex,SK.mode()==='put'?SK.folder():null);if(P.stop)return stopped();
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
  const h0=`<div class="card"><b>Result</b><p style="margin:4px 0"><b>${pl(st.sets,'set')} of identical files, ${pl(st.extra,'extra copy','extra copies')}, ${fmt(st.waste)} that could be freed.</b></p>
<p class="mut small" style="margin:2px 0">${pl(st.looked,'file')} looked at${st.empty?` (${pl(st.empty,'empty file')} ignored)`:''}; ${pl(st.sameSize,'file')} shared a size with another file and were read in full (${fmt(st.readBytes)}). Each extra copy below was compared with its KEEP copy byte for byte.${st.sets?' The first file in each set stays.':''}</p>${mvNote()}</div>`;
  /* the lists sit on tabs (the result above stays in view): identical sets, look-alikes, files that could not be read */
  const secs=[];
  if(S.sets.length){let h=`<div class="rep" style="max-height:520px"><table class="wide"><tr><th>Set<th><th>Folder<th>File name<th class="r">Size<th>Modified<th>What happened`;
    for(const s of S.sets.slice(0,S.shown))s.files.forEach((x,j)=>{h+=`<tr><td>${j?'':s.n}<td>${j?'extra':'<span class="tag">KEEP</span>'}<td title="${esc(x.p)}">${esc(dirOf(x))}<td title="${esc(x.n)}">${esc(x.n)}<td class="r">${fmt(x.size)}<td>${when(x.t)}<td>${esc(x.res||'')}`});
    h+=`</table></div>`;if(S.sets.length>S.shown)h+=`<div class="row"><button class="more">Show the next 100 sets</button><span class="mut small">${S.shown} of ${S.sets.length.toLocaleString('en-US')} sets shown. The downloaded list has all of them.</span></div>`;secs.push({label:`Identical sets (${S.sets.length.toLocaleString('en-US')})`,html:h})}
  if(S.near.length){let h=`<span class="mut small">Same name apart from “(2)” and the like, and the same size, but different bytes. These are left alone. ${S.near.length>20?'The first 20 groups are shown; the downloaded list has all of them.':''}</span><div class="rep" style="max-height:320px"><table class="wide"><tr><th>Group<th>Version<th>Folder<th>File name<th class="r">Size<th>Fingerprint (start)`;
    S.near.slice(0,20).forEach((g,i)=>{const L=new Map();g.forEach(x=>{if(!L.has(x.hash))L.set(x.hash,String.fromCharCode(65+L.size%26))});g.forEach((x,j)=>{h+=`<tr><td>${j?'':i+1}<td>${L.get(x.hash)}<td>${esc(dirOf(x))}<td>${esc(x.n)}<td class="r">${fmt(x.size)}<td>${x.hash.slice(0,12)}`})});h+='</table></div>';secs.push({label:`Look alike, NOT duplicates (${S.near.length.toLocaleString('en-US')})`,html:h})}
  if(S.lost.length)secs.push({label:`Could not be read (${S.lost.length.toLocaleString('en-US')})`,html:`<div class="rep" style="max-height:200px"><table class="pb"><tr><th>File<th>Why`+S.lost.slice(0,100).map(x=>`<tr><td>${esc(x.p+x.n)}<td>${esc(x.err)}`).join('')+'</table></div>'});
  r.innerHTML=h0;
  if(secs.length){const card=document.createElement('div');card.className='card';r.append(card);
    const nodes=secs.map(x=>{const d=document.createElement('div');d.innerHTML=x.html;return d});
    const T=TT.tabs.make(secs.map((x,i)=>({label:x.label,node:nodes[i]})),{label:'Result lists',start:Math.min(S.tab||0,secs.length-1),onSelect:i=>{S.tab=i}});card.append(T.el)}
  const m=q(r,'.more');if(m)m.onclick=()=>{S.shown+=100;render()}}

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
const nbList=TT.name.box({key:'list',label:'Name for the saved list',def:`DuplicateFinder_v${VER}_{datetime}`,ext:'.xlsx'}),nbLog=TT.name.box({key:'log',label:'Name for the log file',def:`DuplicateFinder_v${VER}_{datetime}`,ext:'.log.txt',tick:'Save a log file'});
q(root,'.nmrow').append(nbList.el,nbLog.el);q(root,'.sf').addEventListener('change',()=>nbList.setExt('.'+{x:'xlsx',c:'csv',t:'txt'}[q(root,'.sf').value]));
q(root,'.dx').after(TT.cols.button({key:'list',headers:()=>HD}));
q(root,'.dx').onclick=async()=>{if(!need())return;const b=q(root,'.dx'),f=q(root,'.sf').value;b.disabled=true;try{const n=nbList.get('.'+{x:'xlsx',c:'csv',t:'txt'}[f]),oc=TT.cols.apply('list',HD,dupRows());P.log('Writing '+n+'…');await yld();
  dl(n,f==='x'?await xlsxBook([{name:'Duplicates',H:oc.H,R:oc.R},{name:'Look alike but different',H:HN,R:nearRows()},{name:'Summary',H:['Item','Value'],R:sumRows()}]):f==='c'?csvBlob(oc.H,oc.R):textList());
  P.log(`Saved ${n}: ${pl(S.sets.length,'set')}${S.near.length?`, ${pl(S.near.length,'look-alike group')}`:''}. Nothing was changed.`,'ok')}catch(e){P.log(e.message||String(e),'bad')}finally{b.disabled=false}};

/* ---- moving the extra copies (nothing is ever deleted: each one is moved into the Duplicates folder, keeping its folder path) ---- */
function saveLog(action,settings){if(!nbLog.on())return;dl(nbLog.get('.log.txt'),new Blob(['﻿'+['DUPLICATE FINDER LOG','Program: Duplicate Finder v'+VER,'Action: '+action,'Date: '+new Date().toLocaleString(),'','Settings:',...settings.map(s=>'  '+s),'','Details ('+P.rec.length+' lines):'].join('\r\n')+'\r\n',P.rec.join('\r\n'),'\r\n\r\nMessages on screen:\r\n'+q(root,'.log').innerText],{type:'text/plain'}))}
async function move(){
  if(!S.sets.length)return P.log('Click “Find duplicates” first. There is nothing to move yet.','bad');
  const tf=S.opts.tf,jobs=[],SL=SK.list();for(const s of S.sets){s.ok=null;for(const x of s.files.slice(1))if(!/^(Moved|Copied)/.test(x.res||''))jobs.push({x,s})}
  if(!jobs.length)return P.log('Nothing left to move. Click “Find duplicates” again to check.','ok');const bytes=jobs.reduce((a,j)=>a+j.x.size,0);
  if(!confirm(`Move ${pl(jobs.length,'extra copy','extra copies')} (${fmt(bytes)}) into the folder “${tf}” inside “${S.dir.name}”?\n\n• In each set the KEEP copy stays where it is.\n• Each file keeps its folder path inside “${tf}”, so it is easy to put back.\n• Nothing is deleted. A file is skipped if it changed after the comparison.`+(SK.mode()==='put'?`\n• A skipped file is moved into “${SK.folder()}”, with a log of why.`:'')))return P.log('Cancelled. Nothing was changed.');
  const keepOK=s=>s.ok||(s.ok=(async()=>{try{const k=s.files[0],f=await k.h.getFile();return f.size===k.size&&f.lastModified===k.t}catch{return false}})());
  const dirs=new Map(),dirFor=p=>{let r=dirs.get(p);if(!r){r=(async()=>{let d=await S.dir.getDirectoryHandle(tf,{create:true});for(const s of p.split('/').filter(Boolean))d=await d.getDirectoryHandle(s,{create:true});return d})();dirs.set(p,r)}return r};
  let n=0,moved=0,there=0,changed=0,keepBad=0,fail=0,mb=0;const used=new Set();P.log(`Moving ${pl(jobs.length,'file')}…`);P.phase();
  await pool(jobs,4,async({x,s})=>{const was=x.p+x.n;
    try{if(!await keepOK(s)){keepBad++;x.res='Not moved: the KEEP copy changed or is missing';P.rec.push(`SKIPPED  ${was}  (the KEEP copy ${s.files[0].p}${s.files[0].n} changed or is missing)`);SL.add({n:x.n,p:x.p,d:x.d,h:x.h,why:`the KEEP copy (${s.files[0].p}${s.files[0].n}) changed or is missing, so this copy was not treated as a duplicate`});return}
      const f0=await x.h.getFile();if(f0.size!==x.size||f0.lastModified!==x.t){changed++;x.res='Not moved: the file changed after the comparison';P.rec.push(`SKIPPED  ${was}  (the file changed after the comparison; run Find again)`);SL.add({n:x.n,p:x.p,d:x.d,h:x.h,why:'the file changed after the comparison, so it was not moved as a duplicate'});return}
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
  if(SL.n){P.phase();const r=await SK.finish(SL,{root:S.dir,moves:true,tool:'Move the extra copies',tick:(i,k)=>{P.prog(i,k,`skipped file ${i.toLocaleString('en-US')} of ${k.toLocaleString('en-US')}`);return yld()}});if(r){P.log(r.msg,r.bad?'bad':'ok');SL.items.forEach(x=>P.rec.push('SKIPPED FILE  '+x.p+x.n+'  ('+x.why+')  →  '+x.did+(x.now?'  '+x.now:'')));P.rec.push('SKIPPED FILES LOG: '+r.where)}}
  const msg=`${pl(moved+there,'file')} moved into “${tf}” (${fmt(mb)})${there?`, ${there} of them were already there`:''}.${changed?` ${changed} skipped because they changed.`:''}${keepBad?` ${keepBad} skipped because the KEEP copy changed or is missing.`:''}${fail?` ${fail} had problems (see the log).`:''}`;
  P.log(msg,fail?'bad':'ok');P.log('Click “Find duplicates” again to check that nothing is left.');
  const o=S.opts;saveLog('Move the extra copies',[`Folder: ${S.dir.name}`,`Move into: ${tf}`,`Which copy stays: ${{clean:'cleanest name',path:'first by path',old:'oldest',new:'newest'}[o.kp]}`,`File types: ${o.ex?o.exText:'all'}`,`Sets: ${S.sets.length}`,`Extra copies: ${jobs.length}`]);
  render()}
P.act('.go',find);P.act('.mv',move);

/* ===== Compare two folders and copy what is not in both (Round 19). The engine is CMPF (compare.js, shared with File Toolkit); this part is the screen. ===== */
const DE={pool,sha256File,groupIdentical,sameFile,fileOf,exists,copyChecked,extOf};
const S2={d:[null,null,null],res:null,opts:null,shown:200,tab:0,cache:new Map(),mode:'one'};
let SL2=null;   /* the skipped-files list while a copy is running */
const ui2={get stop(){return P.stop},log:(m,c)=>P.log(m,c),phase:()=>P.phase(),prog:(v,m,t)=>P.prog(v,m,t),yld,rec:l=>P.rec.push(l),skipped:e=>{SL2&&SL2.add(e)}};
const SK2=TT.skip.box({key:'two',host:q(root,'.ex2').closest('.card'),moves:()=>false});
const saveSet=o=>lsSet('dupfinder.settings',{...lsGet('dupfinder.settings',{}),...o});
{const v=lsGet('dupfinder.settings',{});if(v.ex2!=null)q(root,'.ex2').value=v.ex2;if(v.ne2!=null)q(root,'.ne2').checked=v.ne2;S2.mode=v.mode==='two'?'two':'one';q(root,'.dmode').value=S2.mode}
const opts2=()=>{const ex=q(root,'.ex2').value.split(/[\s,;]+/).map(s=>s.replace(/^[.*]+/,'').toLowerCase()).filter(Boolean);return{ex:ex.length?new Set(ex):null,exText:ex.join(', '),ne:q(root,'.ne2').checked}};
const FOLDER=['Folder 1','Folder 2','The folder for the copies'];
/* the three folders must be separate: not the same, and none inside another (the copies must never be searched, and nothing may be compared with itself) */
const nested=async(a,b)=>{try{return !!(await a.resolve(b)||await b.resolve(a))}catch{return false}};
async function badPlaces(){const[a,b,c]=S2.d;
  if(a&&b&&await nested(a,b))return 'Folder 1 and folder 2 are the same folder, or one is inside the other. Choose two separate folders.';
  for(const[x,w]of[[a,'folder 1'],[b,'folder 2']])if(x&&c&&await nested(x,c))return `The folder for the copies is the same as ${w}, or one is inside the other. Choose a folder that is outside both.`;
  return ''}
const clearRes2=()=>{S2.res=null;S2.opts=null;S2.shown=200;S2.tab=0;q(root,'.res').innerHTML=''};
[1,2,3].forEach(n=>{const b=q(root,'.pk'+n);
  b.onclick=async()=>{try{const d=await showDirectoryPicker({mode:n===3?'readwrite':'read'}),prev=S2.d[n-1];S2.d[n-1]=d;const bad=await badPlaces();
      if(bad){S2.d[n-1]=prev;return P.log(bad,'bad')}
      q(root,'.d'+n+'Name').textContent=d.name;P.log(FOLDER[n-1]+': '+d.name);S2.cache.clear();if(S2.mode==='two')clearRes2()}catch(e){if(e.name!=='AbortError')P.log(e.message,'bad')}};
  TT.drop.pick(b.closest('.row'),b,'folder')});
qa(root,'.ex2,.ne2').forEach(c=>c.onchange=()=>{const o=opts2();saveSet({ex2:q(root,'.ex2').value,ne2:o.ne});if(S2.res){clearRes2();P.log('A setting changed, so the list was cleared. Click “Compare the folders” again.')}});
const extFor=()=>'.'+{x:'xlsx',c:'csv',t:'txt'}[q(root,S2.mode==='two'?'.sf2':'.sf').value];
function showMode(){const m=S2.mode;qa(root,'.one').forEach(c=>c.hidden=m==='two');qa(root,'.tw').forEach(c=>c.hidden=m!=='two');nbList.setExt(extFor());m==='two'?render2():render()}
q(root,'.dmode').onchange=()=>{const v=q(root,'.dmode').value;if(P.busy){q(root,'.dmode').value=S2.mode;return P.log('Wait until the job has finished (or click Stop) before you change the task.','bad')}S2.mode=v;saveSet({mode:v});showMode()};
const stopped2=()=>P.log('Stopped. Nothing was changed. Click “Compare the folders” to start again: files that were already read are remembered and are not read a second time.','bad');
const when2=t=>when(t);
async function compare2(){const[a,b]=S2.d;
  if(!a||!b)return P.log('Choose folder 1 and folder 2 first.','bad');
  const bad=await badPlaces();if(bad)return P.log(bad,'bad');
  const o=opts2();clearRes2();S2.opts=o;q(root,'.log').textContent='';
  P.log(`Duplicate Finder v${VER}: comparing “${a.name}” (folder 1) with “${b.name}” (folder 2).`);
  const r=await CMPF.compare(DE,[a,b],{...o,cache:S2.cache},ui2);if(!r)return stopped2();
  S2.res=r;const st=r.stats;
  P.log(`${pl(st.only1,'file')} only in folder 1 (${fmt(st.only1Bytes)}), ${pl(st.only2,'file')} only in folder 2 (${fmt(st.only2Bytes)}), ${pl(st.bothFiles,'file')} in both.`,st.only1+st.only2?'':'ok');
  if(st.sets)P.log(`${pl(st.sets,'set')} of identical files are in both folders. Each file in a set was compared with the first one, byte for byte.`);
  if(!st.only1&&!st.only2)P.log('Nothing to copy: every file is in both folders.','ok');
  if(st.collide)P.log(`${pl(st.collide,'file')} had the same fingerprint as a file in the other folder but different bytes. They were kept apart, so they count as only in their own folder.`,'bad');
  if(st.problems)P.log(`${pl(st.problems,'file')} could not be read or changed while the program was working. They are left out (see the list below).`,'bad');
  render2()}
function render2(){const r=q(root,'.res'),R=S2.res;if(!R){r.innerHTML='';return}
  const st=R.stats,N=st.names,all=[...R.only[0],...R.only[1]],done=all.filter(x=>/^Copied/.test(x.res||'')).length;
  r.innerHTML=`<div class="card"><b>Result</b><p style="margin:4px 0"><b>${pl(st.only1,'file')} only in folder 1, ${pl(st.only2,'file')} only in folder 2, ${pl(st.bothFiles,'file')} in both.</b></p>
<p class="mut small" style="margin:2px 0">Folder 1 is “${esc(N[0])}” (${pl(st.looked[0],'file')}) and folder 2 is “${esc(N[1])}” (${pl(st.looked[1],'file')})${st.empty?`; ${pl(st.empty,'empty file')} ignored`:''}. ${pl(st.cand,'file')} had a size that also occurs in the other folder and were read in full (${fmt(st.readBytes)}). Every file found in both was compared byte for byte. Which of the files that are only in one folder get copied is set in “Copy which files”.</p>${done?`<p style="margin:6px 0"><b>${pl(done,'file')} copied.</b> The lists below show what was found before the copy. Click “Compare the folders” again to check.</p>`:''}</div>`;
  const secs=[],more=(total,n)=>total>n?`<div class="row"><button class="more2">Show the next 200</button><span class="mut small">${n.toLocaleString('en-US')} of ${total.toLocaleString('en-US')} shown. The downloaded list has all of them.</span></div>`:'';
  [0,1].forEach(i=>{const a=R.only[i];if(!a.length)return;
    let h=`<span class="mut small">Only in folder ${i+1}, “${esc(N[i])}”: no file with the same bytes is in the other folder.</span><div class="rep" style="max-height:520px"><table class="cmpt"><tr><th>Folder<th>File name<th class="r">Size<th>Modified<th>What happened`;
    for(const x of a.slice(0,S2.shown))h+=`<tr><td title="${esc(x.p)}">${esc(CMPF.dirOf(x))}<td title="${esc(x.n)}">${esc(x.n)}<td class="r">${fmt(x.size)}<td>${when2(x.t)}<td style="white-space:normal">${esc(x.res||'')}`;
    secs.push({label:`Only in folder ${i+1} (${a.length.toLocaleString('en-US')})`,html:h+'</table></div>'+more(a.length,Math.min(S2.shown,a.length))})});
  if(R.both.length){let h=`<span class="mut small">A file with exactly the same bytes is in the other folder (the name can be different). These files are not copied.</span><div class="rep" style="max-height:520px"><table class="cmpt"><tr><th>Set<th>Where<th>Folder<th>File name<th class="r">Size<th>Modified`;
    for(const s of R.both.slice(0,S2.shown))s.files.forEach((x,j)=>{h+=`<tr><td>${j?'':s.n}<td>Folder ${x.side}<td title="${esc(x.p)}">${esc(CMPF.dirOf(x))}<td title="${esc(x.n)}">${esc(x.n)}<td class="r">${fmt(x.size)}<td>${when2(x.t)}`});
    secs.push({label:`In both (${st.bothFiles.toLocaleString('en-US')})`,html:h+'</table></div>'+more(R.both.length,Math.min(S2.shown,R.both.length))})}
  if(R.lost.length)secs.push({label:`Could not be read (${R.lost.length.toLocaleString('en-US')})`,html:`<div class="rep" style="max-height:200px"><table class="pb"><tr><th>File<th>Why`+R.lost.slice(0,100).map(x=>`<tr><td>folder ${x.side}: ${esc(CMPF.path(x))}<td>${esc(x.err)}`).join('')+'</table></div>'});
  if(secs.length){const card=document.createElement('div');card.className='card';r.append(card);
    const nodes=secs.map(x=>{const d=document.createElement('div');d.innerHTML=x.html;return d});
    const T=TT.tabs.make(secs.map((x,i)=>({label:x.label,node:nodes[i]})),{label:'Result lists',start:Math.min(S2.tab||0,secs.length-1),onSelect:i=>{S2.tab=i}});card.append(T.el)}
  qa(r,'.more2').forEach(m=>m.onclick=()=>{S2.shown+=200;render2()})}
/* the lists to download */
const need2=()=>{if(!S2.res){P.log('Click “Compare the folders” first.','bad');return false}return true};
const sumOpts=()=>({program:'Duplicate Finder v'+VER,dest:S2.d[2]?S2.d[2].name:'',ex:S2.opts.ex,exText:S2.opts.exText,ne:S2.opts.ne});
q(root,'.dx2').after(TT.cols.button({key:'two',headers:()=>CMPF.H}));
q(root,'.sf2').addEventListener('change',()=>nbList.setExt(extFor()));
q(root,'.dx2').onclick=async()=>{if(!need2())return;const b=q(root,'.dx2'),f=q(root,'.sf2').value;b.disabled=true;
  try{const n=nbList.get(extFor()),R=S2.res,rw=CMPF.rows(R,when2),ap=a=>TT.cols.apply('two',CMPF.H,a);P.log('Writing '+n+'…');await yld();
    let blob;
    if(f==='x'){const sh=[['Only in folder 1',rw.only1],['Only in folder 2',rw.only2],['In both',rw.both],['Could not be read',rw.lost]].filter(x=>x[1].length).map(([name,a])=>{const oc=ap(a);return{name,H:oc.H,R:oc.R}});
      blob=await xlsxBook([...sh,{name:'Summary',H:['Item','Value'],R:CMPF.sumRows(R,sumOpts())}])}
    else if(f==='c'){const oc=ap([...rw.only1,...rw.only2,...rw.both,...rw.lost]);blob=csvBlob(oc.H,oc.R)}
    else blob=new Blob(['﻿'+CMPF.text(R,sumOpts(),when2).join('\r\n')+'\r\n'],{type:'text/plain'});
    dl(n,blob);P.log(`Saved ${n}: ${pl(R.stats.only1,'file')} only in folder 1, ${pl(R.stats.only2,'file')} only in folder 2, ${pl(R.stats.bothFiles,'file')} in both. Nothing was changed.`,'ok')}catch(e){P.log(e.message||String(e),'bad')}finally{b.disabled=false}};
/* copying: folders 1 and 2 are only read; every file that is only in one of them is copied, with its folder path, into the third folder */
async function copy2(){const R=S2.res;if(!need2())return;const[a,b,c]=S2.d;
  if(!c)return P.log('Choose the folder for the copies first.','bad');
  const bad=await badPlaces();if(bad)return P.log(bad,'bad');
  const w=q(root,'.cw').value,T=CMPF.toCopy(R,w),list=T.list;
  if(!list.length)return P.log(!T.found?(w==='both'?'Nothing to copy: every file is in both folders.':`Nothing to copy: no file is only in folder ${w}.`+(R.only[w==='1'?1:0].length?` The ${pl(R.only[w==='1'?1:0].length,'file')} only in folder ${w==='1'?2:1} ${R.only[w==='1'?1:0].length===1?'is':'are'} not copied because of your choice in “Copy which files”.`:'')):'Nothing left to copy. Click “Compare the folders” again to check.','ok');
  const bytes=list.reduce((t,x)=>t+x.size,0);
  if(!confirm(`Copy ${pl(list.length,'file')} (${fmt(bytes)}) into the folder “${c.name}”?\n\n• ${CMPF.whichNote(w,[a.name,b.name])}\n• Each file keeps its folder path inside “${c.name}”. If a name is already used there by a file with different contents, (2), (3)… is added.\n• The originals stay where they are and nothing is deleted. Each copy is checked byte for byte.`+(SK2.mode()==='put'?`\n• A skipped file is copied into “${SK2.folder()}” inside “${c.name}”, with a log of why.`:'')))return P.log('Cancelled. Nothing was copied.');
  const left=CMPF.markLeft(R,w);P.log(`Copy which files: ${CMPF.whichText(w)}.`);
  const SL=SK2.list();SL2=SL;let r;
  try{r=await CMPF.copy(DE,list,c,{destName:c.name},ui2)}finally{SL2=null}
  if(P.stop){P.log('Stopped. What was already copied stays copied. Click “Compare the folders” again to see what is left.','bad');P.rec.push('STOPPED by the user')}
  if(SL.n){P.phase();const k=await SK2.finish(SL,{root:c,moves:false,tool:'Copy the files that are not in both',tick:(i,n)=>{P.prog(i,n,`skipped file ${i.toLocaleString('en-US')} of ${n.toLocaleString('en-US')}`);return yld()}});if(k){P.log(k.msg,k.bad?'bad':'ok');SL.items.forEach(x=>P.rec.push('SKIPPED FILE  '+x.p+x.n+'  ('+x.why+')  →  '+x.did+(x.now?'  '+x.now:'')));P.rec.push('SKIPPED FILES LOG: '+k.where)}}
  P.log(`${pl(r.copied,'file')} copied into “${c.name}” (${fmt(r.bytes)})${r.there?`; ${r.there} not copied because an identical file was already there`:''}${r.renamed?`; ${r.renamed} got a number added because the name was already used`:''}.${r.changed?` ${r.changed} skipped because they changed.`:''}${r.fail?` ${r.fail} had problems (see the log).`:''}${left?` ${pl(left,'file')} that are only in folder ${w==='1'?2:1} ${left===1?'was':'were'} left alone, as you chose.`:''}`,r.fail?'bad':'ok');
  P.log('Click “Compare the folders” again to check what is left.');
  const o=S2.opts;saveLog('Copy the files that are not in both',[`Folder 1: ${a.name}`,`Folder 2: ${b.name}`,`Copies go into: ${c.name}`,`File types: ${o.ex?o.exText:'all'}`,`Empty files: ${o.ne?'ignored':'included'}`,`Copy which files: ${CMPF.whichText(w)}`,`Files only in folder 1: ${R.stats.only1}`,`Files only in folder 2: ${R.stats.only2}`,`Files in both: ${R.stats.bothFiles}`,`Files to copy: ${list.length}`]);
  render2()}
P.act('.go2',compare2);P.act('.cp2',copy2);
showMode();

/* ---- the help panel ---- */
$('#help').innerHTML=`<h3>How to use it</h3><ol><li>Click <b>Choose folder…</b> and pick the folder to check. Everything inside it, including sub-folders, is looked at.</li><li>Click <b>Find duplicates</b>. This only reads. Nothing is changed.</li><li>Look at the list. Click <b>Download list</b> to keep it: choose Excel, CSV or text first.</li><li>If it looks right, click <b>Move the extra copies</b>. Each extra goes into the <code>Duplicates</code> folder (made inside the folder you chose), keeping its folder path. The KEEP copy in each set stays where it is.</li></ol>
<h4>Compare two folders and copy what is not in both</h4><p>Set <b>Task</b> to <b>Compare two folders…</b>. Folder 1 has 1, 2, 3 and folder 2 has 2, 3, 4: files 2 and 3 are in both, so <b>1 and 4 are copied</b> into a third folder.</p><ol><li>Choose <b>folder 1</b>, <b>folder 2</b> and the <b>folder for the copies</b>. The three must be separate: none of them can be inside another.</li><li>Click <b>Compare the folders</b>. This only reads. The tabs show what is only in folder 1, only in folder 2, and in both. <b>Download list</b> keeps the result.</li><li>If it looks right, choose <b>Copy which files</b> (<b>Both</b> to start with, or <b>only the files that are only in folder 1</b>, or <b>only the files that are only in folder 2</b>) and click <b>Copy the files that are not in both</b>. Each file keeps its folder path inside the folder for the copies.</li></ol><ul><li><b>Copy which files</b> only limits the copy. The tabs always show everything. The files you did not choose are left alone and marked “Not copied” in the list: choose another side and copy again to copy them. The choice is not remembered: the program starts on <b>Both</b> each time.</li><li><b>In both</b> means a file with <b>exactly the same bytes</b> is in the other folder. The name does not matter, so <code>3.bin</code> and <code>renamed3.bin</code> with the same contents are in both. Two files with the same name but different contents are different files: both are copied, and the second gets <code>(2)</code> added.</li><li>Folders 1 and 2 are only read. Nothing in them is moved, changed or deleted, and each copy is checked byte for byte after it is made.</li><li>A file that is already in the folder for the copies with the same contents is not copied again, so you can run it again later. A different file that has the same name there is never overwritten: the new file gets a number.</li><li>A file that changed after the comparison is not copied. Under <b>Files the program skips</b> you choose to leave it, or copy it into a <code>Skipped</code> folder inside the folder for the copies. A list says which and why.</li></ul>
<h4>What “identical” means here</h4><p>Two files are called duplicates only when <b>every byte is the same</b>. The program gets there in three steps: (1) same size; (2) same SHA-256 fingerprint, worked out from the <b>whole</b> file at any size; (3) each extra copy is then <b>compared with the KEEP copy byte for byte</b>. Name and date play no part, so “…connector4 (2).trc” and “…connector4.trc” are called duplicates only if their contents are exactly the same.</p>
<h4>Which copy stays</h4><p>By default the one with the <b>cleanest name</b>: no “(2)”, “- Copy” or “copy of”, then the shortest name, then the oldest. Change it in the first box if you prefer the oldest, the newest, or the first by folder and name.</p>
<h4>Look alike, but not duplicates</h4><p>If files have the same name (apart from “(2)” and the like) and the same size but different bytes, they are <b>not</b> duplicates and are never moved. They are listed so you can see them.</p>
<h4>Check one yourself</h4><p>In a Command Prompt: <code>fc /b "file one" "file two"</code> says “no differences encountered” for identical files, or <code>certutil -hashfile "file" SHA256</code> prints the same fingerprint as the list.</p>
<h4>Good to know</h4><ul><li>Nothing is ever deleted. Files are moved, and each move is written in a log file that downloads when it finishes (untick <b>Save a log file</b> above the file name if you don’t want one).</li><li>A file is skipped if it changed after the comparison, or if the KEEP copy changed or went missing. Under <b>Files the program skips</b> you choose to leave a skipped file where it is, or put it in a folder (called <code>Skipped</code>, inside the folder you chose; you can rename it). An Excel log lists every skipped file and why: it downloads when you leave them, and is saved in the Skipped folder when you move them there. The Skipped folder is not searched again.</li><li><b>Stop</b> is safe at any time. Files already read are remembered.</li><li>Empty folders left behind are not removed.</li><li>Big piles take a while: every file that shares its size with another one has to be read in full, then the extras are read a second time for the byte-for-byte check.</li></ul>`;
window.DF={CFG,S,S2,CMPF,DE,Sha256,sha256File,eqBytes,sameFile,groupIdentical,marks,baseName,RANK,opts};
