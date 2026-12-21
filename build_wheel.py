import csv, colorsys, math, json

rows = list(csv.DictReader(open('wairo-colors.csv', encoding='utf-8')))
data = []
for r in rows:
    hx = r['hex'].lstrip('#')
    R, G, B = (int(hx[i:i+2], 16) for i in (0, 2, 4))
    H, L, S = colorsys.rgb_to_hls(R/255, G/255, B/255)
    data.append(dict(n=r['name'], k=r['kana'], rm=r['romaji'], h=r['hex'], rgb=[R, G, B],
                     hue=H, L=L, S=S))

R_IN, R_OUT, N = 54.0, 380.0, 12
t = (R_OUT - R_IN) / N
rings = []
for i in range(1, N + 1):
    r0 = R_IN + (i - 1) * t
    r1 = R_IN + i * t
    rm = (r0 + r1) / 2
    S = max(6, round(2 * math.pi * rm / 25))
    rings.append(dict(i=i, r0=r0, r1=r1, S=S))

order = sorted(data, key=lambda c: -c['L'])   # 明るい色が中心
caps = [r['S'] for r in rings]
assert sum(caps) >= len(order), sum(caps)
# 外周リングをぴったり埋める（余りを最終リングの枚数に合わせる）
rest = len(order) - sum(caps[:-1])
if 0 < rest < caps[-1]:
    rings[-1]['S'] = rest
    caps[-1] = rest

cells = []           # dict(ring, sector, color)
pos = 0
for ring in rings:
    k = ring['S']
    group = order[pos:pos + k]
    pos += k
    if not group:
        break
    chrom = sorted([c for c in group if c['S'] >= 0.12], key=lambda c: c['hue'])
    gray = [c for c in group if c['S'] < 0.12]
    free = [True] * k
    placed = {}
    def place(c, pref):
        for off in range(0, k):
            for s in ((pref + off) % k, (pref - off) % k):
                if free[s]:
                    free[s] = False
                    placed[s] = c
                    return
    for c in chrom:
        place(c, int(round(c['hue'] * k)) % k)
    # 無彩色は空きセクターへ均等に
    for j, c in enumerate(gray):
        if not any(free):
            break
        target = int((j + 0.5) * k / max(1, len(gray))) % k
        place(c, target)
    for s, c in placed.items():
        cells.append(dict(ring=ring, sector=s, c=c))
print('placed', len(cells), 'of', len(order), 'capacity', sum(caps))

CX = CY = 400.0
def pt(r, a_deg):
    a = math.radians(a_deg)
    return CX + r * math.cos(a), CY + r * math.sin(a)

def path(r0, r1, a0, a1):
    x0, y0 = pt(r0, a0); x1, y1 = pt(r1, a0)
    x2, y2 = pt(r1, a1); x3, y3 = pt(r0, a1)
    return f"M{x0:.2f} {y0:.2f}L{x1:.2f} {y1:.2f}A{r1:.2f} {r1:.2f} 0 0 1 {x2:.2f} {y2:.2f}L{x3:.2f} {y3:.2f}A{r0:.2f} {r0:.2f} 0 0 0 {x0:.2f} {y0:.2f}Z"

GAP_A = 0.3
paths = []
for idx, cell in enumerate(cells):
    ring, s, c = cell['ring'], cell['sector'], cell['c']
    k = ring['S']
    step = 360.0 / k
    center = 210.0 + (s + 0.5) * step      # セクター番号で均等に並べる（色相はセクター順）
    a1 = center - step / 2 + GAP_A
    a2 = center + step / 2 - GAP_A
    r0 = ring['r0'] + 0.5
    r1 = ring['r1'] - 0.5
    paths.append(f'<path class="tile" data-i="{idx}" tabindex="-1" role="button" '
                 f'aria-label="{c["n"]} {c["h"]}" d="{path(r0, r1, a1, a2)}" fill="{c["h"]}"/>')

payload = [dict(n=c['c']['n'], k=c['c']['k'], rm=c['c']['rm'], h=c['c']['h'], rgb=c['c']['rgb'])
            for c in cells]

