import math
import random

from hhart import noise

from . import props_kit as kit
from .props_kit import Cv, Layers

LEAF = ["K1", "G0", "G1", "G2", "G3"]
LEAF_DARK = ["K1", "G0", "G1", "G2"]
BARK = ["K1", "K2", "A0", "E1", "E2"]


# Mask of a lobed clump around (cx, cy): radius r wobbling with angle so the edge reads as leaf tufts.
def clump_mask(w, h, cx, cy, r, seed, lobes=7, depth=0.18, squash=1.0):
    ph = noise.hash01(seed, 3) * 6.28
    out = kit.empty(w, h)
    for y in range(max(0, int(cy - r - 2)), min(h, int(cy + r + 2))):
        for x in range(max(0, int(cx - r - 2)), min(w, int(cx + r + 2))):
            dx, dy = x + 0.5 - cx, (y + 0.5 - cy) / squash
            a = math.atan2(dy, dx)
            rr = r * (1 - depth * (0.5 + 0.5 * math.sin(a * lobes + ph)))
            rr -= 0.8 * noise.hash01(x, y, seed) * (math.hypot(dx, dy) > rr - 1.5)
            if math.hypot(dx, dy) <= rr:
                out[y][x] = True
    return out


# Shade dict for a foliage clump: dome shading plus little leaf-shaped highlights and dark pockets.
def clump(w, h, cx, cy, r, seed, ramp=LEAF, bias=0.0, lobes=7, squash=1.0, amb=0.15):
    m = clump_mask(w, h, cx, cy, r, seed, lobes, squash=squash)
    sh = kit.dome(m, ramp, r=max(2.0, r * 0.8), amb=amb, bias=bias, jitter=0.18, seed=seed)
    rng = random.Random(seed)
    for (x, y), k in list(sh.items()):
        hsh = noise.hash01(x, y, seed + 7)
        i = ramp.index(k)
        if i >= len(ramp) - 2 and hsh < 0.18 and (x + 1, y + 1) in sh:
            sh[(x + 1, y + 1)] = ramp[max(1, i - 1)]
        elif i <= 2 and hsh < 0.12:
            sh[(x, y)] = ramp[max(0, i - 1)]
    return sh, rng


# Stack of foliage clumps (cx, cy, r) drawn back to front by cy; returns a Layers object.
def foliage(w, h, clumps, seed, ramp=LEAF, sep="K1", bias=0.0, lay=None, squash=1.0, lobes=7):
    lay = lay or Layers(w, h)
    for i, (cx, cy, r) in enumerate(sorted(clumps, key=lambda c: (c[1], c[0]))):
        sh, _ = clump(w, h, cx, cy, r, seed + i * 13, ramp, bias, lobes=lobes, squash=squash)
        lay.add(sh, sep=sep)
    return lay


# Scatter small berries (bright red with a highlight) over foliage pixels.
def berries(cv, pts):
    for x, y in pts:
        if cv.get(x, y) in (None, "K0"):
            continue
        cv.set(x, y, "R3")
        cv.set(x + 1, y, "R2")
        cv.set(x, y + 1, "R1")
        cv.set(x + 1, y + 1, "R0")
        cv.set(x, y - 1, "C1") if cv.get(x, y - 1) not in (None, "K0") else None


