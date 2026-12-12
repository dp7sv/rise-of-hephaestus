import math
import random

from PIL import Image, ImageDraw

from hhart.color import bayer
from hhart.noise import fbm

from .seed import GREEK_KEY
from .style import Canvas

D = 32
E = 160
ER = 78

DECAL_KEYS = {
    "0": "K0", "1": "K1", "2": "K2", "3": "K3", "4": "K4", "5": "K5", "6": "K6", "7": "K7",
    "a": "T0", "b": "T1", "c": "T2", "d": "T3", "r": "R0", "R": "R1", "e": "R2", "E": "R3",
    "f": "F0", "m": "E0", "n": "B0", "N": "B1", "w": "W1", "W": "W2", "x": "W3", "u": "E1", "U": "E2",
    "h": "H0", "H": "H1", "o": "C0", "O": "C1", "g": "G0", "G": "G1", "j": "G2", "q": "D0", "Q": "D1",
    "s": "D2",
}

SKULL = [
    "..22222..",
    ".2566652.",
    "256666652",
    "252256252",
    "252256252",
    "256626552",
    ".2565552.",
    ".2525252.",
    "..22222..",
]
JAW = [
    "2.....2",
    "52...25",
    ".25552.",
    "..222..",
]
HELMET = [
    "....rrrr....",
    "...rRRRRr...",
    "..2mmmmmm2..",
    ".2mnnnnmmm2.",
    "2mnNnnnnmmm2",
    "2mn2222nmm22",
    "2mn2..2nm2..",
    "2mm2..2mm2..",
    ".2m2..2m2...",
    "..22...22...",
]
STARFISH = [
    ".....r.....",
    "....rRr....",
    "....rRr....",
    "rrrrRoRrrrr",
    ".rRRRoRRRr.",
    "..rrRRRrr..",
    "..rRRrRRr..",
    ".rRr...rRr.",
    ".rr.....rr.",
]
SHELL = [
    ".2hh2.",
    "2h6h62",
    "2h6h62",
    ".2hh2.",
    "..22..",
]
AMPHORA_NECK = [
    ".1111.",
    "1WxxW1",
    ".1Ww1.",
    ".1Ww1.",
    "1WxWw1",
    "1xWWw1",
    "1WWww1",
]


# Paint a DECAL_KEYS grid at (x0, y0); "." leaves the pixel alone.
def stamp(cv, x0, y0, rows):
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != ".":
                cv.set(x0 + i, y0 + j, DECAL_KEYS[c])


# Fill a set of pixels with a 4-key ramp (outline, shade, body, light): outlined, lit from the top left.
def shaded(cv, pix, ramp):
    o, lo, mid, hi = ramp
    for x, y in pix:
        up = (x, y - 1) in pix and (x - 1, y) in pix
        down = (x, y + 1) in pix and (x + 1, y) in pix
        cv.set(x, y, hi if not up else (lo if not down else mid))
    for x, y in pix:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in pix and cv.get(*q) is None and 0 <= q[0] < cv.w and 0 <= q[1] < cv.h:
                cv.set(q[0], q[1], o)


# Pixels of a thick segment from a to b with radius r.
def segment(a, b, r):
    (ax, ay), (bx, by) = a, b
    out = set()
    n = int(max(abs(bx - ax), abs(by - ay)) * 2) + 1
    for i in range(n + 1):
        t = i / n
        cx, cy = ax + (bx - ax) * t, ay + (by - ay) * t
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r:
                    out.add((x, y))
    return out


# Pixels of a bone from a to b: a thin shaft with double knobs at both ends.
def bone(a, b):
    (ax, ay), (bx, by) = a, b
    ln = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / ln, (bx - ax) / ln
    pix = segment(a, b, 0.8)
    for px, py in (a, b):
        for s in (-1, 1):
            pix |= segment((px + nx * s * 1.2, py + ny * s * 1.2), (px + nx * s * 1.2, py + ny * s * 1.2), 1.3)
    return pix


# Pixels inside a wobbly blob centred at (cx, cy) with radii rx, ry.
def blob(cx, cy, rx, ry, seed, wobble=0.35):
    out = set()
    for y in range(D):
        for x in range(D):
            d = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
            if d < 1 - wobble * (fbm(x, y, 6, seed, 2) - 0.5) * 2:
                out.add((x, y))
    return out


