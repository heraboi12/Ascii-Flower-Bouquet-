"""Before/after review pages for H2.3 «Movimiento», from the real renderer.

    python3 tools/h23_docs.py   # -> docs/phase2/h23/comparison.html, animation.html

comparison.html  H2.2 (approved, eb565ec) / H2.3 at the six sizes, at moments
                 of the breeze, with the cells that differ outlined, plus a
                 strip of consecutive frames showing how gradual the motion is.
animation.html   synced classic / H2.2 / H2.3 player at 120x40 and 200x60
                 (intro + one turn + a little, 24 FPS, hearts seeded).
H2.2 is reproduced as the "hera" style with the H2.3 switches off.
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
from h21_docs import holes, page, pre  # noqa: E402,F401

from bouquet import style as styles  # noqa: E402
from bouquet.app import Scenes  # noqa: E402
from bouquet.config import Config  # noqa: E402
from bouquet.intro import Intro  # noqa: E402
from bouquet.particles import update_hearts  # noqa: E402
from bouquet.render import render  # noqa: E402
from bouquet.scene import build_scene  # noqa: E402

OUT = os.path.join(ROOT, "docs", "phase2", "h23")
SIZES = [(80, 30), (120, 40), (160, 50), (200, 60), (240, 70), (300, 90)]
H22_STYLE = styles.HERA._replace(name="h22-reference", sway=False, breathing=False)
VARIANTS = [("classic", "classic (Fase 1.5)", Config(style="classic")),
            ("h22", "H2.2 (aprobado)", Config(style="h22-reference")),
            ("h23", "H2.3 (brisa + respiración)", Config(style="hera"))]
BASE = build_scene()


def frame(cfg, t, c, r, hearts=(), st=None, scene=None):
    scn = scene or (BASE if cfg.style == "classic" else Scenes(Config(style="hera")).get(c, r)[1])
    return render(scn, t, c, r, list(hearts), cfg, True, st)


def _diff(a, b):
    """Cells whose visible character or colour differs (blank cells carry no
    colour: the ANSI parser would otherwise give them their neighbour's)."""
    key = lambda cell: (cell[0], cell[1] if cell[0] != " " else None)
    return {(y, x) for y in range(min(len(a), len(b))) for x in range(min(len(a[y]), len(b[y])))
            if key(a[y][x]) != key(b[y][x])}


def comparison():
    secs = []
    for c, r in SIZES:
        font = {80: 8, 120: 6, 160: 4.6, 200: 3.8, 240: 3.2, 300: 2.6}[c]
        for t in (6.2, 9.0):
            ga, gb = to_grid(frame(VARIANTS[1][2], t, c, r)), to_grid(frame(VARIANTS[2][2], t, c, r))
            d = _diff(ga, gb)
            secs.append('<section><h2>%dx%d · t = %.1f s · %d celdas distintas (resaltadas)</h2><div class="pair" style="--f:%spx">'
                        "<figure><figcaption>H2.2 (aprobado)</figcaption>%s</figure>"
                        "<figure><figcaption>H2.3: misma escena, mismo instante</figcaption>%s</figure></div></section>"
                        % (c, r, t, len(d), font, pre(ga, green=d), pre(gb, green=d)))
    # Consecutive frames of one flower region at 200x60: how gradual the motion is.
    strip = []
    for f in range(0, 24, 4):
        t = 7.0 + f / 24
        g = to_grid(frame(VARIANTS[2][2], t, 200, 60))
        strip.append("<figure><figcaption>t = %.2f s</figcaption>%s</figure>" % (t, pre([row[60:110] for row in g[4:22]])))
    body = ("<h1>H2.3 «Movimiento»: antes y después</h1><p>Frames reales (sin corazones). H2.3 añade a <code>--style hera</code> una "
            "brisa ligera (cada flor se desplaza como mucho 0,6 celdas en pantalla, periodo 3,2–4,8 s, fase propia; el tallo la "
            "acompaña) y una respiración de los pétalos (±2,8 %% de tamaño). Empiezan al terminar «Florecer» y entran suavemente en "
            "2 s. En una imagen fija el movimiento solo se ve como celdas sueltas que cambian (resaltadas): para juzgarlo, usa "
            "<code>animation.html</code>.</p>"
            '<section><h2>Seis frames seguidos (200x60, cada 1/6 s): el cambio es gradual</h2><div class="pair" style="--f:9px">%s</div></section>'
            % "".join(strip) + "".join(secs))
    return page("H2.3: antes y después", body)


PLAYER = r"""<h1>H2.3 «Movimiento»: animación sincronizada</h1>
<p>Salida real: introducción «Florecer» y una vuelta y media, 16 s a 24 FPS, corazones con semilla. El movimiento empieza a los 3 s
y llega a su amplitud completa a los 5 s. Teclas <kbd>1</kbd> classic · <kbd>2</kbd> H2.2 · <kbd>3</kbd> H2.3 · <kbd>espacio</kbd> pausa ·
<kbd>←</kbd>/<kbd>→</kbd> frame a frame.</p>
<div class="ctl"><select id="size"></select><button data-v="classic">1 · classic</button><button data-v="h22">2 · H2.2</button>
<button data-v="h23">3 · H2.3</button><button id="pp">⏸ Pausa</button><input id="seek" type="range" min="0" value="0" style="width:300px">
<span id="info">cargando…</span></div>
<pre id="scr" style="display:inline-block"></pre>
<script>
const B64="__DATA__", NAMES={classic:'classic',h22:'H2.2',h23:'H2.3'};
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
 let S=Object.keys(D)[0], v='h23', i=0, playing=true, acc=0, last=performance.now(); const cache={};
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
 document.onkeydown=e=>{const N=D[S][v].length;if(e.key==='1')v='classic';else if(e.key==='2')v='h22';else if(e.key==='3')v='h23';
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
            for i in range(16 * 24):
                t = i / 24
                update_hearts(hearts, 1 / 24 if i else 0.0, rng, 18)
                frames.append(frame(cfg, t, c, r, hearts, intro.frame(t, 9), scn)[3:])
            data["%dx%d" % (c, r)][key] = frames
    blob = base64.b64encode(gzip.compress(json.dumps(data).encode("utf-8"), 9)).decode("ascii")
    return page("H2.3: animación", PLAYER.replace("__DATA__", blob))


def main():
    os.makedirs(OUT, exist_ok=True)
    with mock.patch.dict(styles.STYLES, {"h22-reference": H22_STYLE}):
        with open(os.path.join(OUT, "comparison.html"), "w", encoding="utf-8") as fh:
            fh.write(comparison())
        with open(os.path.join(OUT, "animation.html"), "w", encoding="utf-8") as fh:
            fh.write(animation())
    print("wrote docs/phase2/h23/comparison.html and animation.html")


if __name__ == "__main__":
    main()
