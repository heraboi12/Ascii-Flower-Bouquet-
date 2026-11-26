"""H2.4 «Variedad» (style "hera"): two roses and three lavender spikes.

Reference: H2.3 = "hera" with variety off. Requirements (approved): roses and
lavender join the bouquet, daisies and tulips stay, balanced composition
without saturation, same ASCII/8-bit style and palette, integrated with the
rotation, the depth fog and the H2.3 motion. classic unchanged (other files).
"""

import math
import re
import unittest
from unittest import mock

import support  # noqa: F401

from bouquet import palette as P
from bouquet import style as styles
from bouquet.app import Scenes
from bouquet.config import Config
from bouquet.intro import SETTLED, Intro
from bouquet.render import render
from bouquet.scene import (LAVENDER_SPIKES, Scene, build_scene, lavender_frame)

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
SIZES = [(80, 30), (120, 40), (160, 50), (200, 60), (240, 70), (300, 90)]
TIMES = [k * 0.75 for k in range(14)]
HERA, H23, STILL = Config(style="hera"), Config(style="h23-reference"), Config(style="hera-no-motion")
REFS = {"h23-reference": styles.HERA._replace(name="h23-reference", variety=False),
        "hera-no-motion": styles.HERA._replace(name="hera-no-motion", sway=False, breathing=False)}


def grid(frame, rows):
    return ANSI.sub("", frame).split("\n")[:rows - 2]


def occupied(g):
    return {(y, x) for y, row in enumerate(g) for x, ch in enumerate(row) if ch != " "}


def is_lavender(p):
    return p.palette is P.LAVENDER or p.palette is P.LAVENDER_STEM


class WithRefs(unittest.TestCase):
    def setUp(self):
        p = mock.patch.dict(styles.STYLES, REFS)
        p.start()
        self.addCleanup(p.stop)


class Composition(unittest.TestCase):
    def test_switch(self):
        self.assertTrue(styles.HERA.variety)
        self.assertFalse(styles.CLASSIC.variety)
        self.assertEqual(Config().style, "hera")  # default since 1.0
        self.assertEqual(build_scene(), build_scene(variety=False))

    def test_heads(self):
        base, var = build_scene(), build_scene(variety=True)
        kinds = [h.kind for h in var.flowers]
        self.assertEqual(kinds.count("disc"), 6)
        self.assertEqual(kinds.count("rose"), 2)
        self.assertEqual(kinds.count("tulip"), 2)
        for i, (a, b) in enumerate(zip(base.flowers, var.flowers)):
            self.assertEqual((a.pos, a.radius, a.seed), (b.pos, b.radius, b.seed))   # same place, size, rotation
            if b.kind == "rose":
                self.assertIn(i, P.ROSE_SLOTS)
                self.assertIs(b.petals, P.ROSE_SLOTS[i])
                self.assertEqual(a.kind, "disc")
            else:
                self.assertEqual(a, b)                                              # other heads untouched
        self.assertEqual(var.babies, base.babies)
        self.assertEqual(var.sparkles, base.sparkles)

    def test_lavender_spikes(self):
        base, var = build_scene(), build_scene(variety=True)
        self.assertEqual(var.points[:len(base.points)], base.points)                # appended at the end only
        lav = var.points[len(base.points):]
        self.assertTrue(all(is_lavender(p) for p in lav))
        self.assertLess(len(lav) / len(base.points), 0.08)                          # a few hundred points, not more
        heads_top = max(h.pos[1] + h.radius for h in var.flowers)
        top = max(p.y for p in lav)
        self.assertGreater(top, heads_top)                                          # a vertical accent above the dome
        self.assertLess(top, 0.95)                                                  # ...but only a little
        az = sorted(math.atan2(lavender_frame(s)[1][2], lavender_frame(s)[1][0]) % (2 * math.pi) for s in range(LAVENDER_SPIKES))
        gaps = [(az[(i + 1) % 3] - az[i]) % (2 * math.pi) for i in range(3)]
        for g in gaps:
            self.assertAlmostEqual(g, 2 * math.pi / 3, places=6)                     # evenly around the bouquet

    def test_density_steps_keep_the_composition(self):
        ref = build_scene(variety=True)
        for k in (1.25, 1.5, 1.75):
            s = build_scene(density=k, variety=True)
            self.assertEqual(s.flowers, ref.flowers)
            self.assertEqual(sum(1 for p in s.points if is_lavender(p)) > sum(1 for p in ref.points if is_lavender(p)), True)