# Random-walk crack from (x, y) in direction ang for n steps; returns the pixels.
def walk(rng, x, y, ang, n):
    pts = []
    for _ in range(n):
        pts.append((round(x), round(y)))
        ang += rng.uniform(-0.6, 0.6)
        x += math.cos(ang)
        y += math.sin(ang)
    return pts


# Branching crack network: dark line with a lit pixel below-right; ember keys glow in the deepest part.
def cracks(cv, rng, cx, cy, arms, length, dark, lit, core=None):
    lines = []
    for i in range(arms):
        ang = i * 2 * math.pi / arms + rng.uniform(-0.4, 0.4)
        main = walk(rng, cx, cy, ang, length)
        lines.append(main)
        for _ in range(2):
            p = main[rng.randint(3, len(main) - 3)]
            lines.append(walk(rng, p[0], p[1], ang + rng.choice((-1, 1)) * 0.9, length // 3))
    every = {p for ln in lines for p in ln}
    for ln in lines:
        for x, y in ln:
            if 1 <= x < D - 1 and 1 <= y < D - 1:
                cv.set(x, y, dark)
                if (x + 1, y + 1) not in every and lit:
                    cv.set(x + 1, y + 1, lit)
    if core:
        for ln in lines[:arms]:
            for j, (x, y) in enumerate(ln[: length // 2]):
                if 1 <= x < D - 1 and 1 <= y < D - 1:
                    cv.set(x, y, core[0] if j < length // 4 else core[1])


# Hades decals: bones, a skull, a scorch mark, a crack network, a dropped helmet and spear, an ember fissure.
def hades_decals():
    bone_ramp = ("K2", "K4", "K5", "K6")
    out = []
    cv = Canvas(D, D, None)
    for a, b in (((6, 9), (19, 14)), ((13, 22), (24, 18)), ((22, 7), (26, 12))):
        shaded(cv, bone(a, b), bone_ramp)
    shaded(cv, segment((8, 24), (9, 24), 0.6), bone_ramp)
    out.append(cv)

    cv = Canvas(D, D, None)
    stamp(cv, 9, 9, SKULL)
    stamp(cv, 19, 19, JAW)
    shaded(cv, bone((5, 22), (12, 25)), bone_ramp)
    out.append(cv)

    cv = Canvas(D, D, None)
    rng = random.Random(5)
    for y in range(D):
        for x in range(D):
            d = math.hypot((x + 0.5 - 16) / 13, (y + 0.5 - 16) / 10) + (fbm(x, y, 5, 9, 2) - 0.5) * 0.7
            if d < 0.45:
                cv.set(x, y, "K1")
            elif d < 0.75:
                cv.set(x, y, "K1" if bayer(x, y) < 0.5 else "K2")
            elif d < 1.0 and bayer(x, y) < (1.0 - d) * 2.2:
                cv.set(x, y, "K2")
    for _ in range(5):
        x, y = rng.randint(11, 20), rng.randint(12, 19)
        cv.set(x, y, "R0")
    out.append(cv)

    cv = Canvas(D, D, None)
    cracks(cv, random.Random(11), 15, 16, 4, 13, "K1", "K4")
    out.append(cv)

    cv = Canvas(D, D, None)
    shaded(cv, segment((3, 26), (16, 20), 0.6), ("K1", "E0", "E1", "E2"))
    shaded(cv, segment((19, 24), (28, 20), 0.6), ("K1", "E0", "E1", "E2"))
    stamp(cv, 16, 18, ["..2", ".2n", "2nm", "2m2"])
    stamp(cv, 9, 4, HELMET)
    out.append(cv)

    cv = Canvas(D, D, None)
    cracks(cv, random.Random(3), 16, 16, 2, 15, "K0", None, core=("R2", "R1"))
    for y in range(D):
        for x in range(D):
            if cv.get(x, y) is None:
                near = any(cv.get(x + dx, y + dy) in ("R1", "R2") for dx in (-2, -1, 0, 1, 2) for dy in (-1, 0, 1)
                           if 0 <= x + dx < D and 0 <= y + dy < D)
                if near and bayer(x, y) < 0.5:
                    cv.set(x, y, "R0")
    out.append(cv)
    return [c.image() for c in out]


# Ocean decals: a puddle, shells and a starfish, kelp, barnacles, a broken amphora, a drift of sand.
def ocean_decals():
    out = []
    cv = Canvas(D, D, None)
    body = blob(16, 16, 12, 8, 21)
    deep = blob(17, 16, 7, 4, 22)
    for x, y in body:
        edge = any((x + dx, y + dy) not in body for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        cv.set(x, y, "T2" if edge and y < 16 else ("D0" if (x, y) in deep else "D1"))
    for x, y in ((10, 13), (11, 13), (12, 12), (20, 18), (21, 18)):
        if (x, y) in body:
            cv.set(x, y, "D2")
    out.append(cv)

    cv = Canvas(D, D, None)
    stamp(cv, 12, 9, STARFISH)
    stamp(cv, 4, 6, SHELL)
    stamp(cv, 24, 22, SHELL)
    stamp(cv, 7, 23, ["2h2", ".2."])
    out.append(cv)

    cv = Canvas(D, D, None)
    pts = [(3 + i, 15 + round(4 * math.sin(i / 3.2))) for i in range(27)]
    pix = set()
    for a, b in zip(pts, pts[1:]):
        pix |= segment(a, b, 0.6)
    for n, i in enumerate((4, 9, 14, 19, 23)):
        x, y = pts[i]
        side = -1 if n % 2 else 1
        pix |= segment((x, y), (x + 2, y + side * 4), 1.0)
        pix |= segment((x + 2, y + side * 4), (x + 4, y + side * 6), 0.6)
    shaded(cv, pix, ("G0", "G0", "G1", "G2"))
    out.append(cv)

    cv = Canvas(D, D, None)
    rng = random.Random(8)
    for cx, cy, n in ((10, 12, 7), (21, 20, 5)):
        for _ in range(n):
            x, y = cx + rng.randint(-5, 5), cy + rng.randint(-4, 4)
            if all(cv.get(x + i, y + j) is None for i in (-1, 0, 1, 2) for j in (-1, 0, 1, 2)):
                stamp(cv, x, y, ["56", "a5"] if rng.random() < 0.5 else [".5.", "5a5", ".5."])
    out.append(cv)

    cv = Canvas(D, D, None)
    stamp(cv, 5, 6, AMPHORA_NECK)
    for pts, r in ((((14, 14), (22, 18)), 2.4), (((10, 22), (14, 25)), 1.6), (((22, 25), (25, 24)), 1.2)):
        shaded(cv, segment(pts[0], pts[1], r), ("A0", "W1", "W2", "W3"))
    out.append(cv)

    cv = Canvas(D, D, None)
    for y in range(D):
        for x in range(D):
            d = math.hypot((x + 0.5 - 16) / 14, (y + 0.5 - 17) / 8) + (fbm(x, y, 6, 31, 2) - 0.5) * 0.6
            ripple = (y + round(2 * math.sin(x / 5))) % 4 == 0
            if d < 0.6:
                cv.set(x, y, "E1" if ripple else ("K4" if bayer(x, y) < 0.35 else None))
            elif d < 1.0 and bayer(x, y) < (1.0 - d) * 1.2:
                cv.set(x, y, "K4")
    out.append(cv)
    return [c.image() for c in out]


# The area's six decals.
def decal_frames(spec):
    return hades_decals() if spec["name"] == "hades" else ocean_decals()


# Hound silhouette mask (L image) for the Hades emblem: three canine heads on one sitting body, seen from
# the front; returns the mask, the eye pixels and the collar centres.
def hound_mask():
    m = Image.new("L", (E, E), 0)
    d = ImageDraw.Draw(m)
    c = E // 2
    d.polygon([(c - 26, c + 2), (c + 26, c + 2), (c + 20, c + 36), (c - 20, c + 36)], 255)
    d.ellipse((c - 34, c + 22, c - 10, c + 52), 255)
    d.ellipse((c + 10, c + 22, c + 34, c + 52), 255)
    d.rectangle((c - 12, c + 26, c - 4, c + 52), 255)
    d.rectangle((c + 4, c + 26, c + 12, c + 52), 255)
    d.ellipse((c - 14, c + 48, c - 2, c + 56), 255)
    d.ellipse((c + 2, c + 48, c + 14, c + 56), 255)
    d.ellipse((c - 40, c + 46, c - 24, c + 56), 255)
    d.ellipse((c + 24, c + 46, c + 40, c + 56), 255)
    eyes, collars = [], []
    for sx in (-1, 0, 1):
        hx, hy = c + sx * 28, c - 26 + abs(sx) * 10
        d.polygon([(c + sx * 10 - 9, c + 6), (c + sx * 10 + 9, c + 6), (hx + 7, hy + 6), (hx - 7, hy + 6)], 255)
        d.ellipse((hx - 9, hy - 8, hx + 9, hy + 7), 255)
        mx = hx + sx * 5
        d.polygon([(hx - 6, hy + 2), (hx + 6, hy + 2), (mx + 4, hy + 15), (mx - 4, hy + 15)], 255)
        d.polygon([(hx - 8, hy - 2), (hx - 12 - abs(sx) * 2 * (sx <= 0), hy - 15), (hx - 3, hy - 7)], 255)
        d.polygon([(hx + 8, hy - 2), (hx + 12 + abs(sx) * 2 * (sx >= 0), hy - 15), (hx + 3, hy - 7)], 255)
        eyes += [(hx - 5 + sx * 2, hy), (hx + 3 + sx * 2, hy)]
        collars.append((hx + sx * 2, hy + 18, mx, hy + 14))
    return m, eyes, collars


# Polar coordinates of a pixel centre about the emblem centre.
def polar(x, y):
    dx, dy = x + 0.5 - E / 2, y + 0.5 - E / 2
    return math.hypot(dx, dy), math.atan2(dy, dx)


# Hades emblem: inlaid disc with a meander ring and the three-headed hound, in floor tones.
def hades_emblem():
    cv = Canvas(E, E, None)
    mask, eyes, collars = hound_mask()
    mp = mask.load()
    periods = 56
    for y in range(E):
        for x in range(E):
            r, a = polar(x, y)
            if r > ER:
                continue
            k = "K3"
            if r > ER - 1:
                k = "K2"
            elif r > ER - 2:
                k = "K4"
            elif ER - 10 <= r < ER - 2:
                v = int(ER - 3 - r)
                u = int((a + math.pi) / (2 * math.pi) * periods * 8) % 8
                k = "R0" if GREEK_KEY[min(v, 5)][u] == "1" else "K2"
            elif ER - 11 <= r < ER - 10:
                k = "K4"
            elif ER - 12 <= r < ER - 11:
                k = "K2"
            cv.set(x, y, k)
    for y in range(E):
        for x in range(E):
            if mp[x, y]:
                inside_up = y > 0 and mp[x, y - 1] and x > 0 and mp[x - 1, y]
                cv.set(x, y, "K2" if inside_up else "K4")
    for y in range(E):
        for x in range(E):
            if not mp[x, y] and cv.get(x, y) == "K3" and any(
                    0 <= x + dx < E and 0 <= y + dy < E and mp[x + dx, y + dy]
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                cv.set(x, y, "K1")
    for x, y in eyes:
        cv.set(x, y, "R1")
        cv.set(x + 1, y, "R1")
    for cx, cy, mx, my in collars:
        for i in range(-6, 7):
            if mp[cx + i, cy]:
                cv.set(cx + i, cy, "R0")
                cv.set(cx + i, cy + 1, "R0" if i % 3 else "K4")
        cv.set(mx - 1, my, "K1")
        cv.set(mx, my, "K1")
    return cv.image()


WAVE = [
    "..1111..",
    ".1....1.",
    "1..11..1",
    "1.1..1.1",
    "...1.1..",
    "1111.111",
]


# Ocean emblem: inlaid disc with a whirlpool spiral ringed by a band of running waves, in seastone tones.
def ocean_emblem():
    cv = Canvas(E, E, None)
    periods = 52
    arms = 4
    for y in range(E):
        for x in range(E):
            r, a = polar(x, y)
            if r > ER:
                continue
            k = "T1"
            if r > ER - 1:
                k = "T0"
            elif r > ER - 2:
                k = "T2"
            elif ER - 10 <= r < ER - 2:
                v = int(ER - 3 - r)
                u = int((a + math.pi) / (2 * math.pi) * periods * 8) % 8
                k = "T2" if WAVE[min(v, 5)][u] == "1" else "T0"
            elif ER - 11 <= r < ER - 10:
                k = "T2"
            elif ER - 12 <= r < ER - 11:
                k = "T0"
            elif r < 6:
                k = "D0" if r < 4 else "T0"
            else:
                s = (a * arms + math.log(r) * 5.0) % (2 * math.pi)
                band = s / (2 * math.pi)
                if band < 0.18:
                    k = "T2"
                elif band < 0.26:
                    k = "T0"
                elif r < 22 and band < 0.4:
                    k = "D1" if bayer(x, y) < (22 - r) / 22 else "T1"
            cv.set(x, y, k)
    return cv.image()


# The area's boss-room floor emblem.
def emblem(spec):
    return hades_emblem() if spec["name"] == "hades" else ocean_emblem()
