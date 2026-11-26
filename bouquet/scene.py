"""Builds the bouquet geometry: a list of shaded 3D points plus flower heads.

Every part is a sampled surface. The builders run in the original order and
draw from the seeded RNG in the original order, so ``build_scene(21)``
reproduces the original bouquet exactly (point order matters too: the depth
buffer keeps the first point on ties).
"""

import math
import random
from typing import List, NamedTuple, Optional, Sequence

from . import palette as P
from .flowers import FlowerHead
from .math3d import add, basis, cross, norm

DEFAULT_SCENE_SEED = 21


class Point(NamedTuple):
    x: float
    y: float
    z: float
    nx: float
    ny: float
    nz: float
    palette: Sequence[int]
    tone: float          # brightness offset (folds, leaf ribs, ...)
    two_sided: bool      # lit from behind too (at 55%)
    char: Optional[str]  # fixed character instead of the shade ramp


class Scene(NamedTuple):
    points: List[Point]
    flowers: List[FlowerHead]
    babies: list    # (x, y, z, phase)
    sparkles: list  # (x, y, z, phase, speed)


# Bouquet layout
DOME_CENTER = (0.0, 0.12, 0.0)
DOME_RADIUS = 0.64
NECK = (0.0, -0.12, 0.0)
N_HEADS = 10
TULIP_SLOTS = (3, 8)


def _head_positions(rnd):
    """Spread heads on a dome with the golden angle; returns (pos, axis)."""
    golden = math.pi * (3 - math.sqrt(5))
    heads = []
    for i in range(N_HEADS):
        el = math.radians(88 - 60 * math.sqrt(i / (N_HEADS - 1)))
        az = i * golden
        d = (math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az))
        pos = add(DOME_CENTER, d, DOME_RADIUS * rnd.uniform(0.92, 1.05))
        heads.append((pos, norm(d)))
    return heads


def _count(base, density):
    """Samples along one direction: the original count at density 1."""
    return base if density == 1.0 else max(2, int(round(base * density)))


def _stem(pts, base, neck, axis, density=1.0):
    n = _count(70, density)
    for j in range(n):
        t = j / (n - 1)
        p = (base[0] + (neck[0] - base[0]) * t, base[1] + (neck[1] - base[1]) * t,
             base[2] + (neck[2] - base[2]) * t)
        pts.append(Point(p[0], p[1], p[2], axis[0], 0.0, axis[2], P.STEM_GREENS, -0.15, True, None))


def _heads_and_stems(pts, rnd, density=1.0, variety=False):
    flowers = []
    disc_i = 0
    tulip_slots = set(TULIP_SLOTS)
    for idx, (pos, axis) in enumerate(_head_positions(rnd)):
        _stem(pts, add(pos, axis, -0.03), NECK, axis, density)
        if idx in tulip_slots:
            n_t = len([k for k in tulip_slots if k < idx])
            flowers.append(FlowerHead(pos, "tulip", P.TULIP_COLORS[n_t % len(P.TULIP_COLORS)],
                                      None, 0, 0.11, rnd.uniform(0, 6.28)))
        else:
            petals, center, n_pet = P.DISC_TYPES[disc_i % len(P.DISC_TYPES)]
            disc_i += 1
            # Argument order matters: radius is drawn before the seed.
            radius = rnd.uniform(0.12, 0.14)
            if variety and idx in P.ROSE_SLOTS:
                # H2.4: a rose in this daisy's place (same position, size,
                # rotation seed and RNG draws; colour from ROSE_SLOTS).
                flowers.append(FlowerHead(pos, "rose", P.ROSE_SLOTS[idx], None, 0,
                                          radius, rnd.uniform(0, 6.28)))
            else:
                flowers.append(FlowerHead(pos, "disc", petals, center, n_pet,
                                          radius, rnd.uniform(0, 6.28)))
    return flowers


def _leaves(pts, density=1.0):
    nt = _count(32, density)
    nw = 5 if density == 1.0 else max(5, int(round(5 * density)))
    for i in range(8):
        a = (i + 0.4) / 8 * 2 * math.pi
        c, s = math.cos(a), math.sin(a)
        base = (0.26 * c, 0.30, 0.26 * s)
        d = norm((c, 0.15, s))
        side = (-s, 0.0, c)
        n = norm(cross(side, d))
        L, W = 0.30, 0.07
        for ti in range(nt):
            t = ti / (nt - 1)
            for wi in range(-nw, nw + 1):
                w = wi / nw
                curl = 0.025 * w * w
                p = (base[0] + d[0] * L * t + side[0] * W * math.sin(math.pi * t) * w + n[0] * curl,
                     base[1] + d[1] * L * t - 0.10 * t * t + n[1] * curl,
                     base[2] + d[2] * L * t + side[2] * W * math.sin(math.pi * t) * w + n[2] * curl)
                rib = -0.25 if wi == 0 else 0.0
                pts.append(Point(p[0], p[1], p[2], n[0], n[1], n[2], P.GREENS, rib, True, None))


