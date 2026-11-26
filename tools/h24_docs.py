"""Before/after review pages for H2.4 «Variedad», from the real renderer.

    python3 tools/h24_docs.py   # -> docs/phase2/h24/comparison.html, animation.html

comparison.html  classic / H2.3 (approved, 7581f2f) / H2.4 at the six sizes,
                 plus zooms of the roses and the lavender.
animation.html   synced 3-way player at 120x40 and 200x60 (intro + a turn and
                 a half, 24 FPS, hearts seeded).
H2.3 is reproduced as the "hera" style with variety off.
"""

import base64
import gzip
import json
import os
import random
import sys
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]

from gallery import to_grid  # noqa: E402
from h21_docs import page, pre  # noqa: E402

from bouquet import style as styles  # noqa: E402
from bouquet.app import Scenes  # noqa: E402
from bouquet.config import Config  # noqa: E402
from bouquet.intro import Intro  # noqa: E402
from bouquet.particles import update_hearts  # noqa: E402
from bouquet.render import render  # noqa: E402
from bouquet.scene import build_scene  # noqa: E402

OUT = os.path.join(ROOT, "docs", "phase2", "h24")
SIZES = [(80, 30), (120, 40), (160, 50), (200, 60), (240, 70), (300, 90)]
H23_STYLE = styles.HERA._replace(name="h23-reference", variety=False)
VARIANTS = [("classic", "classic (Fase 1.5)", Config(style="classic")),
            ("h23", "H2.3 (aprobado)", Config(style="h23-reference")),
            ("h24", "H2.4 (rosas + lavanda)", Config(style="hera"))]
BASE = build_scene()


def frame(cfg, t, c, r, hearts=(), st=None, scene=None):
    scn = scene or (BASE if cfg.style == "classic" else Scenes(cfg).get(c, r)[1])
    return render(scn, t, c, r, list(hearts), cfg, True, st)


def comparison():
    secs = []
    for c, r in SIZES:
        font = {80: 8, 120: 6, 160: 4.6, 200: 3.8, 240: 3.2, 300: 2.6}[c]
        figs = "".join("<figure><figcaption>%s</figcaption>%s</figure>" % (lab, pre(to_grid(frame(cfg, 6.4, c, r))))
                       for _, lab, cfg in VARIANTS)
        secs.append('<section><h2>%dx%d · t = 6,4 s</h2><div class="pair" style="--f:%spx">%s</div></section>' % (c, r, font, figs))
    zooms = []
    for c, r, t, (y0, y1, x0, x1), what in ((300, 90, 6.4, (0, 40, 70, 235), "parte superior: lavanda y rosas"),
                                            (200, 60, 9.6, (0, 34, 40, 165), "parte superior (otro ángulo)"),
                                            (120, 40, 6.4, (0, 26, 20, 100), "120x40: el ramo completo arriba")):
        figs = "".join("<figure><figcaption>%s</figcaption>%s</figure>" % (lab, pre([row[x0:x1] for row in to_grid(frame(cfg, t, c, r))[y0:y1]]))
                       for _, lab, cfg in VARIANTS)
        zooms.append('<section><h2>Ampliación %dx%d: %s</h2><div class="pair" style="--f:%spx">%s</div></section>'
                     % (c, r, what, 6 if c == 300 else 8, figs))
    # Rose next to the daisy of the same colour, drawn alone and large.
    var = Scenes(Config(style="hera")).get(300, 90)[1]
    from bouquet.scene import Scene
    pair = []
    for i, label in ((1, "Margarita rosa (sin cambios)"), (9, "Rosa rosa (H2.4, en el hueco de la segunda margarita rosa)"),
                     (2, "Rosa roja (H2.4, en el hueco de la margarita roja)")):
        h = var.flowers[i]._replace(pos=(0.0, 0.2, 0.0))
        g = to_grid(render(Scene([], [h], [], []), 0.0, 300, 90, [], Config(style="hera")))
        rows = [row for row in g[:-2] if any(ch != " " for ch, _ in row)]
        left = min(next(j for j, (ch, _) in enumerate(row) if ch != " ") for row in rows)
        pair.append("<figure><figcaption>%s</figcaption>%s</figure>" % (label, pre([row[left:left + 40] for row in rows])))
    body = ("<h1>H2.4 «Variedad»: antes y después</h1><p>Frames reales (sin corazones). H2.4 añade a <code>--style hera</code> "
            "dos rosas, en el lugar, tamaño y color de la margarita roja y de la segunda margarita rosa, y tres espigas de lavanda "
            "que asoman un poco por encima de la cúpula, repartidas a 120°. Se mantienen 6 margaritas y 2 tulipanes; mismos "
            "caracteres y colores. Las nuevas flores giran, reciben la niebla y se mecen con la brisa de H2.3.</p>"
            '<section><h2>Rosa frente a margarita (dibujadas solas, 300x90)</h2><div class="pair" style="--f:11px">%s</div></section>'
            % "".join(pair) + "".join(zooms) + "".join(secs))
    return page("H2.4: antes y después", body)


