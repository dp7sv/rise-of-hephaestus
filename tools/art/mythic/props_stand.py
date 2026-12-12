import random

from . import props_kit as kit
from .props_kit import Cv, Layers

STATUE_W, STATUE_H = 48, 80
STATUE_BASE = 75

STONE_HADES = ["K2", "K3", "K4", "K5", "K6", "K7"]
STONE_OCEAN = ["T0", "T1", "T2", "T3", "K6"]
STONE_FOREST = ["K2", "K3", "K4", "K5", "K6", "K7"]
MARBLE = ["O0", "O1", "O2", "O3"]

PLINTH = {
    "hades": {"hi": "K6", "top": "K5", "face": "K4", "lo": "K3", "line": "K1"},
    "ocean": {"hi": "T3", "top": "T2", "face": "T2", "lo": "T1", "line": "T0"},
    "forest": {"hi": "K6", "top": "K5", "face": "K4", "lo": "K3", "line": "K2"},
    "olympus": {"hi": "O3", "top": "O2", "face": "O1", "lo": "O0", "line": "K5"},
}


# Shade dict of a 3/4-view slab: top face rows (depth) over a front face (height), lit from the top left.
def slab(x0, x1, top, depth, height, m):
    out = {}
    for y in range(top, top + depth + height):
        for x in range(x0, x1):
            r = y - top
            if r < depth:
                k = m["hi"] if (r == 0 or x == x0) else m["top"]
                if x == x1 - 1:
                    k = m["face"]
            else:
                f = r - depth
                k = m["face"]
                if f == 0:
                    k = m["hi"]
                elif x == x0:
                    k = m["top"]
                elif x >= x1 - 2 or f == height - 1:
                    k = m["lo"]
            out[(x, y)] = k
    return out


# The three-tier plinth every statue stands on, as a list of shade dicts back to front.
def plinth(m):
    base = slab(5, 43, 68, 2, 6, m)
    die = slab(8, 40, 55, 0, 13, m)
    for y in range(58, 66):
        for x in range(11, 37):
            if y in (58, 65) or x in (11, 36):
                die[(x, y)] = m["lo"] if (y == 58 or x == 11) else m["hi"]
    cap = slab(6, 42, 50, 3, 3, m)
    return [base, die, cap]


# Shade a figure grid onto layers. Each part is (chars, ramp, radius, bias), back to front: chars[0] fills
# the part, chars[1] marks a darker crease and chars[2] (optional) a lighter ridge of the same part.
def figure(lay, rows, ox, oy, parts, jitter=0.05, fold=1):
    masks = kit.grid_masks(rows, lay.w, lay.h, ox, oy)
    none = kit.empty(lay.w, lay.h)
    for chars, ramp, r, bias in parts:
        ms = [masks.get(c, none) for c in chars]
        m = kit.union(*ms)
        sh = kit.dome(m, ramp, r=r, bias=bias, jitter=jitter, seed=ord(chars[0]))
        for (x, y) in list(sh):
            if len(ms) > 1 and ms[1][y][x]:
                sh[(x, y)] = kit.step(sh[(x, y)], -fold, ramp)
            elif len(ms) > 2 and ms[2][y][x]:
                sh[(x, y)] = kit.step(sh[(x, y)], 1, ramp)
        lay.add(sh, sep=ramp[0])
    return masks


