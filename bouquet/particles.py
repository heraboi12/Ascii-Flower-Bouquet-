"""Floating hearts in the background.

A heart is ``[x, y, speed, phase, color]`` in screen fractions: ``x`` across,
``y`` down (1.0 = bottom). Hearts rise (``y`` decreases) and respawn at the
bottom when they leave the top.

All randomness comes from ``rng``: the ``random`` module itself (original,
unseeded behaviour) or a ``random.Random(seed)``, which yields the same
sequence as ``random.seed(seed)``.
"""

from .palette import HEART_COLORS


def update_hearts(hearts, dt, rng, count, colors=HEART_COLORS, spawn_visible=False):
    """Top up ``hearts`` to ``count`` and advance them by ``dt`` seconds.

    The original spawns new hearts at ``y`` in [1, 2), i.e. below the screen,
    so none are visible for the first seconds. ``spawn_visible`` (part of
    ``--fixes``) spawns the initial ones across the screen instead.
    """
    while len(hearts) < count:
        if spawn_visible:
            hearts.append([rng.random(), rng.random(), rng.uniform(0.03, 0.08),
                           rng.uniform(0, 6.28), rng.choice(colors)])
        else:
            hearts.append([rng.random(), 1.0 + rng.random(), rng.uniform(0.03, 0.08),
                           rng.uniform(0, 6.28), rng.choice(colors)])
    if len(hearts) > count:
        del hearts[count:]
    for h in hearts:
        h[1] -= h[2] * dt
        if h[1] < 0:
            h[0], h[1], h[4] = rng.random(), 1.0, rng.choice(colors)
