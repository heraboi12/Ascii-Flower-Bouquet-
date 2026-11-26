"""Terminal setup, size and clean shutdown."""

import os
import shutil
import signal
import sys
from contextlib import contextmanager

HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"
CLEAR = "\033[2J"
HOME = "\033[H"
RESET = "\033[0m"


def prepare_stdout():
    """Enable ANSI on Windows consoles and make stdout UTF-8."""
    if os.name == "nt":
        os.system("")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def grid_size(forced=None):
    """Render grid (cols, rows). One column and row are kept free so the
    terminal never scrolls; minimum 20x12 like the original."""
    if forced is not None:
        return forced
    size = shutil.get_terminal_size((80, 30))
    return max(20, size.columns - 1), max(12, size.lines - 1)


def is_tty(stream):
    try:
        return stream.isatty()
    except Exception:
        return False


@contextmanager
def exit_on_signals():
    """Turn SIGTERM/SIGHUP into KeyboardInterrupt so the terminal is restored
    (cursor shown, colours reset) instead of being left hidden. Previous
    handlers are restored on exit. No-op outside the main thread."""
    previous = {}

    def handler(signum, frame):
        raise KeyboardInterrupt

    for name in ("SIGTERM", "SIGHUP"):
        sig = getattr(signal, name, None)
        if sig is None:
            continue
        try:
            previous[sig] = signal.signal(sig, handler)
        except (ValueError, OSError):  # not main thread / unsupported
            pass
    try:
        yield
    finally:
        for sig, old in previous.items():
            try:
                signal.signal(sig, old)
            except (ValueError, OSError):
                pass