FURY = [
    "...............fxf....",
    "..............fxXxf...",
    "..............xXYXx...",
    "......s..s....fxXxf...",
    ".....ss.ss.....fxf....",
    ".....rrrrrr.....t.....",
    "....rrrhhhhrr..aaa....",
    "...srRhhhhhhRrsaAa....",
    "....rrHeHHeHrr.aaa....",
    "....rrhhhhhhrr..aa....",
    "...rrRhhHhhhRr..aa....",
    "...rr.hhhhhh.r.aa.....",
    "...rr..hHHh..rraa.....",
    "..sr....hh...rraa.....",
    "..s....bhhb...aa......",
    "....aabbbbbbbaaa......",
    "...aabvbbbbbbba.......",
    "...aabvbBbvBbbb.......",
    "...aAbbvBbvBbbb.......",
    "...aabbvBbvBbbb.......",
    "...aAbbbbBBbbbb.......",
    "...aa.bbbbbbbb........",
    "...aa.bvbbbbbb........",
    "...aa.bbbbbbbb........",
    "...aa..BBBBBBB........",
    "...aA..bbbbbbb........",
    "...aa.bbbbbbbbb.......",
    "..aaa.bvBbbvBbb.......",
    "..aAa.bvBbbvBbbb......",
    "..aaa.bvBbbvBbbb......",
    "..qq.bbvBbbbvBbb......",
    "..q..bbvBbbbvBbbb.....",
    "..q..bvBbbbbvBbbb.....",
    ".q..bbvBbbbbvBbbb.....",
    ".q..bbvBbbbbbvBbbb....",
    ".q..bvBbbbbbbvBbbb....",
    ".q..bvBbbbbbbvBbbb....",
    "..q.bvBbbbbbbvBbbb....",
    "..qbbvBbbbbbbvBbbbb...",
    "..qbvBbbbbbbbbvBbbb...",
    "...bvBbbbbbbbbvBbbb...",
    "..bbvBbbbbbbbbvBbbb...",
    "..bvBbbbbbbbbbvBbbbb..",
    "..bvBbbbbbbvBbbvBbbb..",
    "..bvBbbbbbbvBbbvBbbb..",
    ".bbvBbbbbbbvBbbvBbbb..",
    ".bvBbbbbbbbvBbbbvBbbb.",
    ".bvBbbbbbbbvBbbbvBbbb.",
    ".bvBbbbbbbbvBbbbvBbbb.",
    ".vBbbbbbbbbvBbbbbvBbb.",
    "bvBbbbbbbbbvBbbbbvBbbb",
    "bvBbbbbbbbbvBbbbbvBbbb",
    ".bbbbbbbbbbbbbbbbbbbb.",
]
FURY_X = 13
FURY_KEYS = {"x": "R2", "X": "F0", "Y": "F2", "e": "F1", "q": "K1"}


# Bat-wing layers (membrane, bones) for the left wing; mirror=True gives the right wing.
def bat_wing(w, h, shoulder, wrist, tips, mirror=False):
    import math
    from PIL import Image, ImageDraw
    fx = (lambda x: w - 1 - x) if mirror else (lambda x: x)
    S = (fx(shoulder[0]), shoulder[1])
    Wr = (fx(wrist[0]), wrist[1])
    T = [(fx(x), y) for x, y in tips]
    img = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(img)
    body_pt = (S[0], S[1] + 14)
    dr.polygon([S, Wr] + T + [body_pt], fill=255)
    pairs = list(zip(T, T[1:] + [body_pt]))
    for (ax, ay), (bx, by) in pairs:
        mx, my = (ax + bx) / 2, (ay + by) / 2
        dx, dy = mx - Wr[0], my - Wr[1]
        n = math.hypot(dx, dy) or 1
        seg = math.hypot(bx - ax, by - ay)
        r = seg * 0.5
        cx, cy = mx + dx / n * (r * 0.45), my + dy / n * (r * 0.45)
        dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=0)
    m = [[img.getpixel((x, y)) > 0 for x in range(w)] for y in range(h)]
    bones = [(S, Wr, 2)] + [(Wr, t, 1) for t in T]
    bone_px = {}
    for (ax, ay), (bx, by), th in bones:
        n = int(max(abs(bx - ax), abs(by - ay)))
        for i in range(n + 1):
            t = i / max(n, 1)
            x, y = round(ax + (bx - ax) * t), round(ay + (by - ay) * t)
            for k in range(th):
                bone_px[(x, y + k)] = ("K7" if th > 1 else "K6") if k == 0 else "K5"
    memb = {}
    for y in range(h):
        for x in range(w):
            if not m[y][x]:
                continue
            d = min(math.hypot(x - bx, y - by) for bx, by in bone_px)
            k = "K4" if d < 2.1 else "K3"
            memb[(x, y)] = k
    for (x, y), k in bone_px.items():
        if (x, y + 1) in memb and (x, y + 1) not in bone_px:
            memb[(x, y + 1)] = "K2"
    bones_d = {p: k for p, k in bone_px.items() if 0 <= p[0] < w and 0 <= p[1] < h and m[p[1]][p[0]]}
    return memb, bones_d