# prop.bush: a wide, dense, dry-edged thicket with berries and thorny twigs (Forest).
def bush():
    W, H = 80, 64
    rng = random.Random(41)
    clumps = []
    for i in range(9):
        cx = 12 + i * 7 + rng.uniform(-2, 2)
        clumps.append((cx, 49 + rng.uniform(-2, 1), 10 + rng.uniform(-1, 2)))
    for i in range(7):
        cx = 16 + i * 8 + rng.uniform(-2, 2)
        clumps.append((cx, 36 + rng.uniform(-3, 2), 10 + rng.uniform(-1, 2)))
    for i in range(4):
        cx = 24 + i * 11 + rng.uniform(-2, 2)
        clumps.append((cx, 24 + rng.uniform(-3, 2), 9 + rng.uniform(-1, 2)))
    lay = Layers(W, H)
    twigs = {}
    for x, y, dx in ((9, 55, -1), (70, 53, 1), (20, 21, -1), (60, 19, 1), (40, 15, 0), (5, 43, -1), (75, 41, 1)):
        for i in range(6):
            twigs[(x + dx * i // 2, y - (i if dx == 0 else i // 2))] = "E1" if i % 2 else "E2"
    lay.add(twigs, sep=None)
    foliage(W, H, clumps, 400, ["K0", "K1", "G0", "G1", "G2"], lay=lay, squash=0.85)
    cv = lay.render()
    dry = random.Random(5)
    for y in range(H):
        for x in range(W):
            k = cv.get(x, y)
            v = noise.value(x, y, 6, 77)
            if k == "G2" and v > 0.7 and dry.random() < 0.6:
                cv.set(x, y, "E2" if dry.random() < 0.5 else "B1")
            elif k == "G1" and v > 0.72 and dry.random() < 0.5:
                cv.set(x, y, "E1")
            elif k == "G2" and v < 0.25 and dry.random() < 0.3:
                cv.set(x, y, "G3")
    berries(cv, [(14, 43), (23, 30), (35, 47), (47, 26), (55, 42), (63, 33), (30, 55), (68, 51), (42, 36)])
    kit.outline(cv)
    kit.rim(cv, table={"G2": "G3", "G1": "G2", "G0": "G1", "E1": "E2", "B1": "B2"})
    return cv


# prop.pine: a tall dark Mediterranean cypress whose flame-shaped crown overhangs a short trunk and root flare.
def pine():
    W, H = 64, 104
    lay = Layers(W, H)
    trunk = {}
    for y in range(78, 100):
        t = (y - 78) / 21
        half = 3 + (t ** 3) * 13
        for x in range(int(32 - half), int(32 + half) + 1):
            u = (x - (32 - half)) / (2 * half + 1)
            k = "E2" if u < 0.25 else ("E1" if u < 0.55 else ("A0" if u < 0.85 else "K2"))
            if t > 0.5 and noise.value(x, y, 2.5, 5) > 0.62:
                k = "K2"
            trunk[(x, y)] = k
    for rx, dx in ((17, -1), (46, 1), (24, -1), (40, 1)):
        for i in range(4):
            trunk[(rx + dx * i, 98 + (i > 1))] = "A0" if i % 2 else "E1"
    lay.add(trunk, sep="K1")
    clumps = []
    rng = random.Random(61)
    y = 86
    while y > 6:
        t = (86 - y) / 80
        width = 20 * math.sin(min(1.0, (t + 0.08) * 1.25) * math.pi) ** 0.7 + 4
        if t < 0.18:
            width = 13 + t * 40
        n = max(1, int(width / 7))
        for i in range(n):
            cx = 32 + (i - (n - 1) / 2) * (2 * width / max(n, 1)) * 0.75 + rng.uniform(-1.5, 1.5)
            clumps.append((cx, y + rng.uniform(-1, 1), 6.5 + rng.uniform(-0.5, 1.2) - 2.5 * (t > 0.85)))
        y -= 5.5
    clumps.append((32, 6, 4.5))
    foliage(W, H, clumps, 600, ["K0", "K1", "G0", "G1", "G2"], lay=lay, squash=1.25, lobes=5)
    cv = lay.render()
    kit.outline(cv)
    kit.rim(cv, table={"G2": "G3", "G1": "G2", "G0": "G1", "K1": "G0"})
    return cv


ROCK_W, ROCK_H = 40, 32


# Boulder mask: union of ellipses resting on the ground line at y 29.
def boulder_mask(seed):
    rng = random.Random(seed)
    parts = [(20, 20, 16, 10), (14 + rng.uniform(-1, 1), 15, 9, 9), (25 + rng.uniform(-1, 1), 14, 9, 8)]
    m = kit.empty(ROCK_W, ROCK_H)
    for cx, cy, rx, ry in parts:
        e = kit.ellipse(ROCK_W, ROCK_H, cx, cy, rx, ry)
        m = kit.union(m, e)
    for y in range(ROCK_H):
        for x in range(ROCK_W):
            if y > 29:
                m[y][x] = False
            elif m[y][x] and noise.value(x, y, 3, seed) < 0.18 and not m[min(y + 3, ROCK_H - 1)][x]:
                m[y][x] = False
    return m


# Dome-shaded boulder in ramp with facets broken by a few darker planes.
def boulder(seed, ramp, bias=0.0):
    m = boulder_mask(seed)
    sh = kit.dome(m, ramp, r=7, amb=0.15, bias=bias, jitter=0.22, seed=seed)
    for (x, y), k in list(sh.items()):
        if noise.value(x * 1.4, y, 5, seed + 9) > 0.7:
            sh[(x, y)] = kit.step(k, -1, ramp)
    lay = Layers(ROCK_W, ROCK_H)
    lay.add(sh)
    return lay.render()


# Hades rock: dark basalt split by a glowing ember crack.
def rock_hades():
    cv = boulder(71, ["K1", "K2", "K3", "K4", "K5"])
    rng = random.Random(3)
    pts = [(17, 8), (18, 9), (18, 10), (19, 11), (20, 12), (20, 13), (21, 14), (21, 15), (20, 16), (21, 17), (22, 18),
           (22, 19), (23, 20), (23, 21), (24, 22), (24, 23), (25, 24)]
    for i, (x, y) in enumerate(pts):
        cv.set(x, y, "F1" if 4 < i < 13 else "F0", True)
        if 6 < i < 11:
            cv.set(x + 1, y, "R3", True)
        else:
            cv.set(x + 1, y, "R1", True)
        cv.set(x - 1, y, "K0")
    for x, y in ((21, 14), (22, 14), (23, 13)):
        cv.set(x, y, "R2", True)
    kit.outline(cv)
    kit.rim(cv)
    return cv


# Ocean rock: wet teal rock with barnacles, weed at the foot and a few wet glints.
def rock_ocean():
    cv = boulder(72, ["T0", "T1", "T2", "T3"])
    for x, y in ((12, 10), (16, 7), (26, 9), (9, 15)):
        if cv.get(x, y):
            cv.set(x, y, "S1")
    for bx, by in ((22, 18), (25, 20), (28, 16), (19, 22), (30, 21)):
        if cv.get(bx, by):
            cv.set(bx, by, "H1")
            cv.set(bx + 1, by, "H0")
            cv.set(bx, by + 1, "H0")
            cv.set(bx + 1, by + 1, "T0")
    rng = random.Random(8)
    for x in (6, 8, 11, 31, 33, 35, 14):
        n = rng.randint(3, 6)
        for i in range(n):
            y = 29 - i
            if 0 <= y:
                cv.set(x + (i // 3) * (1 if x > 20 else -1) * 0, y, "G2" if i < n - 1 else "G3")
    kit.outline(cv)
    kit.rim(cv, table={"T3": "K6", "T2": "T3"})
    return cv


# Forest rock: grey stone capped with moss.
def rock_forest():
    cv = boulder(73, ["K2", "K3", "K4", "K5", "K6"])
    for y in range(ROCK_H):
        for x in range(ROCK_W):
            k = cv.get(x, y)
            if k is None:
                continue
            top = cv.get(x, y - 2) is None or cv.get(x, y - 1) is None
            cap = y < 14 + 3 * noise.value(x, 0, 4, 2)
            if cap and noise.value(x, y, 3, 4) < 0.8:
                cv.set(x, y, "G3" if top and x < 22 else ("G2" if k in ("K5", "K6") else "G1"))
    for x, y in ((10, 14), (15, 15), (24, 15), (28, 13), (19, 16)):
        if cv.get(x, y):
            cv.set(x, y + 1, "G1")
    kit.outline(cv)
    kit.rim(cv, table={"G2": "G3", "G1": "G2"})
    return cv


# Olympus rock: a fallen fluted column drum of white marble lying on its side, end face toward the viewer's left.
def rock_olympus():
    cv = Cv(ROCK_W, ROCK_H)
    top, bot, xl, xr, ex = 9, 29, 9, 36, 5
    ramp = ["O0", "O1", "O2", "O3"]
    for y in range(top, bot + 1):
        v = (y + 0.5 - top) / (bot - top + 1) * 2 - 1
        t = kit.lambert(kit.unit((0.0, v, math.sqrt(max(0.0, 1 - v * v)) + 0.05)), 0.2)
        k = ramp[kit.band(t, 4, 0, y)]
        for x in range(xl, xr):
            kk = k
            if (y - top) % 4 == 3:
                kk = kit.step(k, -1, ["K5"] + ramp)
            if x >= xr - 2:
                kk = kit.step(kk, -1, ["K5"] + ramp)
            cv.set(x, y, kk)
    cyc = (top + bot) / 2
    ry = (bot - top + 1) / 2
    for y in range(top, bot + 1):
        for x in range(xl - ex - 1, xl + ex + 1):
            d = math.hypot((x + 0.5 - xl) / ex, (y + 0.5 - cyc) / ry)
            if d <= 1.0:
                k = "O3" if d < 0.75 else "O2"
                if 0.75 <= d < 0.88 and (y - top) % 4 == 3:
                    k = "O1"
                if d < 0.25:
                    k = "O2"
                cv.set(x, y, k)
    for x, y in ((xl - 2, 15), (xl - 1, 16), (xl - 1, 17), (xl, 18), (xl + 1, 18)):
        cv.set(x, y, "O1")
    crack = [(22, 9), (22, 10), (23, 11), (23, 12), (24, 13), (25, 14), (25, 15), (26, 16), (26, 17)]
    for i, (x, y) in enumerate(crack):
        cv.set(x, y, "N0" if i % 3 else "N1")
    for x in range(xl + 1, xr - 1):
        cv.set(x, top, "O3")
    kit.outline(cv)
    kit.rim(cv, table={"O3": "O3"})
    return cv


# prop.rock: four boulders in area order.
def rocks():
    return [kit.finish(f(), "prop.rock") for f in (rock_hades, rock_ocean, rock_forest, rock_olympus)]


SHOOT = [
    "..g.G..",
    "...gG..",
    ".Gg.e.g",
    "..Gge.G",
    "....eg.",
    ".gG.e..",
    "..Gge..",
    "....e..",
    "....e..",
    "....e..",
    "...e...",
]
SHOOT_KEYS = {"g": "G3", "G": "G2", "e": "E1"}


# prop.trunk: a gnarled, hollowed olive stump with a few leafy shoots.
def trunk():
    W, H = 32, 44
    lay = Layers(W, H)
    body = kit.empty(W, H)
    for y in range(20, 42):
        t = (y - 20) / 21
        half = 7 + 2.5 * t ** 2 + 1.2 * math.sin(y * 0.9)
        cx = 16 + 1.2 * math.sin(y * 0.4)
        for x in range(W):
            if abs(x + 0.5 - cx) <= half:
                body[y][x] = True
    for x, y0 in ((5, 37), (26, 36), (8, 39), (24, 39)):
        for y in range(y0, 42):
            body[y][x] = True
    sh = kit.cylinder(body, BARK, amb=0.15, jitter=0.25, seed=4)
    for (x, y), k in list(sh.items()):
        if noise.value(x * 2.2, y * 0.5, 3, 12) > 0.66:
            sh[(x, y)] = kit.step(k, -1, BARK)
        elif noise.value(x * 2.2, y * 0.5, 3, 13) > 0.78:
            sh[(x, y)] = kit.step(k, 1, BARK)
    lay.add(sh, sep="K1")
    top = kit.ellipse(W, H, 16.5, 21, 8.5, 3.6)
    ts = {}
    for y in range(H):
        for x in range(W):
            if top[y][x]:
                d = math.hypot((x + 0.5 - 16.5) / 8.5, (y + 0.5 - 21) / 3.6)
                ts[(x, y)] = "E1" if d > 0.82 else ("B1" if d > 0.6 else ("E2" if d > 0.35 else "B1"))
    lay.add(ts, sep="K1")
    cv = lay.render()
    for (sx, sy), flip in (((20, 10), False), ((8, 12), True), ((14, 6), False)):
        rows = [r[::-1] for r in SHOOT] if flip else SHOOT
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c != ".":
                    cv.set(sx + i, sy + j, SHOOT_KEYS[c])
    for x, y in ((13, 31), (14, 31), (13, 32), (14, 32), (14, 33), (19, 27), (19, 28)):
        cv.set(x, y, "K0")
    kit.outline(cv)
    kit.rim(cv)
    return cv
