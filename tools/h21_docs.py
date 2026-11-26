"""Before/after review pages for H2.1 «Nitidez», from the real renderer.

    python3 tools/h21_docs.py   # -> docs/phase2/h21/comparison.html, animation.html

comparison.html  classic vs hera side by side at 80x30 ... 300x90, holes in
                 red and cells gained in green, plus zoomed details.
animation.html   synced A/B player (classic / hera) at 200x60 and 300x90:
                 intro + one full turn at 24 FPS, hearts seeded.
"""

import base64
import gzip
import html
import json
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]

from gallery import to_grid, xterm_rgb  # noqa: E402

from bouquet.app import Scenes  # noqa: E402
from bouquet.config import Config  # noqa: E402
from bouquet.intro import Intro  # noqa: E402
from bouquet.particles import update_hearts  # noqa: E402
from bouquet.render import render  # noqa: E402
from bouquet.scene import build_scene  # noqa: E402

OUT = os.path.join(ROOT, "docs", "phase2", "h21")
SIZES = [(80, 30), (120, 40), (160, 50), (200, 60), (240, 70), (300, 90)]
CLASSIC, HERA = Config(style="classic"), Config(style="hera")
BASE = build_scene()
STYLE = """body{background:#111;color:#ddd;font:14px/1.45 -apple-system,system-ui,sans-serif;margin:24px}
h2{margin-top:34px;border-top:1px solid #333;padding-top:12px}.pair{display:flex;gap:14px;flex-wrap:wrap}
figure{margin:0}figcaption{color:#999;font-size:12px;margin-bottom:4px}
pre{background:#1b1e2b;padding:6px;margin:0;font:var(--f,10px)/1.0 Menlo,Monaco,monospace;border:1px solid #2a2d3a}
.h{background:#7a1020}.g{background:#14532d}button{background:#2b2f40;color:#eee;border:1px solid #444;border-radius:6px;padding:4px 10px}
.ctl{display:flex;gap:10px;align-items:center;margin:10px 0;flex-wrap:wrap}code{background:#222;padding:1px 4px}"""


def page(title, body):
    return ('<!doctype html><html lang="es"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head>'
            "<body>%s</body></html>" % (html.escape(title), STYLE, body))


def holes(g):
    out = set()
    for r in range(1, len(g) - 1):
        for c in range(1, len(g[r]) - 1):
            if g[r][c][0] == " " and all(x[0] != " " for x in (g[r][c - 1], g[r][c + 1], g[r - 1][c], g[r + 1][c])):
                out.add((r, c))
    return out


def pre(g, red=(), green=()):
    out = []
    for r, row in enumerate(g):
        for c, (ch, col) in enumerate(row):
            cls = ' class="h"' if (r, c) in red else ' class="g"' if (r, c) in green else ""
            st = ' style="color:#%02x%02x%02x"' % xterm_rgb(col) if ch != " " else ""
            out.append("<span%s%s>%s</span>" % (cls, st, html.escape(ch)) if (cls or st) else ch)
        out.append("\n")
    return "<pre>%s</pre>" % "".join(out)


def frames_for(cols, rows, t):
    k, scn = Scenes(HERA).get(cols, rows)
    return k, to_grid(render(BASE, t, cols, rows, [], CLASSIC)), to_grid(render(scn, t, cols, rows, [], HERA))


def comparison():
    secs = []
    for cols, rows in SIZES:
        k, ga, gb = frames_for(cols, rows, 5.7)
        va, vb = ga[:rows - 2], gb[:rows - 2]
        gained = {(i, j) for i in range(len(va)) for j in range(len(va[i])) if va[i][j][0] == " " and vb[i][j][0] != " "}
        font = {80: 10, 120: 8, 160: 6, 200: 5, 240: 4.2, 300: 3.4}[cols]
        secs.append('<section><h2>%dx%d · densidad ×%.2f</h2><div class="pair" style="--f:%spx">'
                    "<figure><figcaption>classic (Fase 1.5) · huecos en rojo (incluye los intencionados entre pétalos)</figcaption>%s</figure>"
                    "<figure><figcaption>hera (H2.1) · celdas ganadas en verde, huecos restantes en rojo</figcaption>%s</figure></div></section>"
                    % (cols, rows, k, font, pre(ga, red=holes(va)), pre(gb, red=holes(vb), green=gained)))
    zooms = []
    for cols, rows, box, what in ((200, 60, (24, 46, 62, 140), "hojas y papel"), (300, 90, (46, 76, 112, 188), "papel, lazo y tallos")):
        _, ga, gb = frames_for(cols, rows, 5.7)
        y0, y1, x0, x1 = box
        crop = lambda g: [row[x0:x1] for row in g[y0:y1]]
        zooms.append('<section><h2>Ampliación %dx%d: %s</h2><div class="pair" style="--f:12px"><figure><figcaption>classic</figcaption>%s'
                     "</figure><figure><figcaption>hera</figcaption>%s</figure></div></section>" % (cols, rows, what, pre(crop(ga)), pre(crop(gb))))
    body = ("<h1>H2.1 «Nitidez»: antes y después</h1><p>Frames reales del renderizador (t = 5,7 s, sin corazones) con "
            "<code>--style classic</code> y <code>--style hera</code>. Las flores, la paniculata, los destellos, «for you ♥» y "
            "<code>Hera.Boy</code> se dibujan igual; cambian las superficies (tallos, hojas, papel, lazo).</p>"
            + "".join(secs) + "".join(zooms))
    return page("H2.1: antes y después", body)


