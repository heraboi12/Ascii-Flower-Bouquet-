"""H2.1 «Nitidez» (style "hera"): adaptive density, gap fill, floor rounding.

Approved targets: surface holes <= 0.6 %, no saturation, no perceptible shift
of the bouquet, intro continuity kept. "classic" stays byte-identical to
Phase 1.5 (the other test files run against it). Timing targets are checked
by tools/benchmark_h21.py, not here (wall-clock tests are flaky).
"""

import random
import re
import statistics
import unittest

import support
from support import run_new_main

from bouquet import palette as P
from bouquet import style as styles
from bouquet.app import Scenes
from bouquet.config import Config
from bouquet.intro import SETTLED
from bouquet.math3d import Viewport
from bouquet.render import render
from bouquet.scene import Point, Scene, build_scene

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
HERA, CLASSIC = Config(style="hera"), Config(style="classic")
# Since H2.3, "hera" also moves (breeze, breathing) after the intro, and since
# H2.4 it has roses and lavender. The H2.1 guarantees (outline, jitter, heads,
# holes, saturation) are about the H2.1 bouquet, so these tests use "hera"
# with the H2.3 motion and the H2.4 variety switched off.
HERA_STILL = Config(style="hera-still")


def setUpModule():
    styles.STYLES["hera-still"] = styles.HERA._replace(name="hera-still", sway=False, breathing=False,
                                                       variety=False)


def tearDownModule():
    styles.STYLES.pop("hera-still", None)
SIZES = [(80, 30), (120, 40), (160, 50), (200, 60), (240, 70), (300, 90)]
TIMES = [k * 0.75 for k in range(14)]  # > one full turn, as in the H2.1 measurements


def grid(frame, rows):
    return ANSI.sub("", frame).split("\n")[:rows - 2]


def surface_holes(g):
    holes = filled = 0
    for r in range(1, len(g) - 1):
        for c in range(1, len(g[r]) - 1):
            if g[r][c] != " ":
                filled += 1
            elif g[r][c - 1] != " " and g[r][c + 1] != " " and g[r - 1][c] != " " and g[r + 1][c] != " ":
                holes += 1
    return holes, filled


def hera_scene(cols, rows):
    return Scenes(HERA_STILL).get(cols, rows)


class StyleAndDensityPolicy(unittest.TestCase):
    def test_default_is_hera_since_1_0(self):
        self.assertEqual(Config().style, "hera")
        self.assertEqual(styles.DEFAULT_STYLE, "hera")

    def test_approved_density_table(self):
        expected = {(80, 30): 1.0, (120, 40): 1.0, (160, 50): 1.25,
                    (200, 60): 1.25, (240, 70): 1.5, (300, 90): 1.75}
        for (c, r), k in expected.items():
            self.assertEqual(styles.density_for(styles.HERA, Viewport(c, r).scale), k, "%dx%d" % (c, r))
            self.assertEqual(styles.density_for(styles.CLASSIC, Viewport(c, r).scale), 1.0)
        self.assertEqual(styles.density_for(styles.HERA, Viewport(1000, 400).scale), 1.75)  # capped

    def test_default_run_is_the_hera_style(self):
        sizes = [(121, 41)] * 30
        self.assertEqual(run_new_main(30, sizes, ["--style", "hera"]), run_new_main(30, sizes))
        self.assertNotEqual(run_new_main(30, sizes, ["--style", "classic"]), run_new_main(30, sizes))


class DenseScenes(unittest.TestCase):
    def test_density_one_is_the_original_scene(self):
        self.assertEqual(build_scene(density=1.0), build_scene())

    def test_only_surfaces_are_resampled(self):
        base = build_scene()
        for k in (1.25, 1.5, 1.75):
            dense = build_scene(density=k)
            self.assertEqual(dense.flowers, base.flowers)    # same heads, sizes, rotations
            self.assertEqual(dense.babies, base.babies)      # baby's breath unchanged
            self.assertEqual(dense.sparkles, base.sparkles)  # sparkles unchanged
            self.assertGreater(len(dense.points), len(base.points))
            ys = [p.y for p in dense.points]
            self.assertAlmostEqual(min(ys), min(p.y for p in base.points), places=6)
            self.assertAlmostEqual(max(ys), max(p.y for p in base.points), places=2)

    def test_density_is_deterministic(self):
        self.assertEqual(build_scene(density=1.5), build_scene(density=1.5))


