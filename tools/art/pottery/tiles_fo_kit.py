import math

from PIL import Image, ImageDraw

from . import seed
from .palette import PAL, rgba
from .style import canvas, rect

T = 16
DOOR = 80
DECAL = 32
EMBLEM = 160
LINE = 3
DOT_R = 73
DOTS = 56


# RGBA image of a char grid using the shared seed characters plus extra.
def grid(rows, extra=None):
    return seed.sprite(rows, extra)


# Paste a char grid onto img at (x, y), optionally mirrored left to right.
def put(img, rows, x, y, extra=None, flip=False):
    spr = grid(rows, extra)
    if flip:
        spr = spr.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    img.alpha_composite(spr, (x, y))




# Image mirrored left to right.
def mirror(img):
    return img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


# Image mirrored top to bottom.
def flip(img):
    return img.transpose(Image.Transpose.FLIP_TOP_BOTTOM)


# A south-oriented piece (room side on top) turned so the room side faces right, as a west wall.
def to_west(img):
    return img.transpose(Image.Transpose.ROTATE_270)




# Fill an ellipse box of palette key k without anti-aliasing.
def oval(img, box, k):
    ImageDraw.Draw(img).ellipse(box, fill=rgba(k))


# 1 px polyline of palette key k through the points.
def line(img, pts, k):
    ImageDraw.Draw(img).line(pts, fill=rgba(k), width=1)




# Copy of img with a 1 px ring of key k drawn on the transparent pixels around its opaque ones.
def ring(img, k, corners=False):
    out = img.copy()
    src, dst = img.load(), out.load()
    w, h = img.size
    col = rgba(k)
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    if corners:
        nb += [(1, 1), (-1, 1), (1, -1), (-1, -1)]
    for y in range(h):
        for x in range(w):
            if src[x, y][3]:
                continue
            if any(0 <= x + dx < w and 0 <= y + dy < h and src[x + dx, y + dy][3] for dx, dy in nb):
                dst[x, y] = col
    return out




# Wall top in south orientation (room side on row 0): edge lines, a field, a band image and an outer line.
def wall_top(field, lines, band=None, band_y=LINE + 1, outer="K0"):
    img = canvas(T, T, field)
    for i, k in enumerate(lines):
        rect(img, 0, i, T, 1, k)
    if band is not None:
        img.alpha_composite(band, (0, band_y))
    rect(img, 0, T - 1, T, 1, outer)
    return img


