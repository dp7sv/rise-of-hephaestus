import math
import random

from .seed import GREEK_KEY
from .tiles_fo_kit import (DECAL, DOOR_LONG, EMBLEM, JAMB, T, canvas, ellipse, h01, images, mirror,
                           pick, polyline, rotate_cw, stamp, tnoise)

WHITE = {"base": "O2", "vein": "K8", "joint": "P0", "deep": "O1"}
WARM = {"base": "K8", "vein": "H0", "joint": "P0", "deep": "O1"}


# Wandering vein from (x, y) heading (dx, dy) for n steps, drawn in key k on base pixels only.
def vein(cv, x, y, dx, dy, n, k, seed, base):
    rng = random.Random(seed)
    for _ in range(n):
        if 1 <= x < T - 1 and 1 <= y < T - 1 and cv.px[y][x] == base and rng.random() < 0.75:
            cv.set(x, y, k)
        if rng.random() < 0.35:
            x += rng.choice((-1, 0, 1)) if dx == 0 else 0
            y += rng.choice((-1, 0, 1)) if dy == 0 else 0
        x += dx
        y += dy


# One marble floor slab: joint on the right and bottom, lit top-left lip, faint veins.
def slab(m, seed, veins=2):
    cv = canvas(T, T)
    for y in range(T):
        for x in range(T):
            k = m["base"]
            if x == T - 1 or y == T - 1:
                k = m["joint"]
            cv.set(x, y, k)
    cv.set(T - 1, T - 1, m["deep"])
    rng = random.Random(seed)
    for i in range(veins):
        if rng.random() < 0.5:
            vein(cv, rng.randint(1, 5), rng.randint(2, 13), 1, rng.choice((-1, 1)) if rng.random() < 0.3 else 0,
                 rng.randint(7, 13), m["vein"], seed + i, m["base"])
        else:
            vein(cv, rng.randint(2, 13), rng.randint(1, 5), rng.choice((-1, 1)) if rng.random() < 0.3 else 0, 1,
                 rng.randint(7, 13), m["vein"], seed + i, m["base"])
    return cv


# Cloud wisp drifting over a slab: a sparse streak of cool white.
def wisp(cv):
    for y, x0, x1 in ((6, 5, 10), (7, 2, 13), (8, 6, 11)):
        for x in range(x0, x1):
            if (x + y) % 2 == 0:
                cv.set(x, y, "U0")


# Small gold cabochon set into the joint crossing at the slab's lower right.
def cabochon(cv):
    stamp(cv, [".n", "nN"], {"n": "N0", "N": "N1"}, T - 2, T - 2)


# The eight Olympus floor frames: 0..3 plain marble, 4..7 rarer detail.
def floor():
    out = [slab(WHITE, 201), slab(WHITE, 202, 1), slab(WHITE, 209, 2), slab(WARM, 203)]
    f = slab(WHITE, 205, 1)
    cabochon(f)
    out.append(f)
    f = slab(WHITE, 206, 0)
    wisp(f)
    out.append(f)
    out.append(slab(WARM, 207, 2))
    f = slab(WHITE, 208, 1)
    cabochon(f)
    out.append(f)
    return out


# Gold meander band (the seed Greek key) across rows y0..y0+5 of a canvas.
def meander(cv, x0, x1, y0):
    for j, row in enumerate(GREEK_KEY):
        for x in range(x0, x1):
            ch = row[(x - 4) % 8]
            cv.set(x, y0 + j, "N1" if ch == "r" else "O1")


# Engaged fluted pilaster, 5 px wide at column x, rows y0..y1 with a gold capital.
def pilaster(cv, x, y0, y1):
    cols = ["O1", "O3", "O1", "O3", "O0"]
    for y in range(y0, y1):
        for i, k in enumerate(cols):
            cv.set(x + i, y, k)
    for i in range(5):
        cv.set(x + i, y0, "N1" if i < 4 else "N0")
        cv.set(x + i, y0 + 1, "N0")
        cv.set(x + i, y1 - 1, "O2" if i < 4 else "O0")