# Paper cone
WRAP_Y0, WRAP_Y1, WRAP_R0, WRAP_R1 = -0.20, 0.30, 0.06, 0.36
WRAP_SLOPE = (WRAP_R1 - WRAP_R0) / (WRAP_Y1 - WRAP_Y0)


def _wrap(pts, rnd, density=1.0, seed=DEFAULT_SCENE_SEED):
    y0, y1, r0, r1, k = WRAP_Y0, WRAP_Y1, WRAP_R0, WRAP_R1, WRAP_SLOPE
    jitter = rnd
    if density != 1.0:
        # Draw (and discard) exactly what the original paper draws, so the
        # baby's breath and sparkles built afterwards stay where they were;
        # the denser rings get their jitter from a private generator.
        for i in range(50):
            for _ in range(max(8, int(170 * (r0 + (r1 - r0) * (i / 49))))):
                rnd.random()
        jitter = random.Random(seed * 7919 + 1)
    rings = _count(50, density)
    for i in range(rings):
        t = i / (rings - 1)
        r = r0 + (r1 - r0) * t
        count = max(8, int(170 * r)) if density == 1.0 else max(8, int(170 * r * density))
        for j in range(count):
            ph = (j + jitter.random()) / count * 2 * math.pi
            c, s = math.cos(ph), math.sin(ph)
            y = y0 + (y1 - y0) * t
            if t > 0.9:
                y += 0.03 * math.sin(9 * ph)
            fold = 0.3 * (abs(math.sin(5 * ph)) - 0.6)
            nn = norm((c, -k, s))
            pts.append(Point(r * c, y, r * s, nn[0], nn[1], nn[2], P.PAPER, fold, False, None))


def _stem_ends(pts, density=1.0):
    """The cut stems sticking out below the paper."""
    n = _count(40, density)
    for i in range(7):
        a = i / 7 * 2 * math.pi
        sx, sz = 0.025 * math.cos(a), 0.025 * math.sin(a)
        for j in range(n):
            t = j / (n - 1)
            pts.append(Point(sx * (1 + 1.2 * t), -0.20 - 0.30 * t, sz * (1 + 1.2 * t),
                             math.cos(a), 0.0, math.sin(a), P.STEM_GREENS, -0.1, True, None))


def _ribbon(pts, density=1.0):
    by = -0.12
    br = WRAP_R0 + WRAP_SLOPE * (by - WRAP_Y0) + 0.01
    nb, nl, nt = _count(90, density), _count(70, density), _count(30, density)
    for j in range(nb):
        ph = j / nb * 2 * math.pi
        for dy in (-0.012, 0.0, 0.012):
            pts.append(Point(br * math.cos(ph), by + dy, br * math.sin(ph),
                             math.cos(ph), 0.0, math.sin(ph), P.RIBBON, 0.0, False, None))
    knot = (0.0, by, br + 0.01)
    for side in (-1, 1):
        for j in range(nl):  # bow loops
            a = j / nl * 2 * math.pi
            lx = side * (0.07 + 0.07 * math.cos(a))
            ly = 0.04 * math.sin(a) + 0.02 * (0.07 + 0.07 * math.cos(a)) / 0.14
            for fill in (1.0, 0.7):
                pts.append(Point(knot[0] + lx * fill, knot[1] + ly * fill, knot[2] + 0.01,
                                 side * 0.3, 0.2, 0.93, P.RIBBON, 0.1, True, None))
        for j in range(nt):  # tails
            t = j / (nt - 1)
            pts.append(Point(knot[0] + side * 0.06 * t, knot[1] - 0.15 * t, knot[2] + 0.015,
                             side * 0.2, 0.0, 0.98, P.RIBBON, -0.05 + 0.05 * math.sin(t * 9), True, None))
    for dx in (-0.01, 0.0, 0.01):  # knot
        pts.append(Point(dx, by, knot[2] + 0.02, 0, 0, 1, P.RIBBON, 0.2, True, "@"))


