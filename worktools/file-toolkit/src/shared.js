/* ===== shared by every tab: progress (bar, "x of y", percent, time left, Stop, screen kept awake) and saving a preview as Excel, CSV or text. build.py puts this file into the page where the SHARED marker is. ===== */
class Stop extends Error{constructor(){super('Stopped');this.name='Stop'}}
const left=s=>{s=Math.round(s);return s<90?`about ${s} s left`:s<5400?`about ${Math.round(s/60)} min left`:`about ${Math.floor(s/3600)} h ${Math.round(s%3600/60)} min left`};
const num=n=>n.toLocaleString('en-US');
let CUR=null;   // the tab whose action is running right now, so the folder scans can show progress and obey Stop
/* give the page a chance to repaint, at most every 25 ms (a message channel, because timers are slowed right down in a background tab) */
const yld=(()=>{let last=performance.now();return async()=>{if(performance.now()-last<25)return;await new Promise(r=>{const c=new MessageChannel();c.port1.onmessage=()=>{c.port1.close();r()};c.port2.postMessage(0)});last=performance.now()}})();
const phase=el=>{el.t0=performance.now();el.pt=0};
/* the bar and its text: "Checking file 120 of 5,000 · 2% · about 3 min left". t is the text before the percent. */
function pg(el,v,max,t,force){const now=performance.now();if(!force&&v>0&&v<max&&now-(el.pt||0)<120)return;el.pt=now;max=max||1;v=Math.min(v,max);
  const p=q(el,'progress'),s=q(el,'.stat');p.max=max;p.value=v;let e='';
  if(max>1&&v>0&&v<max){e=' · '+Math.floor(v/max*100)+'%';if(el.t0&&max>300&&v>=40)e+=' · '+left((now-el.t0)/v*(max-v)/1000)}
  if(s)s.textContent=(t||'')+e}
/* a job with no known size yet (looking through folders): the bar moves back and forth and the text says how far it has got */
function busy(el,t){const p=q(el,'progress'),s=q(el,'.stat');p.removeAttribute('value');if(s)s.textContent=t}
/* for a loop in an action: update the bar, honour Stop, let the page repaint */
async function tickStep(el,i,n,what){if(el.stop)throw new Stop();pg(el,i,n,`${what} ${num(i+1)} of ${num(n)}`);await yld()}
/* called for every entry of every folder that is read: shows "Looking through the folders…" and honours Stop */
async function scanTick(){const el=CUR;if(!el)return;if(el.stop)throw new Stop();if(((el.sn=(el.sn||0)+1)&127)===0){busy(el,'Looking through the folders… '+num(el.sn)+' items so far');await yld()}}
/* runs one action of a tab: the screen is kept awake, the buttons are off, Stop works, the bar ends tidy */
async function guarded(el,fn){CUR=el;el.run=1;el.sn=0;el.stop=0;phase(el);let wl=null;el.err=0;el.querySelectorAll('[data-a]').forEach(b=>b.disabled=true);
  try{try{wl=await navigator.wakeLock.request('screen')}catch{}await fn()}
  catch(e){el.err=1;log(el,e instanceof Stop?(el.real?'Stopped. What was already done stays done.':'Stopped. Nothing was changed.'):e.message,'bad')}
  finally{try{wl&&await wl.release()}catch{}if(CUR===el)CUR=null;el.run=0;el.querySelectorAll('[data-a]').forEach(b=>b.disabled=false);const p=q(el,'progress');if(!p.hasAttribute('value')){p.value=0;const s=q(el,'.stat');if(s)s.textContent=''}}}