# South-oriented corner of two wall tops: field with a metope, and the room-side lines turning the corner at the top right.
def top_corner(field, lines, metope=None, outer="K0"):
    img = canvas(T, T, field)
    n = len(lines)
    for i, k in enumerate(lines):
        rect(img, T - 1 - i, i, i + 1, 1, k)
        rect(img, T - 1 - i, 0, 1, i + 1, k)
    if metope is not None:
        mx = (T - n - metope.width) // 2
        img.alpha_composite(metope, (max(0, mx), n + (T - n - 1 - metope.height) // 2))
    rect(img, 0, T - 1, T, 1, outer)
    rect(img, 0, 0, 1, T, outer)
    return img


# Raise if any frame uses colours outside the palette.
def check(frames, name):
    for i, f in enumerate(frames):
        PAL.check(f, f"{name}[{i}]")
    return frames


JAMB = 6
SILL = 3
PLATE = [
    "kkkkkkk",
    "kwwwwwk",
    "kwRRRwk",
    "kwRkRwk",
    "kwRkRwk",
    "kwRRRwk",
    "kwwwwwk",
    "kkkkkkk",
]
BAR = 3


# Fluted door post seen from the front over rows y0..15: capital, shaft with flutes and base.
def post_front(img, x, y0, look):
    rect(img, x, y0, JAMB, T - y0, "K0")
    rect(img, x + 1, y0 + 1, JAMB - 2, 1, look["cap"])
    rect(img, x + 1, y0 + 3, JAMB - 2, T - y0 - 6, look["post"])
    rect(img, x + 2, y0 + 4, 1, T - y0 - 8, "K0")
    rect(img, x + 3, y0 + 4, 1, T - y0 - 8, look["post"])
    rect(img, x + 1, T - 2, JAMB - 2, 1, look["cap"])


# Shut door filling a rectangle: dark planks crossed by two bars, with a lock plate on the middle seam.
def leaves(img, x, y, w, h, look):
    rect(img, x, y, w, h, "K0")
    rect(img, x + 1, y + 1, w - 2, h - 2, look["leaf"])
    for px_ in range(x + 4, x + w - 2, 4):
        rect(img, px_, y + 1, 1, h - 2, "K0")
    mid = x + w // 2
    rect(img, mid - 1, y, 2, h, "K0")
    for by in (y + 1, y + h - 1 - BAR):
        rect(img, x + 1, by, w - 2, BAR, "K0")
        rect(img, x + 1, by + 1, w - 2, 1, look["bar"])
    plate = grid(PLATE, look.get("plate_keys"))
    img.alpha_composite(plate, (mid - plate.width // 2, y + (h - plate.height) // 2))


# North door, front view: lintel lip, fluted posts, dark doorway or shut leaves, and a light sill.
def door_north(look, shut, beyond=None):
    img = canvas(DOOR, T, "K0")
    for i, k in enumerate(look["lip"]):
        rect(img, 0, i, DOOR, 1, k)
    top = len(look["lip"])
    inner = DOOR - 2 * JAMB
    if shut:
        leaves(img, JAMB, top, inner, T - top - SILL + 1, look)
    elif beyond:
        beyond(img, JAMB, top, inner, T - top - SILL)
    rect(img, JAMB, T - SILL, inner, 1, "K0")
    rect(img, JAMB, T - SILL + 1, inner, 1, look["sill"])
    rect(img, JAMB, T - 1, inner, 1, "K0")
    post_front(img, 0, top, look)
    post_front(img, DOOR - JAMB, top, look)
    return img


# Square post top seen from above at x: black edge, a light abacus ring and a coloured core.
def post_top(img, x, look):
    rect(img, x, 0, JAMB, T, "K0")
    rect(img, x + 1, 1, JAMB - 2, T - 2, look["cap"])
    rect(img, x + 2, 2, JAMB - 4, T - 4, look["post"])


# South door from above (room side on row 0): posts, a sill, and dark steps down or shut leaves.
def door_south(look, shut, beyond=None):
    img = canvas(DOOR, T, "K0")
    inner = DOOR - 2 * JAMB
    if shut:
        leaves(img, JAMB, SILL, inner, T - SILL, look)
    else:
        for y in range(SILL + 3, T, 4):
            rect(img, JAMB, y, inner, 1, look["step"])
        if beyond:
            beyond(img, JAMB, SILL, inner, T - SILL)
    rect(img, JAMB, 0, inner, 1, "K0")
    rect(img, JAMB, 1, inner, 1, look["sill"])
    rect(img, JAMB, 2, inner, 1, "K0")
    post_top(img, 0, look)
    post_top(img, DOOR - JAMB, look)
    return img


# Ring border of the tondo: two rules with a row of dots between them, on the ground colour.
def tondo(key, ground):
    img = canvas(EMBLEM, EMBLEM)
    oval(img, (0, 0, EMBLEM - 1, EMBLEM - 1), key)
    oval(img, (2, 2, EMBLEM - 3, EMBLEM - 3), ground)
    c = EMBLEM / 2 - 0.5
    for i in range(DOTS):
        a = i * 2 * math.pi / DOTS
        x, y = round(c + math.cos(a) * DOT_R), round(c + math.sin(a) * DOT_R)
        rect(img, x, y, 2, 2, key)
    oval(img, (11, 11, EMBLEM - 12, EMBLEM - 12), key)
    oval(img, (12, 12, EMBLEM - 13, EMBLEM - 13), ground)
    return img
