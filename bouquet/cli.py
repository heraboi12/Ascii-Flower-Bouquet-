"""Command line interface."""

import argparse
import json
import sys

from . import __version__
from .config import COLOR_MODES, ConfigError, build_config, parse_size
from .style import STYLES


def _size(value):
    try:
        return parse_size(value)
    except ConfigError as e:
        raise argparse.ArgumentTypeError(str(e))


def build_parser():
    p = argparse.ArgumentParser(
        prog="bouquet",
        description="A spinning 3D flower bouquet in your terminal. Ctrl+C to quit.",
        epilog="Precedence: built-in defaults < --config file < command line options.",
    )
    look = p.add_argument_group("look")
    look.add_argument("-m", "--message", help='text under the bouquet (default: "for you ♥")')
    look.add_argument("--speed", dest="spin_speed", type=float, help="spin speed in rad/s (default 0.6)")
    look.add_argument("--tilt", type=float, help="camera tilt in radians (default 0.30)")
    look.add_argument("--distance", dest="cam_dist", type=float,
                      help="camera distance, lower = stronger perspective (default 4.0, must be > 1.3)")
    look.add_argument("--hearts", type=int, help="number of floating hearts (default 18)")
    look.add_argument("--color", choices=COLOR_MODES,
                      help="auto (default; honours NO_COLOR), 256 or none")
    look.add_argument("--no-credit", dest="credit", action="store_const", const=False,
                      help="hide the on-screen signature line (credits stay in NOTICE.md)")
    look.add_argument("--style", choices=sorted(STYLES),
                      help="hera (default: depth, a light breeze, roses and lavender) or classic (the original look)")
    look.add_argument("--no-intro", dest="intro", action="store_const", const=False,
                      help="skip the ~3 s blooming intro and start with the full bouquet")
    look.add_argument("--fixes", action="store_const", const=True,
                      help="enable fixes that slightly change the picture (see README)")

    run = p.add_argument_group("run")
    run.add_argument("--fps", type=float, help="frames per second (default 24)")
    run.add_argument("--seed", type=int, help="seed for runtime randomness (hearts)")
    run.add_argument("--scene-seed", dest="scene_seed", type=int, help="seed for the bouquet layout (default 21)")
    run.add_argument("--size", type=_size, metavar="COLSxROWS", help="force the grid size, e.g. 120x40")
    run.add_argument("--frames", type=int, help="stop after N frames")
    run.add_argument("--once", action="store_const", const=True, help="print a single frame and exit")
    run.add_argument("--time", type=float, help="animation time in seconds for --once (default 0)")
    run.add_argument("--config", metavar="FILE", help="load settings from a .json or .toml file")
    run.add_argument("--print-config", action="store_true", help="print the effective settings as JSON and exit")
    p.add_argument("--version", action="version", version="%(prog)s " + __version__)
    return p


_NOT_CONFIG = {"config", "print_config"}


def parse_args(argv=None):
    """Return ``(config, args)``. Exits with status 2 on invalid settings."""
    parser = build_parser()
    args = parser.parse_args(argv)
    overrides = {k: v for k, v in vars(args).items() if v is not None and k not in _NOT_CONFIG}
    try:
        cfg = build_config(args.config, overrides)
    except ConfigError as e:
        parser.error(str(e))
    return cfg, args


def print_config(cfg, stream=None):
    stream = stream or sys.stdout
    stream.write(json.dumps(cfg.to_dict(), indent=2, ensure_ascii=False) + "\n")
