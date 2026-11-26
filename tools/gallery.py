"""Visual comparison gallery: original vs bouquet package, as one HTML file.

    python3 tools/gallery.py                       # -> docs/phase1/gallery.html
    python3 tools/gallery.py --out /tmp/g.html

Frames are rendered with pinned inputs (fixed times, sizes and heart seed),
converted from ANSI 256-colour to HTML, and shown side by side with a
verdict: identical except the bottom signature row ("Hera.Boy" replaces
"@alishsharma on tiktok!"), whose differing cells are outlined. A second section shows what ``--fixes`` changes, with
every differing cell outlined.
"""

import argparse
import html
import os
import random
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from reference.loader import ORIGINAL_SHA256, load_reference  # noqa: E402
from tests.support import swap_signature  # noqa: E402
from bouquet.config import Config  # noqa: E402
from bouquet.particles import update_hearts  # noqa: E402
from bouquet.render import render  # noqa: E402
from bouquet.scene import build_scene  # noqa: E402

HEART_SEED = 1234
CASES = [  # (cols, rows, time in seconds)
    (80, 30, 0.0), (80, 30, 2.6), (120, 40, 5.2), (120, 40, 40.0),
    (160, 50, 9.0), (60, 20, 30.0),
]
TOKEN = re.compile(r"\x1b\[38;5;(\d+)m|\x1b\[[0-9;?]*[A-Za-z]|([^\x1b])", re.S)


def xterm_rgb(n):
    base = [(0, 0, 0), (128, 0, 0), (0, 128, 0), (128, 128, 0), (0, 0, 128), (128, 0, 128),
            (0, 128, 128), (192, 192, 192), (128, 128, 128), (255, 0, 0), (0, 255, 0),
            (255, 255, 0), (0, 0, 255), (255, 0, 255), (0, 255, 255), (255, 255, 255)]
    if n < 16:
        return base[n]
    if n < 232:
        n -= 16
        steps = [0, 95, 135, 175, 215, 255]
        return steps[n // 36], steps[(n // 6) % 6], steps[n % 6]
    g = 8 + 10 * (n - 232)
    return g, g, g


def to_grid(frame):
    """ANSI frame -> rows of (char, colour) cells."""
    rows, row, color = [], [], 7
    for m in TOKEN.finditer(frame):
        if m.group(1) is not None:
            color = int(m.group(1))
        elif m.group(2) is not None:
            if m.group(2) == "\n":
                rows.append(row)
                row = []
            else:
                row.append((m.group(2), color))
    rows.append(row)
    return rows


def grid_html(grid, mark=None):
    """Runs of cells with the same colour share one <span> to keep the file small."""
    out = []
    for r, row in enumerate(grid):
        run, key = [], None
        for c, (ch, color) in enumerate(row):
            k = (color if ch != " " else None, bool(mark and (r, c) in mark))
            if k != key and run:
                out.append(_span(key, "".join(run)))
                run = []
            key = k
            run.append(ch)
        if run:
            out.append(_span(key, "".join(run)))
        out.append("\n")
    return "<pre>%s</pre>" % "".join(out)


def _span(key, text):
    color, marked = key
    if color is None and not marked:
        return text
    attrs = ' class="d"' if marked else ""
    if color is not None:
        attrs += ' style="color:#%02x%02x%02x"' % xterm_rgb(color)
    return "<span%s>%s</span>" % (attrs, html.escape(text))


def frames_at(t, cols, rows, ref, ref_scene, new_scene, cfg_new):
    """Advance hearts to time t in 0.25 s steps (same RNG for both engines)."""
    steps = int(round(t / 0.25))
    random.seed(HEART_SEED)
    rh = []
    for _ in range(steps + 1):
        ref.update_hearts(rh, 0.25 if steps else 0.0)
    rng = random.Random(HEART_SEED)
    nh = []
    for _ in range(steps + 1):
        update_hearts(nh, 0.25 if steps else 0.0, rng, cfg_new.hearts, spawn_visible=cfg_new.fixes)
    return (ref.render(ref_scene, t, cols, rows, rh),
            render(new_scene, t, cols, rows, nh, cfg_new))


def diff_cells(a, b):
    cells = set()
    for r, (ra, rb) in enumerate(zip(a, b)):
        for c, (ca, cb) in enumerate(zip(ra, rb)):
            if ca != cb:
                cells.add((r, c))
    return cells


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "phase1", "gallery.html"))
    args = ap.parse_args()

    ref = load_reference()
    ref_scene, new_scene = ref.build_scene(), build_scene()
    parts = []
    all_equal = True
    for cols, rows, t in CASES:
        a, b = frames_at(t, cols, rows, ref, ref_scene, new_scene, Config(style="classic"))
        same = swap_signature(a) == b   # every byte except the signature row
        all_equal &= same
        ga, gb = to_grid(a), to_grid(b)
        cells = diff_cells(ga, gb)
        sig_only = all(r == rows - 1 for r, _ in cells)
        verdict = ('<b class="ok">idéntico salvo la firma</b> (%d celdas de la fila inferior, resaltadas)'
                   % len(cells) if same and sig_only else
                   '<b class="bad">DIFERENTE (%d celdas)</b>' % len(cells))
        parts.append('<section><h3>%dx%d, t = %.1f s: %s</h3><div class="pair">'
                     '<figure><figcaption>Original (reference/bouquet3d_original.py)</figcaption>%s</figure>'
                     '<figure><figcaption>Nuevo (python3 -m bouquet)</figcaption>%s</figure></div></section>'
                     % (cols, rows, t, verdict, grid_html(ga, cells), grid_html(gb, cells)))

    # --fixes: changes are expected and documented; show where they land.
    fix_parts = []
    for cols, rows, t in [(40, 14, 2.59), (80, 30, 0.0), (80, 30, 12.0)]:
        a, b = frames_at(t, cols, rows, ref, ref_scene, new_scene, Config(style="classic", fixes=True))
        ga, gb = to_grid(a), to_grid(b)
        cells = diff_cells(ga, gb)
        n_sig = sum(1 for r, _ in cells if r == rows - 1)
        fix_parts.append('<section><h3>%dx%d, t = %.2f s: %d celdas distintas (resaltadas; %d son de la firma)</h3>'
                         '<div class="pair">'
                         '<figure><figcaption>Original</figcaption>%s</figure>'
                         '<figure><figcaption>Nuevo con --fixes</figcaption>%s</figure></div></section>'
                         % (cols, rows, t, len(cells), n_sig, grid_html(ga, cells), grid_html(gb, cells)))

    doc = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>Bouquet: Fase 1, galería de comparación</title>
