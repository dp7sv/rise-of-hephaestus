from PIL import Image, ImageDraw

from hhart.grid import outline

from . import seed
from .palette import PAL, rgba

W, H = 512, 384


# Transparent image, or filled with a palette key.
def blank(w, h, key=None):
    return Image.new("RGBA", (w, h), rgba(key) if key else (0, 0, 0, 0))


# Filled polygon without antialiasing.
def poly(img, pts, key):
    ImageDraw.Draw(img).polygon([tuple(p) for p in pts], fill=rgba(key))


# Polyline of a given width; width > 1 is drawn with round joints.
def line(img, pts, key, width=1):
    d = ImageDraw.Draw(img)
    pts = [tuple(p) for p in pts]
    if width == 1:
        d.line(pts, fill=rgba(key), width=1)
        return
    d.line(pts, fill=rgba(key), width=width, joint="curve")
    r = (width - 1) / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(key))


# Filled ellipse inside a box.
def oval(img, box, key):
    ImageDraw.Draw(img).ellipse(box, fill=rgba(key))


# Filled rectangle of size w x h at (x, y).
def rect(img, x, y, w, h, key):
    if w > 0 and h > 0:
        ImageDraw.Draw(img).rectangle([x, y, x + w - 1, y + h - 1], fill=rgba(key))


# Set one pixel if it is inside the image.
def px(img, x, y, key):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), rgba(key))


# Image of a char grid in seed.CHARS plus extra.
def grid(rows, extra=None):
    return seed.sprite(rows, extra, "ui")


# Paste part over img at (x, y) with transparency.
def put(img, part, x=0, y=0):
    layer = blank(img.width, img.height)
    layer.paste(part, (int(x), int(y)))
    img.alpha_composite(layer)


# Paste a part with a 1 px contour in ink around it (the part is padded so the contour fits).
def inked(img, part, x=0, y=0, ink="K0"):
    padded = blank(part.width + 2, part.height + 2)
    padded.alpha_composite(part, (1, 1))
    put(img, outline(padded, PAL[ink], outer_only=True), x - 1, y - 1)


# Tile a two-symbol pattern ("X" fg, "." bg or left alone) over a rectangle with phase (ox, oy).
def pattern(img, rows, x, y, w, h, fg, bg=None, ox=0, oy=0):
    ph, pw = len(rows), len(rows[0])
    for j in range(h):
        for i in range(w):
            ch = rows[(j + oy) % ph][(i + ox) % pw]
            if ch == "X":
                px(img, x + i, y + j, fg)
            elif bg:
                px(img, x + i, y + j, bg)


MEANDER = [
    "XXXXXXXXXX..",
    "XXXXXXXXXX..",
    "XX......XX..",
    "XX......XX..",
    "XX..XX..XX..",
    "XX..XX..XX..",
    "XX..XXXXXX..",
    "XX..XXXXXX..",
    "XX..........",
    "XX..........",
    "XXXXXXXXXXXX",
    "XXXXXXXXXXXX",
]

WAVE = [
    "................",
    "........XXXX....",
    "......XX....X...",
    ".....X..XXX..X..",
    "....X..X...X.X..",
    "...X..X..X.X.X..",
    "...X..X..XX..X..",
    "..X...X.....X...",
    "..X....XXXXX....",
    ".X..............",
    "XXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXX",
]

RAYS = [
    ".......XX.......",
    ".......XX.......",
    "......XXXX......",
    "......XXXX......",
    ".....XXXXXX.....",
    ".....XXXXXX.....",
    "....XXXXXXXX....",
    "....XXXXXXXX....",
    "...XXXXXXXXXX...",
    "..XXXXXXXXXXXX..",
    ".XXXXXXXXXXXXXX.",
    "XXXXXXXXXXXXXXXX",
]

TONGUES = [
    "XXXXXXXX",
    "X.XXXX.X",
    "X.XXXX.X",
    "X.XXXX.X",
    "X..XX..X",
    "XX....XX",
]


# A pattern band: fg ornament on a ground key between rules of rule key, rules height r.
def band(img, rows, y, fg, ground, rule="K0", r=1, x=0, w=W, ox=0):
    h = len(rows)
    rect(img, x, y, w, r, rule)
    rect(img, x, y + r, w, h + 2, ground)
    pattern(img, rows, x, y + r + 1, w, h, fg, ox=ox)
    rect(img, x, y + r + h + 2, w, r, rule)
    return y + h + 2 + 2 * r
