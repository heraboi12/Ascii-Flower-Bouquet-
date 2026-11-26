"""Milestone 1.5 "Florecer": the blooming intro.

All inputs are pinned as in the equivalence tests (simulated clock, scripted
terminal size, seeded hearts, clean env). Key guarantees:

* continuity: from SETTLED (2.8 s) on, a run with the intro writes exactly the
  same frames as a run with --no-intro (same angle, hearts, twinkles, text);
* the intro only ever adds: nothing that appeared disappears again;
* --once never shows the intro; --frames counts intro frames;
* key intro frames match stored snapshots (tests/snapshots/).
"""

import io
import json
import os
import random
import unittest

import support
from support import pinned_environment, run_new_main

from bouquet import intro as I
from bouquet.app import render_once, run
from bouquet.cli import parse_args
from bouquet.config import Config, build_config
from bouquet.render import render
from bouquet.scene import build_scene

SCENE = build_scene()
CLASSIC = Config(style="classic")  # Hito 1.5 was built on the classic look (default until 1.0)
FPS = 24
SNAPSHOT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snapshots")
SNAPSHOT_TIMES = (0.3, 1.2, 2.2)
SNAPSHOT_SIZE = (80, 30)


def split_frames(stream):
    """Main-loop stdout -> list of frames (without the exit sequence)."""
    body = stream.rsplit("\033[0m\033[?25h", 1)[0]
    return body.split("\033[H")[1:]


def intro_render(t, cols=80, rows=30, cfg=None, hearts=()):
    cfg = cfg or CLASSIC
    return render(SCENE, t, cols, rows, list(hearts), cfg, True,
                  I.Intro(SCENE).frame(t, len(cfg.message)))


class Continuity(unittest.TestCase):
    def test_frames_after_settled_match_no_intro_run(self):
        n = 6 * FPS  # 6 s
        sizes = [(101, 35)] * (n + 1)
        with_intro = split_frames(run_new_main(n, sizes, ["--style", "classic"]))
        without = split_frames(run_new_main(n, sizes, ["--style", "classic", "--no-intro"]))
        self.assertEqual(len(with_intro), n)
        self.assertEqual(len(without), n)
        first_settled = next(i for i in range(n) if i / FPS >= I.SETTLED)
        for i in range(first_settled, n):
            self.assertEqual(with_intro[i], without[i], "frame %d (t=%.3f) differs" % (i, i / FPS))
        # ...and the intro really does something before that.
        differing = sum(1 for i in range(first_settled) if with_intro[i] != without[i])
        self.assertGreater(differing, first_settled * 0.9)

    def test_continuity_survives_resizes_during_intro(self):
        n = 5 * FPS
        sizes = [(81, 31)] * 20 + [(141, 45)] * 20 + [(61, 25)] * 30 + [(101, 35)] * (n + 1)
        a = split_frames(run_new_main(n, sizes, ["--style", "classic"]))
        b = split_frames(run_new_main(n, sizes, ["--style", "classic", "--no-intro"]))
        for i in range(n):
            if i / FPS >= I.SETTLED:
                self.assertEqual(a[i], b[i], "frame %d differs" % i)

    def test_settled_frames_equal_full_bouquet_at_any_time(self):
        for t in (I.SETTLED, 2.85, 2.9, 2.99):
            for cols, rows in ((20, 12), (80, 30), (200, 60)):
                full = render(SCENE, t, cols, rows, [], CLASSIC)
                self.assertEqual(intro_render(t, cols, rows), full, "t=%s %dx%d" % (t, cols, rows))

    def test_intro_ends_at_duration(self):
        intro = I.Intro(SCENE)
        self.assertIsNotNone(intro.frame(I.DURATION - 1e-9, 9))
        self.assertIsNone(intro.frame(I.DURATION, 9))
        self.assertIsNone(intro.frame(100.0, 9))
        self.assertAlmostEqual(I.DURATION, 3.0)

    def test_settled_state_is_final(self):
        st = I.Intro(SCENE).frame(I.SETTLED, 9)
        self.assertEqual(st.points, SCENE.points)
        self.assertTrue(all(s == 1.0 for s in st.head_scale))
        self.assertTrue(all(st.baby_on) and all(st.sparkle_on))
        self.assertIsNone(st.seed)
        self.assertEqual(st.message_chars, 9)
        self.assertEqual(st.signature_color, 238)


