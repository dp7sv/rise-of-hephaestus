import math

from hhart import noise

from . import props_kit as kit
from . import seed
from .props_kit import canvas, px

POOL_FRAMES = 3
MOTIF = 12
PHASE_STEP = MOTIF // POOL_FRAMES
LAVA = {
    "prop.lava.tiny": (64, (13, 13, 51, 48), 11),
    "prop.lava.small": (96, (15, 13, 81, 77), 12),
    "prop.lava.medium": (128, (17, 14, 111, 109), 13),
    "prop.lava.large": (160, (16, 13, 144, 134), 14),
}
ISLAND = (51, 45, 109, 102)
WATER_BOX, WATER_RECT = 96, (15, 13, 81, 77)
PIT_W, PIT_H, PIT_RECT = 83, 81, (12, 16, 71, 66)
LAVA_LIP = ("K0", "C1", "C1", "C0")
POOL_LIP = ("K0", "C1", "C1", "C0", "K0")
PIT_LIP = ("C1", "C1", "C0", "K0")
PIT_LINES = {4: "C0", 10: "C0", 17: "K1"}

WATER_MOTIF = [
    "....OOOO....",
    "..OO....OO..",
    ".O..kkkk..O.",
    "..kk....kk..",
    "kk........kk",
    "............",
    "............",
    "............",
    "........O...",
    ".......O.O..",
    "............",
    "............",
]


SCALLOP = {"prop.lava.tiny": 7, "prop.lava.small": 9, "prop.lava.medium": 11, "prop.lava.large": 10, "water": 9}
ISLAND_GROW = 3
ISLAND_CORNER = 10
PIT_POWER = 3.2
PIT_RINGS = ((0.86, "C0"), (0.66, "C0"), (0.44, "K1"))


# Centres of scallop discs along the border of rect inset by r, about 1.5 r apart.
def border_points(rect, r):
    x0, y0, x1, y1 = rect[0] + r, rect[1] + r, rect[2] - r - 1, rect[3] - r - 1
    pts = []
    for a, b, fixed, horiz in ((x0, x1, y0, True), (x0, x1, y1, True), (y0, y1, x0, False), (y0, y1, x1, False)):
        n = max(1, round((b - a) / (1.5 * r)))
        for i in range(n + 1):
            t = a + (b - a) * i / n
            pts.append((t, fixed) if horiz else (fixed, t))
    return pts


# Rect grown by n on every side.
def grow(rect, n):
    return (rect[0] - n, rect[1] - n, rect[2] + n, rect[3] + n)


# Cloud-edged region in a w x h box: the rect inset by r plus scallop discs on its border, never leaving rect.
def scallop(w, h, rect, r, seed):
    pts = border_points(rect, r)
    discs = [(cx, cy, r - int(noise.hash01(i, 0, seed) * 2.5)) for i, (cx, cy) in enumerate(pts)]
    ix0, iy0, ix1, iy1 = rect[0] + r, rect[1] + r, rect[2] - r, rect[3] - r
    out = []
    for y in range(h):
        row = []
        for x in range(w):
            cx, cy = x + 0.5, y + 0.5
            v = ix0 <= cx <= ix1 and iy0 <= cy <= iy1
            if not v:
                v = any(math.hypot(cx - dx - 0.5, cy - dy - 0.5) <= dr + 0.2 for dx, dy, dr in discs)
            row.append(v)
        out.append(row)
    return out


# Painted pool like style.pool, with the motif shifted by (ox, oy) for animation and a configurable inner ring.
def pool(inside, fill, crest, ink, rim, lip, motif, ox=0, oy=0):
    h, w = len(inside), len(inside[0])
    depth = kit.steps([[not v for v in row] for row in inside], 3)
    reach = kit.steps(inside, len(lip))
    out = canvas(w, h)
    for y in range(h):
        for x in range(w):
            if inside[y][x]:
                if depth[y][x] == 1:
                    k = rim
                elif depth[y][x] == 2:
                    k = ink
                else:
                    my, mx = y + oy, x + ox
                    ch = motif[my % MOTIF][(mx + (my // MOTIF % 2) * MOTIF // 2) % MOTIF]
                    k = crest if ch == "O" else ink if ch == "k" else fill
            elif reach[y][x] <= len(lip):
                k = lip[reach[y][x] - 1]
            else:
                continue
            px(out, x, y, k)
    return out


# Three frames of one lava pool: gold surface with drifting crests inside the hazard rectangle.
def lava(name):
    box, rect, sd = LAVA[name]
    inside = scallop(box, box, rect, SCALLOP[name], sd)
    if name == "prop.lava.large":
        isle = [[v > 0 for v in row] for row in noise.pool(box, box, grow(ISLAND, ISLAND_GROW), 0, 0.0, ISLAND_CORNER)]
        inside = [[a and not b for a, b in zip(ra, rb)] for ra, rb in zip(inside, isle)]
    frames = [pool(inside, "F0", "F1", "K0", "W0", LAVA_LIP, seed.LAVA_MOTIF, ox=-i * PHASE_STEP)
              for i in range(POOL_FRAMES)]
    return kit.checked(frames, name)


# Three frames of the water pool: sea fill with slip crests.
def water():
    inside = scallop(WATER_BOX, WATER_BOX, WATER_RECT, SCALLOP["water"], 21)
    frames = [pool(inside, "S1", "W0", "S0", "S2", POOL_LIP, WATER_MOTIF, ox=-i * PHASE_STEP)
              for i in range(POOL_FRAMES)]
    return kit.checked(frames, "prop.water")


# Superellipse size of (x, y) inside rect: below 1 inside, the level sets give the concentric lines.
def squircle(x, y, rect):
    cx, cy = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
    rx, ry = (rect[2] - rect[0]) / 2, (rect[3] - rect[1]) / 2
    return (abs(x + 0.5 - cx) / rx) ** PIT_POWER + (abs(y + 0.5 - cy) / ry) ** PIT_POWER


# The pit: a black void with concentric depth lines inside a clay lip.
def pit():
    raw = [[squircle(x, y, PIT_RECT) <= 1 for x in range(PIT_W)] for y in range(PIT_H)]
    inside = [[raw[y][x] and (raw[y][x - 1] or raw[y][x + 1]) and (raw[y - 1][x] or raw[y + 1][x])
               for x in range(PIT_W)] if 0 < y < PIT_H - 1 else [False] * PIT_W for y in range(PIT_H)]
    reach = kit.steps(inside, len(PIT_LIP))
    out = canvas(PIT_W, PIT_H)
    for y in range(PIT_H):
        for x in range(PIT_W):
            if inside[y][x]:
                px(out, x, y, "K0")
            elif reach[y][x] <= len(PIT_LIP):
                px(out, x, y, PIT_LIP[reach[y][x] - 1])
    for scale, key in PIT_RINGS:
        sub = [[squircle(x, y, PIT_RECT) <= scale ** PIT_POWER for x in range(PIT_W)] for y in range(PIT_H)]
        edge = kit.steps([[not v for v in row] for row in sub], 1)
        for y in range(PIT_H):
            for x in range(PIT_W):
                if sub[y][x] and edge[y][x] == 1:
                    px(out, x, y, key)
    return kit.checked([out], "prop.pit")
