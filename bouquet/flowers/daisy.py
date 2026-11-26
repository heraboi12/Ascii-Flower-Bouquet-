"""Daisy-like disc flower: a polar "rose" of petals around a round centre.

Registered as ``"disc"`` (the original name used by the scene builder).
"""

import math

from ..palette import PETAL_SHADE
from . import register


@register("disc")
def draw(head, fx, fy, rx, ry, zt, dim, rot, plot):
    pal, cpal, n_pet = head.petals, head.center, head.n_petals
    n_shade, n_pal, n_cpal = len(PETAL_SHADE), len(pal), len(cpal)
    for row in range(int(fy - ry) - 1, int(fy + ry) + 2):
        dy = (row + 0.5 - fy) / ry
        for col in range(int(fx - rx) - 1, int(fx + rx) + 2):
            dx = (col + 0.5 - fx) / rx
            s = math.sqrt(dx * dx + dy * dy)
            if s > 1.0:
                continue
            if s < 0.3:
                b = 0.55 - 0.35 * dx - 0.35 * dy + dim
                b = min(0.999, max(0.0, b))
                plot(col, row, zt + 0.06, "@" if s < 0.17 else "o", cpal[int(b * n_cpal)])
                continue
            ph = math.atan2(dy, dx)
            reach = 0.32 + 0.68 * abs(math.cos(n_pet * (ph + rot) / 2)) ** 0.7
            if s > reach:
                continue
            edge = -0.22 if s > reach - 0.14 else 0.0
            b = 0.62 - 0.22 * dx - 0.28 * dy + 0.12 * s + edge + dim
            b = min(0.999, max(0.0, b))
            plot(col, row, zt + 0.04 * (1 - s), PETAL_SHADE[int(b * n_shade)], pal[int(b * n_pal)])