class OnlyEverAdds(unittest.TestCase):
    """Sampled every 1/96 s: what has appeared never disappears."""

    @classmethod
    def setUpClass(cls):
        intro = I.Intro(SCENE)
        cls.states = [(k / 96, intro.frame(k / 96, 9)) for k in range(int(I.SETTLED * 96) + 2)]

    def test_points_never_disappear(self):
        last = 0
        for t, st in self.states:
            self.assertGreaterEqual(len(st.points), last, "t=%.3f" % t)
            last = len(st.points)
        self.assertEqual(last, len(SCENE.points))

    def test_heads_open_once_with_subtle_overshoot(self):
        opened = [False] * len(SCENE.flowers)
        peak = 0.0
        for t, st in self.states:
            for i, s in enumerate(st.head_scale):
                if opened[i]:
                    self.assertGreater(s, 0.0, "head %d closed again at t=%.3f" % (i, t))
                opened[i] = opened[i] or s > 0
                peak = max(peak, s)
        self.assertTrue(all(opened))
        self.assertGreater(peak, 1.0)    # there is a bounce...
        self.assertLessEqual(peak, 1.06)  # ...but a very subtle one

    def test_lower_heads_open_first(self):
        first = {}
        for t, st in self.states:
            for i, s in enumerate(st.head_scale):
                if s > 0 and i not in first:
                    first[i] = t
        by_height = sorted(range(len(SCENE.flowers)), key=lambda i: SCENE.flowers[i].pos[1])
        times = [first[i] for i in by_height]
        self.assertEqual(times, sorted(times))

    def test_baby_breath_and_sparkles_never_switch_off(self):
        prev_b = [False] * len(SCENE.babies)
        prev_s = [False] * len(SCENE.sparkles)
        for t, st in self.states:
            self.assertTrue(all(b or not p for b, p in zip(st.baby_on, prev_b)))
            self.assertTrue(all(s or not p for s, p in zip(st.sparkle_on, prev_s)))
            prev_b, prev_s = st.baby_on, st.sparkle_on

    def test_message_is_typed_progressively(self):
        typed = [st.message_chars for _, st in self.states]
        self.assertEqual(typed, sorted(typed))
        self.assertEqual(typed[0], 0)
        self.assertEqual(typed[-1], 9)
        self.assertGreaterEqual(len(set(typed)), 10)  # one step per character

    def test_signature_fades_in_discreetly(self):
        seen = []
        for t, st in self.states:
            c = st.signature_color
            if not seen or seen[-1] != c:
                seen.append(c)
            if t < 2.4:
                self.assertIsNone(c)
        self.assertEqual(seen, [None, 235, 236, 238])

    def test_seed_sparkle_twinkles_then_goes(self):
        chars = []
        for t, st in self.states:
            ch = st.seed[3] if st.seed else None
            if not chars or chars[-1] != ch:
                chars.append(ch)
        self.assertEqual(chars, ["·", "+", "*", "+", "·", None])