# Plain Olympus north wall: cornice, gold meander band, marble face, pilaster at the tile edge.
def north_plain(seed, crack=False):
    cv = canvas(T, T)
    for x in range(T):
        cv.set(x, 0, "O3")
        cv.set(x, 1, "O2")
        cv.set(x, 2, "O0")
        for y in range(9, 14):
            cv.set(x, y, "O2")
        cv.set(x, 9, "O1")
        cv.set(x, 14, "O1")
        cv.set(x, 15, "O0")
    meander(cv, 0, T, 3)
    for i in range(3):
        vein(cv, 5 + (seed * 3 + i * 4) % 9, 10, 0, 1, 3, "P0", seed + i, "O2")
    if crack:
        for x, y in ((9, 10), (10, 11), (10, 12), (11, 13)):
            cv.set(x, y, "O0")
    pilaster(cv, 0, 3, 15)
    return cv


# Decorated north wall: a round relief medallion with a gold rim.
def north_medallion():
    cv = north_plain(301)
    cx, cy = 10.5, 8.5
    for y in range(T):
        for x in range(5, T):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if d <= 5.2:
                k = "O2"
                if d > 4.3:
                    k = "N1" if (x + 0.5 - cx) + (y + 0.5 - cy) < 0 else "N0"
                cv.set(x, y, k)
    head = [
        "..33..",
        ".3322.",
        "3322..",
        ".322..",
        "..22..",
        ".2222.",
    ]
    stamp(cv, head, {"3": "O3", "2": "O1"}, 8, 6)
    return cv


# Decorated north wall: an arched niche holding a small gold tripod.
def north_niche():
    cv = north_plain(302)
    rows = [
        "...0000...",
        "..0KKKK0..",
        ".0KKKKKK0.",
        ".0KKKKKK0.",
        ".0KKKKKK0.",
        ".0KKKKKK0.",
        ".0KKKKKK0.",
        ".0KKKKKK0.",
        ".0KKKKKK0.",
        ".3333333300",
    ]
    stamp(cv, rows, {"0": "O0", "K": "K5", "3": "O3"}, 5, 4)
    tripod = [
        "nyyyn.",
        ".nNN..",
        "..n...",
        ".n.n..",
        "n...n.",
    ]
    stamp(cv, tripod, {"n": "N0", "N": "N1", "y": "F2"}, 7, 8)
    return cv


# The six Olympus north wall frames.
def wall_north():
    return [north_plain(311), north_plain(312), north_plain(313, True), north_plain(314),
            north_medallion(), north_niche()]


RAIL_END = 8


# Sky beyond the balustrade in (u, v) space from row v0 down, with cloud puffs.
def sky(cv, v0, seed):
    for v in range(v0, T):
        for u in range(T):
            k = "S1" if v < T - 2 or (u + v) % 2 else "S0"
            c = tnoise(u, v, seed, cell=8)
            if c > 0.56:
                k = "O3" if c > 0.64 else "U0"
            elif c > 0.52:
                k = "V1"
            cv.set(u, v, k)


# Balustrade top in (u, v) space, v = 0 on the room side; kind "rail", "post" or "cloud".
def wall_top(seed, kind, edge=True):
    cv = canvas(T, T)
    sky(cv, RAIL_END + 1, seed)
    for u in range(T):
        cv.set(u, 0, "O3" if edge else "O2")
        cv.set(u, 1, "O2")
        for v in range(2, RAIL_END):
            cv.set(u, v, "O2")
        cv.set(u, RAIL_END - 1, "O1")
        cv.set(u, RAIL_END, "O0")
    vein(cv, 2 + seed % 5, 6, 1, 0, 10, "K8", seed, "O2")
    for u in range(T):
        cv.set(u, 3, "N1")
        cv.set(u, 4, "N0")
    if kind == "post":
        stamp(cv, [".yN.", "yNNn", "NNnn", ".nn."], {"y": "F2", "N": "N1", "n": "N0"}, 6, 2)
    if kind == "cloud":
        for v in range(RAIL_END - 1, T):
            for u in range(T):
                d = math.hypot((u + 0.5 - 9) / 6, (v + 0.5 - 12) / 3.5)
                if d < 1.0:
                    cv.set(u, v, "O3" if d < 0.55 else "U0")
    return cv


