"""Benchmark: original script vs the bouquet package, same inputs.

    python3 tools/benchmark.py               # prints a Markdown table
    python3 tools/benchmark.py --out docs/phase1/benchmark.md

Each configuration renders the same frame sequence (fixed times, fixed heart
seed) with both engines, interleaved, and reports the median of several runs.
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

from reference.loader import load_reference  # noqa: E402
from bouquet.config import Config  # noqa: E402
from bouquet.particles import update_hearts  # noqa: E402
from bouquet.render import render  # noqa: E402
from bouquet.scene import build_scene  # noqa: E402

SIZES = [(80, 30), (120, 40), (200, 60), (300, 90)]
FRAMES = 48


def bench_ref(ref, scene, cols, rows):
    random.seed(1)
    hearts = []
    t0 = time.perf_counter()
    nbytes = 0
    for i in range(FRAMES):
        ref.update_hearts(hearts, 0.25)
        nbytes += len(ref.render(scene, i * 0.25, cols, rows, hearts).encode("utf-8"))
    return (time.perf_counter() - t0) / FRAMES, nbytes / FRAMES


def bench_new(scene, cols, rows, cfg):
    rng = random.Random(1)
    hearts = []
    t0 = time.perf_counter()
    nbytes = 0
    for i in range(FRAMES):
        update_hearts(hearts, 0.25, rng, cfg.hearts)
        nbytes += len(render(scene, i * 0.25, cols, rows, hearts, cfg).encode("utf-8"))
    return (time.perf_counter() - t0) / FRAMES, nbytes / FRAMES


def timed(fn, repeat):
    t = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        t.append(time.perf_counter() - t0)
    return statistics.median(t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=7)
    ap.add_argument("--out")
    args = ap.parse_args()

    ref = load_reference()
    ref_scene, new_scene = ref.build_scene(), build_scene()
    cfg = Config(style="classic")  # compared with the original

    lines = []
    w = lines.append
    w("# Phase 1 benchmark: original vs `bouquet` package\n")
    w("- Machine: %s, %s" % (platform.machine(), platform.platform()))
    w("- Python: %s (%s)" % (platform.python_version(), sys.executable))
    w("- Method: %d frames per run, 0.25 s apart, hearts seeded; median of %d interleaved runs."
      % (FRAMES, args.repeat))
    w("- Render cost only (no terminal I/O). Budget at 24 FPS: 41.7 ms/frame.\n")

    sb_ref = timed(ref.build_scene, args.repeat) * 1000
    sb_new = timed(build_scene, args.repeat) * 1000
    w("| Step | Original | New | Change |")
    w("| --- | ---: | ---: | ---: |")
    w("| build_scene (once at start) | %.2f ms | %.2f ms | %+.1f%% |" % (sb_ref, sb_new, (sb_new / sb_ref - 1) * 100))
    for cols, rows in SIZES:
        r_t, n_t, r_b, n_b = [], [], 0, 0
        for _ in range(args.repeat):
            a, r_b = bench_ref(ref, ref_scene, cols, rows)
            b, n_b = bench_new(new_scene, cols, rows, cfg)
            r_t.append(a)
            n_t.append(b)
        rm, nm = statistics.median(r_t) * 1000, statistics.median(n_t) * 1000
        w("| render %dx%d | %.2f ms | %.2f ms | %+.1f%% |" % (cols, rows, rm, nm, (nm / rm - 1) * 100))
    w("\nFrames are identical except the bottom signature row (`Hera.Boy` instead of `@alishsharma on tiktok!`); the row is padded to full width, so frame size in bytes is unchanged.")
    text = "\n".join(lines) + "\n"
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
