"""Turns a scene into one ANSI frame.

Pipeline per frame: hearts (far background) -> shaded surface points ->
[gap fill, "hera" style] -> flower heads (camera-facing billboards) ->
baby's breath -> sparkles -> message and credit rows -> ANSI string. A
per-cell depth buffer decides what is visible; the first write wins on equal
depth.
"""

import math
import unicodedata

from . import flowers as flower_registry
from . import motion
from . import palette as P
from . import style as styles
from .math3d import PIVOT_Y, Viewport, light_direction, make_camera
from .scene import LAVENDER_BASE, LAVENDER_LEAN, LAVENDER_LENGTH, LAVENDER_SPIKES

LAVENDER_HEIGHT = LAVENDER_LENGTH / (1.0 + LAVENDER_LEAN ** 2) ** 0.5  # vertical extent of a spike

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


def _put_text(chars, colors, row, text, color_at, cols, limit=None):
    """Centre ``text`` on ``row``. Wide characters take two cells; the second
    cell holds ``""`` so the line keeps its on-screen width. ``limit`` draws
    only the first characters while keeping the full text's centring (used to
    type the message during the intro without it sliding sideways)."""
    col = max(0, (cols - text_width(text)) // 2)
    for i, ch in enumerate(text if limit is None else text[:limit]):
        w = char_width(ch)
        if col + w > cols:
            break
        chars[row][col] = ch
        colors[row][col] = color_at(i)
        if w == 2:
            chars[row][col + 1] = ""
            colors[row][col + 1] = colors[row][col]
        col += w


def render(scene, t, cols, rows, hearts, cfg, use_color=True, intro=None):
    """Return the frame for time ``t`` (seconds) as a string starting with HOME.

    ``intro`` is an :class:`bouquet.intro.IntroFrame` while the opening plays;
    ``None`` draws the full bouquet.
    """
    pts, flowers, babies, sparkles = scene
    if intro is not None:
        pts = intro.points
    chars = [[" "] * cols for _ in range(rows)]
    colors = [[0] * cols for _ in range(rows)]
    zbuf = [[-1e9] * cols for _ in range(rows)]

    vp = Viewport(cols, rows)
    view_rows = vp.view_rows
    sx_scale, scale = vp.sx_scale, vp.scale

    style = styles.get(cfg.style)
    to_int = math.floor if (cfg.fixes or style.floor_rounding) else int
    ang = t * cfg.spin_speed
    ca, sa = math.cos(ang), math.sin(ang)
    ct, st = math.cos(cfg.tilt), math.sin(cfg.tilt)
    project, project_f = make_camera(vp, ang, cfg.tilt, cfg.cam_dist, to_int)

    def plot(col, row, z, ch, color):
        if 0 <= row < view_rows and 0 <= col < cols and z > zbuf[row][col]:
            zbuf[row][col] = z
            chars[row][col] = ch
            colors[row][col] = color

    # H2.3 motion (hera, after the intro): breeze offsets per head, stems bent
    # to follow, and petal breathing. Off during the intro and in classic.
    env = motion.envelope(t) if (intro is None and (style.sway or style.breathing)) else 0.0
    offsets = None
    if env > 0.0 and style.sway:
        amp = motion.sway_amplitude(sx_scale) * env
        offsets = []
        for i in range(len(flowers)):
            ux, uz = motion.sway_unit(i, t)
            offsets.append((ux * amp, uz * amp))
        per_head, total = _stem_layout(scene)
        if per_head > 1:
            pts = motion.swayed_points(pts, per_head, total, offsets)
        if style.variety:  # H2.4: lavender spikes sway too, each with its own phase
            start, block = _lavender_layout(scene)
            if block:
                lav = []
                for s_ in range(LAVENDER_SPIKES):
                    ux, uz = motion.sway_unit(len(flowers) + s_, t)
                    lav.append((ux * amp, uz * amp))
                pts = motion.swayed_lavender(pts, start, block, LAVENDER_SPIKES, lav,
                                             LAVENDER_BASE[1], LAVENDER_HEIGHT)

    # Hearts: behind everything (depth -50), gently swaying sideways.
    for x, y, _, phase, color in hearts:
        col = int((x + 0.015 * math.sin(t * 1.2 + phase)) * cols) % cols
        plot(col, int(y * view_rows), -50, "♥", color)

    # Surface points with Lambert shading. Normals rotate with the bouquet;
    # the light stays fixed relative to the viewer.
    shade, n_shade = P.SHADE, len(P.SHADE)
    if style.gap_fill:
        _surfaces_with_gap_fill(pts, vp, ca, sa, ct, st, cfg.cam_dist, to_int, chars, colors, zbuf,
                                style.depth_fog, style.light_ribbon)
        pts = ()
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
    for i, head in enumerate(flowers):
        radius = head.radius
        if intro is not None:
            if intro.head_scale[i] <= 0.0:
                continue
            radius *= intro.head_scale[i]
        if env > 0.0 and style.breathing:
            radius *= 1.0 + env * motion.breath(i, t)
        x, y, z = head.pos
        if offsets is not None:
            x += offsets[i][0]
            z += offsets[i][1]
        fx, fy, zt, f = project_f(x, y, z)
        rx, ry = radius * f * sx_scale, radius * f * scale
        dim = -0.4 * (1 - min(1.0, max(0.0, (zt + 0.6) / 1.2)))
        rot = head.seed + ang * 0.7
        flower_registry.get(head.kind)(head, fx, fy, rx, ry, zt, dim, rot, plot)

    # Baby's breath: twinkling dots inside the dome.
    for i, (x, y, z, phase) in enumerate(babies):
        if intro is not None and not intro.baby_on[i]:
            continue
        col, row, zt = project(x, y, z)
        star = math.sin(t * 2 + phase) > 0.6
        plot(col, row, zt + 0.02, "*" if star else "·", P.BABY_STAR if star else P.BABY_DOT)

    # Sparkles: a twinkling halo around the bouquet.
    for i, (x, y, z, phase, speed) in enumerate(sparkles):
        if intro is not None and not intro.sparkle_on[i]:
            continue
        col, row, zt = project(x, y, z)
        tw = math.sin(t * speed + phase)
        if tw > 0.85:
            plot(col, row, zt, "*", P.SPARKLE_BRIGHT)
        elif tw > 0.4:
            plot(col, row, zt, "+", P.SPARKLE_MID)
        elif tw > 0.0:
            plot(col, row, zt, "·", P.SPARKLE_DIM)

    # Intro seed sparkle at the foot of the stems, drawn on top.
    if intro is not None and intro.seed is not None:
        x, y, z, ch, color = intro.seed
        col, row, _ = project(x, y, z)
        plot(col, row, 1e9, ch, color)

    # Message with a colour wave, then the signature line.
    shift = int(t * 6)
    msg_colors = P.MSG_COLORS
    _put_text(chars, colors, rows - 2, cfg.message,
              lambda i: msg_colors[(i + shift) % len(msg_colors)], cols,
              None if intro is None else intro.message_chars)
    if cfg.credit:
        sig_color = P.CREDIT_COLOR if intro is None else intro.signature_color
        if sig_color is not None:
            _put_text(chars, colors, rows - 1, CREDIT_TEXT, lambda i: sig_color, cols)

    return HOME + encode(chars, colors, use_color) + RESET


# H2.1 gap fill: an empty cell between two cells of the same surface (left and
# right, top and bottom, or either diagonal) at a similar depth takes their
# look one touch darker. Stems (STEM_GREENS) and fixed characters never seed a
# fill, so thin lines stay separate. Runs before flowers, text and particles,
# which therefore are never touched.
FILL_DEPTH = 0.12
FILL_DARKEN = 0.08

# H2.2 depth fog: surfaces lose up to FOG_MAX of brightness with distance
# (< 2 steps of the 8-step ramp; the colour follows within the same palette),
# eased with a smoothstep from FOG_NEAR (front quarter of the surface depth
# range -0.50 .. 0.54, untouched) to FOG_FAR. The darkest character is still
# ".", so nothing disappears. Filled cells inherit it from their neighbours.
FOG_NEAR = 0.28
FOG_FAR = -0.50
FOG_MAX = 0.20

# H2.2 lighter ribbon: ribbon points get a slightly lower tone and their
# brightness is capped so they top out at "%"; the knot keeps its fixed "@".
RIBBON_TONE = -0.08
RIBBON_CAP = 0.86


def fog_amount(zt):
    """Brightness removed by the depth fog at view depth ``zt``."""
    if zt >= FOG_NEAR:
        return 0.0
    u = min(1.0, (FOG_NEAR - zt) / (FOG_NEAR - FOG_FAR))
    return FOG_MAX * u * u * (3 - 2 * u)


def _surfaces_with_gap_fill(pts, vp, ca, sa, ct, st, cam_dist, to_int, chars, colors, zbuf,
                            depth_fog=False, light_ribbon=False):
    cols, view_rows = vp.cols, vp.view_rows
    cx, cy, scale, sx_scale = vp.cx, vp.cy, vp.scale, vp.sx_scale
    shade, n_shade = P.SHADE, len(P.SHADE)
    no_fill, ribbon = P.STEM_GREENS, P.RIBBON
    lav, lav_stem = P.LAVENDER, P.LAVENDER_STEM  # H2.4: lavender keeps its floret texture
    fog_inv = 1.0 / (FOG_NEAR - FOG_FAR)
    surf = [[None] * cols for _ in range(view_rows)]
    bri = [[0.0] * cols for _ in range(view_rows)]
    r0, r1, c0, c1 = view_rows, -1, cols, -1
    for x, y, z, nx, ny, nz, pal, tone, two_sided, override in pts:
        # Same projection as math3d.make_camera, inlined (hot loop). This path
        # always rounds with floor(): for v >= 0 floor(v) == int(v), and any
        # v < 0 is off screen either way, so int() after the sign test is exact.
        zr = x * sa + z * ca
        yp = y - PIVOT_Y
        zt = yp * st + zr * ct
        f = cam_dist / (cam_dist - zt)
        v = cy - (yp * ct - zr * st) * f * scale
        if v < 0.0:
            continue
        row = int(v)
        if row >= view_rows:
            continue
        v = cx + (x * ca - z * sa) * f * sx_scale
        if v < 0.0:
            continue
        col = int(v)
        if col >= cols:
            continue
        zrow = zbuf[row]
        if zt <= zrow[col]:
            continue  # hidden: skip the shading work
        nzr = nx * sa + nz * ca
        dot = (nx * ca - nz * sa) * LX + (ny * ct - nzr * st) * LY + (ny * st + nzr * ct) * LZ
        if dot < 0.0:
            dot = -dot * 0.55 if two_sided else 0.0
        lighter = light_ribbon and pal is ribbon and not override
        if lighter:
            tone += RIBBON_TONE
        b = 0.25 + 0.75 * dot + tone
        if depth_fog and zt < FOG_NEAR:
            u = (FOG_NEAR - zt) * fog_inv  # fog_amount(), inlined
            if u > 1.0:
                u = 1.0
            b -= FOG_MAX * u * u * (3 - 2 * u)
        if b > 0.999:
            b = 0.999
        elif b < 0.0:
            b = 0.0
        if lighter and b > RIBBON_CAP:
            b = RIBBON_CAP
        zrow[col] = zt
        chars[row][col] = override or shade[int(b * n_shade)]
        colors[row][col] = pal[int(b * len(pal))]
        surf[row][col] = None if (override or pal is no_fill or pal is lav or pal is lav_stem) else pal
        bri[row][col] = b
        if row < r0:
            r0 = row
        if row > r1:
            r1 = row
        if col < c0:
            c0 = col
        if col > c1:
            c1 = col
    if r1 < 0:
        return
    fills = []
    for r in range(max(1, r0), min(view_rows - 1, r1 + 1)):
        zr_, zu, zd = zbuf[r], zbuf[r - 1], zbuf[r + 1]
        sr, su, sd = surf[r], surf[r - 1], surf[r + 1]
        for c in range(max(1, c0), min(cols - 1, c1 + 1)):
            if zr_[c] > -10:  # occupied (hearts sit at -50 and may be covered)
                continue
            pal = sr[c - 1]
            if pal is not None and sr[c + 1] is pal and abs(zr_[c - 1] - zr_[c + 1]) < FILL_DEPTH:
                fills.append((r, c, pal, min(bri[r][c - 1], bri[r][c + 1]), min(zr_[c - 1], zr_[c + 1])))
                continue
            pal = su[c]
            if pal is not None and sd[c] is pal and abs(zu[c] - zd[c]) < FILL_DEPTH:
                fills.append((r, c, pal, min(bri[r - 1][c], bri[r + 1][c]), min(zu[c], zd[c])))
                continue
            for ra, ca_, rb, cb in ((r - 1, c - 1, r + 1, c + 1), (r - 1, c + 1, r + 1, c - 1)):
                pal = surf[ra][ca_]
                if pal is not None and surf[rb][cb] is pal and abs(zbuf[ra][ca_] - zbuf[rb][cb]) < FILL_DEPTH:
                    fills.append((r, c, pal, min(bri[ra][ca_], bri[rb][cb]), min(zbuf[ra][ca_], zbuf[rb][cb])))
                    break
    for r, c, pal, b, z in fills:  # applied after the scan: fills never chain
        b = max(0.0, b - FILL_DARKEN)
        zbuf[r][c] = z - 1e-3
        chars[r][c] = shade[int(b * n_shade)]
        colors[r][c] = pal[int(b * len(pal))]


_STEM_LAYOUTS = {}


def _stem_layout(scene):
    """Cached motion.stem_layout() per scene (scenes are built once)."""
    key = id(scene.points)
    hit = _STEM_LAYOUTS.get(key)
    if hit is None or hit[0] is not scene.points:
        hit = (scene.points,) + motion.stem_layout(scene, P.STEM_GREENS)
        _STEM_LAYOUTS[key] = hit
    return hit[1], hit[2]


_LAVENDER_LAYOUTS = {}


def _lavender_layout(scene):
    key = id(scene.points)
    hit = _LAVENDER_LAYOUTS.get(key)
    if hit is None or hit[0] is not scene.points:
        hit = (scene.points,) + motion.lavender_layout(scene, (P.LAVENDER, P.LAVENDER_STEM))
        _LAVENDER_LAYOUTS[key] = hit
    return hit[1], hit[2]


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
