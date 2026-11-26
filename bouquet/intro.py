""""Florecer": a ~3 second opening in which the bouquet blooms into place.

The intro only decides *what is visible and how big* at each instant; the
geometry, palette, characters, camera and spin are the normal ones. The
bouquet spins at its normal speed from the first frame, so when the intro
ends nothing jumps: from ``SETTLED`` (2.8 s) on, every element is in its
final state and frames are byte-identical to a run with ``--no-intro``.

Timeline (seconds)::

    0.00-0.80  a seed sparkle at the foot of the stems twinkles  . + * + .
    0.35-2.15  the bouquet grows from the bottom up; points appear in a soft,
               irregular band (per-point jitter) and start dim, using the
               darkest steps of the existing shading ramp
    ~0.9-2.0   each flower head opens as the growth reaches it, with a very
               slight overshoot (~5 %), lower heads first
    ~1.0-2.0   baby's breath lights up as the growth passes through the dome
    1.50-2.50  the sparkle halo switches on, one sparkle at a time
    1.70-2.50  the message is typed letter by letter (no cursor)
    2.40-2.80  the signature fades in through three greys: 235, 236, 238
    3.00       intro over (everything has been final since 2.80)

Everything is a pure function of time, so intro frames are reproducible.
"""

import math

DURATION = 3.0
SETTLED = 2.8  # every element has reached its final state by now

# Seed sparkle: (until, char, colour); drawn at the foot of the stems.
SEED_POS = (0.0, -0.5, 0.0)
SEED_STEPS = ((0.15, "·", 218), (0.30, "+", 225), (0.50, "*", 231), (0.65, "+", 225), (0.80, "·", 218))

# Growth of the surface points.
GROW_START, GROW_END = 0.35, 2.15
LEVEL_MAX = 1.3        # growth level reached at GROW_END (heights are 0..~1)
Y_BOTTOM, Y_TOP = -0.5, 0.76
JITTER = 0.05          # per-point offset of the growth front (organic edge)
EDGE_BAND = 0.10       # fresh points within this band are drawn dimmer
EDGE_DIM = 0.6         # brightness taken off right at the growth front

# Flower heads open when the growth front reaches them.
HEAD_LEAD = 0.12       # start opening slightly before the front arrives
HEAD_SPAN = 0.30       # growth-level span the opening takes
OVERSHOOT = 1.25       # ease-out-back strength (~5 % overshoot)

BABY_DELAY = 0.08      # baby's breath appears just after the front passes
SPARKLE_START, SPARKLE_SPAN = 1.5, 1.0
TYPE_START, TYPE_SPAN = 1.7, 0.8
SIGNATURE_STEPS = ((2.6, 235), (2.8, 236))  # before 2.4: hidden; after 2.8: 238


def _clamp01(x):
    return 0.0 if x < 0.0 else 1.0 if x > 1.0 else x


def smoothstep(u):
    u = _clamp01(u)
    return u * u * (3 - 2 * u)


def ease_out_back(u, s=OVERSHOOT):
    """0 -> 1 with a small overshoot before settling exactly at 1."""
    u = _clamp01(u)
    v = u - 1
    return 1 + (s + 1) * v ** 3 + s * v ** 2


def _hash01(i, salt):
    """Deterministic pseudo-random number in [0, 1) for element ``i``."""
    return ((i * 2654435761 + salt * 40503) % 1000003) / 1000003.0


def _height(y):
    return (y - Y_BOTTOM) / (Y_TOP - Y_BOTTOM)


def growth_level(t):
    return LEVEL_MAX * smoothstep((t - GROW_START) / (GROW_END - GROW_START))


class IntroFrame:
    """What the renderer needs for one intro frame."""

    __slots__ = ("points", "head_scale", "baby_on", "sparkle_on", "seed",
                 "message_chars", "signature_color")

    def __init__(self, points, head_scale, baby_on, sparkle_on, seed, message_chars, signature_color):
        self.points = points                    # visible (possibly dimmed) points, original order
        self.head_scale = head_scale            # per flower head, 0 = hidden
        self.baby_on = baby_on                  # per baby's breath dot
        self.sparkle_on = sparkle_on            # per halo sparkle
        self.seed = seed                        # (x, y, z, char, colour) or None
        self.message_chars = message_chars      # how many message characters are typed
        self.signature_color = signature_color  # None = hidden


class Intro:
    """Precomputes per-element thresholds for a scene; ``frame(t)`` gives the
    state at time ``t`` or ``None`` once the intro is over."""

    def __init__(self, scene, duration=DURATION):
        self.scene = scene
        self.duration = duration
        self.point_th = [max(0.001, _height(p.y) + JITTER * (2 * _hash01(i, 1) - 1))
                         for i, p in enumerate(scene.points)]
        self.head_th = [_height(h.pos[1]) - HEAD_LEAD for h in scene.flowers]
        self.baby_th = [_height(b[1]) + BABY_DELAY + JITTER * _hash01(i, 2)
                        for i, b in enumerate(scene.babies)]
        self.sparkle_t = [SPARKLE_START + SPARKLE_SPAN * _hash01(i, 3)
                          for i in range(len(scene.sparkles))]

    def frame(self, t, message_len):
        if t >= self.duration:
            return None
        level = growth_level(t)

        points = []
        append = points.append
        for p, th in zip(self.scene.points, self.point_th):
            d = level - th
            if d <= 0.0:  # strictly behind the front: nothing shows at t = 0
                continue
            if d < EDGE_BAND:
                p = p._replace(tone=p.tone - EDGE_DIM * (1.0 - d / EDGE_BAND))
            append(p)

        head_scale = [ease_out_back((level - th) / HEAD_SPAN) if level > th else 0.0
                      for th in self.head_th]
        baby_on = [level >= th for th in self.baby_th]
        sparkle_on = [t >= st for st in self.sparkle_t]

        seed = None
        for until, ch, color in SEED_STEPS:
            if t < until:
                seed = SEED_POS + (ch, color)
                break

        typed = int(math.floor(message_len * _clamp01((t - TYPE_START) / TYPE_SPAN)))

        if t < 2.4:
            sig = None
        else:
            sig = 238
            for until, color in SIGNATURE_STEPS:
                if t < until:
                    sig = color
                    break
        return IntroFrame(points, head_scale, baby_on, sparkle_on, seed, typed, sig)