# South wall frames (room side on top).
def wall_south():
    return [wall_top(321, "rail"), wall_top(322, "post"), wall_top(323, "cloud")]


# West wall frames (room side on the right).
def wall_west():
    return [rotate_cw(wall_top(s, k)) for s, k in ((324, "rail"), (325, "post"), (326, "rail"))]


# Gold-capped corner post, 9x8, seen from above.
def post_rows():
    return [
        "000000000",
        "0yyyyyyn0",
        "0yNNNNNn0",
        "0yNNNNNn0",
        "0yNNNNNn0",
        "0yNNNNNn0",
        "0nnnnnnn0",
        "000000000",
    ]


# Corners NW, NE, SW, SE: gold-capped posts where the balustrades meet, sky outside.
def wall_corner():
    nw = rotate_cw(wall_top(327, "rail"))
    stamp(nw, post_rows(), {"0": "B0", "y": "F2", "N": "N1", "n": "N0"}, 7, 0)
    sw = canvas(T, T)
    sky(sw, 0, 328)
    for v in range(0, RAIL_END + 1):
        for u in range(T - RAIL_END - 1, T):
            sw.set(u, v, "O2")
    stamp(sw, post_rows(), {"0": "B0", "y": "F2", "N": "N1", "n": "N0"}, 7, 0)
    sw.set(T - 1, 0, "O3")
    return [nw, mirror(nw), sw, mirror(sw)]


FLAMES = [
    ["...o...", "...o...", "..omo..", "..mcmo.", ".omccmo", ".mcccmo", ".mcccm.", "..mmm.."],
    ["..o....", "..oo...", "..omo..", ".omcmo.", ".omccmo", ".mcccmo", ".mcccm.", "..mmm.."],
    ["....o..", "...oo..", "...mo..", "..omcm.", ".omccmo", ".mcccmo", ".mcccm.", "..mmm.."],
    [".......", "...o...", "..omo..", "..mcmo.", ".omccmo", ".mcccmo", ".mcccm.", "..mmm.."],
]
LAMP = [
    "...0yyyyyyyyy0..",
    "...0NNNNNNNNn0..",
    "....0nNNNNnn0...",
    ".....00nNn00....",
    ".......0N0......",
    "......0yNn0.....",
    "......0Nnn0.....",
    ".......000......",
]


# Gold wall lamp with a white-blue flame, four flicker frames.
def torch():
    out = []
    for f in range(4):
        cv = canvas(T, T)
        stamp(cv, LAMP, {"0": "K1", "y": "F2", "N": "N1", "n": "N0"}, 0, 8)
        stamp(cv, FLAMES[f], {"o": "L1", "m": "L2", "c": "L3"}, 5, 0)
        out.append(cv)
    return out


# Marble jamb seen from the front, JAMB px wide, gold capital and base.
def jamb_front(cv, x0):
    cols = ["O0", "O3", "O2", "O2", "O1", "O0"]
    for y in range(T):
        for i, k in enumerate(cols):
            cv.set(x0 + i, y, k)
    for i in range(JAMB):
        cv.set(x0 + i, 0, "O3" if 0 < i < JAMB - 1 else "O0")
        cv.set(x0 + i, 2, "N1" if 0 < i < JAMB - 1 else "N0")
        cv.set(x0 + i, 3, "N0")
        cv.set(x0 + i, 14, "N0" if 0 < i < JAMB - 1 else "O0")
    for y in range(4, 14):
        cv.set(x0 + 2, y, "N1" if y % 3 else "N0")