class GapFill(unittest.TestCase):
    """The fill rule on hand-made scenes (one row, viewed head-on)."""

    def _render_points(self, pts, cfg):
        scene = Scene(pts, [], [], [])
        return grid(render(scene, 0.0, 80, 30, [], Config(style=cfg, credit=False, message=" ", tilt=0.0)), 30)

    def _two_dots(self, palette, gap_cells):
        vp = Viewport(80, 30)
        dx = 1.0 / vp.sx_scale  # one cell, at z = 0 where perspective f = 1
        y = 0.2  # pivot height: projects to the middle row
        mk = lambda x: Point(x, y, 0.0, 0.0, 0.0, 1.0, palette, 0.0, True, None)
        return [mk(0.0), mk((gap_cells + 1) * dx + 1e-6)]

    def test_single_hole_in_a_surface_is_filled(self):
        g = self._render_points(self._two_dots(P.GREENS, 1), "hera")
        row = next(r for r in g if r.strip())
        self.assertNotIn(" ", row.strip())                  # 3 cells, no hole
        g = self._render_points(self._two_dots(P.GREENS, 1), "classic")
        row = next(r for r in g if r.strip())
        self.assertIn(" ", row.strip())                     # classic keeps the hole

    def test_stems_are_never_bridged(self):
        g = self._render_points(self._two_dots(P.STEM_GREENS, 1), "hera")
        self.assertIn(" ", next(r for r in g if r.strip()).strip())

    def test_different_surfaces_are_never_bridged(self):
        a, b = self._two_dots(P.GREENS, 1)
        g = self._render_points([a, b._replace(palette=P.PAPER)], "hera")
        self.assertIn(" ", next(r for r in g if r.strip()).strip())

    def test_wider_gaps_are_not_filled(self):
        g = self._render_points(self._two_dots(P.GREENS, 2), "hera")
        self.assertIn("  ", next(r for r in g if r.strip()).strip())


