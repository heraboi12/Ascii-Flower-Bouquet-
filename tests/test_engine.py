import io
import math
import os
import random
import re
import signal
import sys
import unittest
from unittest import mock

import support

from bouquet import flowers
from bouquet.app import render_once, run
from bouquet.config import Config
from bouquet.math3d import Viewport, basis, cross, make_camera, norm
from bouquet.particles import update_hearts
from bouquet.render import CREDIT_TEXT, encode, render, text_width
from bouquet.scene import build_scene

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
SCENE = build_scene()


def plain_rows(frame):
    return ANSI.sub("", frame).split("\n")


class Math3D(unittest.TestCase):
    def test_norm_and_cross(self):
        self.assertAlmostEqual(math.sqrt(sum(c * c for c in norm((3, 4, 12)))), 1.0)
        self.assertEqual(norm((0, 0, 0)), (0.0, 0.0, 0.0))
        self.assertEqual(cross((1, 0, 0), (0, 1, 0)), (0, 0, 1))

    def test_basis_is_orthonormal(self):
        for axis in [(0, 1, 0), norm((1, 2, 3)), (1, 0, 0)]:
            u, v = basis(axis)
            for a, b in ((u, v), (u, axis), (v, axis)):
                self.assertAlmostEqual(sum(x * y for x, y in zip(a, b)), 0.0)
            self.assertAlmostEqual(sum(x * x for x in u), 1.0)

    def test_camera_floor_vs_int(self):
        vp = Viewport(80, 30)
        legacy, _ = make_camera(vp, 0.0, 0.0, 4.0, int)
        fixed, _ = make_camera(vp, 0.0, 0.0, 4.0, math.floor)
        # A point projecting to x = -0.5: int() truncates to column 0 (visible,
        # wrong), floor() gives -1 (off screen, right).
        x = (-0.5 - vp.cx) / (vp.sx_scale * 4.0 / (4.0 - 0.0))
        self.assertEqual(legacy(x, 0.2, 0.0)[0], 0)
        self.assertEqual(fixed(x, 0.2, 0.0)[0], -1)


class Flowers(unittest.TestCase):
    def test_registry(self):
        self.assertEqual(flowers.kinds(), ["disc", "rose", "tulip"])  # rose: H2.4, hera only
        with self.assertRaises(KeyError):
            flowers.get("orchid")
        with self.assertRaises(ValueError):
            flowers.register("disc")(lambda *a: None)

    def test_scene_uses_registered_kinds(self):
        self.assertEqual(sorted({h.kind for h in SCENE.flowers}), ["disc", "tulip"])
        self.assertEqual(len(SCENE.points), 6169)


class Rendering(unittest.TestCase):
    def frame(self, **kw):
        use_color = kw.pop("use_color", True)
        cols, rows = kw.pop("cols", 80), kw.pop("rows", 30)
        return render(SCENE, 1.3, cols, rows, [], Config(**kw), use_color)

    def test_frame_shape(self):
        rows = plain_rows(self.frame())
        self.assertEqual(len(rows), 30)
        self.assertTrue(all(len(r) == 80 for r in rows))

    def test_no_color_has_no_colour_escapes(self):
        f = self.frame(use_color=False)
        self.assertNotIn("\033[38;5;", f)
        self.assertEqual(plain_rows(f), plain_rows(self.frame()))

    def test_signature(self):
        self.assertEqual(CREDIT_TEXT, "Hera.Boy")
        frame = self.frame()
        self.assertEqual(plain_rows(frame)[-1].strip(), "Hera.Boy")
        self.assertNotIn("alishsharma", frame)
        self.assertIn("\033[38;5;238mHera.Boy", frame)  # same discreet grey as before

    def test_no_credit(self):
        self.assertEqual(plain_rows(self.frame(credit=False))[-1].strip(), "")

    def test_wide_characters_are_centred_by_cell_width(self):
        msg = "花束 for 🌸 you"
        self.assertEqual(text_width(msg), len(msg) + 3)
        row = plain_rows(self.frame(message=msg))[-2]
        # One cell per wide glyph is an empty placeholder, so the visible
        # line is shorter by 3 characters but still 80 cells on screen.
        self.assertEqual(len(row) + 3, 80)
        left = (80 - text_width(msg)) // 2
        self.assertEqual(row[left:left + len(msg)], msg)

    def test_long_message_is_clipped(self):
        row = plain_rows(self.frame(message="ab" * 100))[-2]
        self.assertEqual(row, ("ab" * 40))

    def test_wide_char_never_overflows(self):
        row = plain_rows(self.frame(message="🌸" * 50))[-2]
        self.assertEqual(text_width(row), 80)

    def test_fixes_only_change_edge_cells(self):
        """--fixes may only differ where int() and floor() disagree: column 0
        or row 0. Documented in docs/phase1/DIFFERENCES.md."""
        for t in [i * 0.37 for i in range(40)]:
            a = plain_rows(render(SCENE, t, 40, 14, [], Config(style="classic")))
            b = plain_rows(render(SCENE, t, 40, 14, [], Config(style="classic", fixes=True)))
            for r, (ra, rb) in enumerate(zip(a, b)):
                for c, (ca, cb) in enumerate(zip(ra, rb)):
                    if ca != cb:
                        self.assertTrue(r == 0 or c == 0, "t=%.2f r=%d c=%d" % (t, r, c))

    def test_encode_skips_escape_for_spaces_and_repeats(self):
        out = encode([["a", "b", " ", "c"]], [[1, 1, 2, 2]])
        self.assertEqual(out, "\033[38;5;1mab \033[38;5;2mc")