# prop.statue frame 0: a bat-winged Fury holding a torch aloft, dark violet stone with ember cracks.
def statue_hades():
    lay = Layers(STATUE_W, STATUE_H)
    for s in plinth(PLINTH["hades"]):
        lay.add(s, sep="K1")
    for mir in (False, True):
        memb, bones = bat_wing(STATUE_W, STATUE_H, (18, 17), (3, 1), [(0, 12), (2, 27), (8, 37), (14, 40)], mir)
        if mir:
            memb = {p: kit.step(k, -1, STONE_HADES) for p, k in memb.items()}
        memb.update(bones)
        lay.add(memb, sep="K1")
    figure(lay, FURY, FURY_X, 0, [("q", ["K1", "K2"], 1, 0.0), ("sS", STONE_HADES[:-1], 1, 0.0),
                                  ("rR", STONE_HADES[:-1], 2, 0.0), ("bBv", STONE_HADES, 4, 0.05),
                                  ("hH", STONE_HADES, 3, 0.15), ("aA", STONE_HADES, 2, 0.1),
                                  ("t", STONE_HADES, 1, 0.0), ("f", STONE_HADES, 2, 0.1)], fold=2)
    cv = lay.render()
    kit.touch(cv, FURY, FURY_X, 0, FURY_KEYS, glow_keys=("R2", "F0", "F1", "F2"))
    rng = random.Random(11)
    for x, y, n, dx in ((20, 38, 7, 1), (14, 59, 6, 1), (34, 70, 4, -1), (27, 51, 3, -1)):
        kit.ember_crack(cv, kit.crack_path(x, y, n, rng, dx), rng)
    kit.outline(cv)
    kit.rim(cv)
    return cv


CORAL = [
    ".c..c.c.",
    "cCc.cCc.",
    ".cC.Cc.c",
    "..CcC.cC",
    "c.RCcCRc",
    "CcRRCRC.",
    ".RRCRR..",
    "..RRR...",
]
CORAL_SMALL = [
    "c.c.",
    "CcCc",
    ".RC.",
    ".RR.",
]
BARNACLE = [
    "hH",
    "Hk",
]
SEA_KEYS = {"c": "C1", "C": "C0", "R": "R1", "h": "H1", "H": "H0", "k": "T0", "g": "G2", "G": "G1", "t": "T3"}
FLUTE = 3


# Paint a decoration grid at (ox, oy) over opaque or transparent pixels.
def decor(cv, rows, ox, oy, keys, over_only=False):
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            x, y = ox + i, oy + j
            if c == "." or not cv.inside(x, y):
                continue
            if over_only and cv.get(x, y) is None:
                continue
            cv.set(x, y, keys[c])


# A hanging strand of weed from (x, y) down n px, wavering; light and dark alternate along it.
def weed(cv, x, y, n, rng, keys=("G2", "G1", "T3")):
    for i in range(n):
        if cv.get(x, y + i) is None:
            break
        cv.set(x, y + i, keys[1] if i % 3 == 2 else keys[0])
        if i and i % 4 == 0:
            x += rng.choice((-1, 1))
    cv.set(x, y + n - 1, keys[2]) if cv.get(x, y + n - 1) else None


# prop.statue frame 1: a broken fluted column of wet teal stone, crusted with coral, barnacles and weed.
def statue_ocean():
    m = {"hi": "T3", "top": "T2", "face": "T1", "lo": "T0", "line": "K1"}
    lay = Layers(STATUE_W, STATUE_H)
    for s in plinth(m):
        lay.add(s, sep="K1")
    x0, x1 = 14, 34
    tops = [17, 15, 14, 13, 14, 12, 13, 15, 14, 13, 11, 12, 14, 13, 15, 16, 15, 17, 19, 20]
    shaft = kit.mask_of(STATUE_W, STATUE_H, lambda x, y: x0 <= x < x1 and tops[x - x0] <= y < 52)
    sh = kit.cylinder(shaft, ["T0", "T1", "T2", "T3"], amb=0.15, gain=1.05)
    for (x, y), k in list(sh.items()):
        u = (x - x0) % FLUTE
        if u == 2:
            sh[(x, y)] = kit.step(k, -1, ["K1", "T0", "T1", "T2", "T3"])
        d = y - tops[x - x0]
        if d < 3:
            sh[(x, y)] = ("K6" if x < 26 else "T3") if d == 0 else ("T3" if d == 1 and x < 30 else "T2")
    lay.add(sh, sep="K1")
    torus = kit.mask_of(STATUE_W, STATUE_H, lambda x, y: 12 <= x < 36 and 46 <= y < 52)
    ts = kit.dome(torus, ["T0", "T1", "T2", "T3"], r=2.5, amb=0.15)
    for (x, y) in list(ts):
        if y == 48:
            ts[(x, y)] = "T0"
    lay.add(ts, sep="K1")
    cv = lay.render()
    rng = random.Random(21)
    decor(cv, CORAL, 9, 41, SEA_KEYS)
    decor(cv, CORAL_SMALL, 33, 45, SEA_KEYS)
    decor(cv, CORAL_SMALL, 28, 22, SEA_KEYS)
    decor(cv, CORAL_SMALL, 13, 30, SEA_KEYS)
    decor(cv, CORAL, 30, 63, SEA_KEYS)
    for bx, by in ((17, 34), (22, 41), (29, 37), (14, 63), (36, 70), (25, 57)):
        decor(cv, BARNACLE, bx, by, SEA_KEYS, over_only=True)
    for x, y, n in ((15, 17, 9), (18, 16, 14), (23, 16, 6), (25, 14, 16), (30, 18, 9), (32, 19, 12), (9, 53, 7), (40, 53, 6)):
        weed(cv, x, y, n, rng)
    kit.outline(cv)
    kit.rim(cv)
    return cv


