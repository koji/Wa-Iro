import csv, colorsys, json

rows = list(csv.DictReader(open('wairo-colors.csv', encoding='utf-8')))
payload = []
for r in rows:
    hx = r['hex'].lstrip('#')
    R, G, B = (int(hx[i:i+2], 16) for i in (0, 2, 4))
    H, L, S = colorsys.rgb_to_hls(R/255, G/255, B/255)
    payload.append([r['name'], r['kana'], r['romaji'], r['hex'], [R, G, B],
                    round(H*360, 1), round(L, 3), round(S, 3)])
print('colors', len(payload))

TEMPLATE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Wa-iro Palette Maker</title>
<style>
:root{color-scheme:light dark;--ease-out:cubic-bezier(.23,1,.32,1);--bg:#f6f6f6;--panel:#fff;--ink:#111;--line:#8886}
@media (prefers-color-scheme:dark){:root{--bg:#161616;--panel:#222;--ink:#eee}}
*{box-sizing:border-box}
body{margin:0;font:14px/1.5 -apple-system,"Hiragino Sans",sans-serif;background:var(--bg);color:var(--ink)}
header{position:sticky;top:0;z-index:9;display:flex;gap:12px;align-items:center;padding:14px 20px;background:var(--bg);border-bottom:1px solid #8884;flex-wrap:wrap}
h1{font-size:16px;margin:0;font-weight:600}
nav{margin-left:auto;display:flex;gap:8px}
nav a{font-size:13px;text-decoration:none;padding:7px 12px;border:1px solid var(--line);border-radius:999px;transition:background-color 140ms var(--ease-out)}
@media (hover:hover) and (pointer:fine){nav a:hover{background:#8881}}
nav a:focus-visible{outline:2px solid #0a84ff;outline-offset:2px}
main{max-width:1120px;margin:0 auto;padding:28px 24px;display:flex;flex-direction:column;gap:24px}
.panel{background:var(--panel);border-radius:16px;padding:24px;box-shadow:0 2px 10px #0001;display:flex;flex-direction:column;gap:20px}
.row{display:flex;gap:24px;align-items:center;flex-wrap:wrap}
.grp{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.label{font-size:12px;opacity:.6;min-width:60px}
.btn{padding:8px 14px;border:1px solid var(--line);border-radius:999px;background:transparent;color:inherit;font-size:13px;cursor:pointer;font-family:inherit;transition:transform 140ms var(--ease-out),background-color 140ms var(--ease-out),border-color 140ms var(--ease-out)}
@media (hover:hover) and (pointer:fine){.btn:hover{border-color:#888c}}
.btn:active{transform:scale(.97)}
.btn:focus-visible{outline:2px solid #0a84ff;outline-offset:2px}
.btn[aria-pressed=true]{background:#111;color:#fff;border-color:#111}
@media (prefers-color-scheme:dark){.btn[aria-pressed=true]{background:#eee;color:#111;border-color:#eee}}
.btn.primary{background:#111;color:#fff;border-color:#111}
@media (prefers-color-scheme:dark){.btn.primary{background:#eee;color:#111;border-color:#eee}}
.baseWrap{position:relative}
#baseBtn{display:flex;align-items:center;gap:10px;padding:5px 14px 5px 5px}
#baseBtn i{width:34px;height:34px;border-radius:999px;display:block;border:1px solid #0002}
#baseBtn b{font-weight:600}
#baseBtn small{opacity:.6;font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
#picker{position:absolute;left:0;right:0;top:calc(100% + 10px);z-index:8;background:var(--panel);border:1px solid #8883;border-radius:16px;box-shadow:0 12px 32px #0003;padding:14px;transform-origin:top left;opacity:0;visibility:hidden;pointer-events:none;transform:scale(.97) translateY(-4px);transition:opacity 140ms var(--ease-out),transform 140ms var(--ease-out),visibility 0s linear 140ms}
#picker.open{opacity:1;visibility:visible;pointer-events:auto;transform:none;transition:opacity 180ms var(--ease-out),transform 180ms var(--ease-out),visibility 0s}
#pkq{flex:1;min-width:160px;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:transparent;color:inherit;font-size:14px}
#pk{display:grid;grid-template-columns:repeat(auto-fill,minmax(26px,1fr));gap:4px;max-height:260px;overflow:auto;margin-top:10px}
#pk button{aspect-ratio:1;border:0;border-radius:6px;cursor:pointer;padding:0}
@media (hover:hover) and (pointer:fine){#pk button:hover{outline:2px solid #111;outline-offset:-2px}}
@media (hover:hover) and (pointer:fine) and (prefers-color-scheme:dark){#pk button:hover{outline-color:#eee}}
#pk button:focus-visible{outline:2px solid #0a84ff;outline-offset:2px}
#palette{display:flex;gap:16px;flex-wrap:wrap}
.card{flex:1 1 180px;min-width:160px;border-radius:16px;overflow:hidden;background:var(--panel);box-shadow:0 2px 10px #0001;cursor:copy;animation:cardIn 200ms var(--ease-out) backwards;transition:transform 140ms var(--ease-out),box-shadow 160ms var(--ease-out)}
@media (hover:hover) and (pointer:fine){.card:hover{transform:translateY(-2px);box-shadow:0 6px 18px #0002}}
.card:active{transform:scale(.985)}
.card:focus-visible{outline:2px solid #0a84ff;outline-offset:2px}
@keyframes cardIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.card .block{height:240px;display:flex;align-items:flex-end;justify-content:flex-end;padding:10px;border:1px solid #0002;border-radius:16px 16px 0 0}
.card .block span{font:12px/1.2 ui-monospace,SFMono-Regular,Menlo,monospace;background:rgba(0,0,0,.55);color:#fff;padding:2px 6px;border-radius:6px}
.card .info{padding:14px 16px 16px}
.card .info b{display:block;font-size:18px;font-weight:700;margin-bottom:3px}
.card .info small{display:block;font-size:12px;opacity:.65;min-height:1.4em}
.card.copied{box-shadow:0 0 0 2px #0a84ff,0 4px 14px #0002}
#msg{font-size:12px;opacity:.6}
#toast{position:fixed;left:50%;bottom:22px;transform:translate(-50%,8px);background:#111;color:#fff;padding:8px 14px;border-radius:999px;font-size:13px;opacity:0;pointer-events:none;transition:opacity 140ms var(--ease-out),transform 140ms var(--ease-out);z-index:12}
#toast.on{opacity:1;transform:translate(-50%,0);transition-duration:200ms}
@media (prefers-color-scheme:dark){#toast{background:#eee;color:#111}}
@media (prefers-reduced-motion:reduce){.card{animation:none}.btn,.card{transition:opacity 120ms ease}}
</style></head><body>
<header>
  <h1>Wa-iro Palette Maker</h1>
  <nav><a href="index.html">Wheel</a><a href="list.html">List</a></nav>
</header>
<main>
  <section class="panel">
    <div class="baseWrap">
      <div class="row">
        <div class="grp">
          <span class="label">Base</span>
          <button id="baseBtn" class="btn" title="Pick a base color" aria-expanded="false" aria-controls="picker"><i></i><b></b><small></small></button>
          <button id="randBtn" class="btn">Random base</button>
          <button id="pickBtn" class="btn" aria-expanded="false" aria-controls="picker">Pick from 630 colors</button>
        </div>
      </div>
      <div id="picker">
        <div class="row"><input id="pkq" type="search" placeholder="Search by name, reading, romaji or HEX" aria-label="Search base color"></div>
        <div id="pk"></div>
      </div>
    </div>
    <div class="row">
      <div class="grp">
        <span class="label">Colors</span>
        <button class="btn sz" data-n="3" aria-pressed="true">3</button>
        <button class="btn sz" data-n="4" aria-pressed="false">4</button>
        <button class="btn sz" data-n="5" aria-pressed="false">5</button>
      </div>
      <div class="grp">
        <span class="label">Harmony</span>
        <button class="btn ty" data-t="auto" aria-pressed="true">Auto</button>
        <button class="btn ty" data-t="analogous" aria-pressed="false">Analogous</button>
        <button class="btn ty" data-t="contrast" aria-pressed="false">Contrast</button>
        <button class="btn ty" data-t="split" aria-pressed="false">Split</button>
        <button class="btn ty" data-t="triad" aria-pressed="false">Triad</button>
        <button class="btn ty" data-t="tone" aria-pressed="false">Tones</button>
      </div>
    </div>
    <div class="row">
      <div class="grp">
        <button id="genBtn" class="btn primary">Generate</button>
        <button id="copyAll" class="btn">Copy all HEX</button>
        <span id="msg"></span>
      </div>
    </div>
  </section>
  <section id="palette" aria-live="polite"></section>
</main>
<div id="toast"></div>
<script>
const RAW=__DATA__;
const C=RAW.map(a=>({n:a[0],k:a[1],rm:a[2],h:a[3],rgb:a[4],hue:a[5],L:a[6],S:a[7]}));
const NAMES={auto:'Auto',analogous:'Analogous',contrast:'Contrast',split:'Split',triad:'Triad',tone:'Tones'};
const AUTO=['analogous','contrast','split','triad','tone'];
const reduce=matchMedia('(prefers-reduced-motion: reduce)');
const $=id=>document.getElementById(id);
const elPal=$('palette'), elMsg=$('msg'), baseBtn=$('baseBtn'), picker=$('picker'), pk=$('pk'), pkq=$('pkq'), toast=$('toast');
let base=null, size=3, type='auto', pal=[];

const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const hd=(a,b)=>{let d=Math.abs(a-b)%360;return d>180?360-d:d};
const rd=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
const rnd=(a,b)=>a+Math.random()*(b-a);
const sign=()=>Math.random()<0.5?-1:1;
function say(t){toast.textContent=t;toast.classList.add('on');clearTimeout(say.t);say.t=setTimeout(()=>toast.classList.remove('on'),1300);}

/* ベースと調和タイプから、追加する色の目標（色相・明度）を作る */
function targets(n, kind, b){
  const out=[];
  const ach=b.S<0.12;
  const s=sign();
  for(let i=1;i<n;i++){
    // 明るいベースは暗い方へ、暗いベースは明るい方へ寄せる
    const dir=b.L>0.68?-1:(b.L<0.32?1:(i%2===1?s:-s));
    const mag=0.2+0.08*Math.floor((i-1)/2)+rnd(0,0.08);
    let off;
    if(kind==='analogous') off=dir*rnd(18,42);
    else if(kind==='contrast') off=(i===1||i===3)?180+rnd(-16,16):dir*rnd(18,38);
    else if(kind==='split') off=(i===1||i===2)?dir*rnd(145,165):(i%2?180+rnd(-16,16):dir*rnd(18,38));
    else if(kind==='triad') off=(i<=2)?dir*rnd(105,130):dir*rnd(50,70);
    else off=rnd(-10,10);
    const hue=(((ach&&kind!=='tone')?rnd(0,360):b.hue+off)%360+360)%360;
    out.push({hue, L:clamp(b.L+dir*mag,0.06,0.94)});
  }
  return out;
}

function pickColor(b, target, chosen, grayish){
  const pool=[];
  for(const c of C){
    if(c.h===b.h) continue;
    if(chosen.some(x=>rd(x.rgb,c.rgb)<50)) continue;
    const pen=grayish?(c.S>=0.12?0.5:0):(b.S>=0.12&&c.S<0.12?0.5:0);
    // すでに選んだ有彩色と色相が近すぎるときのペナルティ
    const used=chosen.filter(x=>x.S>=0.12&&c.S>=0.12).map(x=>hd(x.hue,c.hue));
    const near=used.length?Math.max(0,36-Math.min(...used))/36:0;
    const cost=(hd(c.hue,target.hue)/30)**2+((c.L-target.L)/0.13)**2+pen+near*1.6;
    pool.push([cost,c]);
  }
  if(!pool.length) return null;
  pool.sort((x,y)=>x[0]-y[0]);
  const top=pool.slice(0,Math.min(6,pool.length));
  return top[Math.floor(Math.random()*top.length)][1];
}

function generate(){
  if(!base) base=C[Math.floor(Math.random()*C.length)];
  const kind=type==='auto'?AUTO[Math.floor(Math.random()*AUTO.length)]:type;
  const grayish=kind==='tone'&&base.S<0.12;
  for(let attempt=0;attempt<30;attempt++){
    const chosen=[base];
    for(const t of targets(size,kind,base)){
      const c=pickColor(base,t,chosen,grayish);
      if(c) chosen.push(c);
    }
    const ls=chosen.map(x=>x.L);
    const spread=Math.max(...ls)-Math.min(...ls);
    if(chosen.length===size&&spread>=0.28){pal=chosen;render(kind);return;}
  }
  const chosen=[base];
  while(chosen.length<size){
    const c=C[Math.floor(Math.random()*C.length)];
    if(!chosen.some(x=>rd(x.rgb,c.rgb)<50)) chosen.push(c);
  }
  pal=chosen;render(kind);
}

function copyHex(c,card){
  navigator.clipboard?.writeText(c.h).then(()=>{
    card.classList.add('copied');setTimeout(()=>card.classList.remove('copied'),600);
    say('Copied '+c.h);
  }).catch(()=>{});
}

function render(kind){
  elMsg.textContent=NAMES[kind]+' · '+size+' colors';
  elPal.innerHTML='';
  pal.forEach((c,i)=>{
    const card=document.createElement('article');
    card.className='card';
    card.tabIndex=0;
    card.setAttribute('role','button');
    card.title='Copy '+c.h;
    card.setAttribute('aria-label','Copy '+c.n+' '+c.h);
    if(!reduce.matches) card.style.animationDelay=(i*45)+'ms';
    const block=document.createElement('div');
    block.className='block';
    block.style.background=c.h;
    const hx=document.createElement('span'); hx.textContent=c.h.toUpperCase();
    block.appendChild(hx);
    const info=document.createElement('div');
    info.className='info';
    const nm=document.createElement('b'); nm.textContent=c.n;
    const sub=document.createElement('small'); sub.textContent=c.rm||c.k||'';
    info.append(nm,sub);
    card.append(block,info);
    card.addEventListener('click',()=>copyHex(c,card));
    card.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();copyHex(c,card);}});
    elPal.appendChild(card);
  });
}

function setBase(c){
  base=c;
  baseBtn.querySelector('i').style.background=c.h;
  baseBtn.querySelector('b').textContent=c.n;
  baseBtn.querySelector('small').textContent=c.h;
}

function randomBase(){
  const chrom=C.filter(c=>c.S>=0.15);
  return chrom[Math.floor(Math.random()*chrom.length)];
}

function setPicker(open){
  picker.classList.toggle('open',open);
  baseBtn.setAttribute('aria-expanded',open);
  $('pickBtn').setAttribute('aria-expanded',open);
  if(open) pkq.focus();
}

/* 630色ピッカー */
C.forEach(c=>{
  const b=document.createElement('button');
  b.type='button';
  b.style.background=c.h;
  b.title=c.n+' '+c.h;
  b.setAttribute('aria-label',c.n+' '+c.h);
  b.dataset.q=(c.n+' '+(c.k||'')+' '+(c.rm||'')+' '+c.h).toLowerCase();
  b.addEventListener('click',()=>{setBase(c);setPicker(false);generate();});
  pk.appendChild(b);
});
pkq.addEventListener('input',()=>{
  const s=pkq.value.trim().toLowerCase();
  for(const b of pk.children) b.hidden=!!s&&!b.dataset.q.includes(s);
});

baseBtn.addEventListener('click',()=>setPicker(!picker.classList.contains('open')));
$('pickBtn').addEventListener('click',()=>setPicker(!picker.classList.contains('open')));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&picker.classList.contains('open')){setPicker(false);baseBtn.focus();}});
document.addEventListener('pointerdown',e=>{
  if(picker.classList.contains('open')&&!e.target.closest('.baseWrap')) setPicker(false);
});
$('randBtn').addEventListener('click',()=>{setBase(randomBase());generate();});
$('genBtn').addEventListener('click',generate);
$('copyAll').addEventListener('click',()=>{
  navigator.clipboard?.writeText(pal.map(c=>c.h).join('\n')).then(()=>say('Copied '+pal.length+' HEX')).catch(()=>{});
});
document.querySelectorAll('.sz').forEach(b=>b.addEventListener('click',()=>{
  size=+b.dataset.n;
  document.querySelectorAll('.sz').forEach(x=>x.setAttribute('aria-pressed',x===b));
  generate();
}));
document.querySelectorAll('.ty').forEach(b=>b.addEventListener('click',()=>{
  type=b.dataset.t;
  document.querySelectorAll('.ty').forEach(x=>x.setAttribute('aria-pressed',x===b));
  generate();
}));
setBase(randomBase());
generate();
</script></body></html>
'''
doc = TEMPLATE.replace('__DATA__', json.dumps(payload, ensure_ascii=False))
open('palette.html', 'w', encoding='utf-8').write(doc)
print('ok')
