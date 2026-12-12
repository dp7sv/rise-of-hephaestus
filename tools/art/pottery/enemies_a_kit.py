from hhart.grid import CLEAR, blank, compose, grid, paste

from . import seed
from .palette import PAL, rgba

HATCH_CHAR = "h"
DARK = ("K0", "K1")
NEIGHBOURS = ((1, 0), (-1, 0), (0, 1), (0, -1))


# RGBA image of a char grid (list or block string) in seed.CHARS plus extra; "h" is a solid hatch fill in hatch_key.
def img(rows, name="enemies_a", extra=None, hatch_key="C0"):
    if isinstance(rows, str):
        rows = rows.strip("\n").splitlines()
    rows = seed.even(rows)
    m = dict(seed.CHARS)
    m[HATCH_CHAR] = hatch_key
    if extra:
        m.update(extra)
    return grid(rows, PAL.chars(m), name)


# A w x h frame with each (image, x, y) composited in order.
def frame(w, h, *parts):
    return compose(blank(w, h), *parts)


# Transparent pixels reachable from the border without crossing opaque ones.
def _outside(src, w, h):
    seen = [[False] * w for _ in range(h)]
    stack = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    while stack:
        x, y = stack.pop()
        if 0 <= x < w and 0 <= y < h and not seen[y][x] and not src[x, y][3]:
            seen[y][x] = True
            stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return seen


# Copy with the pottery contour: K0 outside light pixels and, when dark is given, that key outside K0/K1 pixels.
def ring(image, dark=None):
    out = image.convert("RGBA").copy()
    src = image.convert("RGBA").load()
    px = out.load()
    w, h = out.size
    outside = _outside(src, w, h)
    dark_rgb = {PAL[k] for k in DARK}
    for y in range(h):
        for x in range(w):
            if not outside[y][x]:
                continue
            near_light = near_dark = False
            for dx, dy in NEIGHBOURS:
                u, v = x + dx, y + dy
                if 0 <= u < w and 0 <= v < h and src[u, v][3]:
                    if src[u, v][:3] in dark_rgb:
                        near_dark = True
                    else:
                        near_light = True
            if near_light or (near_dark and not dark):
                px[x, y] = rgba("K0")
            elif near_dark:
                px[x, y] = rgba(dark)
    return out


# Copy with pixels of the hatch key thinned to a regular diagonal hatch over a base colour (None leaves gaps).
def hatch(image, key="C0", base="K1"):
    out = image.convert("RGBA").copy()
    px = out.load()
    col = PAL[key]
    gap = PAL.rgba(base) if base else CLEAR
    for y in range(out.height):
        for x in range(out.width):
            p = px[x, y]
            if p[3] and p[:3] == col and (x + y) % seed.HATCH_STEP:
                px[x, y] = gap
    return out


# Copy with the rows from y0 to y1 moved dx pixels sideways.
def slide(image, y0, y1, dx):
    out = image.convert("RGBA").copy()
    band = image.crop((0, y0, image.width, y1))
    out.paste(CLEAR, (0, y0, image.width, y1))
    return paste(out, band, dx, y0)


# Raise if any frame uses colours outside the palette.
def check(name, frames):
    for i, f in enumerate(frames):
        PAL.check(f, f"{name}[{i}]")
