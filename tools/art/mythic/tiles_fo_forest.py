import math
import random

from hhart.color import bayer

from .tiles_fo_kit import (DECAL, DOOR_LONG, EMBLEM, JAMB, T, canvas, copy, ellipse, falloff, h01,
                           images, mirror, outline, pick, polyline, rotate_cw, seg_dist, stamp, tnoise)

EARTH = ["K1", "E0", "E1", "E2"]
MOSS = ["G0", "G1", "G2"]
LEAF_COLS = {"d": "E1", "l": "E2", "o": "B1", "r": "W1", "k": "K1", "g": "G1", "G": "G2", "y": "G3"}


# Packed-earth ground key at (x, y): soft earth grit mixed with low moss, from a per-frame seed.
def ground(x, y, seed):
    n = tnoise(x, y, seed, cell=4)
    m = tnoise(x, y, seed + 40, cell=4)
    j = h01(x, y, seed + 7)
    if m > 0.6:
        if m > 0.68 and j < 0.45:
            return "G2" if (m > 0.78 and j < 0.08) else "G1"
        return "G0"
    if m > 0.55 and j < 0.35:
        return "G0"
    if n < 0.28 and j < 0.3:
        return "K1"
    if n > 0.62 and j < 0.4:
        return "E1"
    return "E1" if j < 0.04 else "E0"


# Earth base tile for one floor frame.
def earth(seed):
    cv = canvas(T, T)
    for y in range(T):
        for x in range(T):
            cv.set(x, y, ground(x, y, seed))
    return cv


# Moss patch over the ground: noise blob around (cx, cy) with radius r, lit on its upper left.
def moss(cv, cx, cy, r, seed, density=1.0):
    mask = [[False] * T for _ in range(T)]
    for y in range(T):
        for x in range(T):
            d = math.hypot(x + 0.5 - cx, (y + 0.5 - cy) * 1.2)
            n = tnoise(x, y, seed, cell=4)
            if n * density * falloff(d, r * 0.4, r) > 0.32:
                mask[y][x] = True
    for y in range(T):
        for x in range(T):
            if not mask[y][x]:
                continue
            up = y > 0 and mask[y - 1][x]
            left = x > 0 and mask[y][x - 1]
            down = y < T - 1 and mask[y + 1][x]
            k = "G1"
            if not up or not left:
                k = "G2" if h01(x, y, seed) < 0.7 else "G1"
            elif not down:
                k = "G0"
            cv.set(x, y, k)


# Short grass tuft with its base at (x, y).
def tuft(cv, x, y, tall=False):
    rows = ["y.G.", "G.GG", ".gg."] if tall else ["G.G", ".g."]
    stamp(cv, rows, LEAF_COLS, x, y - len(rows) + 1)


# Fallen leaf (a 4x3 or 3x3 grid) in one of a few shapes and colours.
def leaf(cv, x, y, shape, col="l"):
    shapes = [
        [".dl", "dl.", "k.."],
        ["dl..", ".dll", "..k."],
        [".l.", "dld", ".k."],
    ]
    m = dict(LEAF_COLS)
    m["l"] = LEAF_COLS[col]
    m["d"] = {"l": "E1", "o": "B0", "r": "R0"}[col]
    stamp(cv, shapes[shape], m, x, y)


# Small pebble: lit top-left stone with a dark underside.
def pebble(cv, x, y, big=False):
    rows = [".56.", "5443", ".33."] if big else ["54", "31"]
    stamp(cv, rows, {"6": "K6", "5": "K5", "4": "K4", "3": "K3", "1": "K1"}, x, y)


