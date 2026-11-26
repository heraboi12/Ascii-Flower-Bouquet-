"""Colour ramps (xterm 256-colour codes) and character shading ramps.

Values are the original ones from bouquet3d.py. Each colour list is a ramp from
dark to light: a brightness value in [0, 1) picks ``ramp[int(b * len(ramp))]``.
"""

WHITE = [244, 248, 251, 254, 255, 231]
PINK = [125, 162, 168, 205, 211, 218, 225]
RED = [52, 88, 124, 160, 196, 203]
PURPLE = [54, 91, 97, 134, 140, 183]
YELLOW = [136, 178, 214, 220, 226, 229]
ORANGE = [130, 166, 202, 208, 214, 216]
GOLD_CENTER = [94, 136, 178, 214, 220]
DARK_CENTER = [52, 58, 94, 130, 136]
GREENS = [22, 28, 28, 34, 35, 71, 77, 114]
# Same colours as GREENS, but a separate list: thin lines (stems) are told
# apart from leaves by identity so the H2.1 gap fill never bridges them.
STEM_GREENS = list(GREENS)
PAPER = [101, 144, 187, 223, 230, 231]
RIBBON = [88, 125, 161, 197, 204, 211]
HEART_COLORS = [161, 197, 204, 205, 211, 218]
MSG_COLORS = [161, 168, 205, 211, 218, 225, 218, 211, 205, 168]

# Baby's breath and sparkle colours (were inline literals in the original).
BABY_STAR = 231
BABY_DOT = 255
SPARKLE_BRIGHT = 231
SPARKLE_MID = 225
SPARKLE_DIM = 218
CREDIT_COLOR = 238
GOODBYE_COLOR = 205

SHADE = ".:-=+*%@"
PETAL_SHADE = "+*#%"

# (petal ramp, centre ramp, petal count) for the daisy-like heads, in the
# order they are handed out around the bouquet.
DISC_TYPES = [
    (WHITE, GOLD_CENTER, 13),
    (PINK, GOLD_CENTER, 8),
    (RED, DARK_CENTER, 6),
    (PURPLE, GOLD_CENTER, 7),
    (YELLOW, DARK_CENTER, 12),
    (ORANGE, DARK_CENTER, 9),
]
TULIP_COLORS = [RED, PINK, YELLOW]

# H2.4 «Variedad» (style "hera" only). No new colours: copies of existing
# ramps, kept as separate lists so the renderer can tell these parts apart.
LAVENDER = list(PURPLE)         # lavender florets
LAVENDER_STEM = list(GREENS)    # lavender stalks
# Head slots that become roses: the red daisy and the second pink daisy keep
# their place, size and colour.
ROSE_SLOTS = {2: RED, 9: PINK}
