from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

from hhart import FONT_PATH
from hhart import noise
from hhart.grid import mirror, outline

from . import seed
from .palette import GROUND, PAL, rgba

TILE = 16
WALL = 16
DOOR = 80
SCREEN = (512, 384)
SLAB = 32
SHEET_BG = (112, 106, 100)
MOTIF_SIZE = 12
LIP = ("K0", "C1", "C1", "C0")

BANDS = {"hades": seed.MEANDER, "ocean": seed.WAVE, "forest": seed.IVY, "olympus": seed.MEANDER, "etna": seed.RAYS}
MARKS = {
    "hades": [".X.", "XXX", ".X."],
    "ocean": [".XX...", "X..X.X", "....X."],
    "forest": ["X.X", ".X.", ".X."],
    "olympus": [".X.", "X.X", ".X."],
    "etna": ["XX.", "..X"],
}


# Image filled with a palette key, or transparent when key is None.
def canvas(w, h, key=None):
    return Image.new("RGBA", (w, h), rgba(key) if key else (0, 0, 0, 0))


# Fill a w x h rectangle at (x, y) with a palette key.
def rect(img, x, y, w, h, key):
    if w > 0 and h > 0:
        ImageDraw.Draw(img).rectangle([x, y, x + w - 1, y + h - 1], fill=rgba(key))


# Set one pixel if it is inside the image.
def px(img, x, y, key):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba(key))


# Tile a two-symbol pattern over a rectangle: "X" is drawn in fg, "." in bg (or left alone); (ox, oy) is the phase.
def pattern(img, rows, x, y, w, h, fg, bg=None, ox=0, oy=0):
    ph, pw = len(rows), len(rows[0])
    for j in range(h):
        for i in range(w):
            if rows[(j + oy) % ph][(i + ox) % pw] == "X":
                px(img, x + i, y + j, fg)
            elif bg:
                px(img, x + i, y + j, bg)


# Draw a char grid (seed.CHARS plus extra) at (x, y), optionally mirrored.
def stamp(img, rows, x, y, extra=None, flip=False):
    spr = seed.sprite(rows, extra)
    if flip:
        spr = mirror(spr)
    img.paste(spr, (x, y), spr)


# Copy with a 1 px contour in a palette key around the opaque pixels; pad the image first if it touches the edge.
def contour(img, key="K0", corners=False):
    return outline(img, PAL[key], outer_only=True, corners=corners)


# Copy with every opaque pixel set to one key: the painted silhouette of a shape.
def silhouette(img, key="K0"):
    out = img.convert("RGBA").copy()
    px_ = out.load()
    col = rgba(key)
    for y in range(out.height):
        for x in range(out.width):
            if px_[x, y][3]:
                px_[x, y] = col
    return out


# Copy with black fills (K0 at least 2 px thick) repainted in dark glaze, so black-figure shapes stay
# solid on the black Hades floor; 1 px lines and contours keep their K0.
def dark_glaze(img, key="K1"):
    out = img.convert("RGBA").copy()
    src = img.convert("RGBA").load()
    px_ = out.load()
    black, col = rgba("K0"), rgba(key)
    w, h = out.size
    for y in range(h - 1):
        for x in range(w - 1):
            block = ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1))
            if all(src[u, v] == black for u, v in block):
                for u, v in block:
                    px_[u, v] = col
    return out


# Manhattan distance of every pixel from the True region of a 2D bool grid, capped at limit + 1.
def _steps(start, limit):
    h, w = len(start), len(start[0])
    dist = [[0 if start[y][x] else limit + 1 for x in range(w)] for y in range(h)]
    frontier = [(x, y) for y in range(h) for x in range(w) if start[y][x]]
    d = 0
    while frontier and d < limit:
        d += 1
        nxt = []
        for x, y in frontier:
            for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= u < w and 0 <= v < h and dist[v][u] > d:
                    dist[v][u] = d
                    nxt.append((u, v))
        frontier = nxt
    return dist


