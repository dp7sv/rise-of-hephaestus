from hhart.grid import blank

from .palette import PAL
from . import style

CHARS = {
    "0": "K0", "1": "K1", "2": "K2", "3": "K3", "4": "K4", "5": "K5", "6": "K6", "7": "K7", "8": "K8",
    "r": "R0", "R": "R1", "e": "R2", "E": "R3",
    "f": "F0", "F": "F1", "y": "F2", "Y": "F3", "o": "O3",
    "b": "B0", "B": "B1", "n": "B2",
    "s": "SK", "S": "W3", "W": "W2", "w": "W1",
    "a": "A0", "c": "E1", "d": "E2",
    "g": "N0", "G": "N1",
    "p": "P0", "P": "P1", "q": "O1", "Q": "O2",
    "u": "U0", "v": "V0", "V": "V1",
    "t": "G1", "T": "G2",
}
OUTLINE = "K0"
SEP = "K0"
RIM_DIRS = [(-1, 0), (0, -1)]
RIM = {
    "K1": "K2", "K2": "K3", "K3": "K4", "R0": "R1", "R1": "R2", "R2": "R3", "W1": "W2", "W2": "W3",
    "W3": "SK", "B0": "B1", "B1": "B2", "A0": "E1", "E1": "E2",
}


# Key grid (rows of palette keys, None transparent) from rows of characters.
def keys(rows, extra=None):
    if isinstance(rows, str):
        rows = rows.strip("\n").splitlines()
    m = dict(CHARS)
    if extra:
        m.update(extra)
    w = max(len(r) for r in rows)
    return [[None if c == "." else m[c] for c in r.ljust(w, ".")] for r in rows]


class Part:
    # A key grid placed at (x, y); sep draws a dividing line on whatever it covers; group parts never divide each other.
    def __init__(self, rows, x, y, sep=True, group=None, extra=None):
        is_keys = isinstance(rows, list) and rows and isinstance(rows[0], list)
        self.grid = rows if is_keys else keys(rows, extra)
        self.x, self.y, self.sep, self.group = x, y, sep, group

    # Copy moved by (dx, dy).
    def at(self, dx=0, dy=0):
        return Part(self.grid, self.x + dx, self.y + dy, self.sep, self.group)

    # Copy with every key remapped through mapping.
    def recolor(self, mapping):
        g = [[mapping.get(k, k) if k else k for k in row] for row in self.grid]
        return Part(g, self.x, self.y, self.sep, self.group)

    # Copy mirrored horizontally inside a cell of width w.
    def mirror(self, w):
        g = [list(reversed(r)) for r in self.grid]
        return Part(g, w - self.x - len(self.grid[0]), self.y, self.sep, self.group)


# Stack parts back to front on a w x h key canvas with dividing lines, then outline and rim-light the figure.
def figure(parts, w=48, h=48, rim=True, outline=True):
    px = [[None] * w for _ in range(h)]
    own = [[None] * w for _ in range(h)]
    for i, p in enumerate(parts):
        mine = set()
        for j, row in enumerate(p.grid):
            for k, key in enumerate(row):
                x, y = p.x + k, p.y + j
                if key is None or not (0 <= x < w and 0 <= y < h):
                    continue
                px[y][x] = key
                own[y][x] = (i, p.group)
                mine.add((x, y))
        if not p.sep:
            continue
        for x, y in mine:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = x + dx, y + dy
                if (u, v) in mine or not (0 <= u < w and 0 <= v < h) or px[v][u] is None:
                    continue
                o = own[v][u]
                if o is not None and p.group is not None and o[1] == p.group:
                    continue
                px[v][u] = SEP
    if outline:
        px = outlined(px, w, h)
    if rim:
        px = rimmed(px, RIM_DIRS)
    return px


# Key grid with a 1 px outline around the opaque pixels (4-neighbour).
def outlined(px, w, h):
    out = [r[:] for r in px]
    for y in range(h):
        for x in range(w):
            if px[y][x] is not None:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = x + dx, y + dy
                if 0 <= u < w and 0 <= v < h and px[v][u] is not None:
                    out[y][x] = OUTLINE
                    break
    return out


# Rim light: lift pixels just inside the outer outline on the lit sides one step (subtler than style.rim).
def rimmed(px, dirs):
    h, w = len(px), len(px[0])

    def empty(x, y):
        return not (0 <= x < w and 0 <= y < h) or px[y][x] is None

    def outer(x, y):
        if empty(x, y):
            return True
        return px[y][x] == OUTLINE and any(empty(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    out = [r[:] for r in px]
    for y in range(h):
        for x in range(w):
            k = px[y][x]
            if k is None or k == OUTLINE:
                continue
            if any(outer(x + dx, y + dy) for dx, dy in dirs):
                out[y][x] = RIM.get(k, k)
    return out


# Overlay a key grid on another at (x, y) without lines (for sparks and effects drawn after the outline).
def overlay(px, rows, x0, y0, extra=None):
    g = keys(rows, extra)
    out = [r[:] for r in px]
    for j, row in enumerate(g):
        for i, k in enumerate(row):
            x, y = x0 + i, y0 + j
            if k is not None and 0 <= y < len(out) and 0 <= x < len(out[0]):
                out[y][x] = k
    return out


# RGBA image of a key grid, checked against the palette.
def image(px, name="hero"):
    img = style.image_of(px) if px else blank(1, 1)
    PAL.check(img, name)
    return img
