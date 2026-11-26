"""Central configuration: one dataclass, loaded from defaults < file < CLI.

Config files use the same keys as :class:`Config` fields. JSON always works;
TOML works on Python 3.11+ (``tomllib``). Example (``bouquet.toml``)::

    message = "for Ana ♥"
    spin_speed = 0.4
    hearts = 24
    size = "120x40"
"""

import json
import os
from dataclasses import dataclass, fields, replace
from typing import Optional, Tuple

from .scene import DEFAULT_SCENE_SEED
from .style import DEFAULT_STYLE, STYLES

COLOR_MODES = ("auto", "256", "none")
MIN_COLS, MIN_ROWS = 20, 12
# The farthest scene point is ~1.24 units from the pivot; the camera has to
# stay outside the scene or perspective divides by zero / flips.
MIN_CAM_DIST = 1.3


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class Config:
    # Look (defaults = the original constants)
    message: str = "for you ♥"
    spin_speed: float = 0.6
    tilt: float = 0.30
    cam_dist: float = 4.0
    fps: float = 24
    hearts: int = 18
    credit: bool = True
    color: str = "auto"          # auto | 256 | none
    fixes: bool = False          # opt-in fixes that change pixels (see README)
    intro: bool = True           # "Florecer" opening (~3 s); not used by --once
    style: str = DEFAULT_STYLE   # hera (default) | classic (the original look)
    # Reproducibility
    seed: Optional[int] = None   # runtime randomness (hearts); None = unseeded
    scene_seed: int = DEFAULT_SCENE_SEED
    # Run control
    size: Optional[Tuple[int, int]] = None   # force grid size (cols, rows)
    frames: Optional[int] = None             # stop after N frames
    once: bool = False                       # print one frame and exit
    time: float = 0.0                        # animation time for --once

    def validate(self):
        if self.style not in STYLES:
            raise ConfigError("style must be one of %s, got %r" % (", ".join(sorted(STYLES)), self.style))
        if self.color not in COLOR_MODES:
            raise ConfigError("color must be one of %s, got %r" % (", ".join(COLOR_MODES), self.color))
        if not self.fps > 0:
            raise ConfigError("fps must be > 0")
        if self.hearts < 0:
            raise ConfigError("hearts must be >= 0")
        if not self.cam_dist > MIN_CAM_DIST:
            raise ConfigError("cam_dist must be > %s (the camera would be inside the bouquet)" % MIN_CAM_DIST)
        if self.frames is not None and self.frames < 1:
            raise ConfigError("frames must be >= 1")
        if self.size is not None:
            c, r = self.size
            if c < MIN_COLS or r < MIN_ROWS:
                raise ConfigError("size must be at least %dx%d" % (MIN_COLS, MIN_ROWS))
        if any(ord(ch) < 32 or ord(ch) == 127 for ch in self.message):
            raise ConfigError("message must be a single line without control characters")
        return self

    def to_dict(self):
        d = {f.name: getattr(self, f.name) for f in fields(self)}
        if d["size"] is not None:
            d["size"] = "%dx%d" % d["size"]
        return d


_FIELDS = {f.name for f in fields(Config)}
_BOOL = {"credit", "fixes", "once", "intro"}
_NUMBER = {"spin_speed", "tilt", "cam_dist", "fps", "time"}
_INT = {"hearts", "scene_seed", "seed", "frames"}
_STR = {"message", "color", "style"}
_NULLABLE = {"seed", "size", "frames"}


def parse_size(value):
    """'120x40', [120, 40] or (120, 40) -> (120, 40)."""
    if isinstance(value, str):
        parts = value.lower().replace("×", "x").split("x")
        if len(parts) != 2:
            raise ConfigError("size must look like COLSxROWS, e.g. 120x40")
        try:
            return int(parts[0]), int(parts[1])
        except ValueError:
            raise ConfigError("size must look like COLSxROWS, e.g. 120x40")
    if isinstance(value, (list, tuple)) and len(value) == 2 and all(type(v) is int for v in value):
        return int(value[0]), int(value[1])
    raise ConfigError("size must look like COLSxROWS, e.g. 120x40")


def _coerce(name, value):
    """Check a value read from a config file against the field's type."""
    if value is None:
        if name in _NULLABLE:
            return None
        raise ConfigError("%s cannot be null" % name)
    if name == "size":
        return parse_size(value)
    if name in _BOOL and type(value) is not bool:
        raise ConfigError("%s must be true or false" % name)
    if name in _NUMBER and type(value) not in (int, float):
        raise ConfigError("%s must be a number" % name)
    if name in _INT and type(value) is not int:
        raise ConfigError("%s must be an integer" % name)
    if name in _STR and not isinstance(value, str):
        raise ConfigError("%s must be a string" % name)
    return value


def from_mapping(data, base=None):
    """Apply a mapping (from a file) on top of ``base`` (default: defaults)."""
    base = base or Config()
    unknown = sorted(set(data) - _FIELDS)
    if unknown:
        raise ConfigError("unknown config key(s): %s" % ", ".join(unknown))
    return replace(base, **{k: _coerce(k, v) for k, v in data.items()}).validate()


def load_file(path):
    """Read a .json or .toml config file into a dict."""
    ext = os.path.splitext(path)[1].lower()
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as e:
        raise ConfigError("cannot read config file %s: %s" % (path, e.strerror))
    if ext == ".toml":
        try:
            import tomllib
        except ImportError:
            raise ConfigError("TOML config needs Python 3.11+; use a .json file instead")
        try:
            return tomllib.loads(raw.decode("utf-8"))
        except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
            raise ConfigError("invalid TOML in %s: %s" % (path, e))
    if ext == ".json":
        try:
            data = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as e:
            raise ConfigError("invalid JSON in %s: %s" % (path, e))
        if not isinstance(data, dict):
            raise ConfigError("%s must contain a JSON object" % path)
        return data
    raise ConfigError("config file must end in .json or .toml: %s" % path)


def build_config(file_path=None, overrides=None):
    """defaults < config file < overrides (CLI values that were given)."""
    cfg = Config()
    if file_path:
        cfg = from_mapping(load_file(file_path), cfg)
    if overrides:
        cfg = replace(cfg, **overrides)
    return cfg.validate()


def use_color(cfg, environ=None):
    """Resolve ``color`` to on/off. ``auto`` honours NO_COLOR (no-color.org)."""
    environ = os.environ if environ is None else environ
    if cfg.color == "none":
        return False
    if cfg.color == "256":
        return True
    return not environ.get("NO_COLOR")
