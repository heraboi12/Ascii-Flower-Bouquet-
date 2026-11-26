"""H2.3 «Movimiento» (style "hera"): light breeze sway and petal breathing.

Reference: H2.2 = "hera" with both H2.3 switches off. Requirements (approved):
head displacement at most +-1 cell, period ~3-5 s, a different phase per
flower, stems following coherently; breathing at most +-3 %, continuous,
same shape and petal count; no vibration, jumps, flicker or discontinuities;
intro unchanged; classic unchanged (other files).
"""

import math
import re
import statistics
import unittest
from unittest import mock

import support  # noqa: F401
from support import run_new_main

from bouquet import flowers as flower_registry
from bouquet import motion
from bouquet import palette as P
from bouquet import style as styles
from bouquet.app import Scenes
from bouquet.config import Config
from bouquet.intro import SETTLED
from bouquet.math3d import Viewport, make_camera
from bouquet.render import render
from bouquet.scene import Scene

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
SIZES = [(80, 30), (120, 40), (160, 50), (200, 60), (240, 70), (300, 90)]
HERA, H22 = Config(style="hera"), Config(style="h22-reference")
H22_STYLE = styles.HERA._replace(name="h22-reference", sway=False, breathing=False)


def grid(frame, rows):
    return ANSI.sub("", frame).split("\n")[:rows - 2]


class WithH22(unittest.TestCase):
    def setUp(self):
        p = mock.patch.dict(styles.STYLES, {"h22-reference": H22_STYLE})
        p.start()
        self.addCleanup(p.stop)
        self.scenes = Scenes(HERA)
        self.scenes.preload(True)


class Timing(unittest.TestCase):
    def test_switches(self):
        self.assertTrue(styles.HERA.sway and styles.HERA.breathing)
        self.assertFalse(styles.CLASSIC.sway or styles.CLASSIC.breathing)
        self.assertEqual(Config().style, "hera")  # default since 1.0

    def test_envelope_starts_after_the_intro_and_is_smooth(self):
        self.assertEqual(motion.envelope(0.0), 0.0)
        self.assertEqual(motion.envelope(motion.MOTION_START), 0.0)
        self.assertGreaterEqual(motion.MOTION_START, 3.0)  # after «Florecer»
        self.assertEqual(motion.envelope(motion.MOTION_START + motion.MOTION_FADE), 1.0)
        prev = 0.0
        for k in range(1, 241):
            e = motion.envelope(motion.MOTION_START + k / 120)
            self.assertGreaterEqual(e, prev)
            self.assertLess(e - prev, 0.02)
            prev = e

    def test_periods_and_phases_differ_per_flower(self):
        periods, phases = set(), set()
        for i in range(10):
            p = motion.SWAY_PERIOD[0] + (motion.SWAY_PERIOD[1] - motion.SWAY_PERIOD[0]) * motion._hash01(i, 11)
            self.assertTrue(3.0 <= p <= 5.0)
            periods.add(round(p, 3))
            phases.add(round(motion._hash01(i, 12), 3))
        self.assertEqual(len(periods), 10)
        self.assertEqual(len(phases), 10)

    def test_breathing_bounds(self):
        for i in range(10):
            vals = [motion.breath(i, k / 24) for k in range(24 * 14)]
            self.assertLessEqual(max(abs(v) for v in vals), motion.BREATH + 1e-12)
            self.assertLessEqual(motion.BREATH, 0.03)
            steps = [abs(b - a) for a, b in zip(vals, vals[1:])]
            self.assertLess(max(steps), 0.002)  # continuous, very slow


class Sway(WithH22):
    def test_head_displacement_at_most_one_cell_and_smooth(self):
        for c, r in SIZES:
            _, scn = self.scenes.get(c, r)
            vp = Viewport(c, r)
            worst = step = 0.0
            for i, h in enumerate(scn.flowers):
                prev = None
                for f in range(int(10.5 * 24)):
                    t = 5.0 + f / 24
                    _, pf = make_camera(vp, t * 0.6, 0.3, 4.0)
                    amp = motion.sway_amplitude(vp.sx_scale) * motion.envelope(t)
                    ux, uz = motion.sway_unit(i, t)
                    x0, y0, _, _ = pf(*h.pos)
                    x1, y1, _, _ = pf(h.pos[0] + ux * amp, h.pos[1], h.pos[2] + uz * amp)
                    d = (x1 - x0, y1 - y0)
                    worst = max(worst, abs(d[0]), abs(d[1]))
                    if prev:
                        step = max(step, math.hypot(d[0] - prev[0], d[1] - prev[1]))
                    prev = d
            with self.subTest(size=(c, r)):
                self.assertLessEqual(worst, 1.0)
                self.assertGreater(worst, 0.3)   # it does move
                self.assertLess(step, 0.06)      # no jumps between frames

    def test_stems_follow_their_head(self):
        _, scn = self.scenes.get(120, 40)
        per_head, total = motion.stem_layout(scn, P.STEM_GREENS)
        self.assertEqual(total, per_head * len(scn.flowers))
        offsets = [(0.01 * (i + 1), -0.005 * (i + 1)) for i in range(len(scn.flowers))]
        moved = motion.swayed_points(scn.points, per_head, total, offsets)
        self.assertEqual(len(moved), len(scn.points))
        self.assertEqual(moved[total:], list(scn.points[total:]))   # everything else untouched
        for i in range(len(scn.flowers)):
            top, base = i * per_head, (i + 1) * per_head - 1
            ox, oz = offsets[i]
            self.assertAlmostEqual(moved[top][0] - scn.points[top].x, ox)       # top moves with the head
            self.assertAlmostEqual(moved[top][2] - scn.points[top].z, oz)
            self.assertAlmostEqual(moved[base][0], scn.points[base].x)          # base inside the paper stays
            mids = [moved[top + j][0] - scn.points[top + j].x for j in range(per_head)]
            self.assertEqual(mids, sorted(mids, reverse=ox > 0))                # monotonic bend

    def test_only_heads_and_stems_move(self):
        _, scn = self.scenes.get(200, 60)
        per_head, total = motion.stem_layout(scn, P.STEM_GREENS)
        # Everything but heads, stems and (H2.4) the lavender spikes, which sway too.
        rest = Scene([p for p in scn.points[total:] if p.palette is not P.LAVENDER and p.palette is not P.LAVENDER_STEM],
                     [], scn.babies, scn.sparkles)
        for t in (5.0, 7.3, 11.1):
            self.assertEqual(render(rest, t, 200, 60, [], HERA), render(rest, t, 200, 60, [], H22))