# Sunken ruin flagstone: an irregular flat slab, lit on its upper left, half buried in earth and moss.
def flagstone(cv, cx, cy, rx, ry, seed):
    inside = lambda x, y: ((x + 0.5 - cx) / rx) ** 4 + ((y + 0.5 - cy) / ry) ** 4 <= 1.0 - 0.5 * h01(x // 2, y // 2, seed)
    for y in range(T):
        for x in range(T):
            if not inside(x, y):
                continue
            k = "K3" if h01(x, y, seed + 3) < 0.7 else "E0"
            if not inside(x, y - 1) or not inside(x - 1, y):
                k = "K4" if h01(x, y, seed + 4) < 0.7 else "K3"
            elif not inside(x, y + 1) or not inside(x + 1, y):
                k = "K1"
            cv.set(x, y, k)
    for y in range(T):
        for x in range(T):
            if tnoise(x, y, seed, cell=4) > 0.58 and inside(x, y):
                cv.set(x, y, "G1" if h01(x, y, seed + 1) < 0.6 else "G0")


# Root arching out of the earth along a list of points, lit on top, dark below.
def root(cv, pts):
    line = polyline(pts)
    for x, y in line:
        cv.set(x, y + 1, "K1")
    for x, y in line:
        cv.set(x, y, "E1")
    for i, (x, y) in enumerate(line):
        if 0 < i < len(line) - 1:
            cv.set(x, y - 1, "E2" if i % 4 else "E1")


# The eight forest floor frames: 0..3 calm earth, 4..7 rarer detail.
def floor():
    out = [earth(sd) for sd in (11, 12, 13, 14)]
    f = earth(15)
    flagstone(f, 8, 8, 5.5, 4.5, 115)
    out.append(f)
    f = earth(16)
    root(f, [(2, 11), (5, 9), (9, 9), (12, 11)])
    out.append(f)
    f = earth(17)
    tuft(f, 4, 7)
    tuft(f, 11, 12)
    out.append(f)
    f = earth(18)
    leaf(f, 3, 3, 1)
    leaf(f, 10, 9, 0, "o")
    out.append(f)
    return out


THICKET_ROWS = 10
STONE_TOP = 10


# Leafy thicket texture over rows y0..y1 of cv: dark depths, clumps lit on the upper left.
def thicket(cv, x0, x1, y0, y1, seed, period=T):
    def t(x, y):
        return tnoise(x, y, seed, cell=4, period=period)
    for y in range(y0, y1):
        for x in range(x0, x1):
            v = t(x, y) + 0.1 - 0.1 * (y - y0 < 1)
            if v > 0.5:
                k = "G1"
                if t(x - 1, y - 1) <= 0.5 or t(x, y - 1) <= 0.47:
                    k = "G2"
                elif t(x + 1, y + 1) <= 0.5:
                    k = "G0"
            elif v > 0.4:
                k = "G0"
            else:
                k = "K1" if v > 0.3 else "K0"
            cv.set(x, y, k)


# Tree trunk 3 px wide at column x from row y0 down to y1: lit left edge, shaded right.
def trunk(cv, x, y0, y1, seed):
    for y in range(y0, y1):
        cv.set(x - 1, y, "K0")
        cv.set(x, y, "E2" if h01(x, y, seed) < 0.7 else "E1")
        cv.set(x + 1, y, "E1" if h01(x + 1, y, seed) < 0.6 else "A0")
        cv.set(x + 2, y, "A0")
        cv.set(x + 3, y, "K0")
        if h01(x + 1, y, seed + 1) < 0.15:
            cv.set(x + 1, y, "K2")


# Low course of mossy ruined stone across rows STONE_TOP..15, with joints at the given columns.
def stone_course(cv, joints, seed, x0=0, x1=T):
    rows = {STONE_TOP: "K5", 11: "K4", 12: "K4", 13: "K3", 14: "K2", 15: "K1"}
    for y, k in rows.items():
        for x in range(x0, x1):
            cv.set(x, y, k)
    for j in joints:
        for y in range(STONE_TOP, 15):
            cv.set(j, y, "K1")
        cv.set(j + 1, STONE_TOP + 1, "K5")
    for x in range(x0, x1):
        m = tnoise(x, 0, seed, cell=4)
        if m > 0.45:
            cv.set(x, STONE_TOP, "G1" if m < 0.6 else "G2")
            if m > 0.62:
                cv.set(x, STONE_TOP + 1, "G1")
                if m > 0.7:
                    cv.set(x, STONE_TOP + 2, "G0")
        if h01(x, 12, seed) < 0.1:
            cv.set(x, 12, "K3")


# Plain north wall: thicket with tree trunks above a mossy stone course.
def north_plain(seed, trunks, joints):
    cv = canvas(T, T)
    thicket(cv, 0, T, 0, THICKET_ROWS, seed)
    for tx in trunks:
        trunk(cv, tx, 1, THICKET_ROWS, seed)
        for x in range(tx - 1, tx + 4):
            if tnoise(x, 3, seed + 5, cell=4) > 0.55:
                cv.set(x, 2, "G1")
                cv.set(x, 1, "G2")
    stone_course(cv, joints, seed + 3)
    return cv


# Ivy strand: leaves along a path of points, alternating sides.
def ivy(cv, pts):
    for i, (x, y) in enumerate(polyline(pts)):
        cv.set(x, y, "G0")
        if i % 3 == 0:
            side = 1 if (i // 3) % 2 else -1
            cv.set(x + side, y, "G2")
            cv.set(x + side, y + 1, "G1")


# Decorated north wall: a carved ruin block wound with ivy.
def north_ruin():
    cv = north_plain(31, [], [])
    x0, x1, y0, y1 = 2, 14, 2, 15
    for y in range(y0, y1):
        for x in range(x0, x1):
            k = "K4"
            if y == y0 or x == x0:
                k = "K5"
            elif x == x1 - 1 or y == y1 - 1:
                k = "K3"
            cv.set(x, y, k)
    for y in range(y0, y1):
        cv.set(x0 - 1, y, "K1")
        cv.set(x1, y, "K1")
    cv.rect(x0, y0 - 1, x1, y0, "K1")
    spiral = [
        ".2222222.",
        ".2.....2.",
        ".2.222.2.",
        ".2.2.2.2.",
        ".2.2...2.",
        ".2.22222.",
    ]
    stamp(cv, spiral, {"2": "K2"}, 4, 4)
    for x in range(x0, x1):
        cv.set(x, 11, "K3")
    cv.set(9, y0, "K3")
    cv.set(10, y0, "K3")
    cv.set(10, y0 + 1, "K3")
    ivy(cv, [(3, 1), (5, 4), (4, 8), (6, 12), (5, 14)])
    ivy(cv, [(12, 1), (11, 3)])
    for x in range(T):
        cv.set(x, 15, "K1")
    return cv


# Decorated north wall: a dark hollow in the thicket with glowing eyes, mushrooms on the stones below.
def north_hollow():
    cv = north_plain(37, [], [6])
    ellipse(cv, 8, 5.5, 4.6, 3.6, "K0")
    for x, y in ((4, 3), (5, 2), (11, 2), (12, 3), (8, 1)):
        cv.set(x, y, "G0")
    for x, y in ((6, 5), (10, 5)):
        cv.set(x, y, "X1")
    cv.set(7, 5, "X0")
    cv.set(11, 5, "X0")
    for x, k in ((2, "H0"), (3, "H1"), (12, "H0"), (13, "H0")):
        cv.set(x, STONE_TOP - 1, k)
    cv.set(3, STONE_TOP, "P0")
    cv.set(12, STONE_TOP, "P0")
    return cv


# The six forest north wall frames.
def wall_north():
    return [
        north_plain(21, [3], [9]),
        north_plain(22, [10], [4]),
        north_plain(23, [], [12]),
        north_plain(24, [6, 13], [2]),
        north_ruin(),
        north_hollow(),
    ]


# Wall top seen from above in (u, v) space, v = 0 on the room side; tiles along u.
# kind: "hedge", "bramble" or "stone"; edge draws the lit inner lip.
def wall_top(seed, kind, edge=True):
    cv = canvas(T, T)
    thicket(cv, 0, T, 0, T, seed)
    if kind == "bramble":
        for k, (base, amp, phase) in enumerate(((6, 2.5, 0.0), (10, 2.0, 2.6))):
            for u in range(T):
                a = u / T * 2 * math.pi
                v = round(base + amp * math.sin(a + phase) + 1.2 * math.sin(2 * a + phase * 1.7))
                cv.set(u, v + 1, "K0")
                cv.set(u, v, "A0" if (u + k) % 4 else "E1")
                if (u * 7 + k * 3) % 6 == 0:
                    cv.set(u, v - 1, "E2")
                    cv.set(u, v + 2, "K0")
    if kind == "stone":
        rows = [
            ".5444.",
            "544443",
            "444431",
            ".3331.",
        ]
        stamp(cv, rows, {"5": "K5", "4": "K4", "3": "K3", "1": "K1"}, 6, 7)
        for v in range(7, 11):
            for u in range(6, 12):
                if cv.get(u, v) in ("K4", "K5") and tnoise(u, v, seed + 9, cell=4) > 0.6:
                    cv.set(u, v, "G2")
    if edge:
        for u in range(T):
            cv.set(u, 0, "G2" if h01(u, 0, seed) < 0.8 else "G3")
            cv.set(u, 1, "G1" if h01(u, 1, seed) < 0.7 else "G2")
            cv.set(u, 2, "G0" if cv.get(u, 2) in ("K0", "K1") else cv.get(u, 2))
    return cv


# South wall frames (lit edge on top).
def wall_south():
    return [wall_top(41, "hedge"), wall_top(42, "bramble"), wall_top(43, "stone")]


# West wall frames (lit edge on the right).
def wall_west():
    return [rotate_cw(wall_top(s, k)) for s, k in ((44, "hedge"), (45, "bramble"), (46, "hedge"))]


# Corners NW, NE, SW, SE: wall tops, lit only where they meet the side walls' lips.
def wall_corner():
    nw = rotate_cw(wall_top(47, "hedge"))
    sw = wall_top(48, "hedge", edge=False)
    for x, y, k in ((15, 0, "G2"), (14, 0, "G2"), (15, 1, "G1"), (14, 1, "G1")):
        sw.set(x, y, k)
    return [nw, mirror(nw), sw, mirror(sw)]


TORCH_C = (8, 6)
GLOW = ["G0", "G1", "G3", "X1", "F3"]
FIREFLIES = [
    [(6, 5, "F3"), (9, 7, "X1"), (11, 4, "F2"), (4, 12, "X1")],
    [(7, 4, "F2"), (10, 6, "F3"), (5, 8, "X1"), (12, 13, "X1")],
    [(8, 6, "F3"), (6, 7, "F2"), (10, 4, "X1"), (3, 11, "F2")],
    [(9, 5, "F2"), (7, 7, "X1"), (5, 4, "F3"), (13, 12, "F2")],
]
TORCH_POWER = [1.0, 0.85, 1.05, 0.9]


# Glowing firefly hollow: a bark-ringed knot hole in pale green-gold light, four flicker frames.
def torch():
    out = []
    cx, cy = TORCH_C
    for f in range(4):
        cv = canvas(T, T)
        for y in range(T):
            for x in range(T):
                d = math.hypot((x + 0.5 - cx) / 6.5, (y + 0.5 - cy - 0.5) / 6.0)
                if d <= 1.0:
                    ang = math.atan2(y + 0.5 - cy - 0.5, x + 0.5 - cx)
                    if d > 0.8:
                        lit = math.cos(ang + 2.4)
                        k = "E2" if lit > 0.5 else ("E1" if lit > -0.2 else "A0")
                        if d > 0.93:
                            k = "K0"
                    elif d > 0.7:
                        k = "K0"
                    else:
                        t = (1 - d / 0.7) * TORCH_POWER[f]
                        k = GLOW[min(len(GLOW) - 1, int(t * len(GLOW)))]
                    cv.set(x, y, k)
        for x, y, k in ((4, 1, "G1"), (5, 1, "G2"), (6, 0, "G1"), (10, 0, "G0"), (11, 1, "G1"), (3, 2, "G0")):
            cv.set(x, y, k)
        for x, y in ((6, 12), (6, 13), (7, 14), (10, 12), (10, 13), (9, 14), (9, 15), (7, 15)):
            cv.set(x, y, "A0" if (x + y) % 3 else "E1")
        for x, y, k in FIREFLIES[f]:
            cv.set(x, y, k)
        out.append(cv)
    return out


# Ruined stone door post, JAMB px wide, seen from the front over rows 0..h-1 with ivy.
def post_front(cv, x0, h, seed, broken):
    for y in range(h):
        for i in range(JAMB):
            k = "K5" if i in (2, 3) else ("K6" if i == 1 else "K3")
            if i in (0, JAMB - 1):
                k = "K0"
            if y % 5 == 4 and 0 < i < JAMB - 1:
                k = "K2"
            cv.set(x0 + i, y, k)
    for i in range(JAMB):
        if broken and i >= 3:
            continue
        cv.set(x0 + i, 0, "K0" if i in (0, JAMB - 1) else "K7")
    for y in range(1, h, 3):
        if h01(x0, y, seed) < 0.6:
            cv.set(x0 + 1 + (y % 2) * 2, y, "G1")
            cv.set(x0 + 2 + (y % 2) * 2, y + 1, "G2")


# Canopy overhang across the top of a doorway: a leafy edge hanging down to row about 3.
def canopy(cv, x0, x1, seed):
    for x in range(x0, x1):
        depth = 2 + round(2 * tnoise(x, 0, seed, cell=4, period=128))
        for y in range(depth):
            v = tnoise(x, y, seed + 1, cell=4, period=128)
            k = "G1" if v > 0.5 else "G0"
            if y == depth - 1:
                k = "G2" if v > 0.55 else "G0"
            cv.set(x, y, k)


# North door, front view: ruined posts, a dark way through the thicket with green light; shut: briar lattice.
def door_north():
    out = []
    for shut in (False, True):
        cv = canvas(DOOR_LONG, T)
        x0, x1 = JAMB, DOOR_LONG - JAMB
        for y in range(T):
            for x in range(x0, x1):
                c = 1 - abs(x - (x0 + x1) / 2) / ((x1 - x0) / 2)
                t = (y - 2) / 12 * (0.45 + 0.55 * c)
                cv.set(x, y, pick(["K0", "K0", "K1", "G0", "G1", "G2"], t, x, y))
        if shut:
            for y in range(T):
                for x in range(x0, x1):
                    a, b = (x + y) % 8, (x - y) % 8
                    if a in (0, 1) or b in (0, 1):
                        k = "E1"
                        if a == 0 or b == 0:
                            k = "E2" if (a == 0) != (b == 0) else "E1"
                        cv.set(x, y, k)
                    elif a == 2 or b == 2:
                        cv.set(x, y, "K0")
                    else:
                        cv.set(x, y, "K1")
            for x in range(x0, x1):
                if (x - x0) % 8 == 4:
                    for y in (3, 11):
                        cv.set(x, y - 1, "B2")
                        cv.set(x + 1, y, "B1")
            for x in range(x0, x1):
                cv.set(x, 7, "A0")
                cv.set(x, 6, "E2" if x % 3 else "E1")
                cv.set(x, 8, "K0")
                if x % 6 == 2:
                    cv.set(x, 5, "E2")
                    cv.set(x, 9, "G1")
                    cv.set(x + 1, 9, "G2")
            for x in range(x0 + 3, x1 - 2, 11):
                stamp(cv, [".G", "Gg", "g."], {"G": "G2", "g": "G1"}, x, 2 + (x * 5) % 9)
        else:
            for x, y in ((24, 7), (31, 10), (45, 6), (52, 9), (38, 11), (60, 8)):
                cv.set(x, y, "X1")
        canopy(cv, x0, x1, 51)
        for x in range(x0, x1):
            cv.set(x, 14, "K5" if not shut else "K4")
            cv.set(x, 15, "K3" if x % 9 else "K1")
        post_front(cv, 0, T, 52, True)
        post_front(cv, DOOR_LONG - JAMB, T, 53, False)
        out.append(cv)
    return out


# Ruined post top seen from above, JAMB px across the wall and T deep.
def post_top(cv, u0, seed):
    for v in range(T):
        for i in range(JAMB):
            k = "K5"
            if i == 0 or v == 0:
                k = "K6"
            if i == JAMB - 1 or v == T - 1:
                k = "K3"
            cv.set(u0 + i, v, k)
    for v in range(2, T - 2):
        if tnoise(u0, v, seed, cell=4) > 0.55:
            cv.set(u0 + 2, v, "G1")
            cv.set(u0 + 3, v, "G2" if v % 2 else "G1")
    cv.set(u0 + 2, 7, "K3")
    cv.set(u0 + 3, 8, "K3")


# South door in (u, v) space, v = 0 on the room side: open path or stakes and briars.
def door_side(shut):
    cv = canvas(DOOR_LONG, T)
    x0, x1 = JAMB, DOOR_LONG - JAMB
    for v in range(T):
        for u in range(x0, x1):
            c = 1 - abs(u - (x0 + x1) / 2) / ((x1 - x0) / 2)
            near = max(0.0, 1 - v / 7) * (0.6 + 0.4 * c)
            far = max(0.0, (v - 8) / 7) * c
            k = pick(["K0", "K1", "E0"], near, u, v)
            if far > 0.05:
                k = pick(["K0", "G0", "G1", "G2"], far * 1.1, u, v)
            cv.set(u, v, k)
    for u in range(x0, x1):
        cv.set(u, 0, "K5")
        cv.set(u, 1, "K4" if u % 7 else "K2")
        cv.set(u, 2, "K2")
    for u in list(range(x0, x0 + 3)) + list(range(x1 - 3, x1)):
        for v in range(T):
            if tnoise(u, v, 62, cell=4) > 0.45 - 0.1 * (u in (x0, x1 - 1)):
                cv.set(u, v, "G1" if tnoise(u - 1, v - 1, 62, cell=4) > 0.45 else "G2")
    if shut:
        for v in range(3, 14):
            for u in range(x0, x1):
                cv.set(u, v, "K0" if (u + v) % 3 else "K1")
        for k, phase in ((0, 0.0), (1, 1.7), (2, 3.6)):
            for u in range(x0, x1):
                v = round(8 + 3.2 * math.sin(u / 7.0 + phase))
                cv.set(u, v + 1, "K0")
                cv.set(u, v, "A0" if k else "E1")
                if (u + 2 * k) % 4 == 0:
                    cv.set(u, v - 1, "E2")
        for u in range(x0 + 3, x1 - 2, 6):
            stamp(cv, [".21.", "2EE1", "1EE0", ".00."], {"2": "E2", "E": "E1", "1": "A0", "0": "K0"}, u, 6)
    post_top(cv, 0, 63)
    post_top(cv, DOOR_LONG - JAMB, 64)
    return cv


# South door frames.
def door_south():
    return [door_side(False), door_side(True)]


# West door frames (the south door turned so the room side faces right).
def door_west():
    return [rotate_cw(door_side(False)), rotate_cw(door_side(True))]


MUSHROOM = [".lh.", "lddh", ".s1."]


# Leaf litter: a loose drift of fallen leaves and a twig.
def decal_leaves():
    cv = canvas(DECAL, DECAL)
    rng = random.Random(71)
    for _ in range(22):
        a, r = rng.uniform(0, 2 * math.pi), 12 * math.sqrt(rng.random())
        x, y = round(16 + r * math.cos(a) - 2), round(16 + r * math.sin(a) * 0.8 - 1)
        leaf(cv, x, y, rng.randrange(3), rng.choice("llor"))
    for x, y in polyline([(8, 22), (13, 20), (19, 21), (23, 19)]):
        cv.set(x, y, "A0")
        cv.set(x, y + 1, "K1")
    return cv


# Mushroom ring: a darker ring of moss with small pale-capped mushrooms around it.
def decal_mushrooms():
    cv = canvas(DECAL, DECAL)
    for y in range(DECAL):
        for x in range(DECAL):
            d = math.hypot(x + 0.5 - 16, (y + 0.5 - 16) * 1.15)
            if abs(d - 10.5) < 1.6 and h01(x, y, 72) < 0.7:
                cv.set(x, y, "G0" if h01(x, y, 73) < 0.7 else "G1")
    m = {"l": "E2", "h": "H0", "d": "E1", "s": "K6", "1": "K1"}
    for i in range(9):
        a = i / 9 * 2 * math.pi + 0.3 * math.sin(i * 2.3)
        x, y = round(16 + 10.5 * math.cos(a) - 2), round(16 + 9 * math.sin(a) - 1)
        stamp(cv, MUSHROOM if i % 3 else [".h.", "ldh", ".s."], m, x, y)
    return cv


# Thick root (2 px) along a path, lit on top, shadowed below.
def thick_root(cv, pts):
    line = polyline(pts)
    for x, y in line:
        cv.set(x, y + 2, "K1")
    for x, y in line:
        cv.set(x, y + 1, "A0")
        cv.set(x, y, "E1")
    for i, (x, y) in enumerate(line):
        if i % 5 == 2:
            cv.set(x, y, "E2")


# Roots: gnarled roots breaking the surface and diving back under.
def decal_roots():
    cv = canvas(DECAL, DECAL)
    thick_root(cv, [(0, 9), (6, 11), (12, 10), (18, 13), (24, 13), (30, 17)])
    root(cv, [(12, 11), (14, 16), (13, 21), (16, 26)])
    root(cv, [(22, 14), (25, 20), (29, 23)])
    root(cv, [(4, 12), (5, 17), (8, 20)])
    return cv


# Mossy broken column drum lying flat: fluted rim, cracked face, moss.
def decal_drum():
    cv = canvas(DECAL, DECAL)
    cx, cy, r = 16, 15, 11.5
    for y in range(DECAL):
        for x in range(DECAL):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            flute = math.cos(ang * 14) > 0.6
            if d <= r - (0.9 if flute else 0):
                k = "K3"
                if d > r - 2.2:
                    k = "K4" if dx + dy < 0 else "K2"
                if -0.3 < ang < 0.5 and d > 6:
                    k = None
                if k:
                    cv.set(x, y, k)
    for x, y in ((16, 15), (18, 15), (19, 16), (21, 17), (14, 15), (13, 14), (11, 14)):
        cv.set(x, y, "K1")
    for y in range(DECAL):
        for x in range(DECAL):
            if cv.px[y][x] in ("K3", "K4") and tnoise(x, y, 74, cell=4, period=32) > 0.58:
                cv.set(x, y, "G1" if tnoise(x - 1, y - 1, 74, cell=4, period=32) > 0.58 else "G2")
    src = [r[:] for r in cv.px]
    for y in range(DECAL):
        for x in range(DECAL - 1):
            if src[y][x] is not None and src[y][x + 1] is None and x + 1 > cx:
                cv.set(x + 1, y, "K1")
    for x in range(DECAL):
        for y in range(DECAL - 1, 0, -1):
            if cv.px[y][x] is None and cv.px[y - 1][x] not in (None, "K1"):
                cv.set(x, y, "K1")
                break
    return cv


# Shed snake skin: a pale, scaly, translucent S-curve.
def decal_skin():
    cv = canvas(DECAL, DECAL)
    pts = [(16 + 7 * math.sin(t / 48 * 2 * math.pi * 1.6), 3 + t / 2) for t in range(0, 52)]
    for i, (px, py) in enumerate(pts):
        w = 2.1 if 6 < i < 40 else (1.6 if i <= 6 else 1.3)
        for y in range(int(py - 2), int(py + 3)):
            for x in range(int(px - 3), int(px + 4)):
                if math.hypot(x + 0.5 - px, y + 0.5 - py) <= w:
                    edge = math.hypot(x + 0.5 - px, y + 0.5 - py) > w - 0.8
                    k = "K4" if edge else ("K5" if (x + y) % 2 else "K4")
                    if not edge and (x * 3 + y) % 5 == 0:
                        k = "K6"
                    cv.set(x, y, k)
    return cv


# Shallow muddy puddle: dark water with a cool reflection and a wet lip.
def decal_puddle():
    cv = canvas(DECAL, DECAL)
    for y in range(DECAL):
        for x in range(DECAL):
            d = math.hypot((x + 0.5 - 16) / 12, (y + 0.5 - 17) / 7.5)
            d += 0.35 * (tnoise(x, y, 75, cell=8, period=32) - 0.5)
            if d < 1.0:
                k = "K1" if d < 0.78 else "E0"
                cv.set(x, y, k)
    for y in range(DECAL):
        for x in range(DECAL):
            if cv.px[y][x] == "K1" and cv.get(x, y - 1) in (None, "E0") and cv.get(x, y - 2) is not None:
                cv.set(x, y, "T0")
            if cv.px[y][x] == "E0" and (cv.get(x, y - 1) == "K1" or cv.get(x - 1, y) == "K1") and x > 16:
                cv.set(x, y, "E1")
    for x, y in polyline([(10, 16), (15, 15), (20, 15)]):
        cv.set(x, y, "T1")
    cv.set(13, 18, "T1")
    cv.set(14, 18, "T1")
    cv.set(16, 15, "T2")
    return cv


# The six forest decals.
def decals():
    return [decal_leaves(), decal_mushrooms(), decal_roots(), decal_drum(), decal_skin(), decal_puddle()]


# Centreline points of the serpent: the spiral coil from tail to neck root, then seven necks to their heads.
def serpent_paths(c, cy):
    turns = 2.0
    end = turns * 2 * math.pi
    r0, r1 = 6, 36
    coil = []
    th = 0.0
    while th <= end:
        r = r0 + (r1 - r0) * th / end
        ang = th - end - math.pi / 2
        coil.append((c + r * math.cos(ang), cy + r * math.sin(ang), min(5.5, 1.6 + th * 0.8)))
        th += 0.6 / max(r, 6)
    rx, ry, _ = coil[-1]
    necks, heads = [], []
    for i in range(7):
        a = -math.pi / 2 + (i - 3) * 0.42
        L = 50 - abs(i - 3) * 3
        hx, hy = rx + L * math.cos(a), ry + L * math.sin(a)
        bend = 6 * (1 if i % 2 else -1)
        ctrl = (rx + (hx - rx) * 0.5 - math.sin(a) * bend, ry + (hy - ry) * 0.5 + math.cos(a) * bend)
        pts = []
        for s in range(41):
            t = s / 40
            x = (1 - t) ** 2 * rx + 2 * (1 - t) * t * ctrl[0] + t * t * hx
            y = (1 - t) ** 2 * ry + 2 * (1 - t) * t * ctrl[1] + t * t * hy
            pts.append((x, y, 4.4 - 1.4 * t))
        necks.append(pts)
        heads.append((hx + 2 * math.cos(a), hy + 2 * math.sin(a), a))
    return coil, necks, heads


# Distance-to-centreline field of a list of (x, y, half-width) points, minimised into field.
def stroke(field, pts):
    for x0, y0, w in pts:
        for y in range(int(y0 - w - 2), int(y0 + w + 3)):
            for x in range(int(x0 - w - 2), int(x0 + w + 3)):
                if 0 <= x < EMBLEM and 0 <= y < EMBLEM:
                    d = math.hypot(x + 0.5 - x0, y + 0.5 - y0) / w
                    if d < field[y][x]:
                        field[y][x] = d


# Coiled many-headed serpent laid out in mossy stones inside a ring of stones.
def emblem():
    cv = canvas(EMBLEM, EMBLEM)
    c, cy = EMBLEM / 2, EMBLEM / 2 + 28
    field = [[9.0] * EMBLEM for _ in range(EMBLEM)]
    coil, necks, heads = serpent_paths(c, cy)
    stroke(field, coil)
    for n in necks:
        stroke(field, n)
    eyes = []
    for hx, hy, a in heads:
        dx, dy = math.cos(a), math.sin(a)
        for y in range(int(hy - 8), int(hy + 9)):
            for x in range(int(hx - 8), int(hx + 9)):
                u = (x + 0.5 - hx) * dx + (y + 0.5 - hy) * dy
                v = -(x + 0.5 - hx) * dy + (y + 0.5 - hy) * dx
                d = math.hypot(u / 7.5, v / max(2.0, 5.6 - 0.35 * u))
                if 0 <= x < EMBLEM and 0 <= y < EMBLEM and d < field[y][x]:
                    field[y][x] = d
        eyes.append((round(hx - dy * 2.5), round(hy + dx * 2.5)))
        eyes.append((round(hx + dy * 2.5), round(hy - dx * 2.5)))
    ring = lambda x, y: abs(math.hypot(x + 0.5 - c, y + 0.5 - c) - 76) < 2.2
    for by in range(0, EMBLEM, 4):
        off = (by // 4) % 2 * 2
        for bx in range(0, EMBLEM, 4):
            sx = int(bx + off)
            mx, my = sx + 1, by + 1
            if not (0 <= mx < EMBLEM and 0 <= my < EMBLEM):
                continue
            f = field[my][mx]
            if f < 1.0:
                if f > 0.62:
                    keys = ("K2", "K3", "K4")
                elif h01(mx, my, 82) < 0.3:
                    keys = ("G0", "G1", "G2")
                else:
                    keys = ("K3", "K4", "K5")
            elif ring(mx, my):
                keys = ("K2", "K3", "K3") if h01(mx, my, 83) < 0.75 else ("G0", "G0", "G1")
            else:
                continue
            lo, mid, hi = keys
            drop = int(h01(sx, by, 84) * 6)
            for j in range(3):
                for i in range(3):
                    if drop < 4 and (i, j) == ((0, 0), (2, 0), (0, 2), (2, 2))[drop]:
                        continue
                    k = hi if i + j == 0 else (lo if i + j >= 3 else mid)
                    cv.set(sx + i, by + j, k)
    for x, y in eyes:
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            cv.set(x + dx - 1, y + dy - 1, "K1")
        cv.set(x, y, "G2")
    return cv


# All forest sprites as (name, frames, fps).
def sprites():
    return [
        ("floor", images(floor()), 0),
        ("wall.north", images(wall_north()), 0),
        ("wall.south", images(wall_south()), 0),
        ("wall.west", images(wall_west()), 0),
        ("wall.corner", images(wall_corner()), 0),
        ("wall.torch", images(torch()), 10),
        ("door.north", images(door_north()), 0),
        ("door.south", images(door_south()), 0),
        ("door.west", images(door_west()), 0),
        ("decal", images(decals()), 0),
        ("emblem", images([emblem()]), 0),
    ]
