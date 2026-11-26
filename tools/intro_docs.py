"""Review material for milestone 1.5 "Florecer", generated from real output.

    python3 tools/intro_docs.py          # -> docs/intro/{storyboard,gallery,preview}.html

* storyboard.html: intro frames every 0.25 s from 0 to 3 s;
* gallery.html:    intro vs --no-intro at the same instants, with a verdict
                   (they must be identical from 2.8 s on);
* preview.html:    a player for the exact stdout of `python3 bouquet3d.py`
                   from launch to Ctrl+C (intro + more than one full turn).

Inputs are pinned (simulated clock, fixed terminal size, seeded hearts), so
the files are reproducible.
"""

import html
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tools")]

from gallery import diff_cells, grid_html, to_grid  # noqa: E402
from support import run_new_main  # noqa: E402

from bouquet import intro as I  # noqa: E402

OUT_DIR = os.path.join(ROOT, "docs", "intro")
FPS = 24
STYLE = """
 body{background:#111;color:#ddd;font:14px/1.45 -apple-system,system-ui,sans-serif;margin:24px}
 h1{font-weight:600} h2{margin-top:36px;border-top:1px solid #333;padding-top:14px}
 .grid{display:flex;flex-wrap:wrap;gap:14px} .pair{display:flex;gap:16px;flex-wrap:wrap}
 figure{margin:0} figcaption{color:#999;font-size:12px;margin-bottom:4px}
 pre{background:#1b1e2b;padding:6px;margin:0;font:10px/1.0 Menlo,Monaco,monospace;border:1px solid #2a2d3a}
 .ok{color:#6c6} .bad{color:#f66} .info{color:#f5a3c7} .d{outline:1px solid #f0f}
 code{background:#222;padding:1px 4px}
 .grid pre{font-size:7px}
"""


def frames_of(stream):
    body = stream.rsplit("\033[0m\033[?25h", 1)[0]
    return body.split("\033[H")[1:]


def capture(n, size, argv=()):
    stream = run_new_main(n, [size] * (n + 1), ["--style", "classic"] + list(argv))  # Hito 1.5 look
    return stream, frames_of(stream)


def page(title, body):
    return ('<!doctype html><html lang="es"><head><meta charset="utf-8"><title>%s</title>'
            "<style>%s</style></head><body>%s</body></html>" % (html.escape(title), STYLE, body))


def storyboard(frames):
    cells = []
    for k in range(13):  # 0.00 .. 3.00 s
        t = k * 0.25
        i = int(round(t * FPS))
        state = ("semilla" if t < 0.35 else "crecimiento" if t < 1.4 else
                 "flores y paniculata" if t < 2.15 else "texto y firma" if t < I.SETTLED else "estado final")
        cells.append("<figure><figcaption>t = %.2f s · %s</figcaption>%s</figure>"
                     % (t, state, grid_html(to_grid(frames[i]))))
    body = ("<h1>Hito 1.5 «Florecer»: storyboard</h1>"
            "<p>Frames reales de <code>python3 bouquet3d.py</code> (terminal 81×31, 24 FPS, reloj fijado), "
            "cada 0,25 s durante la introducción. El ramo gira a velocidad normal desde el primer frame; "
            "desde 2,8 s todo está en su estado final y la imagen coincide con <code>--no-intro</code>.</p>"
            '<div class="grid">%s</div>' % "".join(cells))
    return page("Florecer: storyboard", body)