TEMPLATE = r'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Wa-iro Color Wheel</title>
<style>
:root{color-scheme:light dark;--ease-out:cubic-bezier(.23,1,.32,1);--washi:#fcfaf2;--panel:#fffbeb;--ink:#373737;--ink-2:#6f4d3e;--shu:#e94709;--ai:#1e50a2;--line:rgba(55,55,55,.15);--shadow:rgba(55,55,55,.10);--chip:#efe6d2}
@media (prefers-color-scheme:dark){:root{--washi:#1c1c1c;--panel:#26231f;--ink:#fffbeb;--ink-2:#d9cbb8;--shu:#f08300;--ai:#89c3eb;--line:rgba(255,251,235,.15);--shadow:rgba(0,0,0,.45);--chip:#2c2823}}
*{box-sizing:border-box}
body{margin:0;font:14px/1.5 -apple-system,"Hiragino Sans",sans-serif;background-color:var(--washi);background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='160' height='160' filter='url(%23n)' opacity='.05'/%3E%3C/svg%3E");color:var(--ink);min-height:100vh;padding-left:72px}
header{position:sticky;top:0;z-index:6;background:var(--washi);border-bottom:1px solid var(--line)}
.bar{max-width:1120px;margin:0 auto;display:flex;gap:12px;align-items:center;padding:16px 24px;flex-wrap:wrap}
h1{font-size:15px;margin:0;font-weight:600;white-space:nowrap;font-family:"Hiragino Mincho ProN","Yu Mincho",serif;letter-spacing:.06em}
input[type=search]{flex:1;min-width:140px;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:transparent;color:inherit;font-size:14px}
input[type=search]:focus-visible{outline:2px solid var(--ai);outline-offset:1px}
#count{font-size:12px;color:var(--ink-2);white-space:nowrap}
header nav{display:none}
.wrap{display:flex;gap:32px;align-items:flex-start;padding:24px;max-width:1120px;margin:0 auto}
.stage{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;align-items:center;gap:14px}
#wheel{width:100%;max-width:min(100%,680px);height:auto;filter:drop-shadow(0 6px 18px var(--shadow))}
.tile{cursor:pointer;transition:opacity 120ms var(--ease-out),stroke 120ms var(--ease-out)}
.tile:focus{outline:none}
@media (hover:hover) and (pointer:fine){.tile:hover{stroke:rgba(55,55,55,.6);stroke-width:1.4}}
@media (hover:hover) and (pointer:fine) and (prefers-color-scheme:dark){.tile:hover{stroke:rgba(255,251,235,.8)}}
.tile.sel{stroke:var(--ink);stroke-width:2.2}
.tile:focus-visible{stroke:var(--ai);stroke-width:2.4}
.tile.dim{opacity:.1;pointer-events:none}
aside:not(.rail){flex:0 0 300px;position:sticky;top:88px;background:var(--panel);border-radius:12px;padding:20px;box-shadow:0 2px 12px var(--shadow)}
.chip{height:160px;border-radius:10px;border:1px solid var(--line);background:var(--chip);display:flex;align-items:flex-end;justify-content:flex-end;padding:10px;transition:background-color 180ms var(--ease-out)}
.hx{font:12px/1.2 ui-monospace,SFMono-Regular,Menlo,monospace;background:rgba(0,0,0,.55);color:#fff;padding:2px 6px;border-radius:4px}
.name{font-size:24px;font-weight:600;margin:16px 0 2px;font-family:"Hiragino Mincho ProN","Yu Mincho",serif}
.sub{font-size:13px;color:var(--ink-2);min-height:1.5em}
.rows{margin-top:16px;display:flex;flex-direction:column;gap:10px;font-size:13px}
.row{display:flex;justify-content:space-between;gap:12px;border-top:1px solid var(--line);padding-top:8px}
.row b{font-weight:500;color:var(--ink-2)}
.row span{font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
#toast{position:fixed;left:50%;bottom:22px;transform:translate(-50%,8px);background:var(--ink);color:var(--washi);padding:8px 14px;border-radius:8px;font-size:13px;opacity:0;pointer-events:none;transition:opacity 140ms var(--ease-out),transform 140ms var(--ease-out);z-index:9}
#toast.on{opacity:1;transform:translate(-50%,0);transition-duration:200ms}
.rail{position:fixed;left:0;top:0;bottom:0;width:72px;z-index:10;display:flex;flex-direction:column;align-items:center;gap:16px;padding:16px 0 22px;background:var(--panel);border-right:1px solid var(--line)}
.rail .seal{width:24px;height:24px;border-radius:4px;background:var(--shu);color:#fff;font:600 13px/24px "Hiragino Mincho ProN","Yu Mincho",serif;text-align:center;flex:none}
.rail .rt{writing-mode:vertical-rl;font:600 26px/1 "Hiragino Mincho ProN","Yu Mincho",serif;letter-spacing:.18em;margin-top:8px}
.rail nav{display:flex;flex-direction:column;align-items:center;gap:18px;margin:auto 0 0}
.rail nav a{display:inline-block;writing-mode:vertical-rl;font-family:"Hiragino Mincho ProN","Yu Mincho",serif;font-size:14px;letter-spacing:.14em;text-decoration:none;padding:4px 3px;border:0;border-radius:0;background:none;color:var(--ink-2);transition:color 140ms var(--ease-out)}
@media (hover:hover) and (pointer:fine){.rail nav a:hover{background:none;color:var(--ink)}}
.rail nav a[aria-current=page]{color:var(--ink);font-weight:600;box-shadow:inset -2px 0 0 var(--shu)}
.rail nav a:focus-visible{outline:2px solid var(--ai);outline-offset:2px}
@media (max-width:900px){
  body{padding-left:0;padding-top:56px}
  .rail{width:100%;height:56px;bottom:auto;flex-direction:row;gap:12px;padding:0 16px;border-right:0;border-bottom:1px solid var(--line)}
  .rail .rt{writing-mode:horizontal-tb;font-size:15px;letter-spacing:.08em;margin:0}
  .rail .seal{width:22px;height:22px;font-size:12px;line-height:22px}
  .rail nav{flex-direction:row;margin:0 0 0 auto;gap:6px}
  .rail nav a{writing-mode:horizontal-tb;font-size:13px;letter-spacing:.02em;padding:6px 8px;border-radius:6px}
  .rail nav a[aria-current=page]{box-shadow:none;border-bottom:2px solid var(--shu)}
  header{top:56px}
}
@media (prefers-reduced-motion:reduce){.tile,.chip{transition:opacity 120ms ease}}
@media (max-width:900px){.wrap{flex-direction:column;padding:14px}aside:not(.rail){flex:1 1 auto;width:100%;position:static}}
</style></head><body>
<aside class="rail" aria-label="Pages">
  <span class="seal" aria-hidden="true">和</span>
  <div class="rt">色相環</div>
  <nav aria-label="Pages">
  <a href="index.html" aria-current="page">色相環</a>
  <a href="list.html">一覧</a>
  <a href="palette.html">配色</a>
  </nav>
</aside>

<header>
  <div class="bar">
    <h1>Wa-iro Color Wheel</h1>
    <input id="q" type="search" placeholder="Search by name, reading, romaji or HEX" aria-label="Search">
    <span id="count"></span>
    <nav><a href="list.html">List</a><a href="palette.html">Palette</a></nav>
  </div>
</header>
<div class="wrap">
  <div class="stage">
    <svg id="wheel" viewBox="0 0 800 800" role="group" aria-label="Color wheel — use arrow keys to move, Enter to copy HEX">
      __PATHS__
    </svg>
  </div>
  <aside>
    <div class="chip" id="chip"><span class="hx" id="chipHex"></span></div>
    <div class="name" id="name">Pick a color</div>
    <div class="sub" id="sub">Click a tile to see its details</div>
    <div class="rows" id="rows" hidden>
      <div class="row"><b>HEX</b><span id="hex">—</span></div>
      <div class="row"><b>RGB</b><span id="rgb">—</span></div>
      <div class="row"><b>HSL</b><span id="hsl">—</span></div>
    </div>
  </aside>
</div>
<div id="toast"></div>
<script>
const DATA=__DATA__;
const EASE='cubic-bezier(.23,1,.32,1)';
const reduce=matchMedia('(prefers-reduced-motion: reduce)');
const wheel=document.getElementById('wheel'), q=document.getElementById('q'), count=document.getElementById('count');
const chip=document.getElementById('chip'), chipHex=document.getElementById('chipHex');
const elName=document.getElementById('name'), elSub=document.getElementById('sub'), rows=document.getElementById('rows');
const elHex=document.getElementById('hex'), elRgb=document.getElementById('rgb'), elHsl=document.getElementById('hsl');
const toast=document.getElementById('toast');
const tiles=[...wheel.querySelectorAll('.tile')];
let sel=-1;

function say(t){
  toast.textContent=t; toast.classList.add('on');
  clearTimeout(say.t); say.t=setTimeout(()=>toast.classList.remove('on'),1300);
}

function hslOf([r,g,b]){
  const mx=Math.max(r,g,b)/255, mn=Math.min(r,g,b)/255, l=(mx+mn)/2;
  let h=0,s=0;
  if(mx!==mn){
    const dl=mx-mn;
    s=l>0.5?dl/(2-mx-mn):dl/(mx+mn);
    h=mx===r/255?(g/255-b/255)/dl+(g<b?6:0):mx===g/255?(b/255-r/255)/dl+2:(r/255-g/255)/dl+4;
    h*=60;
  }
  return [h,s,l];
}

function show(i,focus){
  const d=DATA[i];
  if(sel>=0) tiles[sel].classList.remove('sel');
  sel=i;
  tiles.forEach((t,j)=>{
    t.classList.toggle('sel',j===i);
    t.tabIndex=j===i?0:-1;
  });
  chip.style.background=d.h; chipHex.textContent=d.h.toUpperCase();
  elName.textContent=d.n;
  elSub.textContent=[d.k,d.rm].filter(Boolean).join(' / ');
  const [r,g,b]=d.rgb;
  elHex.textContent=d.h.toUpperCase();
  elRgb.textContent=r+', '+g+', '+b;
  const [h,s,l]=hslOf(d.rgb);
  elHsl.textContent='H '+Math.round(h)+'° / S '+Math.round(s*100)+'% / L '+Math.round(l*100)+'%';
  rows.hidden=false;
  if(!reduce.matches){
    chip.animate([{transform:'scale(.98)',opacity:.7},{transform:'scale(1)',opacity:1}],
                 {duration:180,easing:EASE});
  }
  if(focus) tiles[i].focus();
}

function copyHex(){
  if(sel<0) return;
  const d=DATA[sel];
  navigator.clipboard?.writeText(d.h).then(()=>say('Copied '+d.h)).catch(()=>{});
}

wheel.addEventListener('click',e=>{
  const t=e.target.closest('.tile'); if(!t) return; show(+t.dataset.i);
});
wheel.addEventListener('focusin',e=>{
  const t=e.target.closest('.tile'); if(t && +t.dataset.i!==sel) show(+t.dataset.i);
});
wheel.addEventListener('keydown',e=>{
  if(sel<0) return;
  const k=e.key;
  if(k==='ArrowRight'||k==='ArrowDown'){e.preventDefault();show((sel+1)%tiles.length,true);}
  else if(k==='ArrowLeft'||k==='ArrowUp'){e.preventDefault();show((sel-1+tiles.length)%tiles.length,true);}
  else if(k==='Home'){e.preventDefault();show(0,true);}
  else if(k==='End'){e.preventDefault();show(tiles.length-1,true);}
  else if(k==='Enter'||k===' '){e.preventDefault();copyHex();}
});
chip.addEventListener('click',copyHex);
q.addEventListener('input',()=>{
  const s=q.value.trim().toLowerCase(); let n=0;
  for(const t of tiles){
    const d=DATA[+t.dataset.i];
    const hay=(d.n+' '+d.k+' '+d.rm+' '+d.h).toLowerCase();
    const ok=!s||hay.includes(s);
    t.classList.toggle('dim',!ok); if(ok) n++;
  }
  count.textContent=n+' / '+tiles.length+' colors';
});
count.textContent=tiles.length+' / '+tiles.length+' colors';
if(tiles.length) tiles[0].tabIndex=0;
</script></body></html>
'''
doc = TEMPLATE.replace('__PATHS__', '\n      '.join(paths)).replace('__DATA__', json.dumps(payload, ensure_ascii=False))
open('index.html', 'w', encoding='utf-8').write(doc)
print('ok')
