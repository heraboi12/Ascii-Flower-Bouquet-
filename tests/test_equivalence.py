"""The new package must reproduce the original script byte for byte, except
for the on-screen signature on the bottom row, which is now "Hera.Boy"
(requested change, documented in docs/phase1/DIFFERENCES.md).

The original output is passed through ``swap_signature`` (which rewrites only
that row and fails if it does not look as expected); every other byte must
match exactly.

Reference: reference/bouquet3d_original.py (hash-checked, never edited).
All inputs are pinned (see tests/support.py).
"""

import random
import unittest

from support import (HEART_SEED, NEW_SIGNATURE, ORIGINAL_SIGNATURE, SIZES,
                     expected_signature_row, load_reference, run_new_main,
                     run_original_main, simulate_frames, swap_signature)
from reference.loader import ORIGINAL_SHA256, original_sha256

from bouquet.config import Config

# Since 1.0 the default style is "hera"; the original look is "classic".
CLASSIC = Config(style="classic")
from bouquet.particles import update_hearts
from bouquet.render import render
from bouquet.scene import build_scene


class ReferenceIntegrity(unittest.TestCase):
    def test_reference_is_untouched(self):
        self.assertEqual(original_sha256(), ORIGINAL_SHA256)


class SceneEquivalence(unittest.TestCase):
    def test_same_points_flowers_babies_sparkles(self):
        ref = load_reference()
        r_pts, r_fl, r_bb, r_sp = ref.build_scene()
        n_pts, n_fl, n_bb, n_sp = build_scene()
        self.assertEqual(len(r_pts), len(n_pts))
        self.assertEqual([tuple(p) for p in n_pts], r_pts)
        self.assertEqual([tuple(f) for f in n_fl], r_fl)
        self.assertEqual(n_bb, r_bb)
        self.assertEqual(n_sp, r_sp)


def _ref_frames(ref, cols, rows, n, dt, t0=0.0):
    random.seed(HEART_SEED)
    return list(simulate_frames(
        lambda t, h: swap_signature(ref.render(ref_scene(ref), t, cols, rows, h)),
        lambda h, d: ref.update_hearts(h, d), n, dt, t0))


def _new_frames(cfg, cols, rows, n, dt, t0=0.0):
    rng = random.Random(HEART_SEED)
    scene = build_scene(cfg.scene_seed)
    return list(simulate_frames(
        lambda t, h: render(scene, t, cols, rows, h, cfg),
        lambda h, d: update_hearts(h, d, rng, cfg.hearts), n, dt, t0))


_SCENES = {}


def ref_scene(ref):
    key = id(ref)
    if key not in _SCENES:
        _SCENES[key] = ref.build_scene()
    return _SCENES[key]


class FrameEquivalence(unittest.TestCase):
    """render() output for many times and terminal sizes."""

    @classmethod
    def setUpClass(cls):
        cls.ref = load_reference()

    def assertFramesEqual(self, ref_frames, new_frames, label):
        self.assertEqual(len(ref_frames), len(new_frames))
        for (t, a), (_, b) in zip(ref_frames, new_frames):
            if a != b:
                self.fail("%s: frame at t=%.3f differs" % (label, t))

    def test_one_spin_every_size(self):
        # 0.5 s steps over 12 s ~ 1.15 turns at the default speed.
        for cols, rows in SIZES:
            with self.subTest(size=(cols, rows)):
                self.assertFramesEqual(
                    _ref_frames(self.ref, cols, rows, 24, 0.5),
                    _new_frames(CLASSIC, cols, rows, 24, 0.5), "%dx%d" % (cols, rows))

    def test_smooth_24fps(self):
        self.assertFramesEqual(_ref_frames(self.ref, 120, 40, 48, 1 / 24),
                               _new_frames(CLASSIC, 120, 40, 48, 1 / 24), "120x40@24fps")

    def test_long_run_hearts_recycle(self):
        # 3 s steps up to ~3 minutes: hearts cross the screen and respawn.
        self.assertFramesEqual(_ref_frames(self.ref, 100, 36, 60, 3.0),
                               _new_frames(CLASSIC, 100, 36, 60, 3.0), "100x36 long")

    def test_custom_settings_match_patched_original(self):
        """Edited constants in the original == the same settings via Config."""
        cases = [
            dict(MESSAGE="para Ana ♥", SPIN_SPEED=1.3, TILT=0.1, CAM_DIST=2.0, NUM_HEARTS=40),
            dict(MESSAGE="x" * 400, SPIN_SPEED=0.0, TILT=0.6, CAM_DIST=8.0, NUM_HEARTS=0),
        ]
        for consts in cases:
            with self.subTest(consts=consts["MESSAGE"][:12]):
                ref = load_reference()
                for k, v in consts.items():
                    setattr(ref, k, v)
                cfg = Config(style="classic", message=consts["MESSAGE"], spin_speed=consts["SPIN_SPEED"],
                             tilt=consts["TILT"], cam_dist=consts["CAM_DIST"],
                             hearts=consts["NUM_HEARTS"])
                self.assertFramesEqual(_ref_frames(ref, 90, 30, 12, 1.7),
                                       _new_frames(cfg, 90, 30, 12, 1.7), "custom")