/* ---- files that can be saved ---- */
const saveBlob=(n,b)=>{const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=n;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),4000)};
const xmlOk=s=>String(s).replace(/[\x00-\x08\x0b\x0c\x0e-\x1f￾￿]/g,'');
const colL=i=>{let t='';for(i++;i>0;i=Math.floor((i-1)/26))t=String.fromCharCode(65+(i-1)%26)+t;return t};
/* an Excel workbook of one or more sheets [{name,H,R}]: bold frozen header row, filter, column widths; built in pieces so a long list does not run out of memory */
async function xlsxBook(sheets){const Z=new(await jszip())(),X='<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',NS='http://schemas.openxmlformats.org/',n=sheets.length;
  Z.file('[Content_Types].xml',X+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'+sheets.map((_,i)=>`<Override PartName="/xl/worksheets/sheet${i+1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`).join('')+'<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>');
  Z.file('_rels/.rels',X+`<Relationships xmlns="${NS}package/2006/relationships"><Relationship Id="rId1" Type="${NS}officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>`);
  Z.file('xl/workbook.xml',X+`<workbook xmlns="${NS}spreadsheetml/2006/main" xmlns:r="${NS}officeDocument/2006/relationships"><sheets>${sheets.map((s,i)=>`<sheet name="${esc(s.name.replace(/[\[\]:*?\/\\]/g,'').slice(0,31)||'Sheet'+(i+1))}" sheetId="${i+1}" r:id="rId${i+1}"/>`).join('')}</sheets></workbook>`);
  Z.file('xl/_rels/workbook.xml.rels',X+`<Relationships xmlns="${NS}package/2006/relationships">`+sheets.map((_,i)=>`<Relationship Id="rId${i+1}" Type="${NS}officeDocument/2006/relationships/worksheet" Target="worksheets/sheet${i+1}.xml"/>`).join('')+`<Relationship Id="rId${n+1}" Type="${NS}officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>`);
  Z.file('xl/styles.xml',X+`<styleSheet xmlns="${NS}spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>`);
  sheets.forEach((sh,si)=>{const{H,R}=sh,w=H.map((h,c)=>{let m=Math.max(8,String(h).length+2);for(let r=0;r<R.length&&r<200;r++)m=Math.max(m,String(R[r][c]??'').length+1);return Math.min(60,m)});
    const cell=(v,r,c,s)=>typeof v==='number'&&isFinite(v)?`<c r="${colL(c)}${r}"${s?` s="${s}"`:''}><v>${v}</v></c>`:v===''||v==null?'':`<c r="${colL(c)}${r}" t="inlineStr"${s?` s="${s}"`:''}><is><t xml:space="preserve">${esc(xmlOk(v))}</t></is></c>`;
    const parts=[X+`<worksheet xmlns="${NS}spreadsheetml/2006/main"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>${w.map((x,i)=>`<col min="${i+1}" max="${i+1}" width="${x}" customWidth="1"/>`).join('')}</cols><sheetData>`];
    let buf=[];[H,...R].forEach((r,i)=>{buf.push(`<row r="${i+1}">`+r.map((v,c)=>cell(v,i+1,c,i?0:1)).join('')+'</row>');if(buf.length>=2000){parts.push(buf.join(''));buf=[]}});parts.push(buf.join(''));
    parts.push(`</sheetData><autoFilter ref="A1:${colL(H.length-1)}${R.length+1}"/></worksheet>`);Z.file(`xl/worksheets/sheet${si+1}.xml`,new Blob(parts,{type:'application/xml'}))});
  return Z.generateAsync({type:'blob',compression:'DEFLATE',mimeType:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'})}
async function xlsx(name,H,R){saveBlob(name,await xlsxBook([{name:'Data',H,R}]))}
const csvBlob=(H,R)=>new Blob(['﻿',[H,...R].map(r=>r.map(v=>{const s=String(v??'');return/[",\r\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s}).join(',')).join('\r\n'),'\r\n'],{type:'text/csv'});
/* plain text with the columns lined up (opens in Notepad). head = lines above the table. */
function textTable(head,H,R,extra){const cl=v=>String(v??'').replace(/[\r\n\t]+/g,' '),grid=(H,R)=>{const w=H.map(h=>cl(h).length);for(const r of R)for(let c=0;c<w.length;c++){const k=cl(r[c]).length;if(k>w[c])w[c]=Math.min(k,60)}
    const ln=r=>H.map((_,c)=>cl(r[c]).padEnd(w[c])).join('  ').trimEnd();return[ln(H),w.map(k=>'-'.repeat(k)).join('  '),...R.map(ln)]},o=[...head,'',...grid(H,R)];
  for(const x of extra||[])o.push('',x.name+' ('+num(x.R.length)+')','',...grid(x.H,x.R));
  return new Blob(['\ufeff',o.join('\r\n'),'\r\n'],{type:'text/plain'})}
const nameStamp=()=>{const d=new Date(),p=n=>String(n).padStart(2,'0');return`${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())}_${p(d.getHours())}${p(d.getMinutes())}${p(d.getSeconds())}`};

/* ---- "Save the preview as": every tab that shows a preview hands its WHOLE list (not only the lines shown on screen) to setPrev ---- */
const dirp=p=>String(p||'').replace(/\/$/,'')||'(main folder)';
function setPrev(el,title,H,R,opt){opt=opt||{};if(!R.length&&!(opt.extra&&opt.extra.length))return noPrev(el);el.pv={title,H,R,opt};const b=q(el,'.pvbar');if(!b)return;b.hidden=false;const cb=q(b,'.tt-cols');if(cb)cb.dispatchEvent(new Event('pointerenter'));q(el,'.pvn').textContent=`${num(R.length)} ${R.length==1?'row':'rows'} in the preview.`}
const noPrev=el=>{el.pv=null;const b=q(el,'.pvbar');if(b)b.hidden=true};
async function savePrev(el,p,f){const ext={x:'xlsx',c:'csv',t:'txt'}[f],n=el.nbs.prev.get('.'+ext),oc=TT.cols.apply(prevKey(el,p),p.H,p.R);p={...p,H:oc.H,R:oc.R};const when=new Date().toLocaleString(),fo=p.opt.src||(el.fd?el.fd.name:''),f2=el.f2?el.f2.name:'',what=p.opt.src?'Workbook':'Folder',more=p.opt.extra||[];
  const sum=[['Program','File Toolkit v'+VER],['Tool',el.tn],['List',p.title],[what,fo],...(f2?[['Second folder',f2]]:[]),['Date',when],['Rows',p.R.length],['Nothing was changed by saving this list','']];
  if(f==='x')saveBlob(n,await xlsxBook(p.opt.sheets?p.opt.sheets():[{name:p.title,H:p.H,R:p.R},...more,{name:"Summary",H:["Item","Value"],R:sum}]));
  else if(f==='c')saveBlob(n,csvBlob(p.H,p.R));
  else saveBlob(n,p.opt.text?p.opt.text():textTable(['FILE TOOLKIT v'+VER+' – '+el.tn+' – '+p.title,what+': '+fo+(f2?'   Second folder: '+f2:''),'Date: '+when,num(p.R.length)+(p.R.length==1?' row':' rows')+'. Nothing was changed by saving this list.'],p.H,p.R,more));
  q(el,'.pvn').textContent=`Saved ${n} (${num(p.R.length)} ${p.R.length==1?'row':'rows'}).`}
const prevKey=(el,p)=>'pv.'+el.tn+'.'+(p?p.H.join('|'):'');
const PVBAR='<div class="pvbar row" hidden><label class="sv">Save the preview as <select class="pvf"><option value="x">Excel (.xlsx)<option value="c">CSV (.csv)<option value="t">Text (.txt)</select></label><button class="pvb">Download preview</button><span class="pvn mut small"></span></div>';
/* the progress card that mk() and mkx() put at the bottom of every tab */
const PROGCARD='<div class="card"><div class="row"><progress value="0" max="1"></progress><button class="stop">Stop</button><span class="stat mut"></span></div><div class="nmrow"></div>'+PVBAR+'<div class="log"></div></div>';
/* the name boxes of a tab sit together above the preview bar: el.nbs.log (the run log), el.nbs.prev (the saved preview), and any a tab adds with nameBox() */
const tnClean=el=>el.tn.replace(/[^A-Za-z0-9]+/g,'');
function nameBox(el,key,o){const nb=TT.name.box({key:key+'.'+tnClean(el),label:'File name',...o});(el.nbs=el.nbs||{})[key]=nb;q(el,'.nmrow').append(nb.el);return nb}
function wirePrev(el){q(el,'.stop').onclick=()=>el.stop=1;q(el,'.pvb').onclick=async()=>{const p=el.pv,b=q(el,'.pvb');if(!p)return;b.disabled=true;try{await savePrev(el,p,q(el,'.pvf').value)}catch(e){log(el,e.message,'bad')}finally{b.disabled=false}};
  el.nbs={};nameBox(el,'log',{label:'Name for the log file',def:'FileToolkit_'+tnClean(el)+'_{datetime}',ext:'.log.txt',tick:'Save a log file'});
  const np=TT.name.box({key:'prev.'+tnClean(el),label:'Name for the saved preview',def:'FileToolkit_'+tnClean(el)+'_{list}_{datetime}',ext:'.xlsx',tokens:()=>({list:el.pv?el.pv.title:'Preview'})});el.nbs.prev=np;
  q(el,'.pvbar').append(np.el);q(el,'.pvf').onchange=()=>np.setExt('.'+{x:'xlsx',c:'csv',t:'txt'}[q(el,'.pvf').value]);
  q(el,'.pvb').after(TT.cols.button({key:()=>prevKey(el,el.pv),headers:()=>el.pv?el.pv.H:[]}))}
