"""Main loop.

With default settings the bytes written to stdout are identical to the
original script's (see tests/test_equivalence.py).
"""

import random
import sys
import time

from . import terminal
from .config import Config, use_color
from .intro import Intro
from .particles import update_hearts
from .render import render
from .scene import build_scene


def make_rng(cfg):
    """Runtime RNG: the global ``random`` module when unseeded (original
    behaviour), else a private ``random.Random(seed)``."""
    return random if cfg.seed is None else random.Random(cfg.seed)


def render_once(cfg, out=None):
    """Print one frame (no cursor hiding, no screen clearing) and return.
    Always the full bouquet: the intro is never applied here."""
    out = out or sys.stdout
    colored = use_color(cfg)
    scene = build_scene(cfg.scene_seed)
    hearts = []
    update_hearts(hearts, 0.0, make_rng(cfg), cfg.hearts, spawn_visible=cfg.fixes)
    cols, rows = terminal.grid_size(cfg.size)
    frame = render(scene, cfg.time, cols, rows, hearts, cfg, colored)
    out.write(frame[len(terminal.HOME):] + "\n")
    out.flush()


def run(cfg):
    """Animate until Ctrl+C, SIGTERM/SIGHUP or ``cfg.frames`` frames."""
    terminal.prepare_stdout()
    colored = use_color(cfg)
    if not terminal.is_tty(sys.stdout) and cfg.frames is None:
        sys.stderr.write("bouquet: stdout is not a terminal; try --once or --frames N\n")

    scene = build_scene(cfg.scene_seed)
    intro = Intro(scene) if cfg.intro else None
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
                intro_frame = intro.frame(t, len(cfg.message)) if intro is not None else None
                if intro_frame is None:
                    intro = None  # intro over: never evaluated again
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


def main(argv=None):
    from .cli import parse_args, print_config

    cfg, args = parse_args(argv)
    if args.print_config:
        print_config(cfg)
    elif cfg.once:
        terminal.prepare_stdout()
        render_once(cfg)
    else:
        run(cfg)


__all__ = ["Config", "main", "run", "render_once"]
