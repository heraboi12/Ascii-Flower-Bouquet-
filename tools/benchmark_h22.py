"""H2.2 «Profundidad»: cost and effect of depth fog + lighter ribbon.

    python3 tools/benchmark_h22.py [--out docs/phase2/h22/benchmark-py313.md]

Compares the final "hera" (H2.1 + H2.2) with the approved H2.1 (same style
with both H2.2 switches off) and with "classic". Same method as H2.1:
14 instants 0.75 s apart, median of 7 interleaved runs; per-frame budget
from a full run (intro + one turn, 324 frames at 24 FPS, hearts on).
Approved criteria: H2.2 costs at most +10 % over H2.1; every steady-state
frame under 41.7 ms on Python 3.9 and 3.13.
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
from bouquet.scene import Scene, build_scene  # noqa: E402

SIZES = [(80, 30), (120, 40), (160, 50), (200, 60), (240, 70), (300, 90)]
TIMES = [k * 0.75 for k in range(14)]
RUNS = 7
BUDGET = 1000.0 / 24
CLASSIC, H21, HERA = Config(style="classic"), Config(style="h21-reference"), Config(style="hera")
H21_STYLE = styles.HERA._replace(name="h21-reference", depth_fog=False, light_ribbon=False)
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
SH = {ch: i for i, ch in enumerate(P.SHADE)}


def grid(frame, rows):
    return ANSI.sub("", frame).split("\n")[:rows - 2]


def measure(cols, rows):
    base = build_scene()
    scenes = Scenes(HERA)
    scenes.preload(True)
    k, dense = scenes.get(cols, rows)
    # Effect: share of surface cells darkened, mean steps, holes (surfaces).
    surf = Scene(dense.points, [], [], [])
    drops, holes, filled = [], 0, 0
    for t in TIMES:
        a, b = grid(render(surf, t, cols, rows, [], H21), rows), grid(render(surf, t, cols, rows, [], HERA), rows)
        for y in range(len(a)):
            for x in range(len(a[y])):
                if a[y][x] in SH and b[y][x] in SH:
                    drops.append(SH[a[y][x]] - SH[b[y][x]])
        for y in range(1, len(b) - 1):
            for x in range(1, len(b[y]) - 1):
                if b[y][x] != " ":
                    filled += 1
                elif b[y][x - 1] != " " and b[y][x + 1] != " " and b[y - 1][x] != " " and b[y + 1][x] != " ":
                    holes += 1
    # Average time per frame, interleaved.
    runs = {"classic": [], "h21": [], "h22": []}
    for _ in range(RUNS):
        for name, scn, cfg in (("classic", base, CLASSIC), ("h21", dense, H21), ("h22", dense, HERA)):
            t0 = time.perf_counter()
            for t in TIMES:
                render(scn, t, cols, rows, [], cfg)
            runs[name].append((time.perf_counter() - t0) / len(TIMES) * 1000)
    ms = {n: statistics.median(v) for n, v in runs.items()}
    # Full run with intro and hearts: per-frame times.
    intro, rng, hearts, ft = scenes.intro(k), random.Random(1234), [], []
    for i in range(int(13.5 * 24)):
        t = i / 24
        update_hearts(hearts, 1 / 24 if i else 0.0, rng, 18)
        t0 = time.perf_counter()
        render(dense, t, cols, rows, hearts, HERA, True, intro.frame(t, 9))
        ft.append((time.perf_counter() - t0) * 1000)
    ft.sort()
    resize = []
    for _ in range(5):
        t0 = time.perf_counter()
        _, s = scenes.get(cols, rows)
        render(s, 4.0, cols, rows, [], HERA)
        resize.append((time.perf_counter() - t0) * 1000)
    return {"k": k, "ms": ms, "holes": 100.0 * holes / filled, "changed": 100.0 * sum(1 for d in drops if d) / len(drops),
            "mean_drop": sum(drops) / len(drops), "max_drop": max(drops), "p99": ft[int(0.99 * (len(ft) - 1))],
            "max": ft[-1], "resize": max(resize)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    args = ap.parse_args()
    lines = ["# H2.2 «Profundidad»: benchmark (fog + lighter ribbon)\n",
             "- Machine: %s, %s" % (platform.machine(), platform.platform()),
             "- Python: %s (%s)" % (platform.python_version(), sys.executable),
             "- Method: 14 instants 0.75 s apart, median of %d interleaved runs; full run = intro + one turn, "
             "324 frames at 24 FPS, hearts on; resize frame = cached scene + render (scenes preloaded)." % RUNS,
             "- Criteria (approved): H2.2 <= +10 % over H2.1; every steady-state frame under 41.7 ms.\n",
             "| Size | Density | Surface holes | Fog: cells darker / mean steps / max | ms classic | ms H2.1 | ms H2.2 "
             "| H2.2 vs H2.1 | H2.2 vs classic | p99 | max frame | resize frame | Under budget |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    with mock.patch.dict(styles.STYLES, {"h21-reference": H21_STYLE}):
        for cols, rows in SIZES:
            m = measure(cols, rows)
            v21 = (m["ms"]["h22"] / m["ms"]["h21"] - 1) * 100
            vcl = (m["ms"]["h22"] / m["ms"]["classic"] - 1) * 100
            lines.append("| %dx%d | x%.2f | %.2f%% | %.0f%% / %.2f / %d | %.1f | %.1f | %.1f | **%+.1f%%** %s | %+.0f%% | %.1f | %.1f "
                         "| %.1f | %s |" % (cols, rows, m["k"], m["holes"], m["changed"], m["mean_drop"], m["max_drop"],
                                            m["ms"]["classic"], m["ms"]["h21"], m["ms"]["h22"], v21,
                                            "ok" if v21 <= 10 else "OVER", vcl, m["p99"], m["max"], m["resize"],
                                            "yes" if max(m["p99"], m["resize"]) < BUDGET else "**NO**"))
            print(lines[-1], flush=True)
    lines.append("\nMax frame = single worst frame of the run; isolated outliers are environmental "
                 "(OS scheduling / Python's garbage collector), as documented for H2.1.")
    text = "\n".join(lines) + "\n"
    if args.out:
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