def gallery(with_intro, without, size):
    parts = []
    all_ok = True
    for t in (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 2.75, I.SETTLED, 3.0, 5.0, 8.0):
        i = next(k for k in range(len(with_intro)) if k / FPS >= t - 1e-9)
        a, b = with_intro[i], without[i]
        same = a == b
        must_match = i / FPS >= I.SETTLED
        ok = same if must_match else not same
        all_ok &= ok
        cells = diff_cells(to_grid(a), to_grid(b))
        if must_match:
            verdict = ('<b class="ok">idénticos byte a byte</b>' if same else
                       '<b class="bad">DIFERENTES: rompe la continuidad</b>')
        else:
            verdict = '<b class="info">en introducción</b> (%d celdas distintas, resaltadas)' % len(cells)
        parts.append('<section><h3>t = %.3f s (frame %d): %s</h3><div class="pair">'
                     "<figure><figcaption>Con introducción (por defecto)</figcaption>%s</figure>"
                     "<figure><figcaption>Con <code>--no-intro</code></figcaption>%s</figure></div></section>"
                     % (i / FPS, i + 1, verdict, grid_html(to_grid(a), cells), grid_html(to_grid(b), cells)))
    body = ("<h1>Hito 1.5 «Florecer»: galería comparativa</h1>"
            "<p>Misma ejecución (terminal %dx%d, 24 FPS, corazones con semilla) con y sin introducción. "
            "Antes de 2,8 s deben diferir; desde 2,8 s deben ser idénticos byte a byte, lo que demuestra "
            "que la introducción no altera el giro, los corazones, los destellos ni el texto. Resultado: %s</p>%s"
            % (size[0], size[1],
               '<b class="ok">correcto</b>' if all_ok else '<b class="bad">revisar</b>', "".join(parts)))
    return page("Florecer: galería", body), all_ok


PLAYER = r"""<h1>Vista previa completa: <code>python3 bouquet3d.py</code></h1>
<p>Los bytes exactos que el programa escribe en la terminal (__SIZE__, 24 FPS, reloj fijado), desde el
arranque hasta Ctrl+C: introducción «Florecer» (3 s) y más de una vuelta completa (~10,5 s por vuelta).
Se puede enlazar un instante con <code>#t=1.5</code> o <code>#t=exit</code> al final de la URL.</p>
<div style="display:inline-block;background:#1b1e2b;border-radius:10px;overflow:hidden;box-shadow:0 10px 40px #0008">
<div style="height:28px;background:#2a2a2c;display:flex;align-items:center;font:600 12px -apple-system,sans-serif;color:#bbb">
<span style="width:11px;height:11px;border-radius:50%;background:#ff5f57;margin-left:12px"></span>
<span style="width:11px;height:11px;border-radius:50%;background:#febc2e;margin-left:8px"></span>
<span style="width:11px;height:11px;border-radius:50%;background:#28c840;margin-left:8px"></span>
<span style="margin-left:16px">Python bouquet3d.py — __SIZE__</span></div>
<pre id="scr" style="font:12px/14px Menlo,monospace;border:0;padding:6px 8px;min-height:420px;min-width:640px;background:none"></pre></div>
<div style="margin:12px 0;display:flex;gap:10px;align-items:center;flex-wrap:wrap">
<button id="pp">⏸ Pausa</button><input id="seek" type="range" min="0" value="0" style="width:420px">
<span id="info"></span> <b class="info" id="phase"></b>
<label><input type="checkbox" id="loop" checked> Repetir</label>
<select id="spd"><option value="0.25">0,25×</option><option value="0.5">0,5×</option><option value="1" selected>1×</option><option value="2">2×</option></select></div>
<div id="marks" style="display:flex;gap:6px;flex-wrap:wrap">Ir a:
<button data-t="0">Inicio</button><button data-t="0.5">Crecimiento</button><button data-t="1.25">Flores</button>
<button data-t="2.0">Texto</button><button data-t="2.8">Fin de la intro</button><button data-t="5.6">Giro 90°</button>
<button data-t="8.2">Giro 180°</button><button data-t="10.9">Giro 270°</button><button data-t="13.5">Vuelta completa</button>
<button data-t="EXIT">Cierre (Ctrl+C)</button></div>
<style>button{background:#2b2f40;color:#eee;border:1px solid #444;border-radius:6px;padding:4px 10px;cursor:pointer}</style>
<script>
const D=__DATA__, N=D.frames.length, scr=document.getElementById('scr'), seek=document.getElementById('seek');
seek.max=N;
const pal=n=>{const b=[[0,0,0],[128,0,0],[0,128,0],[128,128,0],[0,0,128],[128,0,128],[0,128,128],[192,192,192],[128,128,128],[255,0,0],[0,255,0],[255,255,0],[0,0,255],[255,0,255],[0,255,255],[255,255,255]];
 if(n<16)return b[n]; if(n<232){n-=16;const s=[0,95,135,175,215,255];return[s[Math.floor(n/36)],s[Math.floor(n/6)%6],s[n%6]]}const g=8+10*(n-232);return[g,g,g]};
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
function toHTML(a){let h='',col=null,buf='';const re=/\x1b\[38;5;(\d+)m|\x1b\[[0-9;?]*[A-Za-z]|([^\x1b]+)/g;let m;
 const flush=()=>{if(buf){h+=col===null?esc(buf):'<span style="color:rgb('+pal(col)+')">'+esc(buf)+'</span>';buf=''}};
 while((m=re.exec(a))){if(m[1]!==undefined){flush();col=+m[1]}else if(m[2]!==undefined)buf+=m[2]}flush();return h}
const cache=[];
function show(i){
 if(i>=N){scr.innerHTML=toHTML(D.exit);info.textContent='Cierre';phase.textContent='Terminal restaurada: cursor visible, pantalla limpia y ♥';seek.value=N;return}
 if(!cache[i])cache[i]=toHTML(D.frames[i]); scr.innerHTML=cache[i]; seek.value=i;
 const t=i/24, deg=(t*0.6*180/Math.PI)%360;
 info.textContent='t = '+t.toFixed(2)+' s · frame '+(i+1)+'/'+N+' · giro '+deg.toFixed(0)+'°';
 phase.textContent= t<0.35?'Introducción: semilla': t<1.4?'Introducción: el ramo crece': t<2.15?'Introducción: se abren las flores': t<2.8?'Introducción: texto y firma': t<3?'Introducción: estado final': t<10.5?'Rotación':'Segunda vuelta';
}
let i=0,playing=true,spd=1,last=performance.now(),acc=0;
function tick(now){acc+=(now-last)*spd;last=now;
 if(playing){while(acc>=1000/24){acc-=1000/24;i++; if(i>N+24){ if(loop.checked)i=0; else {i=N;playing=false;pp.textContent='▶ Reproducir'} } }
 show(Math.min(i,N))} else acc=0; requestAnimationFrame(tick)}
pp.onclick=()=>{playing=!playing;pp.textContent=playing?'⏸ Pausa':'▶ Reproducir'};
seek.oninput=()=>{i=+seek.value;show(i)};
const spdEl=document.getElementById('spd'); spdEl.onchange=()=>spd=+spdEl.value;
document.querySelectorAll('#marks button').forEach(b=>b.onclick=()=>{const v=b.dataset.t;i=v==='EXIT'?N:Math.min(N-1,Math.round(+v*24));playing=false;pp.textContent='▶ Reproducir';show(i)});
const h=location.hash.match(/^#t=(exit|[0-9.]+)$/);
if(h){i=h[1]==='exit'?N:Math.min(N-1,Math.round(+h[1]*24));playing=false;pp.textContent='▶ Reproducir'}
show(i);requestAnimationFrame(tick);
</script>"""