# H2.4 lavender: three slim spikes rising a little above the dome, leaning
# slightly outwards between the flower heads. Deterministic (no RNG), added at
# the end of the point list as one block per spike: stalk, then florets.
LAVENDER_SPIKES = 3
LAVENDER_AZIMUTH = 0.35          # radians; spikes 120 degrees apart
LAVENDER_BASE = (0.20, 0.30)     # radius from the axis, height of the stalk base
LAVENDER_LEAN = 0.35             # outward lean of the stalk direction
LAVENDER_LENGTH = 0.62
LAVENDER_FLOWERING = 0.55        # florets cover the stalk from here to the tip
LAVENDER_STALK_FROM = 0.35       # the stalk is drawn from here up: lower down it is hidden among the flowers
LAVENDER_RADIUS = 0.020          # floret cluster radius at its base (tapers to half)


def lavender_frame(s):
    """Base point, unit direction and (u, v) basis of spike ``s``."""
    a = LAVENDER_AZIMUTH + s * 2 * math.pi / LAVENDER_SPIKES
    c, si = math.cos(a), math.sin(a)
    base = (LAVENDER_BASE[0] * c, LAVENDER_BASE[1], LAVENDER_BASE[0] * si)
    d = norm((LAVENDER_LEAN * c, 1.0, LAVENDER_LEAN * si))
    u, v = basis(d)
    return base, d, u, v


def _lavender(pts, density=1.0):
    n_stalk = _count(24, density)
    n_rings = _count(14, density)
    per_ring = 7
    for s in range(LAVENDER_SPIKES):
        base, d, u, v = lavender_frame(s)
        side = norm(cross(d, (0.0, 0.0, 1.0)) if abs(d[2]) < 0.9 else cross(d, (1.0, 0.0, 0.0)))
        for j in range(n_stalk):
            f = LAVENDER_STALK_FROM + (1.0 - LAVENDER_STALK_FROM) * j / (n_stalk - 1)
            p = add(base, d, LAVENDER_LENGTH * f)
            pts.append(Point(p[0], p[1], p[2], side[0], side[1], side[2], P.LAVENDER_STEM, -0.15, True, None))
        for k in range(n_rings):
            t = LAVENDER_FLOWERING + (1.0 - LAVENDER_FLOWERING) * k / (n_rings - 1)
            r = LAVENDER_RADIUS * (1.0 - 0.5 * (t - LAVENDER_FLOWERING) / (1.0 - LAVENDER_FLOWERING))
            centre = add(base, d, LAVENDER_LENGTH * t)
            for m in range(per_ring):
                ang = 2 * math.pi * m / per_ring + k * 0.9  # twist so florets interleave
                ca, sa = math.cos(ang), math.sin(ang)
                n = (u[0] * ca + v[0] * sa, u[1] * ca + v[1] * sa, u[2] * ca + v[2] * sa)
                p = add(centre, n, r)
                pts.append(Point(p[0], p[1], p[2], n[0], n[1], n[2], P.LAVENDER, -0.05, True, None))


def _babies(rnd):
    babies = []
    for _ in range(90):
        a = rnd.random() * 2 * math.pi
        el = rnd.uniform(0.3, 1.4)
        rr = rnd.uniform(0.40, 0.58)
        babies.append((rr * math.cos(a) * math.cos(el), DOME_CENTER[1] + rr * math.sin(el),
                       rr * math.sin(a) * math.cos(el), rnd.uniform(0, 6.28)))
    return babies


def _sparkles(rnd):
    sparkles = []
    for _ in range(30):
        a = rnd.random() * 2 * math.pi
        rr = rnd.uniform(0.75, 0.95)
        sparkles.append((rr * math.cos(a), rnd.uniform(-0.3, 1.0), rr * math.sin(a),
                         rnd.uniform(0, 6.28), rnd.uniform(1.5, 4.0)))
    return sparkles


def build_scene(seed=DEFAULT_SCENE_SEED, density=1.0, variety=False):
    """Build the bouquet. ``density`` (H2.1) samples the surfaces (stems,
    leaves, paper, ribbon) that many times more finely along each direction;
    flower heads, baby's breath and sparkles are never resampled. ``variety``
    (H2.4) turns two daisies into roses and adds three lavender spikes. At
    density 1.0 without variety the result is exactly the original scene."""
    rnd = random.Random(seed)
    pts = []
    flowers = _heads_and_stems(pts, rnd, density, variety)
    _leaves(pts, density)
    _wrap(pts, rnd, density, seed)
    _stem_ends(pts, density)
    _ribbon(pts, density)
    if variety:
        _lavender(pts, density)
    babies = _babies(rnd)
    sparkles = _sparkles(rnd)
    return Scene(pts, flowers, babies, sparkles)
