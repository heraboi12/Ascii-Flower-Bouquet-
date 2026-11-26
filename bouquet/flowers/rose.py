"""Rose (H2.4, style "hera"): a round head of petals wound in a spiral.

Drawn like the other heads (a camera-facing shape), with the existing
characters only: the spiral's petal edges use the darker steps of
PETAL_SHADE, the tight centre uses "@" and "o". The outline is round with
five soft lobes. The rose is slightly smaller than the head slot it takes
(ROSE_SCALE) because, unlike a daisy, it has no gaps between petals.
"""

import math

from ..palette import PETAL_SHADE
from . import register

ROSE_SCALE = 0.9      # of the slot radius
SPIRAL_TURNS = 2.6    # petal rows from the centre to the rim
EDGE_WIDTH = 0.2      # share of each spiral turn drawn as a darker petal edge
_TWO_PI = 2 * math.pi


@register("rose")
def draw(head, fx, fy, rx, ry, zt, dim, rot, plot):
    pal = head.petals
    n_shade, n_pal = len(PETAL_SHADE), len(pal)
    rx, ry = rx * ROSE_SCALE, ry * ROSE_SCALE
    for row in range(int(fy - ry) - 1, int(fy + ry) + 2):
        dy = (row + 0.5 - fy) / ry
        for col in range(int(fx - rx) - 1, int(fx + rx) + 2):
            dx = (col + 0.5 - fx) / rx
            s = math.sqrt(dx * dx + dy * dy)
            if s > 1.0:
                continue
            ph = math.atan2(dy, dx)
            reach = 0.86 + 0.14 * abs(math.cos(5 * (ph + rot) / 2)) ** 0.5
            if s > reach:
                continue
            if s < 0.2:  # tight bud at the centre
                b = 0.5 - 0.3 * dx - 0.3 * dy + dim
                b = min(0.999, max(0.0, b))
                plot(col, row, zt + 0.06, "@" if s < 0.11 else "o", pal[int(b * n_pal)])
                continue
            swirl = (s * SPIRAL_TURNS + (ph + rot) / _TWO_PI) % 1.0
            edge = -0.28 if swirl < EDGE_WIDTH else 0.0
            rim = -0.12 if s > reach - 0.12 else 0.0
            b = 0.66 - 0.22 * dx - 0.28 * dy - 0.10 * s + edge + rim + dim
            b = min(0.999, max(0.0, b))
            plot(col, row, zt + 0.05 * (1 - s), PETAL_SHADE[int(b * n_shade)], pal[int(b * n_pal)])