class SignatureDifference(unittest.TestCase):
    """The one intended difference: only the bottom row changes, to Hera.Boy."""

    def test_only_the_bottom_row_differs(self):
        ref = load_reference()
        scene = build_scene()
        for cols, rows in SIZES:
            with self.subTest(size=(cols, rows)):
                a = ref.render(ref_scene(ref), 2.0, cols, rows, []).split("\n")
                b = render(scene, 2.0, cols, rows, [], CLASSIC).split("\n")
                self.assertEqual(a[:-1], b[:-1])
                self.assertIn(ORIGINAL_SIGNATURE[:cols], a[-1])
                self.assertEqual(b[-1], expected_signature_row(cols) + "\033[0m")

    def test_signature_is_centred_discreet_and_unclipped(self):
        for cols in (20, 21, 80, 121, 300):
            row = expected_signature_row(cols)
            plain = row.replace("\033[38;5;238m", "")
            self.assertEqual(len(plain), cols)
            self.assertEqual(plain.strip(), NEW_SIGNATURE)
            left = plain.index("H")
            right = cols - left - len(NEW_SIGNATURE)
            self.assertIn(right - left, (0, 1))  # centred like the original

    def test_swap_signature_rejects_unexpected_rows(self):
        with self.assertRaises(AssertionError):
            swap_signature("\n   \033[38;5;238msomething else\033[0m")
        with self.assertRaises(AssertionError):
            swap_signature("no signature here")


class MainLoopEquivalence(unittest.TestCase):
    """The whole stdout byte stream of main(): setup, frames, resize, exit.

    The original has no intro, so these runs use --no-intro; the intro has
    its own tests (tests/test_intro.py), including continuity with this mode.
    """

    def test_default_run(self):
        sizes = [(121, 41)] * 30
        self.assertEqual(run_new_main(30, sizes, ["--style", "classic", "--no-intro"]), swap_signature(run_original_main(30, sizes)))

    def test_run_with_resizes(self):
        sizes = [(81, 31)] * 5 + [(161, 51)] * 5 + [(10, 5)] * 5 + [(81, 31)] * 5
        a, b = run_new_main(20, sizes, ["--style", "classic", "--no-intro"]), swap_signature(run_original_main(20, sizes))
        self.assertEqual(a.count("\033[2J"), 1 + 4 + 1)  # start + 4 resizes + exit
        self.assertEqual(a, b)

    def test_compat_script_entry_point(self):
        import runpy
        from support import ROOT, pinned_environment
        import os
        sizes = [(81, 31)] * 8
        with pinned_environment(8, sizes) as out, \
                unittest.mock.patch("sys.argv", ["bouquet3d.py", "--style", "classic", "--no-intro"]):
            runpy.run_path(os.path.join(ROOT, "bouquet3d.py"), run_name="__main__")
        self.assertEqual(out.getvalue(), swap_signature(run_original_main(8, sizes)))


import unittest.mock  # noqa: E402

if __name__ == "__main__":
    unittest.main()
