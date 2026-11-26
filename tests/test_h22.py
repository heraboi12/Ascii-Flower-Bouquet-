"""H2.2 «Profundidad» (style "hera"): depth fog on surfaces and lighter ribbon.

The reference is the approved H2.1 (commit c7414cd): the same "hera" style
with both H2.2 switches off, registered here only for the tests. Acceptance
criteria (approved): fog at most 2 ramp steps and front quarter untouched; no
change in which cells are drawn; "@" only on the ribbon knot; outline, jitter
and flicker as in H2.1; intro continuity; classic unchanged (other files).
Timing criteria are measured by tools/benchmark_h22.py.
"""

import re
import unittest
from unittest import mock

import support  # noqa: F401
from support import run_new_main

from bouquet import palette as P
from bouquet import render as R
from bouquet import style as styles
from bouquet.app import Scenes
from bouquet.config import Config
from bouquet.intro import SETTLED
from bouquet.render import render
from bouquet.scene import Scene

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
SIZES = [(80, 30), (120, 40), (160, 50), (200, 60), (240, 70), (300, 90)]
TIMES = [k * 0.75 for k in range(14)]
HERA = Config(style="hera")
H21 = Config(style="h21-reference")
H21_STYLE = styles.HERA._replace(name="h21-reference", depth_fog=False, light_ribbon=False)
SHADE_INDEX = {ch: i for i, ch in enumerate(P.SHADE)}


def grid(frame, rows):
    return ANSI.sub("", frame).split("\n")[:rows - 2]


def occupied(g):
    return {(y, x) for y, row in enumerate(g) for x, ch in enumerate(row) if ch != " "}


