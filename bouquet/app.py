"""Main loop.

With ``--style classic`` (and ``--no-intro``) the bytes written to stdout
are identical to the original script's, apart from the signature line (see
tests/test_equivalence.py). The default style is ``hera``.
"""

import os
import random
import sys
import time

from . import style as styles
from . import terminal
from .config import Config, use_color
from .intro import Intro
from .math3d import Viewport
from .particles import update_hearts
from .render import render
from .scene import build_scene


def make_rng(cfg):
    """Runtime RNG: the global ``random`` module when unseeded (original
    behaviour), else a private ``random.Random(seed)``."""
    return random if cfg.seed is None else random.Random(cfg.seed)


class Scenes:
    """The bouquet at the density the style wants for the current terminal
    size. Each density step is built once (and its intro thresholds with it);
    the classic style always uses the original scene."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.style = styles.get(cfg.style)
        self._scenes = {}
        self._intros = {}

    def get(self, cols, rows):
        k = styles.density_for(self.style, Viewport(cols, rows).scale)
        if k not in self._scenes:
            self._scenes[k] = build_scene(self.cfg.scene_seed, k, self.style.variety)
        return k, self._scenes[k]

    def intro(self, k):
        if k not in self._intros:
            self._intros[k] = Intro(self._scenes[k])
        return self._intros[k]

    def preload(self, with_intro):
        """Build every density step up front (adaptive styles only), so that
        resizing the terminal never stalls a frame rebuilding the bouquet.
        Costs ~40 ms (Python 3.13) to ~70 ms (3.9) once, before the first frame."""
        if not self.style.adaptive_density:
            return
        for k in (1.0,) + tuple(d for _, d in styles.DENSITY_STEPS):
            if k not in self._scenes:
                self._scenes[k] = build_scene(self.cfg.scene_seed, k, self.style.variety)
            if with_intro:
                self.intro(k)


def render_once(cfg, out=None):
    """Print one frame (no cursor hiding, no screen clearing) and return.
    Always the full bouquet: the intro is never applied here."""
    out = out or sys.stdout
    colored = use_color(cfg)
    hearts = []
    update_hearts(hearts, 0.0, make_rng(cfg), cfg.hearts, spawn_visible=cfg.fixes)
    cols, rows = terminal.grid_size(cfg.size)
    _, scene = Scenes(cfg).get(cols, rows)
    frame = render(scene, cfg.time, cols, rows, hearts, cfg, colored)
    out.write(frame[len(terminal.HOME):] + "\n")
    out.flush()


def run(cfg):
    """Animate until Ctrl+C, SIGTERM/SIGHUP or ``cfg.frames`` frames."""
    terminal.prepare_stdout()
    colored = use_color(cfg)
    if not terminal.is_tty(sys.stdout) and cfg.frames is None:
        sys.stderr.write("bouquet: stdout is not a terminal; try --once or --frames N\n")

    scenes = Scenes(cfg)
    scenes.preload(cfg.intro)
    intro_on = cfg.intro
    rng = make_rng(cfg)
    hearts = []
    frame_time = 1 / cfg.fps
    sys.stdout.write(terminal.HIDE_CURSOR + terminal.CLEAR)
    start = last = time.perf_counter()
    last_size = None
    frames = 0
    try:
        with terminal.exit_on_signals():
            while True:
                now = time.perf_counter()
                dt, last = now - last, now
                cols, rows = terminal.grid_size(cfg.size)
                if (cols, rows) != last_size:
                    sys.stdout.write(terminal.CLEAR)
                    last_size = (cols, rows)
                update_hearts(hearts, dt, rng, cfg.hearts, spawn_visible=cfg.fixes)
                t = now - start
                k, scene = scenes.get(cols, rows)
                intro_frame = scenes.intro(k).frame(t, len(cfg.message)) if intro_on else None
                if intro_frame is None:
                    intro_on = False  # intro over: never evaluated again
                sys.stdout.write(render(scene, t, cols, rows, hearts, cfg, colored, intro_frame))
                sys.stdout.flush()
                frames += 1
                if cfg.frames is not None and frames >= cfg.frames:
                    break
                wait = frame_time - (time.perf_counter() - now)
                if wait > 0:
                    time.sleep(wait)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write(terminal.RESET + terminal.SHOW_CURSOR + terminal.CLEAR + terminal.HOME)
        print("\033[38;5;205m♥\033[0m" if colored else "♥")


def _silence_stdout():
    """Point stdout at /dev/null so Python's final flush cannot raise again."""
    try:
        devnull = os.open(os.devnull, os.O_WRONLY)
        os.dup2(devnull, sys.stdout.fileno())
    except (OSError, ValueError, AttributeError):
        pass


def main(argv=None):
    from .cli import parse_args, print_config

    cfg, args = parse_args(argv)
    try:
        if args.print_config:
            print_config(cfg)
        elif cfg.once:
            terminal.prepare_stdout()
            render_once(cfg)
        else:
            run(cfg)
        sys.stdout.flush()  # small outputs fail here, not at interpreter exit
    except BrokenPipeError:
        # The reader went away (e.g. `bouquet --once | head -1`): stop quietly.
        _silence_stdout()
        sys.exit(0)


__all__ = ["Config", "main", "run", "render_once"]