class Hearts(unittest.TestCase):
    def test_seeded_rng_matches_global_random(self):
        a, b = [], []
        random.seed(5)
        update_hearts(a, 0.1, random, 18)
        update_hearts(b, 0.1, random.Random(5), 18)
        self.assertEqual(a, b)

    def test_original_spawn_is_below_screen(self):
        h = []
        update_hearts(h, 0.0, random.Random(1), 18)
        self.assertTrue(all(1.0 <= x[1] < 2.0 for x in h))

    def test_fixes_spawn_on_screen(self):
        h = []
        update_hearts(h, 0.0, random.Random(1), 18, spawn_visible=True)
        self.assertTrue(all(0.0 <= x[1] < 1.0 for x in h))

    def test_count_can_shrink_and_respawn(self):
        h = []
        rng = random.Random(2)
        update_hearts(h, 0.0, rng, 10)
        update_hearts(h, 0.0, rng, 4)
        self.assertEqual(len(h), 4)
        update_hearts(h, 100.0, rng, 4)
        self.assertTrue(all(x[1] == 1.0 for x in h))


class AppBehaviour(unittest.TestCase):
    def test_once_prints_one_plain_frame(self):
        out = io.StringIO()
        render_once(Config(size=(60, 20), color="none", time=2.0), out)
        text = out.getvalue()
        self.assertNotIn("\033", text.replace("\033[0m", ""))
        self.assertEqual(len(text.rstrip("\n").split("\n")), 20)

    def test_once_is_deterministic_with_seed(self):
        def one():
            out = io.StringIO()
            render_once(Config(size=(60, 20), seed=3, fixes=True), out)
            return out.getvalue()
        self.assertEqual(one(), one())

    def test_frames_limit_and_terminal_restored(self):
        with support.pinned_environment(1000, [(81, 31)]) as out:
            run(Config(frames=3))
        text = out.getvalue()
        self.assertEqual(text.count("\033[H"), 3 + 1)
        self.assertTrue(text.endswith("\033[0m\033[?25h\033[2J\033[H\033[38;5;205m♥\033[0m\n"))

    def test_terminal_restored_on_crash(self):
        with support.pinned_environment(1000, [(81, 31)]) as out:
            with mock.patch("bouquet.app.render", side_effect=RuntimeError("boom")):
                with self.assertRaises(RuntimeError):
                    run(Config())
        self.assertIn("\033[?25h", out.getvalue())

    @unittest.skipUnless(hasattr(signal, "SIGTERM") and os.name == "posix", "POSIX signals")
    def test_sigterm_exits_cleanly_and_restores_handler(self):
        before = signal.getsignal(signal.SIGTERM)

        def kill_on_render(*a, **k):
            os.kill(os.getpid(), signal.SIGTERM)
            return ""

        with support.pinned_environment(1000, [(81, 31)]) as out:
            with mock.patch("bouquet.app.render", side_effect=kill_on_render):
                run(Config())
        self.assertIn("\033[?25h", out.getvalue())
        self.assertEqual(signal.getsignal(signal.SIGTERM), before)

    def test_non_tty_warning(self):
        err = io.StringIO()
        with support.pinned_environment(1000, [(81, 31)]):
            with mock.patch.object(sys, "stdout", io.StringIO()), mock.patch.object(sys, "stderr", err):
                run(Config(frames=1))
        self.assertEqual(err.getvalue(), "")  # --frames given: no warning
        err = io.StringIO()
        with support.pinned_environment(2, [(81, 31)]):
            with mock.patch.object(sys, "stdout", io.StringIO()), mock.patch.object(sys, "stderr", err):
                run(Config())
        self.assertIn("not a terminal", err.getvalue())

    def test_closed_pipe_ends_quietly(self):
        """Output into a pipe whose reader has gone: no traceback, exit 0."""
        import subprocess
        script = os.path.join(support.ROOT, "bouquet3d.py")
        for args in (["--once", "--size", "300x90"], ["--frames", "3", "--size", "120x40"], ["--print-config"]):
            with self.subTest(args=args):
                r, w = os.pipe()
                os.close(r)  # nobody will ever read
                try:
                    p = subprocess.run([sys.executable, script] + args, stdout=w, stderr=subprocess.PIPE, timeout=60)
                finally:
                    os.close(w)
                self.assertEqual(p.returncode, 0)
                self.assertEqual(p.stderr.decode(), "")

    def test_no_color_env(self):
        with support.pinned_environment(1000, [(81, 31)]) as out:
            os.environ["NO_COLOR"] = "1"
            run(Config(frames=2))
        self.assertNotIn("\033[38;5;", out.getvalue())


if __name__ == "__main__":
    unittest.main()