HERM_HEAD = [
    "....hhvhhh....",
    "..hvhhvhhvhh..",
    ".hvhhvhhvhhHh.",
    ".vhHhvhHhhHhh.",
    ".hhHHHHHHHHhh.",
    ".hvhhhhhhhhHh.",
    ".hHHHhhHHHhHh.",
    ".hhHhhhhHhhHh.",
    ".hhhhvvhhhhHh.",
    "..hhhvvhhhhH..",
    "..hdHHHHHHdH..",
    "..ddvddvddDd..",
    "..dvdDvdDvdD..",
    "...dvdDvdDd...",
    "...ddDvdDdD...",
    "....dvdDdd....",
    ".....dDdd.....",
    "......dd......",
]
IVY = [
    "..gG.....",
    ".gGGg.gG.",
    "gGlGG.GGg",
    ".GGlgGlG.",
    "..GlGGg..",
    ".gGGlG...",
    "gGlGg.gG.",
    ".GGl.gGGg",
    "..lGgGlG.",
    ".gGlGGl..",
    "gGG.lGg..",
    ".Gg.lG.gG",
    "...gGlGGG",
    "..gGGlGg.",
]
FOREST_KEYS = {"g": "G3", "G": "G2", "l": "G1", "m": "G1", "M": "G2", "d": "G0"}


# Mossy speckle over the lit top rows of opaque pixels whose key is in keys (moss on stone tops).
def moss(cv, x0, y0, x1, y1, seed, keys=("K5", "K6", "K7"), density=0.5):
    from hhart import noise
    for y in range(y0, y1):
        for x in range(x0, x1):
            k = cv.get(x, y)
            if k in keys and noise.value(x, y, 3.0, seed) < density:
                cv.set(x, y, "G2" if noise.value(x, y, 1.5, seed + 1) < 0.6 else "G1")


# prop.statue frame 2: a herm (square pillar topped with a bearded head) overgrown with ivy and moss.
def statue_forest():
    m = {"hi": "K6", "top": "K5", "face": "K4", "lo": "K3", "line": "K2"}
    lay = Layers(STATUE_W, STATUE_H)
    for s in plinth(m):
        lay.add(s, sep="K1")
    px0, px1, side = 17, 29, 3
    pillar = {}
    for y in range(22, 52):
        for x in range(px0, px1 + side):
            if x < px1:
                k = "K5" if x > px0 else "K6"
                if y >= 49:
                    k = "K4"
            else:
                k = "K3" if x < px1 + side - 1 else "K2"
            pillar[(x, y)] = k
    for y in range(20, 22):
        for x in range(px0 - 1, px1 + side + 1):
            pillar[(x, y)] = "K6" if y == 20 else "K5"
    for x, y in ((px0 - 3, 26), (px0 - 2, 26), (px1 + side, 26), (px1 + side + 1, 26)):
        for j in range(3):
            pillar[(x, y + j)] = "K5" if x < px0 else "K3"
    lay.add(pillar, sep="K1")
    figure(lay, HERM_HEAD, 16, 4, [("hHv", STONE_FOREST, 4, 0.05), ("dDv", STONE_FOREST[:-1], 2, 0.05)])
    cv = lay.render()
    moss(cv, 6, 50, 42, 54, 31, density=0.55)
    moss(cv, 5, 68, 43, 70, 32, density=0.55)
    moss(cv, 16, 4, 30, 8, 33, density=0.45)
    moss(cv, 16, 20, 33, 22, 34, density=0.6)
    decor(cv, IVY, 14, 34, FOREST_KEYS)
    decor(cv, IVY, 26, 22, FOREST_KEYS)
    decor(cv, [r[::-1] for r in IVY], 6, 47, FOREST_KEYS)
    decor(cv, IVY[:8], 33, 49, FOREST_KEYS)
    decor(cv, IVY[4:], 30, 60, FOREST_KEYS)
    kit.outline(cv)
    kit.rim(cv)
    return cv


