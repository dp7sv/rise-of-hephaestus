from PIL import Image, ImageDraw

from . import seed
from .palette import PAL, rgba

HAIR = (1, 2, 3, 255)
CHARS = {"H": "K0"}


# Transparent w x h canvas.
def new(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


# Empty w x h drawing mask.
def mask(w, h):
    return Image.new("L", (w, h), 0)


# Add a polygon to a mask.
def mpoly(m, pts):
    ImageDraw.Draw(m).polygon([(round(x), round(y)) for x, y in pts], fill=255)
    return m


# Add an ellipse with centre (cx, cy) and radii (rx, ry) to a mask, measured by distance so it is symmetric.
def mellipse(m, cx, cy, rx, ry):
    px = m.load()
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if 0 <= x < m.width and 0 <= y < m.height:
                if ((x - cx) / (rx + 0.5)) ** 2 + ((y - cy) / (ry + 0.5)) ** 2 <= 1.0:
                    px[x, y] = 255
    return m


# Add a thick polyline to a mask, with round joints of the same width.
def mline(m, pts, width):
    d = ImageDraw.Draw(m)
    pts = [(round(x), round(y)) for x, y in pts]
    d.line(pts, fill=255, width=width)
    if width > 2:
        r = (width - 1) / 2
        for x, y in pts:
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return m


# Mask of the pixels 4-adjacent to m but outside it.
def ring(m):
    src = m.load()
    out = mask(*m.size)
    px = out.load()
    w, h = m.size
    for y in range(h):
        for x in range(w):
            if src[x, y]:
                continue
            for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= u < w and 0 <= v < h and src[u, v]:
                    px[x, y] = 255
                    break
    return out


# Paint a palette key (or the HAIR sentinel) over the mask's pixels.
def fill(img, m, key):
    col = HAIR if key == "H" else rgba(key)
    img.paste(col, (0, 0), m.point(lambda v: 255 if v else 0))


# Paint a shape: a 1 px ink ring outside the mask (skipped when ink is None), then the flat fill.
def part(img, m, key, ink="K0"):
    if ink:
        fill(img, ring(m), ink)
    fill(img, m, key)


# Tile a pattern ("X" = fg, other = bg or untouched) over the pixels of a mask; (ox, oy) is the phase.
def band(img, m, rows, fg, bg=None, ox=0, oy=0):
    px = m.load()
    ph, pw = len(rows), len(rows[0])
    fc = rgba(fg)
    bc = rgba(bg) if bg else None
    out = img.load()
    for y in range(m.height):
        for x in range(m.width):
            if px[x, y]:
                if rows[(y + oy) % ph][(x + ox) % pw] == "X":
                    out[x, y] = fc
                elif bc:
                    out[x, y] = bc


# Pixels of m that touch a pixel outside it (4-neighbours).
def inner(m):
    return both(m, ring(m.point(lambda v: 0 if v else 255)))


# Intersection of masks.
def both(a, b):
    return Image.composite(a, mask(*a.size), b)


# Mask a minus mask b.
def minus(a, b):
    return Image.composite(mask(*a.size), a, b)


# Mask of the opaque pixels of an image.
def solid(img):
    return img.getchannel("A").point(lambda v: 255 if v else 0)


# Image of a char grid in the seed alphabet plus "H" (K0 hair that carries a clay contour).
def grid(rows, extra=None):
    ex = dict(CHARS)
    if extra:
        ex.update(extra)
    img = seed.sprite(rows, ex, "boss_gods")
    px = img.load()
    for y, row in enumerate(seed.even(rows)):
        for x, ch in enumerate(row):
            if ch == "H":
                px[x, y] = HAIR
    return img


# Paste a part image onto img in place at (x, y).
def put(img, part_img, x, y):
    img.paste(part_img, (x, y), part_img)


# Finish a sprite: C1 contour outside exposed hair, K0 contour outside any other exposed light pixel,
# then hair becomes K0.
def finish(img):
    out = img.copy()
    src = img.load()
    px = out.load()
    w, h = img.size
    k0, c1 = rgba("K0"), rgba("C1")
    for y in range(h):
        for x in range(w):
            if src[x, y][3]:
                continue
            nb = [src[u, v] for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
                  if 0 <= u < w and 0 <= v < h and src[u, v][3]]
            if any(c == HAIR for c in nb):
                px[x, y] = c1
            elif any(c != k0 for c in nb):
                px[x, y] = k0
    for y in range(h):
        for x in range(w):
            if px[x, y] == HAIR:
                px[x, y] = k0
    return out


# Raise if the image has off-palette colours or partial alpha; returns it.
def checked(img, name):
    PAL.check(img, name)
    for count, (_, _, _, a) in img.getcolors(1 << 24):
        if a not in (0, 255):
            raise ValueError(f"{name}: partial alpha {a}")
    return img