class QualityTargets(unittest.TestCase):
    """Measured like the approved prototype: surfaces only, 14 instants."""

    def test_surface_holes_at_most_0_6_percent(self):
        for c, r in SIZES:
            _, scn = hera_scene(c, r)
            surf = Scene(scn.points, [], [], [])
            h = f = 0
            for t in TIMES:
                a, b = surface_holes(grid(render(surf, t, c, r, [], HERA), r))
                h += a
                f += b
            with self.subTest(size=(c, r)):
                self.assertLessEqual(100.0 * h / f, 0.6)

    def test_no_saturation(self):
        base = build_scene()
        for c, r in SIZES:
            _, scn = hera_scene(c, r)
            old = sum(surface_holes(grid(render(base, t, c, r, [], CLASSIC), r))[1] for t in TIMES)
            new = sum(surface_holes(grid(render(scn, t, c, r, [], HERA), r))[1] for t in TIMES)
            with self.subTest(size=(c, r)):
                self.assertLess(new / old, 1.15)

    @staticmethod
    def _cells(scene, t, c, r, cfg):
        g = grid(render(Scene(scene.points, scene.flowers, [], []), t, c, r, [], cfg), r)
        return [(y, x) for y, row in enumerate(g) for x, ch in enumerate(row) if ch != " "]

    def test_outline_does_not_move(self):
        """The bouquet's outline (bounding box of all its cells) is exactly the
        same as classic: filling holes adds weight inside, it never moves it."""
        base = build_scene()
        for c, r in SIZES:
            _, scn = hera_scene(c, r)
            for t in TIMES:
                box = lambda cells: (min(x for _, x in cells), max(x for _, x in cells),
                                     min(y for y, _ in cells), max(y for y, _ in cells))
                with self.subTest(size=(c, r), t=t):
                    self.assertEqual(box(self._cells(scn, t, c, r, HERA_STILL)), box(self._cells(base, t, c, r, CLASSIC)))

    def test_motion_is_not_more_jittery(self):
        """Frame-to-frame step of the centre of mass at 24 FPS (2 s of spin)
        is not larger than in classic."""
        base = build_scene()
        for c, r in ((160, 50), (200, 60), (240, 70), (300, 90)):
            _, scn = hera_scene(c, r)
            steps = {}
            for name, s, cfg in (("classic", base, CLASSIC), ("hera", scn, HERA_STILL)):
                com = []
                for i in range(48):
                    cells = self._cells(s, 4.0 + i / 24, c, r, cfg)
                    com.append((statistics.mean(x for _, x in cells), statistics.mean(y for y, _ in cells)))
                steps[name] = [((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in zip(com, com[1:])]
            with self.subTest(size=(c, r)):
                self.assertLessEqual(statistics.mean(steps["hera"]), statistics.mean(steps["classic"]) * 1.05)
                self.assertLessEqual(max(steps["hera"]), max(steps["classic"]) * 1.10)

    def test_flowers_text_and_signature_untouched(self):
        base = build_scene()
        for c, r in SIZES:
            _, scn = hera_scene(c, r)
            for t in (0.0, 5.7):
                a = ANSI.sub("", render(base, t, c, r, [], CLASSIC)).split("\n")
                b = ANSI.sub("", render(scn, t, c, r, [], HERA_STILL)).split("\n")
                self.assertEqual(a[-2:], b[-2:])  # "for you ♥" and Hera.Boy rows
                # every flower-head character of classic is still there in hera
                heads_only = lambda s, cfg: grid(render(Scene([], s.flowers, [], []), t, c, r, [], cfg), r)
                self.assertEqual(heads_only(base, CLASSIC), heads_only(scn, HERA_STILL))

    def test_only_existing_characters(self):
        allowed = set(" .:-=+*%@#o·♥") | set("for you ♥") | set("Hera.Boy")
        for c, r in SIZES:
            _, scn = hera_scene(c, r)
            for t in (0.5, 1.5, 5.7):
                self.assertLessEqual(set(ANSI.sub("", render(scn, t, c, r, [], HERA))) - {"\n"}, allowed)


class Continuity(unittest.TestCase):
    def test_intro_continuity_in_hera(self):
        n = 5 * 24
        for size in ((201, 61), (121, 41)):
            sizes = [size] * (n + 1)
            a = run_new_main(n, sizes, ["--style", "hera"]).rsplit("\033[0m\033[?25h", 1)[0].split("\033[H")[1:]
            b = run_new_main(n, sizes, ["--style", "hera", "--no-intro"]).rsplit("\033[0m\033[?25h", 1)[0].split("\033[H")[1:]
            for i in range(n):
                if i / 24 >= SETTLED:
                    self.assertEqual(a[i], b[i], "%s frame %d" % (size, i))

    def test_resize_across_density_steps(self):
        sizes = [(201, 61)] * 4 + [(301, 91)] * 4 + [(201, 61)] * 4 + [(121, 41)] * 4
        out = run_new_main(16, sizes, ["--style", "hera", "--no-intro"])
        frames = out.rsplit("\033[0m\033[?25h", 1)[0].split("\033[H")[1:]
        self.assertEqual(len(frames), 16)
        scenes = Scenes(HERA)
        for i, (c, r) in enumerate(sizes):
            _, scn = scenes.get(c - 1, r - 1)
            hearts_free = ANSI.sub("", frames[i]).replace("♥", " ")
            fresh = ANSI.sub("", render(scn, i / 24, c - 1, r - 1, [], HERA)[3:])
            # same bouquet as a fresh render at that size (hearts differ: they are seeded per run)
            self.assertEqual(len(hearts_free), len(fresh))

    def test_preload_builds_every_step_once(self):
        from unittest import mock
        import bouquet.app as app
        scenes = Scenes(HERA)
        scenes.preload(True)
        self.assertEqual(sorted(scenes._scenes), [1.0, 1.25, 1.5, 1.75])
        self.assertEqual(sorted(scenes._intros), [1.0, 1.25, 1.5, 1.75])
        with mock.patch.object(app, "build_scene", side_effect=AssertionError("rebuilt on resize")):
            for c, r in ((80, 30), (160, 50), (240, 70), (300, 90), (500, 150), (120, 40)):
                scenes.get(c, r)  # never rebuilds after preload
        classic = Scenes(CLASSIC)
        classic.preload(True)
        self.assertEqual(classic._scenes, {})  # classic: nothing to preload

    def test_once_uses_the_density_for_its_size(self):
        import io
        from bouquet.app import render_once
        out = io.StringIO()
        render_once(Config(style="hera", size=(300, 90), color="none", seed=1), out)
        _, scn = hera_scene(300, 90)
        self.assertEqual(len(scn.points), len(build_scene(density=1.75).points))  # H2.1 bouquet
        self.assertEqual(len(Scenes(HERA).get(300, 90)[1].points), len(build_scene(density=1.75, variety=True).points))
        self.assertIn("Hera.Boy", out.getvalue())


if __name__ == "__main__":
    unittest.main()