class Look(WithRefs):
    def test_no_saturation(self):
        for c, r in SIZES:
            _, a = Scenes(H23).get(c, r)
            _, b = Scenes(HERA).get(c, r)
            n_a = sum(len(occupied(grid(render(Scene(a.points, a.flowers, [], []), t, c, r, [], H23), r))) for t in TIMES)
            n_b = sum(len(occupied(grid(render(Scene(b.points, b.flowers, [], []), t, c, r, [], HERA), r))) for t in TIMES)
            with self.subTest(size=(c, r)):
                self.assertLess(n_b / n_a, 1.10)   # at most +10 % of cells
                self.assertGreater(n_b / n_a, 1.0)  # something was added

    def test_roses_are_dense_and_use_existing_characters(self):
        var = build_scene(variety=True)
        rose = next(h for h in var.flowers if h.kind == "rose")
        daisy = next(h for h in var.flowers if h.kind == "disc" and h.petals is P.PINK)
        cells = {}
        for name, h in (("rose", rose), ("daisy", daisy)):
            g = grid(render(Scene([], [h._replace(pos=(0.0, 0.2, 0.0))], [], []), 0.0, 200, 60, [], HERA), 60)
            occ = occupied(g)
            ys = [y for y, _ in occ]
            xs = [x for _, x in occ]
            area = (max(ys) - min(ys) + 1) * (max(xs) - min(xs) + 1)
            cells[name] = len(occ) / area
            chars = {g[y][x] for y, x in occ}
            self.assertLessEqual(chars, set("+*#%@o"))
            if name == "rose":
                self.assertIn("@", chars)
        self.assertGreater(cells["rose"], cells["daisy"])   # no gaps between petals

    def test_lavender_keeps_its_texture(self):
        """Gap fill never touches the lavender (florets and stalk)."""
        import bouquet.render as R
        var = Scenes(HERA).get(200, 60)[1]
        lav = Scene([p for p in var.points if is_lavender(p)], [], [], [])
        for t in (0.0, 4.0, 8.0):
            a = render(lav, t, 200, 60, [], HERA)
            with mock.patch.object(R, "FILL_DEPTH", -1.0):  # no depth difference can pass: fill disabled
                b = render(lav, t, 200, 60, [], HERA)
            self.assertEqual(a, b)


class Integration(WithRefs):
    def test_fog_dims_lavender_at_the_back(self):
        var = Scenes(HERA).get(200, 60)[1]
        lav = Scene([p for p in var.points if p.palette is P.LAVENDER], [], [], [])
        no_fog = Config(style="hera-nofog")
        with mock.patch.dict(styles.STYLES, {"hera-nofog": REFS["hera-no-motion"]._replace(name="hera-nofog", depth_fog=False)}):
            darker = 0
            for t in TIMES:
                a, b = grid(render(lav, t, 200, 60, [], no_fog), 60), grid(render(lav, t, 200, 60, [], STILL), 60)
                self.assertEqual(occupied(a), occupied(b))
                darker += sum(1 for y in range(len(a)) for x in range(len(a[y]))
                              if a[y][x] != " " and P.SHADE.find(b[y][x]) < P.SHADE.find(a[y][x]))
            self.assertGreater(darker, 0)

    def test_lavender_sways_after_the_intro_with_a_still_base(self):
        var = Scenes(HERA).get(200, 60)[1]
        lav = Scene([p for p in var.points if is_lavender(p)], [], [], [])
        for t in (0.5, 2.0, 2.9):
            self.assertEqual(render(lav, t, 200, 60, [], HERA), render(lav, t, 200, 60, [], STILL))
        moved = sum(render(lav, t, 200, 60, [], HERA) != render(lav, t, 200, 60, [], STILL) for t in (6.0, 7.5, 9.0, 10.5))
        self.assertGreaterEqual(moved, 3)
        from bouquet import motion
        from bouquet.render import LAVENDER_HEIGHT
        from bouquet.scene import LAVENDER_BASE
        pts = list(var.points)
        start = len(pts) - len(lav.points)
        out = motion.swayed_lavender(pts, start, len(lav.points), LAVENDER_SPIKES, [(0.01, 0.0)] * 3,
                                     LAVENDER_BASE[1], LAVENDER_HEIGHT)
        shift = [out[i][0] - pts[i].x for i in range(start, len(pts))]
        self.assertTrue(all(0.0 <= d <= 0.01 + 1e-12 for d in shift))
        self.assertEqual(out[:start], pts[:start])

    def test_intro_reveals_everything(self):
        for c, r in ((80, 30), (300, 90)):
            _, var = Scenes(HERA).get(c, r)
            st = Intro(var).frame(SETTLED, 9)
            self.assertEqual(st.points, var.points)
            self.assertTrue(all(s == 1.0 for s in st.head_scale))
            early = Intro(var).frame(1.0, 9)
            self.assertLess(sum(1 for p in early.points if is_lavender(p)),
                            sum(1 for p in var.points if is_lavender(p)))   # lavender grows in with the rest

    def test_deterministic(self):
        self.assertEqual(build_scene(density=1.5, variety=True), build_scene(density=1.5, variety=True))
        _, var = Scenes(HERA).get(120, 40)
        self.assertEqual(render(var, 7.3, 120, 40, [], HERA), render(var, 7.3, 120, 40, [], HERA))


if __name__ == "__main__":
    unittest.main()
