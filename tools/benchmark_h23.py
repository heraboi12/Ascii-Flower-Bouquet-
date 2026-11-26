"""H2.3 «Movimiento»: subtlety, smoothness and cost of the breeze + breathing.

    python3 tools/benchmark_h23.py [--out docs/phase2/h23/benchmark-py313.md]

Compares the final "hera" with H2.2 (the same style with motion off).
* Head displacement: on-screen offset of each head centre over one full turn
  after the fade-in (max, max change per frame, max second difference).
* Outline: largest change of the bouquet's bounding box vs H2.2.
* Flicker: cells that change per frame and cells that appear or vanish for a
  single frame, over one turn at 24 FPS (every 2nd frame above 200 columns).
* Cost: median of 7 interleaved runs over 14 instants after the fade-in;
  per-frame p99 of a full run (intro + one turn, hearts on); resize frame.
"""

import argparse
import math
import os
import platform
import random
import re
import statistics
import sys
import time
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bouquet import motion  # noqa: E402
from bouquet import style as styles  # noqa: E402
from bouquet.app import Scenes  # noqa: E402
from bouquet.config import Config  # noqa: E402
from bouquet.math3d import Viewport, make_camera  # noqa: E402
from bouquet.particles import update_hearts  # noqa: E402
from bouquet.render import render  # noqa: E402
from bouquet.scene import Scene  # noqa: E402

SIZES = [(80, 30), (120, 40), (160, 50), (200, 60), (240, 70), (300, 90)]
TIMES = [5.0 + k * 0.75 for k in range(14)]
BUDGET = 1000.0 / 24
H22, HERA = Config(style="h22-reference"), Config(style="hera")
H22_STYLE = styles.HERA._replace(name="h22-reference", sway=False, breathing=False)
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def grid(frame, rows):
    return ANSI.sub("", frame).split("\n")[:rows - 2]


def box(g):
    o = [(y, x) for y, row in enumerate(g) for x, ch in enumerate(row) if ch != " "]
    return (min(x for _, x in o), max(x for _, x in o), min(y for y, _ in o), max(y for y, _ in o))


def measure(cols, rows, scenes):
    k, scn = scenes.get(cols, rows)
    vp = Viewport(cols, rows)
    worst = step = accel = 0.0
    for i, h in enumerate(scn.flowers):
        prev = prev2 = None
        for f in range(int(10.5 * 24)):
            t = 5.0 + f / 24
            _, pf = make_camera(vp, t * 0.6, 0.3, 4.0)
            amp = motion.sway_amplitude(vp.sx_scale) * motion.envelope(t)
            ux, uz = motion.sway_unit(i, t)
            x0, y0, _, _ = pf(*h.pos)
            x1, y1, _, _ = pf(h.pos[0] + ux * amp, h.pos[1], h.pos[2] + uz * amp)
            d = (x1 - x0, y1 - y0)
            worst = max(worst, abs(d[0]), abs(d[1]))
            if prev is not None:
                step = max(step, math.hypot(d[0] - prev[0], d[1] - prev[1]))
                if prev2 is not None:
                    accel = max(accel, math.hypot(d[0] - 2 * prev[0] + prev2[0], d[1] - 2 * prev[1] + prev2[1]))
            prev2, prev = prev, d
    body = Scene(scn.points, scn.flowers, [], [])
    stride = 1 if cols <= 200 else 2
    seqs = {"h22": [], "h23": []}
    outline = 0
    for f in range(0, int(10.5 * 24), stride):
        t = 5.0 + f / 24
        a, b = grid(render(body, t, cols, rows, [], H22), rows), grid(render(body, t, cols, rows, [], HERA), rows)
        outline = max(outline, max(abs(p - q) for p, q in zip(box(a), box(b))))
        seqs["h22"].append(a)
        seqs["h23"].append(b)
    flick = {}
    for n, G in seqs.items():
        changed = statistics.mean(sum(p != q for ra, rb in zip(G[j - 1], G[j]) for p, q in zip(ra, rb)) for j in range(1, len(G)))
        blinks = sum(1 for j in range(2, len(G)) for y in range(len(G[j])) for x in range(cols)
                     if G[j - 2][y][x] == G[j][y][x] and (G[j - 1][y][x] == " ") != (G[j][y][x] == " ")) / (len(G) - 2)
        flick[n] = (changed, blinks)
    runs = {"h22": [], "h23": []}
    for _ in range(7):
        for n, cfg in (("h22", H22), ("h23", HERA)):
            t0 = time.perf_counter()
            for t in TIMES:
                render(scn, t, cols, rows, [], cfg)
            runs[n].append((time.perf_counter() - t0) / len(TIMES) * 1000)
    ms = {n: statistics.median(v) for n, v in runs.items()}
    intro, rng, hearts, ft = scenes.intro(k), random.Random(1234), [], []
    for i in range(int(13.5 * 24)):
        t = i / 24
        update_hearts(hearts, 1 / 24 if i else 0.0, rng, 18)
        t0 = time.perf_counter()
        render(scn, t, cols, rows, hearts, HERA, True, intro.frame(t, 9))
        ft.append((time.perf_counter() - t0) * 1000)
    ft.sort()
    resize = []
    for _ in range(5):
        t0 = time.perf_counter()
        _, s = scenes.get(cols, rows)
        render(s, 7.0, cols, rows, [], HERA)
        resize.append((time.perf_counter() - t0) * 1000)
    return dict(worst=worst, step=step, accel=accel, outline=outline, flick=flick, ms=ms,
                p99=ft[int(0.99 * (len(ft) - 1))], resize=max(resize))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    args = ap.parse_args()
    lines = ["# H2.3 «Movimiento»: benchmark (breeze + breathing)\n",
             "- Machine: %s, %s" % (platform.machine(), platform.platform()),
             "- Python: %s (%s)" % (platform.python_version(), sys.executable),
             "- Reference: H2.2 = hera with motion off. Method in tools/benchmark_h23.py.\n",
             "| Size | Head offset max (cells) | Step max / accel max | Outline vs H2.2 | Changed cells/frame H2.2 -> H2.3 "
             "| 1-frame blinks/frame H2.2 -> H2.3 | ms H2.2 | ms H2.3 | Cost | p99 | resize | Under budget |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    with mock.patch.dict(styles.STYLES, {"h22-reference": H22_STYLE}):
        scenes = Scenes(HERA)
        scenes.preload(True)
        for cols, rows in SIZES:
            m = measure(cols, rows, scenes)
            (c2, b2), (c3, b3) = m["flick"]["h22"], m["flick"]["h23"]
            cost = (m["ms"]["h23"] / m["ms"]["h22"] - 1) * 100
            lines.append("| %dx%d | %.2f | %.3f / %.4f | %d | %.0f -> %.0f | %.1f -> %.1f (%+.0f%%) | %.1f | %.1f | %+.1f%% | %.1f | %.1f | %s |" % (
                cols, rows, m["worst"], m["step"], m["accel"], m["outline"], c2, c3, b2, b3, (b3 / b2 - 1) * 100,
                m["ms"]["h22"], m["ms"]["h23"], cost, m["p99"], m["resize"],
                "yes" if max(m["p99"], m["resize"]) < BUDGET else "**NO**"))
            print(lines[-1], flush=True)
    text = "\n".join(lines) + "\n"
    if args.out:
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
