/* The page run.cpp shows at http://localhost:8777 while it plays. */
static const char *PAGE = R"PAGE(<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Doomsday simulator</title>
<style>
:root{--bg:#f1f3ef;--ink:#1b2a2c;--dim:#5c6b69;--line:#cfd6cf;--row:#e4e9e2;--up:#1d7a50;--down:#b23a2a;--pick:#9a6a00;--pickbg:#f6e7c1;--btn:#1b4a4a;--btnink:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#16211f;--ink:#e6ece6;--dim:#9aaba5;--line:#33443f;--row:#1e2d2a;--up:#5cc490;--down:#ee8471;--pick:#e6b84c;--pickbg:#3b3214;--btn:#7fc4b4;--btnink:#10201d}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.45 "Segoe UI",system-ui,sans-serif;padding:0 24px 110px}
main{max-width:1120px;margin:0 auto}h1{font-size:26px;font-weight:650;margin:26px 0 2px}.now{color:var(--dim);margin:0 0 18px;font-variant-numeric:tabular-nums}
.now b{color:var(--ink);font-weight:600}.only{display:flex;gap:14px;align-items:center;flex-wrap:wrap;background:var(--pickbg);border-left:4px solid var(--pick);padding:10px 14px;margin:0 0 16px}
.tools{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:0 0 12px}input[type=search]{font:inherit;color:inherit;background:transparent;border:1px solid var(--dim);border-radius:4px;padding:6px 10px;width:230px}
button{font:inherit;cursor:pointer;border-radius:4px;border:1px solid var(--dim);background:transparent;color:inherit;padding:6px 12px}button:hover{border-color:var(--ink)}button.go{background:var(--btn);border-color:var(--btn);color:var(--btnink);font-weight:600}
button.tag{padding:3px 9px;font-size:14px}button.tag[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}:focus-visible{outline:3px solid var(--pick);outline-offset:2px}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}th{font-weight:600;font-size:14px;text-align:left;color:var(--dim);padding:6px 8px;border-bottom:1px solid var(--line)}td{padding:7px 8px;border-bottom:1px solid var(--line)}
.r{text-align:right;white-space:nowrap}tbody tr{cursor:pointer}tbody tr:hover{background:var(--row)}tr.sel{background:var(--pickbg)!important}tr.off td{color:var(--dim)}.up{color:var(--up);font-weight:650}.down{color:var(--down);font-weight:650}
td.plot{width:30%;min-width:190px}svg{display:block;width:100%;height:18px;overflow:visible}input[type=checkbox]{width:18px;height:18px;accent-color:var(--pick);vertical-align:middle}
.bar{position:fixed;left:0;right:0;bottom:0;background:var(--bg);border-top:2px solid var(--pick);padding:12px 24px}.bar div{max-width:1120px;margin:0 auto;display:flex;gap:10px;align-items:center;flex-wrap:wrap}[hidden]{display:none!important}
.sim{display:inline-flex;gap:7px;align-items:center;cursor:pointer}.lost{color:var(--down);font-weight:600}@media(max-width:720px){body{padding:0 12px 130px}td.plot,th.plot,.g{display:none}}
</style><main><h1>Doomsday simulator</h1><p class="now" id="now">Loading</p>
<div class="only" id="only" hidden><span id="onlyt"></span><button id="all">Play everything again</button></div>
<div class="tools"><input type="search" id="q" placeholder="Filter, such as Tomb" aria-label="Filter changes"><span id="tags" class="tools" style="margin:0"></span><button id="shown">Select all shown</button><label class="sim"><input type="checkbox" id="hide"> Hide stopped</label></div>
<table><thead><tr><th></th><th>Change to your list</th><th class="r">Points</th><th class="r">Margin</th><th class="plot">Likely range</th><th class="r g">Games</th><th>Status</th></tr></thead><tbody id="t"></tbody></table></main>
<div class="bar" id="bar" hidden><div><span id="n"></span><button class="go" id="focus">Play only these</button><label class="sim"><input type="checkbox" id="sim"> Also try similar lists</label><button id="stop">Stop these</button><button id="clear">Clear selection</button></div></div>
<script>
const $=i=>document.getElementById(i),sel=new Set();let D={rows:[]},tag='',last=-1,shown=[],lost=0;
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const send=async(c,names)=>{await fetch('/do',{method:'POST',headers:{'X-Sim':'1'},body:[c,...names].join('\n')});sel.clear();load()};
function draw(){const f=D.focus>0,q=$('q').value.trim().toLowerCase();$('now').className='now'+(lost>2?' lost':'');
 $('now').innerHTML=lost>2?'The simulator has stopped. Start it again and this page will carry on.':`Your list wins <b>${D.list.toFixed(1)}%</b> of game 1s. ${D.idle?'<b>Everything is played.</b> Select some changes to play more of them.':`${D.rate?`Playing <b>${D.rate.toLocaleString()}</b> games a second`:'Warming up'}, <b>${D.games.toLocaleString()}</b> so far this run.`+(f||!D.rate?'':` At most <b>${D.left}</b> min left.`)}`;
 $('only').hidden=!f;$('onlyt').textContent=D.similar?`Trying lists like the ones you picked: one card different each time, building on the best so far. ${D.focus} in play.`:`Playing only ${D.focus} change${D.focus>1?'s':''}, until you say otherwise.`;
 const words={};D.rows.forEach(r=>r.n.split(', ').forEach(w=>{w=w.replace(/^[+-]\d+ /,'');words[w]=(words[w]||0)+1}));
 $('tags').innerHTML=Object.entries(words).filter(w=>w[1]>1).sort((a,b)=>b[1]-a[1]).slice(0,10).map(w=>`<button class="tag" aria-pressed="${tag===w[0]}" data-w="${esc(w[0])}">${esc(w[0])}</button>`).join('');
 shown=D.rows.filter(r=>r.n.toLowerCase().includes(q)&&(!tag||r.n.includes(tag))&&!($('hide').checked&&r.st==='stopped'));
 const M=Math.max(1,...D.rows.filter(r=>r.st!=='stopped').map(r=>Math.abs(r.m)+r.s)),x=v=>50+48*Math.max(-1,Math.min(1,v/M));
 $('t').innerHTML=shown.map((r,i)=>{const c=r.m>r.s?'up':-r.m>r.s?'down':'',col=c?`var(--${c})`:'var(--dim)',st=r.st==='stopped'?'Stopped':r.st==='focus'?'Playing':f?'Waiting':c==='up'?'Better':c==='down'?'Worse':'Too close';
  return `<tr data-i="${i}" class="${sel.has(r.n)?'sel':''} ${r.st==='stopped'?'off':''}"><td><input type="checkbox" ${sel.has(r.n)?'checked':''} aria-label="${esc(r.n)}"></td><td>${esc(r.n)}</td><td class="r ${c}">${r.m>0?'+':''}${r.m.toFixed(2)}</td><td class="r">±${r.s.toFixed(2)}</td><td class="plot"><svg aria-hidden="true"><line x1="50%" x2="50%" y1="0" y2="18" stroke="var(--line)" stroke-width="2"/><line x1="${x(r.m-r.s)}%" x2="${x(r.m+r.s)}%" y1="9" y2="9" stroke="${col}" stroke-width="3"/><circle cx="${x(r.m)}%" cy="9" r="5" fill="${col}"/></svg></td><td class="r g">${r.g.toLocaleString()}</td><td style="white-space:nowrap">${st}</td></tr>`}).join('');
 $('bar').hidden=!sel.size;$('n').textContent=`${sel.size} selected`}
async function load(){try{const r=await fetch('/data');D=await r.json();lost=0}catch(e){lost++}draw()}
$('t').onclick=e=>{const tr=e.target.closest('tr');if(!tr)return;const i=+tr.dataset.i,on=!sel.has(shown[i].n);if(e.shiftKey&&last>=0)for(let k=Math.min(i,last);k<=Math.max(i,last);k++)on?sel.add(shown[k].n):sel.delete(shown[k].n);else on?sel.add(shown[i].n):sel.delete(shown[i].n);last=i;draw();const b=$('t').querySelectorAll('input')[i];if(b)b.focus()};
$('t').onmousedown=e=>{if(e.shiftKey)e.preventDefault()};$('q').oninput=draw;$('hide').onchange=draw;$('tags').onclick=e=>{const w=e.target.dataset.w;if(w){tag=tag===w?'':w;draw()}};
$('shown').onclick=()=>{shown.forEach(r=>sel.add(r.n));draw()};$('clear').onclick=()=>{sel.clear();draw()};$('focus').onclick=()=>send($('sim').checked?'similar':'focus',sel);$('stop').onclick=()=>send('stop',sel);$('all').onclick=()=>send('all',[]);
load();setInterval(load,2000)</script></html>)PAGE";
