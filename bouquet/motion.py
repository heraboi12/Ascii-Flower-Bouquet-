"""H2.3 «Movimiento»: a light breeze (sway) and petal breathing.

Everything is a pure function of time, so frames stay reproducible.

Sway
    Each flower head drifts on a small horizontal ellipse, as if a light
    breeze passed through the bouquet. Every head has its own period
    (3.2-4.8 s) and phase, so the bouquet never moves in lockstep. The world
    amplitude is chosen per viewport so that the on-screen displacement never
    exceeds SWAY_CELLS (< 1 cell) at any terminal size. The stem follows its
    head with a weight that grows towards the head (quadratic bend), so the
    base inside the paper stays put.

Breathing
    Each head's radius varies by at most BREATH (2.8 %) with its own slow
    period (4.5-6.5 s). Only the size changes: shape and petal count stay the
    same. 2.8 % leaves room for the tiny perspective change caused by the
    breeze moving a head back and forth, so the visible size never changes by
    more than 3 %.

Both start after the «Florecer» intro and fade in smoothly (MOTION_START to
MOTION_START + MOTION_FADE), so the intro is exactly as before and there is
no jump when the movement begins.
"""

import math

MOTION_START = 3.0      # end of the intro
MOTION_FADE = 2.0       # seconds to reach full amplitude
SWAY_CELLS = 0.85       # max on-screen displacement of a head, in cells
SWAY_PERIOD = (3.2, 4.8)
BREATH = 0.028          # +-2.8 % radius (visible size, with sway perspective, <= 3 %)
BREATH_PERIOD = (4.5, 6.5)
_PERSPECTIVE_MAX = 1.25  # upper bound of the perspective factor for head positions
_TWO_PI = 2 * math.pi


def _hash01(i, salt):
    return ((i * 2654435761 + salt * 40503) % 1000003) / 1000003.0


def envelope(t):
    """0 until MOTION_START, then a smoothstep up to 1."""
    u = (t - MOTION_START) / MOTION_FADE
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    return u * u * (3 - 2 * u)


def sway_unit(i, t):
    """Unit-amplitude breeze offset (dx, dz) of head ``i`` at time ``t``;
    |dx| + |dz| <= 1."""
    period = SWAY_PERIOD[0] + (SWAY_PERIOD[1] - SWAY_PERIOD[0]) * _hash01(i, 11)
    phase = _TWO_PI * _hash01(i, 12)
    w = _TWO_PI / period
    return 0.7 * math.sin(w * t + phase), 0.3 * math.sin(w * 0.73 * t + phase * 1.7)


def sway_amplitude(sx_scale):
    """World amplitude so that the on-screen offset stays <= SWAY_CELLS."""
    return SWAY_CELLS / (sx_scale * _PERSPECTIVE_MAX)


def breath(i, t):
    """Radius factor of head ``i`` (1 +- BREATH, before the envelope)."""
    period = BREATH_PERIOD[0] + (BREATH_PERIOD[1] - BREATH_PERIOD[0]) * _hash01(i, 21)
    return BREATH * math.sin(_TWO_PI / period * t + _TWO_PI * _hash01(i, 22))


def stem_layout(scene, stem_palette):
    """(stem points per head, total) for a scene whose points start with one
    contiguous stem per head (as built by scene.build_scene)."""
    total = 0
    for p in scene.points:
        if p.palette is not stem_palette:
            break
        total += 1
    heads = len(scene.flowers)
    if not heads or total % heads:
        return 0, 0
    return total // heads, total


def swayed_points(points, per_head, total, offsets):
    """Points with every stem bent towards its head's offset. The stem runs
    from the head (j = 0) to the neck (j = per_head - 1); weight (1 - j/(n-1))^2."""
    out = []
    append = out.append
    last = per_head - 1
    for idx in range(total):
        i, j = divmod(idx, per_head)
        ox, oz = offsets[i]
        w = 1.0 - j / last
        w *= w
        x, y, z, nx, ny, nz, pal, tone, two_sided, char = points[idx]
        append((x + ox * w, y, z + oz * w, nx, ny, nz, pal, tone, two_sided, char))
    out.extend(points[total:])
    return out


def lavender_layout(scene, palettes):
    """(start, points per spike) of the trailing lavender block (H2.4), whose
    points use one of ``palettes``; (0, 0) when the scene has none."""
    pts = scene.points
    start = len(pts)
    while start > 0 and any(pts[start - 1].palette is p for p in palettes):
        start -= 1
    n = len(pts) - start
    return (start, n) if n else (0, 0)


def swayed_lavender(points, start, block, spikes, offsets, base_y, height):
    """Bend each lavender spike towards its breeze offset; the weight grows
    with height above the stalk base (quadratic), so the base stays put."""
    out = list(points[:start])
    per = block // spikes
    for idx in range(start, start + block):
        x, y, z, nx, ny, nz, pal, tone, two_sided, char = points[idx]
        ox, oz = offsets[min((idx - start) // per, spikes - 1)]
        w = (y - base_y) / height
        w = 0.0 if w < 0.0 else (1.0 if w > 1.0 else w)
        w *= w
        out.append((x + ox * w, y, z + oz * w, nx, ny, nz, pal, tone, two_sided, char))
    out.extend(points[start + block:])
    return out

