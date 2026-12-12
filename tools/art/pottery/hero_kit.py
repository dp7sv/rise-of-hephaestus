from hhart.grid import grid

from . import seed

CELL = 48
GROUND_Y = 40
LIGHT_RING = "k"
DARK_RING = "c"
DARK_FILL = "h"
LINE = "k"
CHARS = dict(seed.CHARS, h="K0")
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


# Shift whole rows r0..r1 (inclusive) of a part's grid down by n, leaving the rows above blank; used for breathing.
def sink(part, r0, r1, n=1):
    rows = list(part.rows)
    w = len(rows[0])
    moved = rows[:]
    for r in range(r1, r0 - 1, -1):
        if 0 <= r + n < len(rows):
            moved[r + n] = rows[r]
    for r in range(r0, r0 + n):
        moved[r] = "." * w
    return Part(moved, part.x, part.y, part.outline)