# Painted pool from a mask ("L" image or a 2D field, > 0 inside): flat fill with tiled wave crests and
# bubbles, a slip line and an ink line inside the edge, and a clay lip outside it. Returns an RGBA image.
def pool(mask, fill="F0", crest="F1", ink="K0", rim="W0", lip=LIP, motif=seed.LAVA_MOTIF):
    if isinstance(mask, Image.Image):
        m = mask.convert("L").load()
        inside = [[m[x, y] > 0 for x in range(mask.width)] for y in range(mask.height)]
    else:
        inside = [[v > 0 for v in row] for row in mask]
    h, w = len(inside), len(inside[0])
    depth = _steps([[not v for v in row] for row in inside], 3)
    reach = _steps(inside, len(lip))
    out = canvas(w, h)
    for y in range(h):
        for x in range(w):
            if inside[y][x]:
                if depth[y][x] == 1:
                    k = rim
                elif depth[y][x] == 2:
                    k = ink
                else:
                    ch = motif[y % MOTIF_SIZE][(x + (y // MOTIF_SIZE % 2) * MOTIF_SIZE // 2) % MOTIF_SIZE]
                    k = crest if ch == "O" else ink if ch == "k" else fill
            elif reach[y][x] <= len(lip):
                k = lip[reach[y][x] - 1]
            else:
                continue
            px(out, x, y, k)
    return out


# The pixel font at a given size.
@lru_cache(maxsize=None)
def font(size=8):
    return ImageFont.truetype(str(FONT_PATH), size)


# Draw text without antialiasing, with an optional 1 px drop in another key (mock-ups only: sprites carry no text).
def text(img, x, y, s, key, drop="K0", size=8):
    mask = Image.new("L", (len(s) * size + 2, size + 2), 0)
    d = ImageDraw.Draw(mask)
    d.fontmode = "1"
    d.text((0, 0), s, font=font(size), fill=255)
    if drop:
        img.paste(rgba(drop), (x + 1, y + 1), mask)
    img.paste(rgba(key), (x, y), mask)


# Panel: black field inside a slip rule, with a clay mini-meander along the top and bottom edges.
def panel(img, x, y, w, h):
    rect(img, x, y, w, h, "K0")
    rect(img, x + 1, y + 1, w - 2, h - 2, "W0")
    rect(img, x + 2, y + 2, w - 4, h - 4, "K0")
    pattern(img, seed.MINI_MEANDER, x + 3, y + 3, w - 6, 6, "C1", "K0")
    pattern(img, seed.MINI_MEANDER, x + 3, y + h - 9, w - 6, 6, "C1", "K0")


# Horizontal bar with a slip frame and a partial fill.
def bar(img, x, y, w, h, frac, key):
    rect(img, x, y, w, h, "W0")
    rect(img, x + 1, y + 1, w - 2, h - 2, "K0")
    rect(img, x + 1, y + 1, int((w - 2) * frac), h - 2, key)


# Flat ground shadow as the mock-up draws it.
def shadow(img, cx, cy, rx, ry):
    ImageDraw.Draw(img).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=rgba("K1"))


# Plain test floor for an area: its ground colour with staggered slab joints and a small mark on alternate slabs.
def ground(area, w, h):
    g = GROUND[area]
    img = canvas(w, h, g["ground"])
    mark = MARKS[area]
    for row, y in enumerate(range(0, h, SLAB)):
        rect(img, 0, y, w, 1, g["line"])
        off = SLAB // 2 if row % 2 else 0
        for col, x in enumerate(range(-off, w, SLAB)):
            rect(img, x, y, 1, SLAB, g["line"])
            if (row + col) % 2 == 0:
                pattern(img, mark, x + SLAB // 2 - 1, y + SLAB // 2 - 1, len(mark[0]), len(mark), g["line"])
    return img


# One-tile-thick walls around a screen-sized image: frieze face on top, wall tops seen from above elsewhere.
def walls(img, area):
    w, h = img.size
    band = BANDS[area]
    trim = GROUND[area]["accent"]
    rect(img, 0, 0, w, WALL, "C1")
    rect(img, 0, 0, w, 2, "C0")
    rect(img, 0, 2, w, 1, "K0")
    pattern(img, band, 0, 4, w, 8, "K0")
    rect(img, 0, 12, w, 1, "K0")
    rect(img, 0, 13, w, 1, trim)
    rect(img, 0, 14, w, 2, "K0")
    for x0, inner in ((0, WALL - 3), (w - WALL, 0)):
        rect(img, x0, WALL, WALL, h - WALL, "C1")
        for y in range(WALL + 2, h - WALL, TILE):
            stamp(img, seed.RINGS, x0 + 2, y)
        rect(img, x0 + inner, WALL, 3, h - 2 * WALL, "K0")
        rect(img, x0 + inner + (0 if inner else 2), WALL, 1, h - 2 * WALL, "W0")
    rect(img, 0, WALL, 1, h - WALL, "K0")
    rect(img, w - 1, WALL, 1, h - WALL, "K0")
    rect(img, 0, h - WALL, w, WALL, "C1")
    rect(img, WALL - 3, h - WALL, w - 2 * WALL + 6, 3, "K0")
    rect(img, WALL - 3, h - WALL + 2, w - 2 * WALL + 6, 1, "W0")
    pattern(img, seed.WAVE, 0, h - 11, w, 8, "K0")
    rect(img, 0, h - 1, w, 1, "K0")


# Doorways for the mock-up: open north, west and south, a barred gate east.
def doors(img, area):
    w, h = img.size
    trim = GROUND[area]["accent"]
    x0, y0 = (w - DOOR) // 2, (h - DOOR) // 2
    for y in (0, h - WALL):
        rect(img, x0, y, DOOR, WALL, "K0")
        for i in range(2, WALL, 4):
            rect(img, x0 + 8, y + i, DOOR - 16, 1, "K1")
        for jx in (x0, x0 + DOOR - 3):
            rect(img, jx, y, 3, WALL, trim)
            rect(img, jx + 1, y, 1, WALL, "W0")
    rect(img, 0, y0, WALL, DOOR, "K0")
    for i in range(2, WALL, 4):
        rect(img, i, y0 + 8, 1, DOOR - 16, "K1")
    for jy in (y0, y0 + DOOR - 3):
        rect(img, 0, jy, WALL, 3, trim)
        rect(img, 0, jy + 1, WALL, 1, "W0")
    rect(img, w - WALL, y0, WALL, DOOR, "K0")
    for y in range(y0 + 4, y0 + DOOR - 4, 7):
        rect(img, w - WALL + 1, y, WALL - 1, 3, "C1")
        rect(img, w - WALL + 1, y, WALL - 1, 1, "C2")
        rect(img, w - WALL + 1, y + 2, WALL - 1, 1, "C0")
    rect(img, w - WALL + 5, y0 + 34, 7, 11, "K0")
    rect(img, w - WALL + 6, y0 + 35, 5, 9, "R1")
    rect(img, w - WALL + 8, y0 + 38, 1, 4, "K0")


# HUD of the mock-up: status panel, flame selector and minimap frame.
def mock_hud(img):
    w, h = img.size
    panel(img, 4, 4, 124, 50)
    bar(img, 10, 15, 64, 11, 1.0, "R1")
    text(img, 22, 17, "13/13", "W0")
    bar(img, 10, 29, 64, 6, 0.55, "C2")
    text(img, 80, 28, "LV 4", "W0")
    stamp(img, seed.COIN, 81, 16)
    text(img, 91, 16, "7", "F1")
    panel(img, 4, h - 38, 140, 34)
    for i, name in enumerate(("phlegethon", "lethe", "acheron")):
        bx = 10 + i * 15
        if i == 0:
            rect(img, bx - 1, h - 29, 15, 16, "F0")
            rect(img, bx, h - 28, 13, 14, "K0")
        stamp(img, seed.FLAME_ICON, bx + 2, h - 27, seed.FLAMES[name])
    text(img, 58, h - 25, "Forge", "F1")
    panel(img, w - 80, 4, 76, 60)


# The mock-up room for an area at 512x384: floor, walls, doors, pools, the sample sprites and the HUD.
def mock_room(area="hades"):
    w, h = SCREEN
    img = canvas(w, h, "K0")
    floor = ground(area, w - 2 * WALL, h - 2 * WALL)
    img.paste(floor, (WALL, WALL))
    walls(img, area)
    doors(img, area)
    if area in ("hades", "ocean"):
        fill, crest = ("F0", "F1") if area == "hades" else ("S1", "S2")
        for box, at, sd in (((8, 8, 104, 88), (60, 60), 3), ((8, 8, 72, 56), (330, 262), 5)):
            field = noise.blob(box[2] + 8, box[3] + 8, box, seed=sd, discs=6, wobble=1.0)
            p = pool(field, fill, crest)
            img.paste(p, at, p)
    for at in ((424, 76), (424, 236)):
        stamp(img, seed.STATUE, *at)
    shadow(img, 74, 314, 12, 3)
    stamp(img, seed.CHEST, 62, 296)
    stamp(img, seed.HEART, 178, 306)
    for cx, cy in ((300, 244), (312, 252), (196, 118)):
        shadow(img, cx + 3, cy + 7, 3, 1)
        stamp(img, seed.COIN, cx, cy)
    shadow(img, 127, 213, 9, 2)
    stamp(img, seed.SKELETON, 118, 184)
    bar(img, 118, 178, 20, 3, 0.67, "R1")
    shadow(img, 250, 294, 10, 2)
    stamp(img, seed.URCHIN, 236, 270)
    stamp(img, seed.SHADE, 330, 54)
    shadow(img, 253, 207, 9, 2)
    stamp(img, seed.HERO_CAST, 244, 176)
    stamp(img, seed.FIREBALL, 276, 184, seed.FLAMES["phlegethon"])
    stamp(img, seed.FIREBALL, 300, 150, seed.FLAMES["lethe"])
    stamp(img, seed.FIREBALL, 324, 120, seed.FLAMES["acheron"])
    stamp(img, seed.HERO_IDLE, 200, 150)
    mock_hud(img)
    return img