PLAYER = r"""<h1>H2.4 «Variedad»: animación sincronizada</h1>
<p>Salida real: introducción «Florecer» y una vuelta y media, 16 s a 24 FPS, corazones con semilla. Teclas <kbd>1</kbd> classic ·
<kbd>2</kbd> H2.3 · <kbd>3</kbd> H2.4 · <kbd>espacio</kbd> pausa · <kbd>←</kbd>/<kbd>→</kbd> frame a frame.</p>
<div class="ctl"><select id="size"></select><button data-v="classic">1 · classic</button><button data-v="h23">2 · H2.3</button>
<button data-v="h24">3 · H2.4</button><button id="pp">⏸ Pausa</button><input id="seek" type="range" min="0" value="0" style="width:300px">
<span id="info">cargando…</span></div>
<pre id="scr" style="display:inline-block"></pre>
<script>
const B64="__DATA__", NAMES={classic:'classic',h23:'H2.3',h24:'H2.4'};
const pal=n=>{const b=[[0,0,0],[128,0,0],[0,128,0],[128,128,0],[0,0,128],[128,0,128],[0,128,128],[192,192,192],[128,128,128],[255,0,0],[0,255,0],[255,255,0],[0,0,255],[255,0,255],[0,255,255],[255,255,255]];
 if(n<16)return b[n]; if(n<232){n-=16;const s=[0,95,135,175,215,255];return[s[Math.floor(n/36)],s[Math.floor(n/6)%6],s[n%6]]}const g=8+10*(n-232);return[g,g,g]};
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
function toHTML(a){let h='',col=null,buf='';const re=/\x1b\[38;5;(\d+)m|\x1b\[[0-9;?]*[A-Za-z]|([^\x1b]+)/g;let m;
 const fl=()=>{if(buf){h+=col===null?esc(buf):'<span style="color:rgb('+pal(col)+')">'+esc(buf)+'</span>';buf=''}};
 while((m=re.exec(a))){if(m[1]!==undefined){fl();col=+m[1]}else if(m[2]!==undefined)buf+=m[2]}fl();return h}
(async()=>{
 const bytes=Uint8Array.from(atob(B64),c=>c.charCodeAt(0));
 const D=JSON.parse(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text());
 Object.keys(D).forEach(s=>{const o=document.createElement('option');o.textContent=s;size.appendChild(o)});
 let S=Object.keys(D)[0], v='h24', i=0, playing=true, acc=0, last=performance.now(); const cache={};
 const h=location.hash.match(/^#(\d+x\d+)?(?:,t=([0-9.]+))?(?:,(\w+))?$/);
 if(h){if(h[1]&&D[h[1]])S=h[1]; if(h[2]){i=Math.round(+h[2]*24);playing=false} if(h[3]&&NAMES[h[3]])v=h[3]} size.value=S;
 const font={'120x40':'8px','200x60':'5.5px'};
 const draw=()=>{const N=D[S][v].length;i=Math.min(i,N-1);seek.max=N-1;const key=S+v+i;
  if(!cache[key])cache[key]=toHTML(D[S][v][i]);scr.innerHTML=cache[key];scr.style.font=font[S]+'/'+font[S]+' Menlo,monospace';seek.value=i;
  document.querySelectorAll('[data-v]').forEach(b=>b.style.outline=b.dataset.v===v?'2px solid #f5a3c7':'');
  const t=i/24;info.textContent=NAMES[v]+' · '+S+' · t = '+t.toFixed(2)+' s · giro '+((t*0.6*180/Math.PI)%360).toFixed(0)+'°'+(playing?'':' · pausa')};
 size.onchange=()=>{S=size.value;draw()};
 document.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>{v=b.dataset.v;draw()});
 pp.onclick=()=>{playing=!playing;pp.textContent=playing?'⏸ Pausa':'▶ Reproducir';draw()};
 seek.oninput=()=>{i=+seek.value;draw()};
 document.onkeydown=e=>{const N=D[S][v].length;if(e.key==='1')v='classic';else if(e.key==='2')v='h23';else if(e.key==='3')v='h24';
  else if(e.key===' '){pp.onclick();e.preventDefault()} else if(e.key==='ArrowRight')i=Math.min(N-1,i+1);else if(e.key==='ArrowLeft')i=Math.max(0,i-1);draw()};
 const tick=now=>{acc+=now-last;last=now;if(playing){while(acc>=1000/24){acc-=1000/24;i=(i+1)%D[S][v].length}draw()}else acc=0;requestAnimationFrame(tick)};
 draw();requestAnimationFrame(tick);
})();
</script>"""


def animation():
    data = {}
    for c, r in ((120, 40), (200, 60)):
        data["%dx%d" % (c, r)] = {}
        for key, _, cfg in VARIANTS:
            scn = BASE if cfg.style == "classic" else Scenes(cfg).get(c, r)[1]
            intro, rng, hearts, frames = Intro(scn), random.Random(1234), [], []
            for i in range(16 * 24):
                t = i / 24
                update_hearts(hearts, 1 / 24 if i else 0.0, rng, 18)
                frames.append(frame(cfg, t, c, r, hearts, intro.frame(t, 9), scn)[3:])
            data["%dx%d" % (c, r)][key] = frames
    blob = base64.b64encode(gzip.compress(json.dumps(data).encode("utf-8"), 9)).decode("ascii")
    return page("H2.4: animación", PLAYER.replace("__DATA__", blob))


def main():
    os.makedirs(OUT, exist_ok=True)
    with mock.patch.dict(styles.STYLES, {"h23-reference": H23_STYLE}):
        with open(os.path.join(OUT, "comparison.html"), "w", encoding="utf-8") as fh:
            fh.write(comparison())
        with open(os.path.join(OUT, "animation.html"), "w", encoding="utf-8") as fh:
            fh.write(animation())
    print("wrote docs/phase2/h24/comparison.html and animation.html")


if __name__ == "__main__":
    main()
