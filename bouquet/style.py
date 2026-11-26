"""Visual styles.

``classic``  the Phase 1.5 look, byte for byte (default for now).
``hera``     the Phase 2 look in progress:
             H2.1 «Nitidez»: adaptive surface density, gap fill, floor() rounding;
             H2.2 «Profundidad»: depth fog on surfaces, lighter ribbon;
             H2.3 «Movimiento»: light breeze sway and petal breathing;
             H2.4 «Variedad»: two roses and three lavender spikes.

A style is a set of parameters, not a second engine: the renderer and the
scene builder read these switches.
"""

from typing import NamedTuple


class Style(NamedTuple):
    name: str
    adaptive_density: bool   # sample surfaces more finely on large terminals
    gap_fill: bool           # fill single-cell holes inside a surface
    floor_rounding: bool     # floor() instead of int() when projecting
    depth_fog: bool = False      # H2.2: surfaces dim with distance (needs gap_fill's render path)
    light_ribbon: bool = False   # H2.2: ribbon tops out at "%", the knot keeps its "@"
    sway: bool = False           # H2.3: heads (and their stems) drift in a light breeze
    breathing: bool = False      # H2.3: head radius varies by at most 3 %
    variety: bool = False        # H2.4: roses in two daisy slots, three lavender spikes


CLASSIC = Style("classic", adaptive_density=False, gap_fill=False, floor_rounding=False)
HERA = Style("hera", adaptive_density=True, gap_fill=True, floor_rounding=True,
             depth_fog=True, light_ribbon=True, sway=True, breathing=True, variety=True)

STYLES = {s.name: s for s in (CLASSIC, HERA)}
DEFAULT_STYLE = "classic"   # not switched to "hera" until every Phase 2 milestone is approved

# Density policy (H2.1, approved table): thresholds on the viewport scale
# (math3d.Viewport.scale), each halfway between two evaluated sizes:
#   80x30 (17.9) x1 | 120x40 (24.8) x1 | 160x50 (31.7) x1.25 | 200x60 (38.6) x1.25
#   240x70 (45.5) x1.5 | 300x90 (59.3) x1.75 | anything larger x1.75 (cap)
DENSITY_STEPS = ((28.3, 1.25), (42.1, 1.5), (52.4, 1.75))


def get(name):
    return STYLES[name]


def density_for(style, scale):
    """Surface density for a viewport ``scale`` (see math3d.Viewport)."""
    if not style.adaptive_density:
        return 1.0
    k = 1.0
    for threshold, density in DENSITY_STEPS:
        if scale >= threshold:
            k = density
    return k