NIKE = [
    "......................",
    "......................",
    "......................",
    ".........hhh..........",
    "........hvhhh.........",
    ".......hhhhhHh........",
    "......hvhhhhhHh.......",
    "......hvssssssh.......",
    "......hsHHssHHh.......",
    "......hsssssssh.......",
    "......hhssvsssh.......",
    ".......hssssssh.......",
    "........sHHHs....gGg..",
    ".........sss....g...g.",
    ".......bbsssbb..g...g.",
    ".....bbbbbbbbbaaa...g.",
    "....abbvbbbbbbaaag.g..",
    "....abvbbbbbbBb...g...",
    "....abvbbBbbbBb.......",
    "...aabvbbBbbBbb.......",
    "...aabbnnnnnnnn.......",
    "...aAbbvbbbbBbbb......",
    "...aabbvbbbbBbbb......",
    "...aabvbbbbbBbbbb.....",
    "...aabvbbbbBbbbbb.....",
    "..aaabvbbbbBbbbbbb....",
    "..aaabvbbbbBbbbbbb....",
    "..aa.bvbbbbBbbbvBbb...",
    "...bbvbbbbBbbbvBbbb...",
    "...bvbbbbbBbbbvBbbbb..",
    "...bvbbbbbBbbbvBbbbbb.",
    "..bbvbbbbBbbbvBbbbBbb.",
    "..bvbbbbbBbbbvBbbbBbbb",
    "..bvbbbbBbbbvBbbbBbb..",
    "..bvbbbbBbbbvBbbbBb...",
    ".bbvbbbbBbbbvBbbBbb...",
    ".bvbbbbBbbbbvBbbBb....",
    ".bvbbbbBbbbvBbbbBb....",
    ".bvbbbbBbbbvBbbbb.....",
    ".bvbbbbBbbbvBbbbb.....",
    ".bvbbbBbbbbvBbbbb.....",
    ".bvbbbBbbbvBbbbbb.....",
    ".bvbbbBbbbvBbbbbbb....",
    ".bvbbbBbbbvBbbbbbb....",
    "bbvbbbBbbbvBbbbbbbb...",
    "bvbbbbBbbbvBbbbbbbb...",
    "bvbbbBbbbbvBbbbbbbbb..",
    "nnnnnnnnnnnnnnnnnnnn..",
    "bvbbbBbbbbvBbbbbbbbbb.",
    ".ss.bBbbbbvBbbbbbbbbb.",
    "sss..bbbbbbbbbbbbbbb..",
]
NIKE_X = 13
MARBLE_FIG = ["K5", "O0", "O1", "O2", "O3"]
GOLD = ["N0", "N1", "F2"]


NIKE_WING = [
    "..w...................",
    "..ww..................",
    ".wwvw.................",
    ".wwwvw................",
    ".wWwwvw...............",
    ".wwWwwvw..............",
    "wwwwWwwvw.............",
    "wWwwwWwwvw............",
    "wwWwwwWwwvw...........",
    "wwwWwwwWwwvw..........",
    "wWwwWwwwWwwvw.........",
    "wwWwwWwwwWwwvw........",
    "wwwWwwWwwwWwwvw.......",
    "wWwwWwwWwwwWwwvw......",
    "wwWwwWwwWwwwWwwvw.....",
    "wwwWwwWwwWwwwWwwvw....",
    ".wWwwWwwWwwWwwwWwwvw..",
    ".wwWwwWwwWwwWwwwWwwww.",
    ".wwwWwwWwwWwwWwwwWwwww",
    ".wWwwWwwWwwWwwWwwwWwww",
    "..wWwwWwwWwwWwwWwwwWww",
    "..wwWwwWwwWwwWwwWwwwWw",
    "..wwwWwwWwwWwwWwwWwwww",
    "...wWwwWwwWwwWwwWwww..",
    "...wwWwwWwwWwwWwwWw...",
    "...wwwWwwWwwWwwWww....",
    "....wWwwWwwWwwWww.....",
    "....wwWwwWwwWwwW......",
    "....ww.wW.wwW.ww......",
    ".....w..w..w..w.......",
]
NIKE_WING_Y = 4


