import math

from hhart.noise import distance

from .boss_gods_kit import (Scene, clamp, dome, flip, keygrid, lit, mirror_rows, norm, pick, polygon,
                            tube)

CELL_W, CELL_H = 112, 136
ANCHOR = (56, 90)
CX = 56

SKIN = ["T0", "T1", "V0", "V1", "U0"]
ROBE = ["D0", "D1", "D2", "S0"]
TEAL = ["T0", "T1", "T2", "T3"]
WATER = ["D0", "D1", "D2", "L1", "L2"]
GOLD = ["B0", "N0", "N1", "F2", "F3"]
LIGHT2 = (-0.64, -0.77)

CH = {
    "0": "K0", "1": "K1", "2": "K2",
    "a": "T1", "b": "V0", "c": "V1", "d": "U0", "e": "O3",
    "h": "T1", "i": "T1", "j": "T2", "k": "T3", "w": "S1",
    "g": "T0",
    "n": "B0", "o": "N0", "p": "N1", "q": "F2", "r": "F3",
    "y": "L2", "Y": "L3", "m": "R0", "M": "R1", "t": "O2",
}
DARKER = {"c": "b", "d": "c", "e": "d", "b": "a", "k": "j", "j": "h", "q": "p", "p": "o", "r": "q", "Y": "y",
          "w": "k"}

CROWN = [
    ".............0",
    "............0r",
    "............0q",
    "........0...0q",
    ".......0r0.0qp",
    "...0...0q0.0pp",
    "..0r0.0qp00ppp",
    ".0qp00qpppppqq",
    ".0popppoypppoy",
    "0nnnnnnnnnnnnn",
]
FACE_TOP = [
    ".0hjk0cddddddd",
    "0hjkj0cddddeed",
    "0hjk0cc11ddddd",
    "0hjk0cbcc111de",
    "0hj0cb0yY01cdd",
    "0hk0cbbbbbbcde",
    "0jh0ccbbbbbcde",
    "0hj0bcccccbcdd",
    "0hjk0bcccb10bd",
]
BEARD = [
    ".0hkjhkjhkjhkj",
    ".0hkjhkjhkjhkj",
    ".0hjkjhkjhkjhk",
    "..0hkjhkjhkjhk",
    "..0hkjjhkjhkjh",
    "...0kjhkjhkjhk",
    "...0hkjhkjhkjh",
    "....0kjhkjhwjh",
    "....0hkjhkjhkj",
    ".....0kjhkjhkj",
]
BEARD_TIP = [
    "......0kjhkjh0",
    ".......0jhkj0.",
    "........0hk0..",
    ".........00...",
]
BEARD_TIP_SWAY = [
    "......0hkjhkj0",
    "......0jhkjh0.",
    ".......0hkj0..",
    "........00....",
]
FACE_STERN = FACE_TOP + [
    "0hjkj0kjjkjjkk",
    "0hjkkjjkjh111h",
] + BEARD
FACE_ROAR = [
    ".0hjk0cddddddd",
    "0hjkj0c1dddeed",
    "0hjk0cbc11dddd",
    "0hjk0cb0yY11de",
    "0hj0cbc0yy0cdd",
    "0hk0cbbbbbbcde",
    "0jh0ccbbbbbcde",
    "0hj0bcccccbcdd",
    "0hjk0bcccb10bd",
    "0hjkj0kjj00000",
    "0hjkkj0tttttt0",
    ".0hkjh0mMMMMMM",
    ".0hjkj0mMMMMMM",
    "..0hkj0mmMMMMM",
    "..0hkjj0tttttt",
    "...0kjhk000000",
    "...0hkjhkjhkjh",
    "....0kjhkjhwjh",
    "....0hkjhkjhkj",
    ".....0kjhkjhkj",
]
HEAD_W = 28

FIST = [
    "..00000000..",
    ".0eddddcc10.",
    ".0cbbbbbba0.",
    "0cdddddccb0.",
    "0bccccbbba0.",
    "0cdddddccb0.",
    "0bccccbbba0.",
    "0cdddddcca0.",
    "0bcccbbbaa0.",
    ".0cddccba0..",
    "..0000000...",
]
HAND_OPEN = [
    "..000000...",
    ".0cdddcc0..",
    "0cdddddcb0.",
    "0cdddcccb00",
    "0cdcccccb0b",
    "0dccccbbbb0",
    "0dcc0cb0ba0",
    "0dc0dc0cb0.",
    "0c00c0cb0..",
    "0c0dc0c0b0.",
    ".00c0.c00..",
    "...0..0....",
]


