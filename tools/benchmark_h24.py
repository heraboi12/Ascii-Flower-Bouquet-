"""H2.4 «Variedad»: composition and cost of the roses and lavender.

    python3 tools/benchmark_h24.py [--out docs/phase2/h24/benchmark-py313.md]

Compares the final "hera" with H2.3 (the same style with variety off):
cells occupied by the bouquet (saturation), surface holes (H2.1 surfaces:
stems, leaves, paper, ribbon), time per frame (median of 7 interleaved runs
over 14 instants after the motion fade-in), per-frame p99 of a full run
(intro + one turn, hearts on), resize frame and startup preload.
"""

import argparse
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

from bouquet import palette as P  # noqa: E402
from bouquet import style as styles  # noqa: E402
from bouquet.app import Scenes  # noqa: E402
from bouquet.config import Config  # noqa: E402
from bouquet.particles import update_hearts  # noqa: E402
from bouquet.render import render  # noqa: E402
from bouquet.scene import Scene  # noqa: E402

SIZES = [(80, 30), (120, 40), (160, 50), (200, 60), (240, 70), (300, 90)]
TIMES = [5.0 + k * 0.75 for k in range(14)]
BUDGET = 1000.0 / 24
H23, HERA = Config(style="h23-reference"), Config(style="hera")
H23_STYLE = styles.HERA._replace(name="h23-reference", variety=False)
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def grid(frame, rows):
    return ANSI.sub("", frame).split("\n")[:rows - 2]


def cells(scene, t, c, r, cfg):
    g = grid(render(Scene(scene.points, scene.flowers, [], []), t, c, r, [], cfg), r)
    return sum(1 for row in g for ch in row if ch != " ")


def holes(scene, t, c, r, cfg):
    surf = Scene([p for p in scene.points if p.palette is not P.LAVENDER and p.palette is not P.LAVENDER_STEM], [], [], [])
    g = grid(render(surf, t, c, r, [], cfg), r)
    h = f = 0
    for y in range(1, len(g) - 1):
        for x in range(1, len(g[y]) - 1):
            if g[y][x] != " ":
                f += 1
            elif g[y][x - 1] != " " and g[y][x + 1] != " " and g[y - 1][x] != " " and g[y + 1][x] != " ":
                h += 1
    return h, f


def measure(c, r, s23, s24):
    _, a = s23.get(c, r)
    k, b = s24.get(c, r)
    n23 = sum(cells(a, t, c, r, H23) for t in TIMES)
    n24 = sum(cells(b, t, c, r, HERA) for t in TIMES)
    hh = ff = 0
    for t in TIMES:
        h, f = holes(b, t, c, r, HERA)
        hh, ff = hh + h, ff + f
    runs = {"h23": [], "h24": []}
    for _ in range(7):
        for n, scn, cfg in (("h23", a, H23), ("h24", b, HERA)):
            t0 = time.perf_counter()
            for t in TIMES:
                render(scn, t, c, r, [], cfg)
            runs[n].append((time.perf_counter() - t0) / len(TIMES) * 1000)
    ms = {n: statistics.median(v) for n, v in runs.items()}
    intro, rng, hearts, ft = s24.intro(k), random.Random(1234), [], []
    for i in range(int(13.5 * 24)):
        t = i / 24
        update_hearts(hearts, 1 / 24 if i else 0.0, rng, 18)
        t0 = time.perf_counter()
        render(b, t, c, r, hearts, HERA, True, intro.frame(t, 9))
        ft.append((time.perf_counter() - t0) * 1000)
    ft.sort()
    resize = []
    for _ in range(5):
        t0 = time.perf_counter()
        _, s = s24.get(c, r)
        render(s, 7.0, c, r, [], HERA)
        resize.append((time.perf_counter() - t0) * 1000)
    return dict(points=(len(a.points), len(b.points)), cells=(n23 / len(TIMES), n24 / len(TIMES)),
                holes=100.0 * hh / ff, ms=ms, p99=ft[int(0.99 * (len(ft) - 1))], resize=max(resize))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    args = ap.parse_args()
    lines = ["# H2.4 «Variedad»: benchmark (roses + lavender)\n",
             "- Machine: %s, %s" % (platform.machine(), platform.platform()),
             "- Python: %s (%s)" % (platform.python_version(), sys.executable),
             "- Reference: H2.3 = hera with variety off. Method in tools/benchmark_h24.py.\n",
             "| Size | Points H2.3 -> H2.4 | Cells H2.3 -> H2.4 | Surface holes | ms H2.3 | ms H2.4 | Cost | p99 | resize | Under budget |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    with mock.patch.dict(styles.STYLES, {"h23-reference": H23_STYLE}):
        s23, s24 = Scenes(H23), Scenes(HERA)
        s23.preload(True)
        t0 = time.perf_counter()
        s24.preload(True)
        preload = (time.perf_counter() - t0) * 1000
        for c, r in SIZES:
            m = measure(c, r, s23, s24)
            cost = (m["ms"]["h24"] / m["ms"]["h23"] - 1) * 100
            lines.append("| %dx%d | %d -> %d | %.0f -> %.0f (%+.1f%%) | %.2f%% | %.1f | %.1f | %+.1f%% | %.1f | %.1f | %s |" % (
                c, r, m["points"][0], m["points"][1], m["cells"][0], m["cells"][1], (m["cells"][1] / m["cells"][0] - 1) * 100,
                m["holes"], m["ms"]["h23"], m["ms"]["h24"], cost, m["p99"], m["resize"],
                "yes" if max(m["p99"], m["resize"]) < BUDGET else "**NO**"))
            print(lines[-1], flush=True)
    lines.append("\nStartup preload (all density steps + intro thresholds, hera with variety): %.1f ms." % preload)
    print(lines[-1])
    text = "\n".join(lines) + "\n"
    if args.out:
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
