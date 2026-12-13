from hhart.grid import grid

from . import seed

CELL = 48
LIGHT_RING = "k"
DARK_RING = "c"
DARK_FILL = "h"
LINE = "k"
CHARS = dict(seed.CHARS, h="K0")
HERO_CHARS = dict(CHARS, y="W2")
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


class Part:
    # A char grid placed at (x, y) in figure coordinates; outline draws a K0 line round it over what it covers.
    def __init__(self, rows, x=0, y=0, outline=False):
        if isinstance(rows, str):
            rows = rows.strip("\n").splitlines()
        w = max(len(r) for r in rows)
        self.rows = [r.ljust(w, ".") for r in rows]
        self.x, self.y, self.outline = x, y, outline

    # Copy moved by (dx, dy).
    def at(self, dx=0, dy=0):
        return Part(self.rows, self.x + dx, self.y + dy, self.outline)

    # Copy mirrored about the vertical line x = axis (in figure coordinates, between pixels when .5).
    def mirror(self, axis):
        w = len(self.rows[0])
        return Part([r[::-1] for r in self.rows], int(2 * axis - self.x - w + 1), self.y, self.outline)

    # Copy with characters swapped through a mapping.
    def swap(self, mapping):
        return Part(["".join(mapping.get(c, c) for c in r) for r in self.rows], self.x, self.y, self.outline)


# Empty w x h char canvas.
def canvas(w=CELL, h=CELL):
    return [["."] * w for _ in range(h)]


# Stack parts back to front onto a canvas, offset by (ox, oy); outlined parts get their own K0 line.
def stack(parts, ox=0, oy=0, w=CELL, h=CELL):
    g = canvas(w, h)
    for p in parts:
        cells = {}
        for j, row in enumerate(p.rows):
            for i, ch in enumerate(row):
                if ch != ".":
                    cells[(p.x + i + ox, p.y + j + oy)] = ch
        edge = set()
        if p.outline:
            edge = {(x + dx, y + dy) for (x, y) in cells for dx, dy in N4} - set(cells)
        for (x, y) in sorted(edge):
            if 0 <= x < w and 0 <= y < h:
                g[y][x] = LINE
        for (x, y), ch in cells.items():
            if 0 <= x < w and 0 <= y < h:
                g[y][x] = ch
    return g


# Outer ring: K0 round light pixels, C1 round dark fills (hair), nothing next to existing lines.
def ring(g):
    h, w = len(g), len(g[0])
    out = [row[:] for row in g]
    for y in range(h):
        for x in range(w):
            if g[y][x] != ".":
                continue
            near = [g[y + dy][x + dx] for dx, dy in N4 if 0 <= x + dx < w and 0 <= y + dy < h]
            if any(c not in ".kh" for c in near):
                out[y][x] = LIGHT_RING
            elif DARK_FILL in near:
                out[y][x] = DARK_RING
    return out


# Paste a char grid over g at (x, y), ignoring '.' cells.
def overlay(g, rows, x, y):
    if isinstance(rows, str):
        rows = rows.strip("\n").splitlines()
    out = [row[:] for row in g]
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != "." and 0 <= y + j < len(out) and 0 <= x + i < len(out[0]):
                out[y + j][x + i] = ch
    return out


# Finished frame grid: parts stacked with the figure origin at (ox, oy), then ringed.
def figure(parts, ox, oy, w=CELL, h=CELL):
    return ring(stack(parts, ox, oy, w, h))


# RGBA image of a char grid.
def image(g, name="hero"):
    from .palette import PAL
    img = grid(["".join(r) for r in g], PAL.chars(CHARS), name)
    PAL.check(img, name)
    return img


# Hero outer ring: K0 round every fill except hair, so hair and beard get no clay halo.
def hero_ring(g):
    h, w = len(g), len(g[0])
    out = [row[:] for row in g]
    for y in range(h):
        for x in range(w):
            if g[y][x] != ".":
                continue
            near = [g[y + dy][x + dx] for dx, dy in N4 if 0 <= x + dx < w and 0 <= y + dy < h]
            if any(c not in ".kh" for c in near):
                out[y][x] = LIGHT_RING
    return out


# Hero frame grid: parts stacked at figure origin (ox, oy), ringed, then overlays (rows, x, y) pasted in cell coordinates.
def hero_frame(parts, ox, oy, overlays=()):
    g = hero_ring(stack(parts, ox, oy))
    for rows, x, y in overlays:
        g = overlay(g, rows, x, y)
    return g


# RGBA image of a hero char grid, checked against the palette.
def hero_image(g, name):
    from .palette import PAL
    img = grid(["".join(r) for r in g], PAL.chars(HERO_CHARS), name)
    PAL.check(img, name)
    return img


# Grid turned a quarter counter-clockwise: a standing figure facing right ends up lying head-left, face up.
def turn_left(g):
    h, w = len(g), len(g[0])
    return [[g[x][w - 1 - y] for x in range(h)] for y in range(w)]


# Grid moved by (dx, dy) on a canvas of the same size.
def shift(g, dx, dy):
    h, w = len(g), len(g[0])
    out = canvas(w, h)
    for y in range(h):
        for x in range(w):
            if g[y][x] != "." and 0 <= x + dx < w and 0 <= y + dy < h:
                out[y + dy][x + dx] = g[y][x]
    return out


WHEEL = Part([
    "..kkkkk..",
    ".kCCCCCk.",
    "kCbkkkbCk",
    "kCkbkbkCk",
    "kCkkkkkCk",
    "kCkbkbkCk",
    "kCbkkkbCk",
    ".kCCCCCk.",
    "..kkkkk..",
])

WHEEL_EDGE = Part([
    ".kkk.",
    "kCCCk",
    "kCkCk",
    "kCkCk",
    "kCkCk",
    "kCkCk",
    "kCkCk",
    "kCCCk",
    ".kkk.",
])

WING_UP = Part([
    "ww..............",
    "wwww............",
    ".wwwww..........",
    ".wkwwwww........",
    "..wkwkwwww......",
    "..wwkwkwwwRR....",
    "...wwkwkwRRRR...",
    "...wwwkwkRrRR...",
    "....wwwkwRRRRR..",
    ".....wwkwkRrRR..",
    "......wwkwRRRRR.",
    ".......wwkRRrRR.",
    "........wwkRRRRR",
    "..........wRRRRR",
    "............RRRR",
], 0, 0, True)
WING_UP_HUB = (15, 14)

WING_BACK = Part([
    "...........RRRRRR.",
    ".......RRRRRrRRRRR",
    "wwwwwwkwRRRRRRRRR.",
    "wkwkwkwkwkRRRR....",
    ".wkwkwkwkwk.......",
    "...wwwwww.........",
], 0, 0, True)
WING_BACK_HUB = (17, 2)

WING_FOLD = Part([
    ".w.....",
    "www....",
    "wwww...",
    "wkww...",
    "wkwwR..",
    "wwkwRR.",
    ".wkwRR.",
    ".wkRRR.",
    ".wwRrR.",
    "..wRRRR",
    "..wkRRR",
    "..wwRrR",
    "...wRRR",
    "...wkRR",
    "....wRR",
    ".....RR",
], 0, 0, True)
WING_FOLD_HUB = (6, 15)


# Wing pair for the front and back views: the left wing placed so its hub sits on (hx, hy), the right one mirrored.
def wing_pair(wing, hub, hx, hy, axis):
    left = wing.at(hx - hub[0], hy - hub[1])
    return [left, left.mirror(axis)]