# North door, front view: marble jambs and lintel, a violet-lit passage; shut: bronze double doors.
def door_north():
    out = []
    x0, x1 = JAMB, DOOR_LONG - JAMB
    for shut in (False, True):
        cv = canvas(DOOR_LONG, T)
        for y in range(T):
            for x in range(x0, x1):
                c = 1 - abs(x - (x0 + x1) / 2) / ((x1 - x0) / 2)
                t = (y - 3) / 11 * (0.5 + 0.5 * c)
                cv.set(x, y, pick(["K1", "K1", "K2", "V0", "V1"], t, x, y))
        if shut:
            mid = (x0 + x1) // 2
            for y in range(3, T - 1):
                for x in range(x0, x1):
                    k = "B1"
                    lx = x - x0 if x < mid else x - mid
                    w = mid - x0
                    if lx in (1, w - 2) or y in (4, 13):
                        k = "B0"
                    elif lx in (2,) or y == 5:
                        k = "B2"
                    elif (lx - 6) % 8 == 0 and y in (7, 10):
                        k = "F2"
                    elif (lx - 6) % 8 == 1 and y in (7, 10):
                        k = "N0"
                    cv.set(x, y, k)
            for y in range(3, T - 1):
                cv.set(mid - 1, y, "K0")
                cv.set(mid, y, "B0")
            for dx in (-4, 3):
                stamp(cv, [".yy.", "y..n", ".nn."], {"y": "F2", "n": "N0"}, mid + dx - (1 if dx < 0 else 0), 8)
        for x in range(x0, x1):
            cv.set(x, 0, "O3")
            cv.set(x, 1, "O2")
            cv.set(x, 2, "O0")
            cv.set(x, 14, "N1" if not shut else "B0")
            cv.set(x, 15, "O2" if not shut else "O1")
        jamb_front(cv, 0)
        jamb_front(cv, DOOR_LONG - JAMB)
        out.append(cv)
    return out


# Marble post top with a gold cap, seen from above, JAMB px across the wall.
def post_top(cv, u0):
    for v in range(T):
        for i in range(JAMB):
            k = "O2"
            if i == 0 or v == 0:
                k = "O3"
            if i == JAMB - 1 or v == T - 1:
                k = "O0"
            cv.set(u0 + i, v, k)
    stamp(cv, ["0000", "0yN0", "0Nn0", "0000"], {"0": "B0", "y": "F2", "N": "N1", "n": "N0"}, u0 + 1, 3)
    stamp(cv, ["0000", "0yN0", "0Nn0", "0000"], {"0": "B0", "y": "F2", "N": "N1", "n": "N0"}, u0 + 1, 9)


# South door in (u, v) space, v = 0 on the room side: violet-lit passage or a gold grille.
def door_side(shut):
    cv = canvas(DOOR_LONG, T)
    x0, x1 = JAMB, DOOR_LONG - JAMB
    for v in range(T):
        for u in range(x0, x1):
            c = 1 - abs(u - (x0 + x1) / 2) / ((x1 - x0) / 2)
            t = (1 - (v - 3) / 12) * (0.45 + 0.55 * c)
            cv.set(u, v, pick(["K1", "K2", "V0", "V1"], t, u, v))
    for u in range(x0, x1):
        cv.set(u, 0, "O3")
        cv.set(u, 1, "O2")
        cv.set(u, 2, "N1" if u % 4 else "N0")
    if shut:
        for v in range(4, 13):
            for u in range(x0, x1):
                cv.set(u, v, "K1")
        for u in range(x0, x1):
            cv.set(u, 8, "N0")
            cv.set(u, 5, "B0")
            cv.set(u, 11, "B0")
        for u in range(x0 + 1, x1 - 3, 5):
            stamp(cv, [".yN.", "yNNn", "NNnn", ".nn."], {"y": "F2", "N": "N1", "n": "N0"}, u, 6)
    post_top(cv, 0)
    post_top(cv, DOOR_LONG - JAMB)
    return cv


# South door frames.
def door_south():
    return [door_side(False), door_side(True)]


# West door frames (the south door turned so the room side faces right).
def door_west():
    return [rotate_cw(door_side(False)), rotate_cw(door_side(True))]


# Laurel leaf, 4 px long, in the given orientation (0 horizontal, 1 diagonal).
def laurel(cv, x, y, d, keys=("G2", "G3")):
    lo, hi = keys
    if d == 0:
        stamp(cv, [".hh.", "llll"], {"h": hi, "l": lo}, x, y)
    elif d == 1:
        stamp(cv, ["..h", ".hl", "hl.", "l.."], {"h": hi, "l": lo}, x, y)
    else:
        stamp(cv, ["h..", "lh.", ".lh", "..l"], {"h": hi, "l": lo}, x, y)