<style>
 body{background:#111;color:#ddd;font:14px/1.4 -apple-system,system-ui,sans-serif;margin:24px}
 h1{font-weight:600} h2{margin-top:40px;border-top:1px solid #333;padding-top:16px}
 .pair{display:flex;gap:16px;flex-wrap:wrap} figure{margin:0}
 figcaption{color:#999;font-size:12px;margin-bottom:4px}
 pre{background:#000;padding:8px;margin:0;font:11px/1.0 Menlo,Monaco,monospace;border:1px solid #222}
 .ok{color:#6c6} .bad{color:#f66} .d{outline:1px solid #f0f}
 code{background:#222;padding:1px 4px}
</style></head><body>
<h1>Fase 1: original vs paquete <code>bouquet</code></h1>
<p>Entradas fijadas: tiempos, tamaños de terminal y semilla de corazones (%d). Referencia SHA-256
<code>%s</code>. Resultado global: %s</p>
<h2>1. Configuración por defecto (idéntica salvo la firma)</h2>
<p>La única diferencia buscada es la firma de la fila inferior: <code>Hera.Boy</code> sustituye a
<code>@alishsharma on tiktok!</code>, centrada en la misma fila y con el mismo gris discreto (color 238).
Las celdas que cambian están resaltadas en magenta. El resto del frame se compara byte a byte.</p>%s
<h2>2. Diferencias documentadas: <code>--fixes</code> (opcional, desactivado por defecto)</h2>
<p><code>--fixes</code> hace dos cosas: redondea con <code>floor</code> en vez de truncar (los puntos
justo fuera del borde izquierdo o superior ya no aparecen en la columna o fila 0) y hace que los
corazones iniciales nazcan dentro de la pantalla en vez de debajo. Por eso, en los frames con
corazones las diferencias incluyen también su posición.</p>%s
</body></html>""" % (HEART_SEED, ORIGINAL_SHA256,
                     '<b class="ok">todos los frames son idénticos salvo la firma</b>' if all_equal
                     else '<b class="bad">hay diferencias</b>',
                     "".join(parts), "".join(fix_parts))
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(doc)
    print("wrote %s (default frames identical except signature: %s)" % (args.out, all_equal))
    return 0 if all_equal else 1


if __name__ == "__main__":
    sys.exit(main())