def preview(stream, frames, size):
    exit_seq = "\033[0m\033[?25h" + stream.rsplit("\033[0m\033[?25h", 1)[1]
    data = json.dumps({"frames": frames, "exit": exit_seq})
    body = PLAYER.replace("__DATA__", data).replace("__SIZE__", "%dx%d" % size)
    return page("Florecer: vista previa completa", body)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    # Storyboard and gallery: terminal 81x31 -> grid 80x30.
    n = 9 * FPS
    _, with_intro = capture(n, (81, 31))
    _, without = capture(n, (81, 31), ["--no-intro"])
    with open(os.path.join(OUT_DIR, "storyboard.html"), "w", encoding="utf-8") as fh:
        fh.write(storyboard(with_intro))
    doc, ok = gallery(with_intro, without, (80, 30))
    with open(os.path.join(OUT_DIR, "gallery.html"), "w", encoding="utf-8") as fh:
        fh.write(doc)
    # Player: terminal 92x32 -> grid 91x31; intro + one full turn + a little.
    m = 14 * FPS
    stream, frames = capture(m, (92, 32))
    with open(os.path.join(OUT_DIR, "preview.html"), "w", encoding="utf-8") as fh:
        fh.write(preview(stream, frames, (91, 31)))
    print("wrote docs/intro/storyboard.html, gallery.html, preview.html (continuity ok: %s)" % ok)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
