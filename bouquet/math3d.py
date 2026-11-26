"""Small vector helpers, the light direction and the camera projection.

Formulas and evaluation order are kept exactly as in the original script so
that frames stay byte-identical (floating point is order-sensitive).
"""

import math


def norm(v):
    m = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2) or 1.0
    return (v[0] / m, v[1] / m, v[2] / m)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def basis(axis):
    """Two unit vectors perpendicular to ``axis`` (and to each other)."""
    helper = (0.0, 1.0, 0.0) if abs(axis[1]) < 0.9 else (1.0, 0.0, 0.0)
    u = norm(cross(helper, axis))
    return u, cross(axis, u)


def add(p, d, k):
    return (p[0] + d[0] * k, p[1] + d[1] * k, p[2] + d[2] * k)


def light_direction(v=(-0.45, 0.6, 0.66)):
    """Normalised light vector, in view space (it does not spin with the bouquet)."""
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


# Height the bouquet spins and tilts around.
PIVOT_Y = 0.2


class Viewport:
    """Screen layout for a ``cols`` x ``rows`` grid.

    The last two rows are reserved for the message and the credit line. Terminal
    cells are about twice as tall as wide, hence ``sx_scale = 2 * scale``.
    """

    __slots__ = ("cols", "rows", "view_rows", "scale", "sx_scale", "cx", "cy")

    def __init__(self, cols, rows):
        self.cols = cols
        self.rows = rows
        self.view_rows = rows - 2
        self.scale = max(1.0, min((self.view_rows - 2) / 1.45, (cols - 2) / 2.7))
        self.sx_scale = self.scale * 2.0
        self.cx = cols / 2
        self.cy = 1 + 0.78 * self.scale


def make_camera(vp, angle, tilt, cam_dist, to_int=int):
    """Return ``(project, project_f)`` closures for one frame.

    ``project`` gives integer cell coordinates plus depth; ``project_f`` gives
    float coordinates plus depth and the perspective factor. ``to_int`` is
    ``int`` (original truncation) or ``math.floor`` (``--fixes``).
    """
    ca, sa = math.cos(angle), math.sin(angle)
    ct, st = math.cos(tilt), math.sin(tilt)
    cx, cy, scale, sx_scale = vp.cx, vp.cy, vp.scale, vp.sx_scale

    def project(x, y, z):
        xr = x * ca - z * sa
        zr = x * sa + z * ca
        yp = y - PIVOT_Y
        yt = yp * ct - zr * st
        zt = yp * st + zr * ct
        f = cam_dist / (cam_dist - zt)
        return to_int(cx + xr * f * sx_scale), to_int(cy - yt * f * scale), zt

    def project_f(x, y, z):
        xr = x * ca - z * sa
        zr = x * sa + z * ca
        yp = y - PIVOT_Y
        yt = yp * ct - zr * st
        zt = yp * st + zr * ct
        f = cam_dist / (cam_dist - zt)
        return cx + xr * f * sx_scale, cy - yt * f * scale, zt, f

    return project, project_f