class WithH21Reference(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(styles.STYLES, {"h21-reference": H21_STYLE})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.scenes = Scenes(HERA)

    def scene(self, c, r):
        return self.scenes.get(c, r)[1]


class StyleSwitches(unittest.TestCase):
    def test_hera_has_both_effects_and_classic_none(self):
        self.assertTrue(styles.HERA.depth_fog and styles.HERA.light_ribbon)
        self.assertFalse(styles.CLASSIC.depth_fog or styles.CLASSIC.light_ribbon)
        self.assertEqual(Config().style, "hera")  # default since 1.0

    def test_fog_curve(self):
        self.assertEqual(R.fog_amount(R.FOG_NEAR), 0.0)
        self.assertEqual(R.fog_amount(0.54), 0.0)        # front quarter untouched
        self.assertAlmostEqual(R.fog_amount(R.FOG_FAR), R.FOG_MAX)
        self.assertAlmostEqual(R.fog_amount(-3.0), R.FOG_MAX)
        self.assertLess(R.FOG_MAX, 2 / len(P.SHADE))      # < two ramp steps
        prev = 0.0
        for k in range(101):                              # grows smoothly towards the back
            z = R.FOG_NEAR - k / 100 * (R.FOG_NEAR - R.FOG_FAR)
            a = R.fog_amount(z)
            self.assertGreaterEqual(a, prev)
            self.assertLess(a - prev, 0.01)
            prev = a


class Fog(WithH21Reference):
    def test_same_cells_drawn_and_at_most_two_steps_darker(self):
        for c, r in SIZES:
            scn = self.scene(c, r)
            surf = Scene(scn.points, [], [], [])
            drops = []
            for t in TIMES:
                a = grid(render(surf, t, c, r, [], H21), r)
                b = grid(render(surf, t, c, r, [], HERA), r)
                self.assertEqual(occupied(a), occupied(b), "%dx%d t=%s" % (c, r, t))
                for y in range(len(a)):
                    for x in range(len(a[y])):
                        if a[y][x] in SHADE_INDEX and b[y][x] in SHADE_INDEX:
                            drops.append(SHADE_INDEX[a[y][x]] - SHADE_INDEX[b[y][x]])
            with self.subTest(size=(c, r)):
                self.assertLessEqual(max(drops), 2)
                self.assertGreaterEqual(min(drops), 0)          # never brighter (ribbon cap aside)
                self.assertGreater(sum(1 for d in drops if d) / len(drops), 0.2)   # visible
                self.assertLess(sum(drops) / len(drops), 0.6)   # gentle on average

    def test_flowers_particles_and_text_untouched(self):
        for c, r in SIZES:
            scn = self.scene(c, r)
            for t in (0.0, 5.7):
                no_surf = Scene([], scn.flowers, scn.babies, scn.sparkles)
                self.assertEqual(render(no_surf, t, c, r, [], H21), render(no_surf, t, c, r, [], HERA))
                a = ANSI.sub("", render(scn, t, c, r, [], H21)).split("\n")
                b = ANSI.sub("", render(scn, t, c, r, [], HERA)).split("\n")
                self.assertEqual(a[-2:], b[-2:])

    def test_holes_unchanged_and_within_target(self):
        for c, r in SIZES:
            scn = self.scene(c, r)
            # Surfaces as defined in H2.1 (stems, leaves, paper, ribbon); the H2.4
            # lavender florets have intended gaps, like petals.
            surf = Scene([p for p in scn.points if p.palette is not P.LAVENDER and p.palette is not P.LAVENDER_STEM], [], [], [])
            h = f = 0
            for t in TIMES:
                g = grid(render(surf, t, c, r, [], HERA), r)
                for y in range(1, len(g) - 1):
                    for x in range(1, len(g[y]) - 1):
                        if g[y][x] != " ":
                            f += 1
                        elif g[y][x - 1] != " " and g[y][x + 1] != " " and g[y - 1][x] != " " and g[y + 1][x] != " ":
                            h += 1
            with self.subTest(size=(c, r)):
                self.assertLessEqual(100.0 * h / f, 0.6)


class LightRibbon(WithH21Reference):
    def test_at_sign_only_on_the_knot(self):
        for c, r in SIZES:
            scn = self.scene(c, r)
            ribbon = Scene([p for p in scn.points if p.palette is P.RIBBON], [], [], [])
            knot = Scene([p for p in scn.points if p.palette is P.RIBBON and p.char == "@"], [], [], [])
            for t in TIMES:
                g = grid(render(ribbon, t, c, r, [], HERA), r)
                g0 = grid(render(ribbon, t, c, r, [], H21), r)
                knot_cells = occupied(grid(render(knot, t, c, r, [], HERA), r))
                self.assertEqual(occupied(g), occupied(g0))     # same ribbon cells
                stray = [(y, x) for y, row in enumerate(g) for x, ch in enumerate(row) if ch == "@" and (y, x) not in knot_cells]
                self.assertEqual(stray, [], "%dx%d t=%s" % (c, r, t))
                # The knot keeps its "@" (its fixed character is never touched;
                # depths are unchanged, so it is visible exactly where it was).
                gk = grid(render(knot, t, c, r, [], HERA), r)
                self.assertTrue(all(gk[y][x] == "@" for (y, x) in knot_cells))

    def test_ribbon_is_lighter_than_h21(self):
        c, r = 200, 60
        scn = self.scene(c, r)
        ribbon = Scene([p for p in scn.points if p.palette is P.RIBBON and p.char is None], [], [], [])
        at = lambda cfg: sum(row.count("@") for t in TIMES for row in grid(render(ribbon, t, c, r, [], cfg), r))
        self.assertGreater(at(H21), 0)
        self.assertEqual(at(HERA), 0)


class MotionAndContinuity(WithH21Reference):
    def test_outline_and_cells_identical_to_h21(self):
        """Fog and ribbon change brightness only: the bouquet occupies exactly
        the same cells, so outline, centre of mass, jitter and flicker are
        those of H2.1."""
        for c, r in SIZES:
            scn = self.scene(c, r)
            body = Scene(scn.points, scn.flowers, [], [])
            for t in TIMES:
                self.assertEqual(occupied(grid(render(body, t, c, r, [], HERA), r)),
                                 occupied(grid(render(body, t, c, r, [], H21), r)), "%dx%d t=%s" % (c, r, t))

    def test_only_existing_characters_and_colours(self):
        allowed_chars = set(" .:-=+*%@#o·♥") | set("for you ♥") | set("Hera.Boy")
        palette_codes = set()
        for name in dir(P):
            v = getattr(P, name)
            if isinstance(v, list) and v and isinstance(v[0], int):
                palette_codes |= set(v)
            elif isinstance(v, int):
                palette_codes.add(v)
        for _, cp, _ in P.DISC_TYPES:
            palette_codes |= set(cp)
        for c, r in SIZES:
            scn = self.scene(c, r)
            for t in (0.5, 1.5, 5.7):
                frame = render(scn, t, c, r, [], HERA)
                self.assertLessEqual(set(ANSI.sub("", frame)) - {"\n"}, allowed_chars)
                codes = {int(m) for m in re.findall(r"\x1b\[38;5;(\d+)m", frame)}
                self.assertLessEqual(codes, palette_codes)

    def test_intro_continuity(self):
        n = 5 * 24
        for size in ((201, 61), (121, 41)):
            sizes = [size] * (n + 1)
            a = run_new_main(n, sizes, ["--style", "hera"]).rsplit("\033[0m\033[?25h", 1)[0].split("\033[H")[1:]
            b = run_new_main(n, sizes, ["--style", "hera", "--no-intro"]).rsplit("\033[0m\033[?25h", 1)[0].split("\033[H")[1:]
            for i in range(n):
                if i / 24 >= SETTLED:
                    self.assertEqual(a[i], b[i], "%s frame %d" % (size, i))


if __name__ == "__main__":
    unittest.main()
