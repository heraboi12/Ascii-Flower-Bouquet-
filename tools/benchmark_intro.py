"""Benchmark for milestone 1.5: cost of intro frames vs normal frames.

    python3 tools/benchmark_intro.py [--out docs/intro/benchmark-py313.md]

Intro frames include computing the intro state (``Intro.frame``) plus the
render; normal frames are the regular render. Same times, same sizes.
"""

import argparse
import os
import platform
import statistics
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bouquet.config import Config  # noqa: E402
from bouquet.intro import DURATION, Intro  # noqa: E402
from bouquet.render import render  # noqa: E402
from bouquet.scene import build_scene  # noqa: E402

SIZES = [(80, 30), (120, 40), (200, 60), (300, 90)]
TIMES = [k / 24 for k in range(int(DURATION * 24))]  # every intro frame at 24 FPS


def run_frames(scene, cols, rows, cfg, intro):
    t0 = time.perf_counter()
    for t in TIMES:
        state = intro.frame(t, len(cfg.message)) if intro is not None else None
        render(scene, t, cols, rows, [], cfg, True, state)
    return (time.perf_counter() - t0) / len(TIMES)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=5)
    ap.add_argument("--out")
    args = ap.parse_args()

    scene, cfg = build_scene(), Config(style="classic")  # the intro as built in Hito 1.5
    setup = []
    for _ in range(args.repeat):
        t0 = time.perf_counter()
        intro = Intro(scene)
        setup.append(time.perf_counter() - t0)

    lines = ["# Milestone 1.5 «Florecer»: benchmark\n",
             "- Machine: %s, %s" % (platform.machine(), platform.platform()),
             "- Python: %s (%s)" % (platform.python_version(), sys.executable),
             "- Method: all %d frames of the intro (0-3 s at 24 FPS), median of %d interleaved runs."
             % (len(TIMES), args.repeat),
             "- Render cost only (no terminal I/O). Budget at 24 FPS: 41.7 ms/frame.\n",
             "| Step | Normal frame | Intro frame | Change |",
             "| --- | ---: | ---: | ---: |",
             "| Intro setup (once at start) | | %.2f ms | |" % (statistics.median(setup) * 1000)]
    for cols, rows in SIZES:
        normal, with_intro = [], []
        for _ in range(args.repeat):
            normal.append(run_frames(scene, cols, rows, cfg, None))
            with_intro.append(run_frames(scene, cols, rows, cfg, intro))
        n, w = statistics.median(normal) * 1000, statistics.median(with_intro) * 1000
        lines.append("| render %dx%d | %.2f ms | %.2f ms | %+.1f%% |" % (cols, rows, n, w, (w / n - 1) * 100))
    lines.append("\nAfter the intro (t >= 3 s) frames go through the normal path: no extra cost.")
    text = "\n".join(lines) + "\n"
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
