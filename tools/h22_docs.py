"""Before/after review pages for H2.2 «Profundidad», from the real renderer.

    python3 tools/h22_docs.py   # -> docs/phase2/h22/comparison.html, animation.html

comparison.html  classic / H2.1 (approved, c7414cd) / H2.2 at the six sizes,
                 plus zooms of the back surfaces, the ribbon and the flowers.
animation.html   synced 3-way player at 120x40 and 200x60 (intro + one turn,
                 24 FPS, hearts seeded).
H2.1 is reproduced as the "hera" style with both H2.2 switches off.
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

OUT = os.path.join(ROOT, "docs", "phase2", "h22")
SIZES = [(80, 30), (120, 40), (160, 50), (200, 60), (240, 70), (300, 90)]
H21_STYLE = styles.HERA._replace(name="h21-reference", depth_fog=False, light_ribbon=False)
VARIANTS = [("classic", "classic (Fase 1.5)", Config(style="classic")),
            ("h21", "H2.1 (aprobado)", Config(style="h21-reference")),
            ("h22", "H2.2 (niebla + lazo)", Config(style="hera"))]
BASE = build_scene()


def frame(cfg, t, c, r, hearts=(), st=None, scene=None):
    scn = scene or (BASE if cfg.style == "classic" else Scenes(Config(style="hera")).get(c, r)[1])
    return render(scn, t, c, r, list(hearts), cfg, True, st)


def comparison():
    secs = []
    for c, r in SIZES:
        font = {80: 8, 120: 6, 160: 4.6, 200: 3.8, 240: 3.2, 300: 2.6}[c]
        figs = "".join("<figure><figcaption>%s</figcaption>%s</figure>" % (lab, pre(to_grid(frame(cfg, 5.7, c, r))))
                       for _, lab, cfg in VARIANTS)
        secs.append('<section><h2>%dx%d · t = 5,7 s</h2><div class="pair" style="--f:%spx">%s</div></section>' % (c, r, font, figs))
    zooms = []
    for c, r, t, (y0, y1, x0, x1), what in ((200, 60, 5.7, (22, 46, 50, 150), "superficies traseras (niebla)"),
                                            (200, 60, 2.0, (38, 56, 82, 118), "lazo (el nudo conserva «@»)"),
                                            (300, 90, 5.7, (46, 76, 112, 188), "papel, lazo y tallos"),
                                            (200, 60, 5.7, (2, 26, 50, 150), "flores (sin cambios)")):
        figs = "".join("<figure><figcaption>%s</figcaption>%s</figure>" % (lab, pre([row[x0:x1] for row in to_grid(frame(cfg, t, c, r))[y0:y1]]))
                       for _, lab, cfg in VARIANTS)
        zooms.append('<section><h2>Ampliación %dx%d: %s</h2><div class="pair" style="--f:10px">%s</div></section>' % (c, r, what, figs))
    body = ("<h1>H2.2 «Profundidad»: antes y después</h1><p>Frames reales del renderizador (sin corazones). H2.2 añade a "
            "<code>--style hera</code> una niebla de profundidad suave en tallos, hojas, papel y lazo (como mucho 2 pasos de la "
            "rampa, el cuarto delantero sin cambios) y un lazo más ligero (brillo máximo «%», el nudo conserva «@»). Las flores, "
            "la paniculata, los destellos, «for you ♥» y <code>Hera.Boy</code> no cambian; tampoco qué celdas se dibujan.</p>"
            + "".join(zooms) + "".join(secs))
    return page("H2.2: antes y después", body)


PLAYER = r"""<h1>H2.2 «Profundidad»: animación sincronizada</h1>
<p>Salida real: introducción «Florecer» y una vuelta, 13,5 s a 24 FPS, corazones con semilla. Teclas <kbd>1</kbd> classic ·
<kbd>2</kbd> H2.1 · <kbd>3</kbd> H2.2 · <kbd>espacio</kbd> pausa · <kbd>←</kbd>/<kbd>→</kbd> frame a frame.</p>
<div class="ctl"><select id="size"></select><button data-v="classic">1 · classic</button><button data-v="h21">2 · H2.1</button>
<button data-v="h22">3 · H2.2</button><button id="pp">⏸ Pausa</button><input id="seek" type="range" min="0" value="0" style="width:300px">
<span id="info">cargando…</span></div>
<pre id="scr" style="display:inline-block"></pre>
<script>
const B64="__DATA__", NAMES={classic:'classic',h21:'H2.1',h22:'H2.2'};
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
 let S=Object.keys(D)[0], v='h22', i=0, playing=true, acc=0, last=performance.now(); const cache={};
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
 document.onkeydown=e=>{const N=D[S][v].length;if(e.key==='1')v='classic';else if(e.key==='2')v='h21';else if(e.key==='3')v='h22';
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
            scn = BASE if cfg.style == "classic" else Scenes(Config(style="hera")).get(c, r)[1]
            intro, rng, hearts, frames = Intro(scn), random.Random(1234), [], []
            for i in range(int(13.5 * 24)):
                t = i / 24
                update_hearts(hearts, 1 / 24 if i else 0.0, rng, 18)
                frames.append(frame(cfg, t, c, r, hearts, intro.frame(t, 9), scn)[3:])
            data["%dx%d" % (c, r)][key] = frames
    blob = base64.b64encode(gzip.compress(json.dumps(data).encode("utf-8"), 9)).decode("ascii")
    return page("H2.2: animación", PLAYER.replace("__DATA__", blob))


def main():
    os.makedirs(OUT, exist_ok=True)
    with mock.patch.dict(styles.STYLES, {"h21-reference": H21_STYLE}):
        with open(os.path.join(OUT, "comparison.html"), "w", encoding="utf-8") as fh:
            fh.write(comparison())
        with open(os.path.join(OUT, "animation.html"), "w", encoding="utf-8") as fh:
            fh.write(animation())
    print("wrote docs/phase2/h22/comparison.html and animation.html")


if __name__ == "__main__":
    main()
