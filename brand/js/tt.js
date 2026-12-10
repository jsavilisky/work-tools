/* Tabby Technologies helpers shared by every program: the Refresh button and the "stop this job first?" box. Edit here, then run: python3 tools/brand.py apply */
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