# Head grid (28 wide): crown over face; roar or stern; sway moves the beard tip.
def head_keys(roar=False, sway=False):
    face = list(FACE_ROAR if roar else FACE_STERN) + (BEARD_TIP_SWAY if sway else BEARD_TIP)
    face = face[:9] + [curls(r, j, sway) for j, r in enumerate(face[9:])]
    rows = mirror_rows(CROWN + face, DARKER)
    return keygrid(rows, CH)


CURL = ["wkjh", "kjjh", "jhhg"]


# Beard row with its h/j/k hair replaced by a staggered ringlet pattern (sway shifts it a pixel).
def curls(row, j, sway):
    out = []
    for i, c in enumerate(row):
        if c in "hjk" and 0 < i and row[i - 1] not in ".0" and i < len(row) - 0:
            ox = (j // 3) % 2 * 2 + (1 if sway else 0)
            c = CURL[j % 3][(i + ox) % 4]
        out.append(c)
    return "".join(out)


# Key grid with its outer ring of K0 removed (the scene redraws the outline).
def strip_outline(keys):
    h, w = len(keys), len(keys[0])
    out = [r[:] for r in keys]
    for y in range(h):
        for x in range(w):
            if keys[y][x] != "K0":
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = x + dx, y + dy
                if not (0 <= u < w and 0 <= v < h) or keys[v][u] is None:
                    out[y][x] = None
                    break
    return out


# Gold trident drawn analytically: butt at base, pointing at angle degrees (0 up, clockwise), length px.
def trident(sc, base, angle, length, lid):
    a = math.radians(angle)
    ux, uy = math.sin(a), -math.cos(a)
    vx, vy = math.cos(a), math.sin(a)
    lit_side = 1 if vx * LIGHT2[0] + vy * LIGHT2[1] > 0 else -1
    L = length
    reach = L + 10
    bx, by = base
    xs = [bx - reach, bx + reach]
    for y in range(int(by - reach), int(by + reach) + 1):
        for x in range(int(bx - reach), int(bx + reach) + 1):
            dx, dy = x + 0.5 - bx, y + 0.5 - by
            u = dx * ux + dy * uy
            v = dx * vx + dy * vy
            k = trident_px(u, v, L, lit_side)
            if k:
                sc.put(x, y, k, lid)
    return xs


# Gold key for a trident point at (u along, v across) or None.
def trident_px(u, v, L, side):
    def band(off, half):
        q = (v - off) / half * side
        return GOLD[3] if q > 0.45 else GOLD[2] if q > -0.4 else GOLD[1]
    if u < 0 or u > L:
        return None
    if u < 3.5:
        return band(0, 2.2) if abs(v) < 2.2 else None
    head = L - 26
    if u < head:
        return band(0, 1.5) if abs(v) < 1.5 else None
    if u < head + 4:
        return (GOLD[4] if v * side > 1.2 else band(0, 2.6)) if abs(v) < 2.6 else None
    lo = head + 4 + 0.07 * v * v
    if lo <= u < lo + 3.2 and abs(v) < 8.0:
        return band(0, 8.0) if abs(v) > 1.5 else GOLD[2]
    if abs(v) < 1.5 and u >= head + 4:
        tipw = 1.5
        if u > L - 9:
            f = (u - (L - 9)) / 9
            tipw = 2.8 * math.sin(math.pi * min(f, 0.999)) ** 0.6 if f < 0.92 else 2.8 * (1 - f) * 4
            tipw = max(tipw, 0.0)
        if abs(v) < max(tipw, 1.5 if u < L - 2 else tipw):
            return band(0, 1.5)
    if L - 9 < u <= L and abs(v) < 2.8:
        f = (u - (L - 9)) / 9
        tipw = 2.8 * math.sin(math.pi * f) ** 0.6 if f < 0.92 else 2.8 * (1 - f) * 4
        if abs(v) < tipw:
            return band(0, max(tipw, 0.5))
    for off in (-6.5, 6.5):
        base_u = head + 4 + 0.07 * off * off + 1
        top = L - 4
        dv = v - off
        out = dv * (1 if off > 0 else -1)
        if base_u <= u <= top:
            half = 1.3
            if u > top - 3:
                half = 1.3 * (top - u) / 3 + 0.2
            if abs(dv) < half:
                return band(off, 1.3)
            if top - 9 < u < top - 4 and 0 < out < 1.3 + (u - (top - 9)) * 0.55:
                return GOLD[1] if out > 1.6 else band(off, 1.3)
    return None


# Hand grid placed centred on (x, y); kind "fist", "open" (fingers down) or "up" (palm out, fingers up); right mirrors.
def hand(sc, kind, at, mirror, lid):
    if kind in ("fist", "fistside"):
        g = keygrid(FIST, CH)
        if kind == "fistside":
            g = [list(r) for r in zip(*g)]
    else:
        g = keygrid(HAND_OPEN, CH)
        if kind == "up":
            g = [r[:] for r in reversed(g)]
    if mirror:
        g = flip(g)
    g = strip_outline(g)
    sc.blit(g, int(at[0]) - len(g[0]) // 2, int(at[1]) - len(g) // 2, lid)


# Skin key for a normal.
def skin_key(n, x, y, bias=0.0):
    t = 0.04 + 0.98 * lit(*n[:3]) + bias
    return pick(SKIN, t, x, y)


# Normals of a mask whose rounded height (edge radius rad) is raised by bumps (cx, cy, rx, ry, height).
def sculpt(mask, rad, bumps):
    xs = [p[0] for p in mask]
    ys = [p[1] for p in mask]
    x0, y0 = min(xs) - 1, min(ys) - 1
    w, h = max(xs) - x0 + 2, max(ys) - y0 + 2
    grid = [[False] * w for _ in range(h)]
    for x, y in mask:
        grid[y - y0][x - x0] = True
    d = distance(grid)

    def ht(i, j):
        if not (0 <= i < w and 0 <= j < h) or not grid[j][i]:
            return 0.0
        q = 1 - min(d[j][i] / rad, 1.0)
        base = rad * math.sqrt(max(0.0, 1 - q * q))
        x, y = i + x0 + 0.5, j + y0 + 0.5
        extra = 0.0
        for cx, cy, rx, ry, hh in bumps:
            e = 1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2
            if e > 0:
                extra = max(extra, hh * math.sqrt(e))
        return base + extra
    out = {}
    for x, y in mask:
        i, j = x - x0, y - y0
        gx = (ht(i + 1, j) - ht(i - 1, j)) / 2
        gy = (ht(i, j + 1) - ht(i, j - 1)) / 2
        out[(x, y)] = norm(-gx, -gy, 1.0)
    return out


# Torso: broad chest tapering to the waist, sculpted pecs, sternum and abs.
def torso(sc, dy, lid):
    top = 35 + dy
    pts = [(29, top + 7), (36, top + 2), (46, top - 3), (66, top - 3), (76, top + 2), (83, top + 7),
           (80, top + 16), (74, top + 25), (72, top + 34), (40, top + 34), (38, top + 25), (32, top + 16)]
    mask = polygon(pts)
    bumps = [(47, top + 10, 11, 7.5, 5), (66, top + 10, 11, 7.5, 5)]
    for j in range(3):
        for sx in (51.5, 60.5):
            bumps.append((sx, top + 20.5 + j * 4.6, 4.2, 2.6, 2.2))
    bumps += [(41, top + 25, 3, 7, 1.5), (71, top + 25, 3, 7, 1.5)]
    nm = sculpt(mask, 12, bumps)
    px = {(x, y): skin_key(n, x, y, 0.12) for (x, y), n in nm.items()}
    sc.paint(px, lid)


# Arm from shoulder through elbow to wrist: biceps swell, tapering forearm, rounded deltoid.
def arm(sc, sh, el, wr, lid):
    px = {}
    for (x, y), (s_, v, f, nx, ny, nz) in tube([el, wr], lambda f: 5.0 + 0.8 * math.sin(math.pi * min(1, f * 1.4)) - 1.6 * f).items():
        px[(x, y)] = skin_key((nx, ny, nz), x, y)
    for (x, y), (s_, v, f, nx, ny, nz) in tube([sh, el], lambda f: 5.2 + 1.5 * math.sin(math.pi * clamp((f - 0.15) / 0.75)) - 0.6 * f).items():
        px[(x, y)] = skin_key((nx, ny, nz), x, y)
    sc.paint(px, lid)


# Robe skirt from waist to hem with deep radiating folds and a gold belt; hem waves with phase.
def skirt(sc, dy, phase, lid):
    top = 67 + dy
    bot = 98 + dy
    px = {}
    for y in range(top, bot + 5):
        f = (y - top) / (bot - top)
        hw = 17 + 14 * f ** 0.8
        for x in range(int(CX - hw) - 1, int(CX + hw) + 2):
            dx = (x + 0.5 - CX) / hw
            if abs(dx) > 1:
                continue
            hem = bot + 2 * math.sin(x * 0.4 + phase) + 1.5 * math.sin(x * 0.13 - phase)
            if y > hem:
                continue
            fold = math.sin((x + 0.5 - CX) * (0.5 - 0.22 * f) + 0.3 + f * 0.6) * (0.2 + 0.35 * f)
            nx = dx * 0.8 + fold
            nz = math.sqrt(max(0.05, 1 - min(0.95, nx * nx)))
            t = 0.05 + 1.0 * lit(nx, 0.1, nz) - 0.1 * f
            px[(x, y)] = pick(ROBE, t, x, y)
    for y in range(top, top + 3):
        f = (y - top) / (bot - top)
        hw = 17 + 14 * f ** 0.8
        for x in range(int(CX - hw), int(CX + hw) + 1):
            dx = (x + 0.5 - CX) / hw
            k = "N1" if y == top else "N0" if y == top + 2 else ("F2" if dx < -0.3 else "N1")
            px[(x, y)] = k
    for y in range(top - 1, top + 4):
        for x in range(CX - 3, CX + 3):
            edge = x in (CX - 3, CX + 2) or y in (top - 1, top + 3)
            px[(x, y)] = "N0" if edge else ("F2" if x < CX and y < top + 2 else "N1")
    sc.paint(px, lid)


# Himation draped from the left shoulder (viewer right) across the chest to the right hip, gold-edged.
def drape(sc, dy, lid):
    top = 35 + dy
    pts = [(68, top - 1), (82, top + 1), (85, top + 9), (54, top + 33), (38, top + 33), (38, top + 27)]
    mask = polygon(pts)
    nm = dome(mask, 6)
    px = {}
    for (x, y), n in nm.items():
        fold = math.sin((x * 0.8 + y * 1.0) * 0.55)
        t = 0.12 + 0.85 * lit(*n[:3]) + 0.18 * fold
        px[(x, y)] = pick(ROBE, t, x, y)
    for (x, y) in mask:
        if (x - 1, y - 1) not in mask and (x - 1, y) not in mask or (x, y - 1) not in mask and (x - 1, y - 1) not in mask:
            px[(x, y)] = "N1"
    sc.paint(px, lid)


# Seawater swirl below the hem: a tapering waterspout of spiral foam streaks with curling crests at the sides.
def swirl(sc, dy, phase, lid):
    px = {}
    top, bot = 90 + dy, 131
    cxs = {}
    for y in range(top, bot + 1):
        f = (y - top) / (bot - top)
        hw = 28.5 * (1 - f) ** 0.85 + 2.5
        cx = CX + 5 * math.sin(f * 3.0 + phase * 0.5) * f
        cxs[y] = (cx, hw)
        for x in range(int(cx - hw) - 1, int(cx + hw) + 2):
            dx = (x + 0.5 - cx) / hw
            if abs(dx) > 1:
                continue
            nz = math.sqrt(max(0.0, 1 - dx * dx))
            t = 0.05 + 0.85 * lit(dx * 0.9, 0.2, nz) - 0.1 * f
            px[(x, y)] = pick(WATER[:4], t, x, y)
    for k in range(3):
        ph = k * 2 * math.pi / 3 + phase
        prev = None
        for y in range(top + 1, bot):
            f = (y - top) / (bot - top)
            cx, hw = cxs[y]
            th = ph + f * 7.0
            x = cx + hw * 0.95 * math.sin(th)
            front = math.cos(th)
            if front > 0.05 and prev is not None:
                n = int(max(abs(x - prev[0]), 1))
                for i in range(n + 1):
                    xx = int(prev[0] + (x - prev[0]) * i / n)
                    bright = front * (1 - 0.4 * f)
                    key = "O3" if bright > 0.85 else "L2" if bright > 0.5 else "L1"
                    px[(xx, y)] = key
                    if (xx, y + 1) in px and px[(xx, y + 1)] in WATER[:3]:
                        px[(xx, y + 1)] = "L1" if bright > 0.5 else "D2"
            prev = (x, y) if front > 0.05 else None
    hem = {}
    for x in range(CX - 26, CX + 27):
        if (x, top) in px:
            hem[(x, top)] = "O3" if x < CX else "L2"
            if (x, top + 1) in px:
                hem[(x, top + 1)] = "L2" if x < CX else "L1"
    px.update(hem)
    sc.paint(px, lid)


POSES = {
    "idle0": dict(dy=0, phase=0.0, head="stern", sway=False,
                  r_arm=((34, 40), (25, 57), (21, 72)), r_hand="fist",
                  l_arm=((78, 40), (87, 57), (89, 72)), l_hand="open",
                  trident=((21, 128), 0, 126)),
    "idle1": dict(dy=1, phase=1.6, head="stern", sway=True,
                  r_arm=((34, 41), (25, 58), (21, 73)), r_hand="fist",
                  l_arm=((78, 41), (87, 58), (89, 73)), l_hand="open",
                  trident=((21, 129), 0, 126)),
    "cast0": dict(dy=0, phase=0.8, head="stern", sway=False,
                  r_arm=((34, 40), (20, 43), (28, 29)), r_hand="fist",
                  l_arm=((78, 40), (92, 49), (98, 39)), l_hand="up",
                  trident=((8, 4), 140, 80)),
    "cast1": dict(dy=1, phase=2.0, head="roar", sway=True,
                  r_arm=((34, 40), (40, 55), (55, 63)), r_hand="fist",
                  l_arm=((78, 40), (92, 49), (100, 43)), l_hand="up",
                  trident=((28, 31), 140, 80)),
    "storm": dict(dy=0, phase=3.0, head="roar", sway=True,
                  r_arm=((34, 39), (20, 25), (27, 7)), r_hand="fist",
                  l_arm=((78, 39), (92, 25), (85, 7)), l_hand="fist",
                  trident=((3, 6), 90, 105)),
}


# One Poseidon frame from a pose name.
def frame(name):
    p = POSES[name]
    dy = p["dy"]
    sc = Scene(CELL_W, CELL_H)
    swirl(sc, dy, p["phase"], sc.layer("K1"))
    skirt(sc, dy, p["phase"], sc.layer("K1"))
    torso(sc, dy, sc.layer("K1"))
    drape(sc, dy, sc.layer("K1"))
    hk = head_keys(p["head"] == "roar", p["sway"])
    hlid = sc.layer("K0")
    hy = 2 + dy + (3 if name == "storm" else 0)
    sc.blit(strip_outline(hk), CX - HEAD_W // 2, hy, hlid)
    storm = name == "storm"
    if storm:
        tl = sc.layer("K0")
        trident(sc, *p["trident"], tl)
    l_lid = sc.layer("K1")
    arm(sc, *p["l_arm"], l_lid)
    r_lid = sc.layer("K1")
    arm(sc, *p["r_arm"], r_lid)
    if not storm:
        tl = sc.layer("K0")
        trident(sc, *p["trident"], tl)
    hl = sc.layer("K0")
    hand(sc, p["l_hand"], p["l_arm"][2], True, hl)
    hand(sc, p["r_hand"], p["r_arm"][2], False, hl)
    return sc.finish()


# Frames per sprite.
def sprites():
    return {
        "poseidon.idle": [frame("idle0"), frame("idle1")],
        "poseidon.cast": [frame("cast0"), frame("cast1")],
        "poseidon.storm": [frame("storm")],
    }