class Breathing(WithH22):
    def test_only_the_size_changes(self):
        _, scn = self.scenes.get(200, 60)
        calls = {}

        def spy(store):
            def draw(head, fx, fy, rx, ry, *rest):
                store.append((head.n_petals, head.kind, rx / ry))
            return draw
        for name, cfg in (("h22", H22), ("hera", HERA)):
            calls[name] = []
            with mock.patch.dict(flower_registry._REGISTRY, {k: spy(calls[name]) for k in flower_registry.kinds()}):
                for t in (5.0, 6.5, 8.0, 9.5):
                    render(Scene([], scn.flowers, [], []), t, 200, 60, [], cfg)
        self.assertEqual([c[:2] for c in calls["h22"]], [c[:2] for c in calls["hera"]])   # same kinds and petals
        for a, b in zip(calls["h22"], calls["hera"]):
            self.assertAlmostEqual(a[2], b[2])                                          # same aspect: no deformation

    def test_radius_within_three_percent(self):
        _, scn = self.scenes.get(300, 90)
        radii = {"h22": [], "hera": []}

        def spy(store):
            def draw(head, fx, fy, rx, ry, *rest):
                store.append(ry)
            return draw
        for name, cfg in (("h22", H22), ("hera", HERA)):
            with mock.patch.dict(flower_registry._REGISTRY, {k: spy(radii[name]) for k in flower_registry.kinds()}):
                for f in range(0, 24 * 8, 3):
                    render(Scene([], scn.flowers, [], []), 6.0 + f / 24, 300, 90, [], cfg)
        ratios = [b / a for a, b in zip(radii["h22"], radii["hera"])]
        self.assertLessEqual(max(abs(x - 1) for x in ratios), 0.03 + 1e-9)
        self.assertGreater(max(abs(x - 1) for x in ratios), 0.01)


class NoArtefacts(WithH22):
    def test_intro_is_unchanged(self):
        for c, r in ((80, 30), (200, 60)):
            k, scn = self.scenes.get(c, r)
            intro = self.scenes.intro(k)
            for j in range(0, 72, 3):
                t = j / 24
                st = intro.frame(t, 9)
                self.assertEqual(render(scn, t, c, r, [], HERA, True, st), render(scn, t, c, r, [], H22, True, st))

    def test_no_extra_flicker_and_outline_stable(self):
        c, r = 120, 40
        _, scn = self.scenes.get(c, r)
        body = Scene(scn.points, scn.flowers, [], [])
        seqs = {}
        for name, cfg in (("h22", H22), ("hera", HERA)):
            seqs[name] = [grid(render(body, 5.0 + f / 24, c, r, [], cfg), r) for f in range(96)]
        blinks = {n: sum(1 for j in range(2, len(G)) for y in range(len(G[j])) for x in range(c)
                         if G[j - 2][y][x] == G[j][y][x] and (G[j - 1][y][x] == " ") != (G[j][y][x] == " "))
                  for n, G in seqs.items()}
        self.assertLessEqual(blinks["hera"], blinks["h22"] * 1.10 + 2)
        box = lambda g: (lambda o: (min(x for _, x in o), max(x for _, x in o), min(y for y, _ in o), max(y for y, _ in o)))(
            {(y, x) for y, row in enumerate(g) for x, ch in enumerate(row) if ch != " "})
        for a, b in zip(seqs["h22"], seqs["hera"]):
            self.assertLessEqual(max(abs(p - q) for p, q in zip(box(a), box(b))), 2)

    def test_intro_continuity_and_determinism(self):
        n = 6 * 24
        sizes = [(121, 41)] * (n + 1)
        a = run_new_main(n, sizes, ["--style", "hera"])
        b = run_new_main(n, sizes, ["--style", "hera", "--no-intro"])
        self.assertEqual(a, run_new_main(n, sizes, ["--style", "hera"]))
        fa = a.rsplit("\033[0m\033[?25h", 1)[0].split("\033[H")[1:]
        fb = b.rsplit("\033[0m\033[?25h", 1)[0].split("\033[H")[1:]
        for i in range(n):
            if i / 24 >= SETTLED:
                self.assertEqual(fa[i], fb[i], "frame %d" % i)


if __name__ == "__main__":
    unittest.main()
