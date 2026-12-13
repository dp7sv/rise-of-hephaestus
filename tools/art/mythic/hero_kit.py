from hhart.grid import blank

from .palette import PAL
from . import style

CELL = 48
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
HERO_CHARS = {"t": "O0", "u": "O1", "U": "O2", "h": "O3", "c": "E0", "d": "E1", "D": "E2"}
OUTLINE = "K0"
SEP = "K0"
RIM_DIRS = [(-1, 0), (0, -1)]
RIM = {
    "K1": "K2", "K2": "K3", "K3": "K4", "R0": "R1", "R1": "R2", "R2": "R3", "W1": "W2", "W2": "W3",
    "W3": "SK", "B0": "B1", "B1": "B2", "A0": "E1", "E1": "E2",
}
HERO_RIM = dict(RIM, K4="K5", K5="K6", K6="K7", O0="O1", O1="O2", O2="O3", E0="E1", N0="N1")
LAME = {"SK": "W3", "W3": "W2", "W2": "W1", "W1": "K2"}
FAR = {"SK": "W3", "W3": "W2", "W2": "W1", "W1": "K2", "O3": "O2", "O2": "O1", "O1": "O0", "O0": "K4",
       "R3": "R2", "R2": "R1", "R1": "R0", "K3": "K2", "K2": "K1", "E2": "E1", "E1": "E0",
       "N1": "N0", "F2": "N1", "B2": "B1", "B1": "B0", "K7": "K6", "K6": "K5", "K5": "K4"}

HEAD_UP = """
6787776
5777765
5666654
4555543
"""
WING_SPREAD = """
Y............
Gy...........
GGy..........
gGGy..yY.....
.gGGy.GGy....
..gGGyGGGy...
...gGGGyGGy..
yGy.gGGGyGGn.
GGGy.gGGGgBn.
ggGGGggGGGBn.
...ggGGGGGBn.
......ggBBBn.
"""
WING_SWEPT = """
..Y..
.yGy.
.GGg.
yGGgb
GGGgb
GyGgb
gGGgb
gGGgb
gGgb.
bgGb.
bgGb.
.bgb.
.bgb.
..bn.
..bn.
"""
WHEEL_EDGE = """
.n.
nBb
nBb
nBb
nBb
nBb
nBb
nBb
nBb
.b.
"""
WHEEL = """
...bBBBb...
.bBn...nBb.
.Bn.b.b.bB.
bn...b...Bb
B.b..b..b.B
B..bbgbb..B
B.b..b..b.B
bB...b...Bb
.Bb.b.b.bB.
.bBb...bBb.
...bBBBb...
"""
SPARK = """
...o...
...y...
..yYy..
oyYYYyo
..yYy..
...y...
...o...
"""
SPARK_R = 3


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
    def mirror(self, w=CELL):
        g = [list(reversed(r)) for r in self.grid]
        return Part(g, w - self.x - len(self.grid[0]), self.y, self.sep, self.group)


# Hero figure: figure() with the hero's rim colours.
def hero(parts, **kw):
    return figure(parts, rim_map=HERO_RIM, **kw)


# Hammer whose grip is in the hand at (hx, hy), haft running in grid direction (dx, dy) in {-1, 0, 1},
# head at the far end; tail is how far the haft pokes out behind the fist.
def hammer(hx, hy, dx, dy, length=11, tail=2):
    grid = [[None] * CELL for _ in range(CELL)]

    def put(x, y, k):
        if 0 <= x < CELL and 0 <= y < CELL:
            grid[y][x] = k
    for t in range(-tail, length):
        x, y = hx + dx * t, hy + dy * t
        put(x, y, "E2" if t % 3 else "E1")
    put(hx - dx * tail, hy - dy * tail, "B1")
    ex, ey = hx + dx * length, hy + dy * length
    head = keys(HEAD_UP, HERO_CHARS)
    if dy != 0:
        if dy > 0:
            head = list(reversed(head))
        ox, oy = -3 + dx, (-3 if dy < 0 else 0)
    else:
        head = [list(r) for r in zip(*head)]
        if dx < 0:
            head = [list(reversed(r)) for r in head]
        ox, oy = (0 if dx > 0 else -3), -3
    for j, row in enumerate(head):
        for i, k in enumerate(row):
            if k:
                put(ex + ox + i, ey + oy + j, k)
    return Part(grid, 0, 0)


# Grid rotated a quarter turn counter-clockwise.
def rot_ccw(grid):
    w = len(grid[0])
    return [[row[w - 1 - x] for row in grid] for x in range(w)]


# Hero part: a Part read with the hero's character map.
def hp(rows, x, y, **kw):
    return Part(rows, x, y, extra=HERO_CHARS, **kw)


# Stack parts back to front on a w x h key canvas with dividing lines, then outline and rim-light the figure.
def figure(parts, w=CELL, h=CELL, rim=True, outline=True, rim_map=None):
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
        for x, y in sorted(mine):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = x + dx, y + dy
                if (u, v) in mine or not (0 <= u < w and 0 <= v < h) or px[v][u] is None:
                    continue
                o = own[v][u]
                if o is not None and p.group is not None and o[1] == p.group:
                    continue
                px[v][u] = SEP
                own[v][u] = (i, p.group)
    if outline:
        px = outlined(px, w, h)
    if rim:
        px = rimmed(px, RIM_DIRS, rim_map or RIM)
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


# Rim light: lift pixels just inside the outer outline on the lit sides one step.
def rimmed(px, dirs, rim_map=RIM):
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
                out[y][x] = rim_map.get(k, k)
    return out


# Overlay a key grid on another at (x, y) without lines (for sparks and effects drawn after the outline).
def overlay(px, rows, x0, y0, extra=None):
    g = keys(rows, extra) if isinstance(rows, str) else rows
    out = [r[:] for r in px]
    for j, row in enumerate(g):
        for i, k in enumerate(row):
            x, y = x0 + i, y0 + j
            if k is not None and 0 <= y < len(out) and 0 <= x < len(out[0]):
                out[y][x] = k
    return out


# White-gold spark overlaid centred on (x, y), after the outline so it reads as light.
def spark(px, x, y):
    return overlay(px, SPARK, x - SPARK_R, y - SPARK_R)


# RGBA image of a key grid, checked against the palette.
def image(px, name="hero"):
    img = style.image_of(px) if px else blank(1, 1)
    PAL.check(img, name)
    return img