PLAYER = r"""<h1>H2.1 «Nitidez»: animación A/B</h1>
<p>Salida real (introducción «Florecer» y una vuelta, 13,5 s a 24 FPS, corazones con semilla). Teclas <kbd>1</kbd> classic ·
<kbd>2</kbd> hera · <kbd>espacio</kbd> pausa · <kbd>←</kbd>/<kbd>→</kbd> frame a frame.</p>
<div class="ctl"><select id="size"></select><button data-v="a">1 · classic</button><button data-v="b">2 · hera</button>
<button id="pp">⏸ Pausa</button><input id="seek" type="range" min="0" value="0" style="width:340px"> <span id="info">cargando…</span></div>
<pre id="scr" style="display:inline-block"></pre>
<script>
const B64="__DATA__";
const pal=n=>{const b=[[0,0,0],[128,0,0],[0,128,0],[128,128,0],[0,0,128],[128,0,128],[0,128,128],[192,192,192],[128,128,128],[255,0,0],[0,255,0],[255,255,0],[0,0,255],[255,0,255],[0,255,255],[255,255,255]];
 if(n<16)return b[n]; if(n<232){n-=16;const s=[0,95,135,175,215,255];return[s[Math.floor(n/36)],s[Math.floor(n/6)%6],s[n%6]]}const g=8+10*(n-232);return[g,g,g]};
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
function toHTML(a){let h='',col=null,buf='';const re=/\x1b\[38;5;(\d+)m|\x1b\[[0-9;?]*[A-Za-z]|([^\x1b]+)/g;let m;
 const fl=()=>{if(buf){h+=col===null?esc(buf):'<span style="color:rgb('+pal(col)+')">'+esc(buf)+'</span>';buf=''}};
 while((m=re.exec(a))){if(m[1]!==undefined){fl();col=+m[1]}else if(m[2]!==undefined)buf+=m[2]}fl();return h}
(async()=>{
 const bytes=Uint8Array.from(atob(B64),c=>c.charCodeAt(0));
 const D=JSON.parse(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text());
 const sizes=Object.keys(D); sizes.forEach(s=>{const o=document.createElement('option');o.textContent=s;size.appendChild(o)});
 let S=sizes[0], v='b', i=0, playing=true, acc=0, last=performance.now(); const cache={};
 const h=location.hash.match(/^#(\d+x\d+)?(?:,t=([0-9.]+))?(?:,([ab]))?$/);
 if(h){if(h[1]&&D[h[1]])S=h[1]; if(h[2]){i=Math.round(+h[2]*24);playing=false} if(h[3])v=h[3]} size.value=S;
 const font={'200x60':'5.5px','300x90':'3.7px'};
 const draw=()=>{const N=D[S].a.length;i=Math.min(i,N-1);seek.max=N-1;const key=S+v+i;
  if(!cache[key])cache[key]=toHTML(D[S][v][i]);scr.innerHTML=cache[key];scr.style.font=(font[S]||'6px')+'/'+(font[S]||'6px')+' Menlo,monospace';seek.value=i;
  document.querySelectorAll('[data-v]').forEach(b=>b.style.outline=b.dataset.v===v?'2px solid #f5a3c7':'');
  const t=i/24;info.textContent=(v==='a'?'classic':'hera')+' · '+S+' · t = '+t.toFixed(2)+' s · giro '+((t*0.6*180/Math.PI)%360).toFixed(0)+'°'+(playing?'':' · pausa')};
 size.onchange=()=>{S=size.value;draw()};
 document.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>{v=b.dataset.v;draw()});
 pp.onclick=()=>{playing=!playing;pp.textContent=playing?'⏸ Pausa':'▶ Reproducir';draw()};
 seek.oninput=()=>{i=+seek.value;draw()};
 document.onkeydown=e=>{const N=D[S].a.length;if(e.key==='1')v='a';else if(e.key==='2')v='b';else if(e.key===' '){pp.onclick();e.preventDefault()}
  else if(e.key==='ArrowRight')i=Math.min(N-1,i+1);else if(e.key==='ArrowLeft')i=Math.max(0,i-1);draw()};
 const tick=now=>{acc+=now-last;last=now;if(playing){while(acc>=1000/24){acc-=1000/24;i=(i+1)%D[S].a.length}draw()}else acc=0;requestAnimationFrame(tick)};
 draw();requestAnimationFrame(tick);
})();
</script>"""


def animation():
    data = {}
    for cols, rows in ((200, 60), (300, 90)):
        data["%dx%d" % (cols, rows)] = {}
        for key, cfg in (("a", CLASSIC), ("b", HERA)):
            _, scn = Scenes(cfg).get(cols, rows)
            intro, rng, hearts, frames = Intro(scn), random.Random(1234), [], []
            for i in range(int(13.5 * 24)):
                t = i / 24
                update_hearts(hearts, 1 / 24 if i else 0.0, rng, 18)
                frames.append(render(scn, t, cols, rows, hearts, cfg, True, intro.frame(t, 9))[3:])
            data["%dx%d" % (cols, rows)][key] = frames
    blob = base64.b64encode(gzip.compress(json.dumps(data).encode("utf-8"), 9)).decode("ascii")
    return page("H2.1: animación A/B", PLAYER.replace("__DATA__", blob))


def main():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "comparison.html"), "w", encoding="utf-8") as fh:
        fh.write(comparison())
    with open(os.path.join(OUT, "animation.html"), "w", encoding="utf-8") as fh:
        fh.write(animation())
    print("wrote docs/phase2/h21/comparison.html and animation.html")


if __name__ == "__main__":
    main()