# prop.statue frame 3: a winged Nike of white marble with gold trim on a marble plinth.
def statue_olympus():
    m = PLINTH["olympus"]
    lay = Layers(STATUE_W, STATUE_H)
    plin = plinth(m)
    for (x, y) in list(plin[1]):
        if 66 <= y <= 66:
            plin[1][(x, y)] = "N1"
    for (x, y) in list(plin[2]):
        if y == 54:
            plin[2][(x, y)] = "N1" if x > 6 else "N0"
    for s in plin:
        lay.add(s, sep="K5")
    figure(lay, [r.ljust(STATUE_W, ".") for r in NIKE_WING], 0, NIKE_WING_Y, [("wWv", MARBLE_FIG, 3, 0.0)])
    figure(lay, [r[::-1].rjust(STATUE_W, ".") for r in NIKE_WING], 0, NIKE_WING_Y, [("wWv", MARBLE_FIG, 3, -0.12)])
    figure(lay, NIKE, NIKE_X, 0, [("hHv", MARBLE_FIG, 2, 0.05), ("sHv", MARBLE_FIG, 3, 0.2),
                                  ("bBv", MARBLE_FIG, 4, 0.12), ("aA", MARBLE_FIG, 2, 0.15),
                                  ("n", GOLD, 1, 0.1), ("gG", GOLD, 1, 0.1)], fold=1)
    cv = lay.render()
    kit.outline(cv)
    kit.rim(cv, table={"O3": "O3", "N1": "F2"})
    return cv


# All four statue frames in area order.
def statues():
    return [kit.finish(f(), "prop.statue") for f in (statue_hades, statue_ocean, statue_forest, statue_olympus)]


WOOD = ["E0", "E1", "E2", "B1"]
IRON = ["K1", "K2", "K3", "K4", "K5", "K6"]


