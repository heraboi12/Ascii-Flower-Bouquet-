"""Deterministic harness shared by the tests and tools.

Every input that can change a frame is pinned:

* time      -> a simulated clock: ``perf_counter`` returns simulated seconds,
               ``sleep`` advances them (render cost counts as zero);
* terminal  -> ``shutil.get_terminal_size`` returns a scripted size per frame;
* randomness-> the global ``random`` module is seeded (the original uses it
               unseeded for hearts); the scene uses its own fixed seed 21;
* env/io    -> NO_COLOR removed, stdout/stderr captured in memory, and
               ``isatty`` reported as True.
"""

import io
import os
import random
import re
import sys
from contextlib import contextmanager
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from reference.loader import load_reference  # noqa: E402

HEART_SEED = 1234
SIZES = [(20, 12), (80, 30), (120, 40), (200, 60), (300, 90)]


class StopRun(BaseException):
    pass


class FakeTTY(io.StringIO):
    def isatty(self):
        return True


class SimClock:
    def __init__(self, max_sleeps):
        self.now = 1000.0
        self.sleeps = 0
        self.max_sleeps = max_sleeps

    def perf_counter(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps += 1
        if self.sleeps >= self.max_sleeps:
            raise KeyboardInterrupt  # what Ctrl+C does in the real loop
        self.now += seconds


class ScriptedSize:
    """Returns sizes[i] on the i-th call, then keeps the last one."""

    def __init__(self, sizes):
        self.sizes = list(sizes)
        self.calls = 0

    def __call__(self, fallback=(80, 30)):
        # argparse also asks for the terminal width while formatting; those
        # calls must not consume the scripted per-frame sizes.
        if sys._getframe(1).f_globals.get("__name__") == "argparse":
            return os.terminal_size((80, 24))
        s = self.sizes[min(self.calls, len(self.sizes) - 1)]
        self.calls += 1
        return os.terminal_size(s)


@contextmanager
def pinned_environment(frames, sizes):
    """Run a main loop under fully controlled inputs; yields the stdout buffer."""
    clock = SimClock(frames)
    out, err = FakeTTY(), io.StringIO()
    env = {k: v for k, v in os.environ.items() if k != "NO_COLOR"}
    random.seed(HEART_SEED)
    with mock.patch("time.perf_counter", clock.perf_counter), \
            mock.patch("time.sleep", clock.sleep), \
            mock.patch("shutil.get_terminal_size", ScriptedSize(sizes)), \
            mock.patch.dict(os.environ, env, clear=True), \
            mock.patch.object(sys, "stdout", out), \
            mock.patch.object(sys, "stderr", err):
        yield out


def run_original_main(frames, sizes):
    ref = load_reference()
    with pinned_environment(frames, sizes) as out:
        ref.main()
    return out.getvalue()


def run_new_main(frames, sizes, argv=()):
    from bouquet.app import main
    with pinned_environment(frames, sizes) as out:
        main(list(argv))
    return out.getvalue()


ORIGINAL_SIGNATURE = "@alishsharma on tiktok!"
NEW_SIGNATURE = "Hera.Boy"
SIGNATURE_COLOR = 238
# The bottom row of every original frame: centring spaces, the colour escape,
# the (possibly clipped) signature, padding spaces, then RESET.
_SIG_ROW = re.compile(r"\n( *)\x1b\[38;5;238m([^\x1b\n]*)(?=\x1b\[0m)")


def expected_signature_row(cols):
    """Bottom row as the new renderer must encode it for ``cols`` columns."""
    text = NEW_SIGNATURE[:cols]
    start = max(0, (cols - len(NEW_SIGNATURE)) // 2)
    return " " * start + "\033[38;5;%dm" % SIGNATURE_COLOR + text + " " * (cols - start - len(text))


def swap_signature(original_output):
    """Rewrite the original's signature row(s) into the expected ``Hera.Boy``
    row, leaving every other byte untouched. Works on a single frame or on a
    whole main-loop stream. Fails loudly if a row does not look as expected."""
    count = [0]

    def repl(m):
        spaces, rest = m.group(1), m.group(2)
        cols = len(spaces) + len(rest)
        if not ORIGINAL_SIGNATURE.startswith(rest.rstrip(" ")) or not rest.strip():
            raise AssertionError("unexpected signature row: %r" % m.group(0))
        count[0] += 1
        return "\n" + expected_signature_row(cols)

    out = _SIG_ROW.sub(repl, original_output)
    if count[0] == 0:
        raise AssertionError("no signature row found")
    return out


def simulate_frames(render_fn, update_fn, n, dt, t0=0.0):
    """Yield n frames rendered by ``render_fn(t, hearts)`` with hearts advanced
    by ``update_fn(hearts, dt)`` before each frame, like the main loop."""
    hearts = []
    t = t0
    for _ in range(n):
        update_fn(hearts, dt)
        yield t, render_fn(t, hearts)
        t += dt