# Scattered laurel leaves.
def decal_laurel():
    cv = canvas(DECAL, DECAL)
    rng = random.Random(401)
    for _ in range(8):
        laurel(cv, rng.randint(5, 24), rng.randint(6, 24), rng.randrange(3))
    return cv


# Fallen golden laurel wreath with a pale ribbon.
def decal_wreath():
    cv = canvas(DECAL, DECAL)
    for i in range(16):
        a = i / 16 * 2 * math.pi
        x, y = round(16 + 9.5 * math.cos(a) - 1.5), round(16 + 8 * math.sin(a) - 1)
        laurel(cv, x, y, (i // 2) % 3, ("N0", "N1"))
    stamp(cv, ["vV..Vv", ".vVVv.", "..vv..", ".v..v.", "v....v"], {"v": "V0", "V": "V1"}, 13, 23)
    return cv


# Cracked floor tile: a branching hairline with a lit lip and a chipped corner.
def decal_crack():
    cv = canvas(DECAL, DECAL)
    for pts in ([(4, 10), (10, 13), (15, 13), (19, 18), (27, 21)], [(15, 13), (17, 7), (21, 4)],
                [(19, 18), (17, 24), (19, 28)]):
        for x, y in polyline(pts):
            cv.set(x, y, "O0")
            if cv.px[y + 1][x] is None:
                cv.set(x, y + 1, "P1")
    stamp(cv, ["111", "11.", "1.."], {"1": "O1"}, 15, 12)
    return cv


# Drift of cloud lying across the floor: soft, pale, low contrast.
def decal_cloud():
    cv = canvas(DECAL, DECAL)
    for y in range(DECAL):
        for x in range(DECAL):
            d = min(math.hypot((x + 0.5 - 12) / 9, (y + 0.5 - 15) / 5), math.hypot((x + 0.5 - 21) / 8, (y + 0.5 - 18) / 5))
            d += 0.3 * (tnoise(x, y, 404, cell=8, period=32) - 0.5)
            if d < 0.45:
                cv.set(x, y, "U0" if (x + y) % 2 or d < 0.25 else "O3")
            elif d < 0.9 and (x + y) % 2 == 0:
                cv.set(x, y, "U0")
    return cv


# Spilled kylix: a black-glazed cup on its side and a tongue of dark wine.
def decal_kylix():
    cv = canvas(DECAL, DECAL)
    for y in range(DECAL):
        for x in range(DECAL):
            d = math.hypot((x + 0.5 - 20) / 8, (y + 0.5 - 20) / 4)
            d += 0.4 * (tnoise(x, y, 405, cell=4, period=32) - 0.5)
            if d < 1.0 and x > 13:
                cv.set(x, y, "H0" if d > 0.45 or (x + y) % 2 else "W3")
    cup = [
        "..1111..",
        ".1SSSS1.",
        "11S11S11",
        "1S1111S1",
        ".1SSSS1.",
        "..1111..",
    ]
    stamp(cv, cup, {"1": "K1", "S": "W3"}, 6, 13)
    stamp(cv, ["11", "1."], {"1": "K1"}, 4, 12)
    stamp(cv, ["11", ".1"], {"1": "K1"}, 14, 18)
    return cv


# A scatter of gold coins.
def decal_coins():
    cv = canvas(DECAL, DECAL)
    coin = [".yN.", "yNNn", ".nn."]
    for x, y in ((9, 12), (15, 15), (19, 11), (13, 20), (21, 19)):
        stamp(cv, coin, {"y": "F2", "N": "N1", "n": "N0"}, x, y)
        cv.set(x + 1, y + 3, "O1")
        cv.set(x + 2, y + 3, "O1")
    return cv


# The six Olympus decals.
def decals():
    return [decal_laurel(), decal_wreath(), decal_crack(), decal_cloud(), decal_kylix(), decal_coins()]


# Two rows of blue-grey wave lines across the lower field of the emblem.
def waves(cv, c):
    for row, y0 in enumerate((112, 121)):
        for x in range(34, 127):
            ph = (x + row * 9) / 18 * 2 * math.pi
            y = round(y0 + 3 * math.sin(ph))
            if math.hypot(x + 0.5 - c, y + 0.5 - c) < 64 and abs(x - c) > 3:
                cv.set(x, y, "O1")
                cv.set(x, y + 1, "O0" if math.cos(ph) < 0 else "O1")


# Gold crown 41 px wide with five points, band at the bottom; top-left at (cx - 20, y0).
def crown(cv, cx, y0):
    W, H, BAND = 41, 15, 5
    peaks = [(2, 9), (11, 6), (20, 10), (29, 6), (38, 9)]
    for y in range(H):
        for x in range(W):
            inside = y >= H - BAND
            if not inside:
                for px, ph in peaks:
                    top = H - BAND - ph
                    if y >= top and abs(x - px) <= (y - top) * 0.55 + 0.5:
                        inside = True
            if inside:
                cv.set(cx - W // 2 + x, y0 + y, "N0")
    out = []
    for y in range(H):
        for x in range(W):
            X, Y = cx - W // 2 + x, y0 + y
            if cv.px[Y][X] != "N0":
                continue
            if cv.get(X - 1, Y) != "N0" or cv.get(X, Y - 1) != "N0":
                out.append((X, Y, "N1"))
            elif cv.get(X + 1, Y) != "N0" or cv.get(X, Y + 1) != "N0":
                out.append((X, Y, "B1"))
    for X, Y, k in out:
        cv.set(X, Y, k)
    for x in range(W):
        cv.set(cx - W // 2 + x, y0 + H - BAND, "B1")
        cv.set(cx - W // 2 + x, y0 + H - 1, "B1")
    for px, ph in peaks:
        cv.set(cx - W // 2 + px, y0 + H - BAND - ph, "F2")
    for gx in range(4, W - 2, 6):
        cv.set(cx - W // 2 + gx, y0 + H - 3, "F2")
        cv.set(cx - W // 2 + gx + 1, y0 + H - 3, "N1")


# Trident and crown inside a gold meander ring, inlaid in blue-grey marble.
def emblem():
    cv = canvas(EMBLEM, EMBLEM)
    c = EMBLEM / 2
    R, band = 78, 10
    reps = 56
    for y in range(EMBLEM):
        for x in range(EMBLEM):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            r = math.hypot(dx, dy)
            if r > R:
                continue
            if r > R - 1 or (R - band - 1 < r <= R - band):
                cv.set(x, y, "N0")
            elif r > R - band:
                a = (math.atan2(dy, dx) / (2 * math.pi)) % 1.0
                col = int(a * reps * 8) % 8
                row = min(5, max(0, int((R - 2 - r) / (band - 3) * 6)))
                cv.set(x, y, "N1" if GREEK_KEY[row][col] == "r" else "O1")
            else:
                cv.set(x, y, "O2")
    blue = {"0": "V0", "1": "O1", "2": "O0"}
    for y in range(26, 142):
        for i, k in enumerate("01120"):
            cv.set(int(c) - 2 + i, y, blue[k])
    head = [
        "0.............0.............0",
        "00...........000...........00",
        "010..........010..........010",
        "0110........01110........0110",
        "0120.........010.........0120",
        "0120.........010.........0120",
        "0120.........010.........0120",
        ".0120........010........0120.",
        ".0120........010........0120.",
        "..0120.......010.......0120..",
        "...01120.....010.....02110...",
        "....011120000010000021110....",
        ".....0011111111111111100.....",
        ".......00022211122200........",
        "..........00011100...........",
    ]
    stamp(cv, head, blue, int(c) - 14, 22)
    for y in range(EMBLEM):
        for x in range(EMBLEM):
            if cv.px[y][x] == "O2" and h01(x, y, 408) < 0.5 and abs(tnoise(x, y, 409, cell=16, period=160) - 0.5) < 0.012:
                cv.set(x, y, "K8")
    waves(cv, c)
    crown(cv, int(c), 62)
    return cv


# All Olympus sprites as (name, frames, fps).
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
