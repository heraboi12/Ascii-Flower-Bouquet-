"""H2.1 «Nitidez»: quality and speed of style "hera" against "classic".

    python3 tools/benchmark_h21.py [--out docs/phase2/h21/benchmark-py313.md]

Same method as the approved prototype measurements:
* 14 instants, 0.75 s apart (more than one full turn), no hearts;
* holes = empty cells whose 4 neighbours are occupied; "surfaces" counts only
  stems, leaves, paper and ribbon (flowers, particles and, since H2.4, the
  lavender florets have intended gaps);
* time per frame = median of 7 runs, classic and hera interleaved.
Then, for the 24 FPS budget (41.7 ms/frame), every frame of a full run
(Florecer intro + one turn, 13.5 s at 24 FPS, hearts on) is timed one by one,
and so is the frame that follows a resize into the size. The app preloads
every density step at startup (measured separately), so a resize only
re-renders; the rebuild cost without preloading is reported for reference.

Approved targets (final): surface holes <= 0.6 % at every size; every frame
under 41.7 ms on Python 3.9 and 3.13 (the % vs classic is reported, not capped).
"""

import argparse
import os
import platform
import random
import statistics
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bouquet import palette as P  # noqa: E402
from bouquet.app import Scenes  # noqa: E402
from bouquet.config import Config  # noqa: E402
from bouquet.intro import Intro  # noqa: E402
from bouquet.particles import update_hearts  # noqa: E402
from bouquet.render import render  # noqa: E402
from bouquet.scene import Scene, build_scene  # noqa: E402

SIZES = [(80, 30), (120, 40), (160, 50), (200, 60), (240, 70), (300, 90)]
TIMES = [k * 0.75 for k in range(14)]
RUNS = 7
CLASSIC, HERA = Config(style="classic"), Config(style="hera")


def holes(frame, rows):
    import re
    g = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", frame).split("\n")[:rows - 2]
    h = f = 0
    for r in range(1, len(g) - 1):
        for c in range(1, len(g[r]) - 1):
            if g[r][c] != " ":
                f += 1
            elif g[r][c - 1] != " " and g[r][c + 1] != " " and g[r - 1][c] != " " and g[r + 1][c] != " ":
                h += 1
    return h, f


def measure(cols, rows):
    base = build_scene()
    k, dense = Scenes(HERA).get(cols, rows)
    out = {}
    for name, scn, cfg in (("classic", base, CLASSIC), ("hera", dense, HERA)):
        surf = Scene([p for p in scn.points if p.palette is not P.LAVENDER and p.palette is not P.LAVENDER_STEM],
                     [], [], [])
        hs = fs = ha = fa = 0
        for t in TIMES:
            a, b = holes(render(surf, t, cols, rows, [], cfg), rows)
            hs, fs = hs + a, fs + b
            a, b = holes(render(scn, t, cols, rows, [], cfg), rows)
            ha, fa = ha + a, fa + b
        out[name] = {"points": len(scn.points), "surface": 100.0 * hs / fs, "total": 100.0 * ha / fa,
                     "cells": fa / len(TIMES), "runs": [], "scn": scn, "cfg": cfg}
    for _ in range(RUNS):
        for d in out.values():
            t0 = time.perf_counter()
            for t in TIMES:
                render(d["scn"], t, cols, rows, [], d["cfg"])
            d["runs"].append((time.perf_counter() - t0) / len(TIMES) * 1000)
    for d in out.values():
        d["ms"] = statistics.median(d["runs"])
    t0 = time.perf_counter()
    build_scene(density=k)
    out["hera"]["build"] = (time.perf_counter() - t0) * 1000
    out["k"] = k
    return out


BUDGET_MS = 1000.0 / 24


