"""Turns a scene into one ANSI frame.

Pipeline per frame: hearts (far background) -> shaded surface points ->
flower heads (camera-facing billboards) -> baby's breath -> sparkles ->
message and credit rows -> ANSI string. A per-cell depth buffer decides what
is visible; the first write wins on equal depth.
"""

import math
import unicodedata

from . import flowers as flower_registry
from . import palette as P
from .math3d import Viewport, light_direction, make_camera

RESET = "\033[0m"
HOME = "\033[H"
# On-screen signature (bottom row). The original showed "@alishsharma on tiktok!"
# here; attribution to the original author is kept in NOTICE.md and LICENSE.
CREDIT_TEXT = "Hera.Boy"

LX, LY, LZ = light_direction()


def char_width(ch):
    """Terminal cells taken by ``ch``: 2 for wide/fullwidth (CJK, most emoji)."""
    return 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1


def text_width(text):
    return sum(char_width(ch) for ch in text)


def _put_text(chars, colors, row, text, color_at, cols):
    """Centre ``text`` on ``row``. Wide characters take two cells; the second
    cell holds ``""`` so the line keeps its on-screen width."""
    col = max(0, (cols - text_width(text)) // 2)
    for i, ch in enumerate(text):
        w = char_width(ch)
        if col + w > cols:
            break
        chars[row][col] = ch
        colors[row][col] = color_at(i)
        if w == 2:
            chars[row][col + 1] = ""
            colors[row][col + 1] = colors[row][col]
        col += w


def render(scene, t, cols, rows, hearts, cfg, use_color=True):
    """Return the frame for time ``t`` (seconds) as a string starting with HOME."""
    pts, flowers, babies, sparkles = scene
    chars = [[" "] * cols for _ in range(rows)]
    colors = [[0] * cols for _ in range(rows)]
    zbuf = [[-1e9] * cols for _ in range(rows)]

    vp = Viewport(cols, rows)
    view_rows = vp.view_rows
    sx_scale, scale = vp.sx_scale, vp.scale

    ang = t * cfg.spin_speed
    ca, sa = math.cos(ang), math.sin(ang)
    ct, st = math.cos(cfg.tilt), math.sin(cfg.tilt)
    project, project_f = make_camera(vp, ang, cfg.tilt, cfg.cam_dist,
                                     math.floor if cfg.fixes else int)

    def plot(col, row, z, ch, color):
        if 0 <= row < view_rows and 0 <= col < cols and z > zbuf[row][col]:
            zbuf[row][col] = z
            chars[row][col] = ch
            colors[row][col] = color

    # Hearts: behind everything (depth -50), gently swaying sideways.
    for x, y, _, phase, color in hearts:
        col = int((x + 0.015 * math.sin(t * 1.2 + phase)) * cols) % cols
        plot(col, int(y * view_rows), -50, "♥", color)

    # Surface points with Lambert shading. Normals rotate with the bouquet;
    # the light stays fixed relative to the viewer.
    shade, n_shade = P.SHADE, len(P.SHADE)
    for x, y, z, nx, ny, nz, pal, tone, two_sided, override in pts:
        col, row, zt = project(x, y, z)
        nxr = nx * ca - nz * sa
        nzr = nx * sa + nz * ca
        nyt = ny * ct - nzr * st
        nzt = ny * st + nzr * ct
        dot = nxr * LX + nyt * LY + nzt * LZ
        if two_sided and dot < 0:
            dot = -dot * 0.55
        b = 0.25 + 0.75 * max(0.0, dot) + tone
        b = min(0.999, max(0.0, b))
        ch = override or shade[int(b * n_shade)]
        plot(col, row, zt, ch, pal[int(b * len(pal))])

    # Flower heads: flat shapes facing the camera, dimmed when at the back.
    for head in flowers:
        x, y, z = head.pos
        fx, fy, zt, f = project_f(x, y, z)
        rx, ry = head.radius * f * sx_scale, head.radius * f * scale
        dim = -0.4 * (1 - min(1.0, max(0.0, (zt + 0.6) / 1.2)))
        rot = head.seed + ang * 0.7
        flower_registry.get(head.kind)(head, fx, fy, rx, ry, zt, dim, rot, plot)

    # Baby's breath: twinkling dots inside the dome.
    for x, y, z, phase in babies:
        col, row, zt = project(x, y, z)
        star = math.sin(t * 2 + phase) > 0.6
        plot(col, row, zt + 0.02, "*" if star else "·", P.BABY_STAR if star else P.BABY_DOT)

    # Sparkles: a twinkling halo around the bouquet.
    for x, y, z, phase, speed in sparkles:
        col, row, zt = project(x, y, z)
        tw = math.sin(t * speed + phase)
        if tw > 0.85:
            plot(col, row, zt, "*", P.SPARKLE_BRIGHT)
        elif tw > 0.4:
            plot(col, row, zt, "+", P.SPARKLE_MID)
        elif tw > 0.0:
            plot(col, row, zt, "·", P.SPARKLE_DIM)

    # Message with a colour wave, then the signature line.
    shift = int(t * 6)
    msg_colors = P.MSG_COLORS
    _put_text(chars, colors, rows - 2, cfg.message,
              lambda i: msg_colors[(i + shift) % len(msg_colors)], cols)
    if cfg.credit:
        _put_text(chars, colors, rows - 1, CREDIT_TEXT, lambda i: P.CREDIT_COLOR, cols)

    return HOME + encode(chars, colors, use_color) + RESET


def encode(chars, colors, use_color=True):
    """Grid -> text, emitting a colour escape only when the colour changes."""
    lines = []
    for rc, rcol in zip(chars, colors):
        if not use_color:
            lines.append("".join(rc))
            continue
        last = -1
        parts = []
        for ch, color in zip(rc, rcol):
            if ch != " " and color != last:
                last = color
                parts.append("\033[38;5;%dm" % last)
            parts.append(ch)
        lines.append("".join(parts))
    return "\n".join(lines)