class Rendering(unittest.TestCase):
    def test_typing_keeps_the_message_centred(self):
        import re
        ansi = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
        final = ansi.sub("", render(SCENE, 5.0, 80, 30, [], CLASSIC)).split("\n")[-2]
        start = final.index("f")
        for t in (1.75, 1.9, 2.1, 2.3):
            row = ansi.sub("", intro_render(t)).split("\n")[-2]
            if row.strip():
                self.assertEqual(row.index("f"), start, "t=%s" % t)
                self.assertTrue(final.strip().startswith(row.strip()))

    def test_first_frame_is_just_the_seed(self):
        import re
        plain = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", intro_render(0.0))
        self.assertEqual(plain.replace(" ", "").replace("\n", ""), "·")

    def test_uses_only_existing_characters(self):
        allowed = set(" \n.:-=+*%@#o·♥" + Config().message + "Hera.Boy")
        import re
        for t in (0.2, 0.7, 1.1, 1.5, 1.9, 2.5):
            plain = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", intro_render(t))
            self.assertLessEqual(set(plain), allowed, "t=%s" % t)

    def test_no_credit_still_hides_signature(self):
        import re
        f = intro_render(2.7, cfg=Config(style="classic", credit=False))
        self.assertNotIn("Hera.Boy", re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", f))

    def test_reproducible(self):
        self.assertEqual(run_new_main(40, [(81, 31)] * 41, ["--style", "classic"]), run_new_main(40, [(81, 31)] * 41, ["--style", "classic"]))


class Snapshots(unittest.TestCase):
    """Key intro frames, compared byte for byte with stored files.

    After an intentional visual change (e.g. Phase 2), regenerate with
    ``BOUQUET_UPDATE_SNAPSHOTS=1 python3 -m unittest discover -s tests -p test_intro.py`` and
    review them in docs/intro/storyboard.html before committing.
    """

    def test_key_frames(self):
        update = os.environ.get("BOUQUET_UPDATE_SNAPSHOTS") == "1"
        cols, rows = SNAPSHOT_SIZE
        for t in SNAPSHOT_TIMES:
            frame = intro_render(t, cols, rows)
            path = os.path.join(SNAPSHOT_DIR, "intro_t%.1f_%dx%d.ansi" % (t, cols, rows))
            if update:
                os.makedirs(SNAPSHOT_DIR, exist_ok=True)
                with open(path, "w", encoding="utf-8", newline="") as fh:
                    fh.write(frame)
                continue
            with open(path, encoding="utf-8", newline="") as fh:
                self.assertEqual(frame, fh.read(), "snapshot %s differs" % os.path.basename(path))


class AppAndCli(unittest.TestCase):
    def test_intro_is_on_by_default_and_cli_can_disable_it(self):
        self.assertTrue(Config().intro)
        cfg, _ = parse_args([])
        self.assertTrue(cfg.intro)
        cfg, _ = parse_args(["--no-intro"])
        self.assertFalse(cfg.intro)

    def test_config_file_can_disable_it(self):
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "c.json")
        with open(path, "w") as fh:
            json.dump({"intro": False}, fh)
        self.assertFalse(build_config(path).intro)
        with open(path, "w") as fh:
            json.dump({"intro": "no"}, fh)
        with self.assertRaises(Exception):
            build_config(path)

    def test_once_never_shows_the_intro(self):
        outs = []
        for intro in (True, False):
            out = io.StringIO()
            render_once(Config(style="classic", size=(80, 30), seed=1, intro=intro, time=0.5), out)
            outs.append(out.getvalue())
        self.assertEqual(outs[0], outs[1])
        import re
        self.assertIn("for you", re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", outs[0]))

    def test_frames_count_includes_intro_frames(self):
        with pinned_environment(1000, [(81, 31)]) as out:
            run(Config(style="classic", frames=10))
        frames = split_frames(out.getvalue())
        self.assertEqual(len(frames), 10)
        import re
        last = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", frames[-1])
        self.assertNotIn("f", last.split("\n")[-2])  # t = 0.375 s: message not typed yet

    def test_ctrl_c_during_intro_restores_terminal(self):
        with pinned_environment(5, [(81, 31)]) as out:  # 5th sleep = Ctrl+C at ~0.17 s
            run(CLASSIC)
        text = out.getvalue()
        self.assertEqual(len(split_frames(text)), 5)
        self.assertTrue(text.endswith("\033[0m\033[?25h\033[2J\033[H\033[38;5;205m♥\033[0m\n"))


if __name__ == "__main__":
    unittest.main()
