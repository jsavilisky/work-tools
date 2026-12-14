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
 box(o){const wrap=el('div','tt-name'),lab=el('label','',(o.label||'File name')+' '),inp=el('input');inp.type='text';inp.spellcheck=false;inp.setAttribute('aria-label',o.label||'File name');lab.append(inp);wrap.append(lab);
  const nb=TT.name.attach(inp,o);nb.el=wrap;return nb}
};

/* ================= column order for Excel and CSV downloads ================= */
const hkeys=H=>{const seen={};return H.map(h=>{const b=String(h==null?'':h);seen[b]=(seen[b]||0)+1;return seen[b]>1?b+'#'+seen[b]:b})};
TT.cols={
 /* the saved order, as a list of positions in H (new headings not in the saved list go last, in their own order) */
 order(key,H){const k=hkeys(H),sv=S.get('cols.'+prog()+'.'+key,null),out=[];if(Array.isArray(sv))for(const n of sv){const i=k.indexOf(n);if(i>=0&&!out.includes(i))out.push(i)}for(let i=0;i<H.length;i++)if(!out.includes(i))out.push(i);return out},
 /* {H, R} in the saved order. Rows may be arrays. Nothing is left out. */
 apply(key,H,R){const o=TT.cols.order(key,H);if(o.every((v,i)=>v===i))return{H,R};return{H:o.map(i=>H[i]),R:R.map(r=>o.map(i=>r[i]))}},
 /* the "Columns" button: o = {key, headers:()=>[...], onChange} */
 button(o){const b=el('button',(o.cls?o.cls+' ':'')+'tt-cols','Columns…');b.type='button';b.title='Choose the order of the columns in the saved file';b.onclick=()=>TT.cols.dialog(o);return b},
 dialog(o){const KEY=typeof o.key==='function'?o.key():o.key,H=o.headers().map(h=>String(h==null?'':h)),k=hkeys(H);let ord=TT.cols.order(KEY,o.headers());
  const d=el('div','tt-ask'),box=el('div','box tt-colbox','<h3>Order of the columns</h3><p>Move a column up or down. The saved file follows this order. Nothing is left out.</p><div class="tt-collist"></div><div class="row"><button type="button" class="rs">Standard order</button><button type="button" class="pri ok">Done</button></div>');
  box.setAttribute('role','dialog');box.setAttribute('aria-modal','true');d.append(box);const list=box.querySelector('.tt-collist');
  const draw=()=>{list.innerHTML='';ord.forEach((i,p)=>{const r=el('div','tt-colrow'),nm=el('span','nm');nm.textContent=H[i]===''?'(no title)':H[i];
   const up=el('button','small','▲'),dn=el('button','small','▼');up.type=dn.type='button';up.title='Move up';dn.title='Move down';up.setAttribute('aria-label','Move '+nm.textContent+' up');dn.setAttribute('aria-label','Move '+nm.textContent+' down');up.disabled=p===0;dn.disabled=p===ord.length-1;
   up.onclick=()=>{[ord[p-1],ord[p]]=[ord[p],ord[p-1]];draw();list.children[p-1].querySelector('.small').focus()};dn.onclick=()=>{[ord[p+1],ord[p]]=[ord[p],ord[p+1]];draw();list.children[p+1].querySelector('.small:last-child').focus()};
   r.append(el('span','n',String(p+1)),nm,up,dn);list.append(r)})};
  const close=()=>{document.removeEventListener('keydown',kd,true);d.remove()},kd=e=>{if(e.key==='Escape'){e.preventDefault();e.stopPropagation();close()}};
  box.querySelector('.rs').onclick=()=>{ord=H.map((_,i)=>i);draw()};
  box.querySelector('.ok').onclick=()=>{const names=ord.map(i=>k[i]);if(ord.every((v,i)=>v===i))S.del('cols.'+prog()+'.'+KEY);else S.set('cols.'+prog()+'.'+KEY,names);close();o.onChange&&o.onChange()};
  d.onclick=e=>{if(e.target===d)close()};document.addEventListener('keydown',kd,true);draw();document.body.append(d);box.querySelector('.ok').focus()}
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
})();