# Iron strap columns sx..sx+w over rows y0..y1 on a face: face is "top" (lighter) or "front"; rivets every 4 rows.
def strap(cv, sx, w, y0, y1, face, rivets=True):
    for y in range(y0, y1):
        for x in range(sx, sx + w):
            if face == "top":
                k = "K5" if x == sx else ("K4" if x < sx + w - 1 else "K3")
            else:
                k = "K4" if x == sx else ("K3" if x < sx + w - 1 else "K2")
            cv.set(x, y, k)
        if rivets and (y - y0) % 4 == 1 and w >= 3:
            cv.set(sx + w // 2, y, "K6")


# Planked wood face over x0..x1, y0..y1: base tone, lit top row, seam every `seam` rows, darker right end.
def planks(cv, x0, x1, y0, y1, seam, base="E1", hi="E2", lo="E0", top_hi=True, grain_seed=0):
    from hhart import noise
    for y in range(y0, y1):
        for x in range(x0, x1):
            r = y - y0
            k = base
            if r == 0 and top_hi:
                k = hi
            elif seam and r % seam == seam - 1:
                k = lo
            elif x >= x1 - 2:
                k = lo
            elif x == x0:
                k = hi
            elif noise.value(x * 0.3, y * 3.0, 2.0, grain_seed) > 0.8:
                k = hi if base != hi else base
            cv.set(x, y, k)


# Bronze lock plate centred on cx with top at y: plate, lit edge, keyhole.
def lock(cv, cx, y, w, h):
    x0 = cx - w // 2
    for j in range(h):
        for i in range(w):
            k = "B1"
            if i == 0 or j == 0:
                k = "B2"
            elif i == w - 1 or j == h - 1:
                k = "B0"
            cv.set(x0 + i, y + j, k)
    cv.set(x0 - 1, y - 1, "K0")
    kx = cx - (1 if w % 2 == 0 else 0)
    cv.set(kx, y + h // 2 - 1, "K0")
    cv.set(kx, y + h // 2, "K0")
    if w >= 6:
        cv.set(x0 + 1, y + 1, "F2")


# Bronze corner bracket: an n x n L in the corner at (x, y) opening toward (dx, dy).
def bracket(cv, x, y, dx, dy, n):
    for i in range(n):
        cv.set(x + i * dx, y, "B2" if dy > 0 else "B1")
        cv.set(x, y + i * dy, "B1" if dx > 0 else "B0")
    cv.set(x + dx, y + dy, "B0")


# A chest drawn in a W x H cell. g gives x0, x1, top, lid depth, lid front height, body height, strap x list,
# strap width, lock size; opened draws the lid thrown back and gold light inside.
def chest(W, H, g, opened):
    x0, x1, top, lid_d, lid_f, body_h, straps, sw, (lw, lh) = g
    cv = Cv(W, H)
    y_lf = top + lid_d
    y_seam = y_lf + lid_f
    y_b0 = y_seam + 1
    y_end = y_b0 + body_h
    cx = (x0 + x1) // 2
    if not opened:
        for y in range(top, y_lf):
            r = y - top
            k = "B1" if r in (1, 2) else ("E2" if r < lid_d - 2 else "E1")
            if r == 0:
                k = "E2"
            if r == lid_d - 1:
                k = "E0"
            for x in range(x0, x1):
                kk = k
                if x >= x1 - 2:
                    kk = kit.step(k, -1, WOOD)
                if r > 2 and r % 3 == 0 and r < lid_d - 1:
                    kk = kit.step(kk, -1, WOOD)
                cv.set(x, y, kk)
        planks(cv, x0, x1, y_lf, y_seam, 0, top_hi=True, grain_seed=1)
        cv.rect(x0, y_seam, x1, y_seam + 1, "K1")
        for sx in straps:
            strap(cv, sx, sw, top, y_lf, "top", rivets=False)
            strap(cv, sx, sw, y_lf, y_seam, "front")
    else:
        hinge = top + lid_d // 2
        open_top = hinge - (lid_d + lid_f) + 2
        for y in range(open_top, hinge):
            r = y - open_top
            for x in range(x0 + 1, x1 - 1):
                k = "E1" if r < 2 else "E0"
                if r == 0:
                    k = "E2"
                if r > 2 and (y - hinge) % 3 == 0:
                    k = "K2"
                if r >= (hinge - open_top) - 3:
                    k = "B1" if r == (hinge - open_top) - 1 else "E2"
                if x >= x1 - 3:
                    k = kit.step(k, -1, WOOD) if k in WOOD else k
                cv.set(x, y, k, glow=r >= (hinge - open_top) - 3)
        for sx in straps:
            for y in range(open_top, hinge - 1):
                for x in range(sx, sx + sw):
                    cv.set(x, y, "K3" if x == sx else "K2")
        for y in range(hinge, y_b0):
            r = y - hinge
            for x in range(x0, x1):
                if x in (x0, x0 + 1) or x >= x1 - 2:
                    k = "E2" if x == x0 else ("E1" if x == x0 + 1 else "E0")
                elif r == 0:
                    k = "E2"
                elif r == 1:
                    k = "K1"
                else:
                    k = gold_at(x, y, x0 + 2, x1 - 2, hinge + 2, y_b0, top)
                    if k is None:
                        k = "E0"
                cv.set(x, y, k, glow=k in ("N1", "F2", "F3", "N0", "B2"))
    planks(cv, x0, x1, y_b0, y_end, 4, grain_seed=2)
    for sx in straps:
        strap(cv, sx, sw, y_b0, y_end, "front")
    n = 3 if body_h > 10 else 2
    for bx, dx in ((x0, 1), (x1 - 1, -1)):
        bracket(cv, bx, y_end - 1, dx, -1, n)
        bracket(cv, bx, y_b0, dx, 1, n)
    if opened:
        lock(cv, cx, y_b0 + 1, lw, max(3, lh // 2 + 1))
    else:
        lock(cv, cx, y_seam - lh // 2, lw, lh)
    kit.outline(cv)
    kit.rim(cv)
    return cv


# Key for the gold heap inside an open chest, or None above the heap.
def gold_at(x, y, x0, x1, y0, y1, seed):
    import math
    from hhart import noise
    w = x1 - x0
    u = (x + 0.5 - x0) / w * 2 - 1
    crest = y0 + (y1 - y0) * (0.55 - 0.45 * math.cos(u * math.pi / 2) ** 0.5) + 1.5 * (noise.value(x, 0, 3, seed) - 0.5)
    if y < crest:
        return "K1" if y < crest - 2 else "E0"
    d = y - crest
    h = noise.hash01(x, y, seed)
    if h < 0.08:
        return "F3"
    if d < 1.2:
        return "F2"
    k = "N1" if (u < 0.3 or h < 0.5) else "N0"
    if h > 0.9:
        k = "B2"
    return k


CHEST_BIG = (4, 60, 14, 9, 6, 17, [13, 47], 4, (10, 10))
CHEST_SMALL = (2, 30, 7, 5, 3, 10, [7, 22], 3, (4, 5))


# prop.chest: the great treasure chest, closed and open.
def chests_big():
    return [kit.finish(chest(64, 52, CHEST_BIG, o), "prop.chest") for o in (False, True)]


# prop.chest.small: the small coffer, closed and open.
def chests_small():
    return [kit.finish(chest(32, 28, CHEST_SMALL, o), "prop.chest.small") for o in (False, True)]


BRAZIER_W, BRAZIER_H = 32, 80
FLAMES = [
    [
        "......2.........",
        ".....23.........",
        ".....33....2....",
        "....343...32....",
        "..2.3443..33....",
        "..3.34543343.2..",
        ".33.3455443432..",
        ".3433455544543..",
        ".34445555545443.",
        "2344555555554432",
        "3445555555555443",
        ".34455555555443.",
        "..333333333333..",
    ],
    [
        "........2.......",
        "........32......",
        "...2....43......",
        "...32..343..2...",
        "...33.3443..3...",
        "..343.34543.32..",
        "..3443455443432.",
        ".34445555443443.",
        ".34455555554443.",
        "2344555555554432",
        "3445555555555443",
        ".34455555555443.",
        "..333333333333..",
    ],
    [
        ".....2..........",
        "....32.....2....",
        "....343....3....",
        "..2.343...343...",
        "..3.3443..3443..",
        ".33.34543.3453..",
        ".343345543454432",
        ".3443555443554..",
        ".34455555554443.",
        "2344555555554432",
        "3445555555555443",
        ".34455555555443.",
        "..333333333333..",
    ],
    [
        ".........2......",
        "..2......3......",
        "..3.....343.....",
        "..33...3443.2...",
        ".343..34543.3...",
        ".3443.345543432.",
        ".34443455543443.",
        ".34455555554443.",
        ".34455555554443.",
        "2344555555554432",
        "3445555555555443",
        ".34455555555443.",
        "..333333333333..",
    ],
]
FLAME_KEYS = {"2": "R2", "3": "F0", "4": "F1", "5": "F2"}


# One brazier frame: bronze bowl of fire on a slender fluted marble column on a stepped base.
def brazier(flame):
    lay = Layers(BRAZIER_W, BRAZIER_H)
    m = PLINTH["olympus"]
    lay.add(slab(5, 27, 70, 2, 5, m), sep="K5")
    lay.add(slab(7, 25, 65, 2, 3, m), sep="K5")
    col = kit.mask_of(BRAZIER_W, BRAZIER_H, lambda x, y: 12 <= x < 20 and 22 <= y < 65)
    cs = kit.cylinder(col, MARBLE_FIG, amb=0.25, gain=1.0)
    for (x, y), k in list(cs.items()):
        if (x - 12) % 3 == 2:
            cs[(x, y)] = kit.step(k, -1, MARBLE_FIG)
    lay.add(cs, sep="K5")
    neck = kit.mask_of(BRAZIER_W, BRAZIER_H, lambda x, y: (10 <= x < 22 and 19 <= y < 22) or (10 <= x < 22 and 62 <= y < 65))
    lay.add(kit.cylinder(neck, MARBLE_FIG, amb=0.3), sep="K5")
    bowl = {}
    for y in range(12, 20):
        r = y - 12
        half = 11 - max(0, r - 3) * 1.4
        for x in range(BRAZIER_W):
            u = (x + 0.5 - 16) / half
            if abs(u) > 1:
                continue
            if r == 0:
                k = "B2"
            elif r == 1:
                k = "B1" if u > -0.7 else "B2"
            else:
                k = "B2" if u < -0.45 else ("B1" if u < 0.4 else "B0")
                if r == 3:
                    k = "N1" if u < 0.3 else "B1"
            bowl[(x, y)] = k
    for x in range(6, 26):
        if (x + 1) % 4 == 0:
            bowl[(x, 15)] = "B0"
    lay.add(bowl, sep="K1")
    cv = lay.render()
    for x in range(6, 26):
        cv.set(x, 12, "K1" if 7 < x < 24 else cv.get(x, 12))
    rows = FLAMES[flame]
    fw = len(rows[0])
    kit.touch(cv, [r.ljust(fw, ".") for r in rows], 16 - fw // 2, 0, FLAME_KEYS, glow_keys=tuple(FLAME_KEYS.values()))
    kit.outline(cv)
    kit.rim(cv, table={"O3": "O3", "B2": "F2"})
    for y in range(BRAZIER_H):
        for x in range(BRAZIER_W):
            k = cv.px[y][x]
            if k == "K0" and y < 13 and any(cv.get(x + a, y + b) in ("F2",) for a, b in ((0, 1), (1, 0), (-1, 0))):
                cv.set(x, y, "R2", True)
    return cv


# prop.brazier: four flicker frames.
def braziers():
    return [kit.finish(brazier(i), "prop.brazier") for i in range(4)]
