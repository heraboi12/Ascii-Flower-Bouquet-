"""Tulip: a cup-shaped silhouette with three petal tips and two seams."""

import math

from ..palette import PETAL_SHADE
from . import register


@register("tulip")
def draw(head, fx, fy, rx, ry, zt, dim, rot, plot):
    pal = head.petals
    n_shade, n_pal = len(PETAL_SHADE), len(pal)
    for row in range(int(fy - ry) - 1, int(fy + ry) + 2):
        dy = (row + 0.5 - fy) / ry
        for col in range(int(fx - rx) - 1, int(fx + rx) + 2):
            dx = (col + 0.5 - fx) / rx
            v = (1 - dy) / 2
            if v < 0 or v > 1:
                continue
            hw = 0.62 * math.sin(math.pi * 0.5 * min(1.0, v * 1.5 + 0.05))
            if hw <= 0 or abs(dx) > hw:
                continue
            xn = dx / hw
            if v > 0.72 + 0.28 * math.cos(1.5 * math.pi * xn) ** 2:
                continue
            seam = -0.25 if abs(abs(xn) - 0.33) < 0.12 and v > 0.3 else 0.0
            b = 0.55 - 0.3 * xn + 0.1 * v + seam + dim
            b = min(0.999, max(0.0, b))
            plot(col, row, zt + 0.03, PETAL_SHADE[int(b * n_shade)], pal[int(b * n_pal)])