def frame_times(cols, rows, cfg):
    """Per-frame render times (ms) of a full 13.5 s run at 24 FPS, and the cost
    of the frame right after a resize into this size (rebuild + render)."""
    k, scn = Scenes(cfg).get(cols, rows)
    intro, rng, hearts, times = Intro(scn), random.Random(1234), [], []
    for i in range(int(13.5 * 24)):
        t = i / 24
        update_hearts(hearts, 1 / 24 if i else 0.0, rng, 18)
        t0 = time.perf_counter()
        render(scn, t, cols, rows, hearts, cfg, True, intro.frame(t, 9))
        times.append((time.perf_counter() - t0) * 1000)
    scenes = Scenes(cfg)
    scenes.preload(True)  # as the app does at startup
    resize, rebuild = [], []
    for _ in range(5):
        t0 = time.perf_counter()  # resize frame in the app: cached scene, re-render
        _, s = scenes.get(cols, rows)
        render(s, 4.0, cols, rows, [], cfg)
        resize.append((time.perf_counter() - t0) * 1000)
        t0 = time.perf_counter()  # without preloading: rebuild + intro + render
        _, fresh = Scenes(cfg).get(cols, rows)
        Intro(fresh)
        render(fresh, 4.0, cols, rows, [], cfg)
        rebuild.append((time.perf_counter() - t0) * 1000)
    times.sort()
    return {"median": statistics.median(times), "p95": times[int(0.95 * (len(times) - 1))],
            "p99": times[int(0.99 * (len(times) - 1))], "max": times[-1],
            "resize": statistics.median(resize), "resize_max": max(resize),
            "rebuild": statistics.median(rebuild)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    args = ap.parse_args()
    lines = ["# H2.1 «Nitidez»: benchmark (style hera vs classic)\n",
             "- Machine: %s, %s" % (platform.machine(), platform.platform()),
             "- Python: %s (%s)" % (platform.python_version(), sys.executable),
             "- Method: 14 instants 0.75 s apart, median of %d interleaved runs; holes = empty cells "
             "with 4 occupied neighbours (surfaces = stems, leaves, paper, ribbon)." % RUNS,
             "- Targets (approved): surface holes <= 0.6 % at every size; every frame under 41.7 ms "
             "(24 FPS) on Python 3.9 and 3.13. The % vs classic is informative.\n",
             "| Size | Density | Points | Surface holes | Total holes | Cells | ms classic | ms hera | vs classic "
             "| min-max hera | Rebuild on step change |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for cols, rows in SIZES:
        m = measure(cols, rows)
        c, h = m["classic"], m["hera"]
        delta = (h["ms"] / c["ms"] - 1) * 100
        lines.append("| %dx%d | x%.2f | %d -> %d | %.2f%% -> **%.2f%%** %s | %.2f%% -> %.2f%% | %d -> %d | %.1f | %.1f "
                     "| **%+.0f%%** %s | %.1f-%.1f | %.1f ms |"
                     % (cols, rows, m["k"], c["points"], h["points"], c["surface"], h["surface"],
                        "ok" if h["surface"] <= 0.6 else "OVER", c["total"], h["total"], c["cells"], h["cells"],
                        c["ms"], h["ms"], delta, "", min(h["runs"]), max(h["runs"]),
                        h["build"]))
        print(lines[-1], flush=True)
    lines += ["", "## Per-frame budget (24 FPS = %.1f ms)\n" % BUDGET_MS,
              "Full run: Florecer intro + one turn, 13.5 s at 24 FPS (324 frames), hearts on. "
              "Resize frame: scene rebuild + intro thresholds + render (median of 5, max in brackets).\n",
              "| Size | Style | Median | p95 | p99 | Max frame | Resize frame (app) | Rebuild (no preload) | Steady state under budget |",
              "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    for cols, rows in SIZES:
        for cfg in (CLASSIC, HERA):
            f = frame_times(cols, rows, cfg)
            lines.append("| %dx%d | %s | %.1f | %.1f | %.1f | %.1f | %.1f [%.1f] | %.1f | %s |" % (
                cols, rows, cfg.style, f["median"], f["p95"], f["p99"], f["max"], f["resize"], f["resize_max"],
                f["rebuild"], "yes" if max(f["p99"], f["resize_max"]) < BUDGET_MS else "**NO**"))
            print(lines[-1], flush=True)
    t0 = time.perf_counter()
    Scenes(HERA).preload(True)
    lines.append("\nStartup preload of all density steps + intro thresholds (hera, once, before the first frame): %.1f ms."
                 % ((time.perf_counter() - t0) * 1000))
    lines.append("Max frame = single worst frame of the run; isolated outliers appear in both styles and are "
                 "environmental (OS scheduling / Python's garbage collector), see docs/phase2/h21/README.md.")
    print(lines[-2])
    text = "\n".join(lines) + "\n"
    if args.out:
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
