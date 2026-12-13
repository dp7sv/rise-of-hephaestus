import math
import random

from PIL import Image, ImageDraw

from hhart.color import bayer
from hhart.noise import fbm

from .seed import GREEK_KEY
from .style import Canvas
from .tiles_ho_parts import T, WALL_KEYS, polyline, stamp as wall_stamp

D = 32
E = 160
ER = 78

DECAL_KEYS = {
    "0": "K0", "1": "K1", "2": "K2", "3": "K3", "4": "K4", "5": "K5", "6": "K6", "7": "K7",
    "a": "T0", "b": "T1", "c": "T2", "d": "T3", "r": "R0", "R": "R1", "e": "R2", "E": "R3",
    "f": "F0", "F": "F1", "m": "E0", "n": "B0", "N": "B1", "B": "B2", "w": "W1", "W": "W2", "x": "W3",
    "u": "E1", "U": "E2", "h": "H0", "H": "H1", "o": "C0", "O": "C1", "g": "G0", "G": "G1", "j": "G2",
    "v": "G3", "X": "X0", "y": "X1", "q": "D0", "Q": "D1", "s": "D2", "l": "L1", "A": "A0",
}

FORGE = [
    "..000000000000..",
    ".0NNnnnnnnnnnm0.",
    ".0Nnnnnnnnnnmm0.",
    "..0mmmmmmmmmm0..",
    "..000000000000..",
    "..065......430..",
    "..065......430..",
    "..065......430..",
    "..065......430..",
    "..065......430..",
    "..065......430..",
    "..065......430..",
    ".00000000000000.",
    ".07666666666650.",
    ".00000000000000.",
    "................",
]
FORGE_FIRE_X, FORGE_FIRE_Y = 5, 5
FORGE_FIRES = [
    ["00q000",
     "0qf0q0",
     "qfFqf0",
     "fFyfFq",
     "FyYyFf",
     "eFyYye",
     "reyeer"],
    ["000q00",
     "0q0fq0",
     "0fqfFq",
     "qFfFyf",
     "fyYyFf",
     "eyYFye",
     "reeyer"],
    ["0q0000",
     "qf0q00",
     "fFqfq0",
     "FyfFfq",
     "FYyyFf",
     "eyYyFe",
     "rerere"],
    ["0000q0",
     "00qfq0",
     "0qfFf0",
     "qfFyFq",
     "fFyYyf",
     "eFYyFe",
     "reyere"],
]
VENT = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "....00000000....",
    "...0wqeRRerw0...",
    "..0wAqeffeqA20..",
    "..0AA2qeeq2A20..",
    "...022222220....",
    "....0000000.....",
    "................",
]
VENT_FLAMES = [
    ["................",
     "........f.......",
     ".......ff.......",
     ".......fFf......",
     "......efFf.f....",
     "......fFyFff....",
     ".....efyYyFe....",
     ".....eFyYYFfe...",
     "....efFyYYyFe...",
     "................"],
    ["......y.........",
     "......f.........",
     "......ff....f...",
     ".....fFFf...f...",
     ".....fFyFf.fe...",
     ".....fFyyFfF....",
     "....efFyYyFe....",
     "....eFyYYyFe....",
     "....efFyYYyFe...",
     "................"],
    ["..........y.....",
     ".......f..f.....",
     "......ff.ff.....",
     "......fFfFf.....",
     ".....efFFFf.....",
     ".....fFyyFfe....",
     ".....eFyYyFe....",
     "....efyYYyFe....",
     "....eFyYYYyFe...",
     "................"],
    [".........y......",
     ".........f......",
     ".....f..ff......",
     ".....f..fFf.....",
     ".....ef.fFFf....",
     "......ffFyFf....",
     ".....efyYyFe....",
     ".....eFyYYFfe...",
     "....efFyYYyFe...",
     "................"],
]
SCONCE = [
    "...0tllLLllt0...",
    "..0h6h6h6h6h0...",
    "...06h6h6h50....",
    "....0565650.....",
    ".....00Nn0......",
    "......0Nn0......",
    ".....0NnNm0.....",
    "......0000......",
]
FLAMES = [
    [
        "................",
        "........f.......",
        ".......ff.......",
        ".......fFf......",
        "......fFFf......",
        "......fFyFf.....",
        ".....efyYyFe....",
        ".....eFyYYFe....",
    ],
    [
        "......y.........",
        "......f.........",
        "......ff........",
        ".....fFFf.......",
        ".....fFyFf......",
        ".....fFyyFf.....",
        ".....eFyYyFe....",
        ".....eFyYYFe....",
    ],
    [
        ".......f........",
        ".......f..f.....",
        "......ff.ff.....",
        "......fFfFf.....",
        "......fFFFf.....",
        ".....fFyyFf.....",
        ".....eFyYyFe....",
        ".....eFyYYFe....",
    ],
    [
        "..........y.....",
        ".........f......",
        "........ff......",
        "........fFf.....",
        ".......fFFf.....",
        "......fFyFFf....",
        ".....efyYyFe....",
        ".....eFyYYFe....",
    ],
]
COLD = {"e": "t", "f": "s", "F": "l", "y": "L", "Y": "i"}


# Four frames of a small Lemnos wall forge: a bronze hood over a stone firebox of flickering coals.
def forge_frames():
    out = []
    for fire in FORGE_FIRES:
        cv = Canvas(T, T, None)
        wall_stamp(cv, 0, 0, FORGE)
        wall_stamp(cv, FORGE_FIRE_X, FORGE_FIRE_Y, fire)
        out.append(cv.image())
    return out


# Four frames of an Etna fire vent: flame jetting from a glowing crack in a lump of basalt.
def vent_frames():
    out = []
    for fl in VENT_FLAMES:
        cv = Canvas(T, T, None)
        wall_stamp(cv, 0, 0, VENT)
        wall_stamp(cv, 0, 0, fl)
        out.append(cv.image())
    return out


# Four flickering frames of the sea's cold-flame sconce on a transparent 16x16 tile.
def sconce_frames():
    out = []
    for rows in FLAMES:
        cv = Canvas(T, T, None)
        rows = ["".join(COLD.get(c, c) for c in r) for r in rows]
        wall_stamp(cv, 0, 0, rows)
        wall_stamp(cv, 0, 8, SCONCE)
        out.append(cv.image())
    return out


# The area's four wall-light frames.
def torch_frames(spec):
    return {"lemnos": forge_frames, "etna": vent_frames, "sea": sconce_frames}[spec["name"]]()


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
HAMMER_HEAD = [
    ".000000.",
    "07766650",
    "06655440",
    "05544330",
    ".000000.",
]
TONG_JAWS = [
    "..00..",
    ".0660.",
    "06..50",
    "05..40",
    ".0..0.",
]
PAW = [
    "...0000...",
    "..0BBNN0..",
    ".0BNNNNn0.",
    ".0NNNNnn0.",
    "0BNNnnnnn0",
    "0Nn0Nn0Nn0",
    ".00.00.00.",
]
TROUGH = [
    "..0000000000000000000000..",
    ".066666666666666666666650.",
    "06555555555555555555555430",
    "0650000000000000000000430.",
    "065qQQQQQQQQQQQQQQQQQq430.",
    "065qQQQlQQQQQQQQQQQQQq430.",
    "065qqQQQQQQQQQQlQQQQqq430.",
    "065qqqqqqqqqqqqqqqqqqq430.",
    "0654444444444444444444330.",
    "0533333333333333333333320.",
    ".02222222222222222222220..",
    "..0000000000000000000000..",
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


# Pixels inside a wobbly blob centred at (cx, cy) with radii rx, ry.
def blob(cx, cy, rx, ry, seed, wobble=0.35):
    out = set()
    for y in range(D):
        for x in range(D):
            d = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
            if d < 1 - wobble * (fbm(x, y, 6, seed, 2) - 0.5) * 2:
                out.add((x, y))
    return out


# Pixels of a filled convex polygon given its corner points.
def polygon(pts):
    m = Image.new("L", (D, D), 0)
    ImageDraw.Draw(m).polygon(pts, 255)
    px = m.load()
    return {(x, y) for y in range(D) for x in range(D) if px[x, y]}


# Dithered soot splat centred at (cx, cy): dense core, ordered-dither fringe; keys are (core, fringe).
def splat(cv, cx, cy, rx, ry, seed, keys=("K1", "K2"), spikes=0):
    for y in range(D):
        for x in range(D):
            a = math.atan2(y + 0.5 - cy, x + 0.5 - cx)
            ray = 0.25 * max(0.0, math.cos(a * spikes)) if spikes else 0.0
            d = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry) - ray + (fbm(x, y, 5, seed, 2) - 0.5) * 0.6
            if d < 0.45:
                cv.set(x, y, keys[0])
            elif d < 0.75:
                cv.set(x, y, keys[0] if bayer(x, y) < 0.5 else keys[1])
            elif d < 1.0 and bayer(x, y) < (1.0 - d) * 2.2:
                cv.set(x, y, keys[1])


# One bronze ingot lying flat: a bevelled bar whose top face is lit and front face shaded.
def ingot(cv, x0, y0, w):
    for x in range(x0, x0 + w):
        cv.set(x, y0, "K1")
        cv.set(x, y0 + 4, "K1")
        cv.set(x, y0 + 1, "B2" if x < x0 + w - 2 else "B1")
        cv.set(x, y0 + 2, "B1")
        cv.set(x, y0 + 3, "B0")
    for y in range(y0, y0 + 5):
        cv.set(x0 - 1, y, "K1")
        cv.set(x0 + w, y, "K1")
    cv.set(x0 + 1, y0 + 1, "F2")


# Lemnos decals: stacked ingots, a quench trough, dropped hammer and tongs, a scorch mark, a broken tripod
# leg, and lumps of slag.
def lemnos_decals():
    out = []
    cv = Canvas(D, D, None)
    ingot(cv, 4, 17, 11)
    ingot(cv, 15, 19, 11)
    ingot(cv, 9, 12, 11)
    ingot(cv, 19, 8, 7)
    out.append(cv)

    cv = Canvas(D, D, None)
    stamp(cv, 3, 10, TROUGH)
    out.append(cv)

    cv = Canvas(D, D, None)
    shaded(cv, segment((5, 26), (17, 14), 0.8), ("K0", "A0", "W2", "E2"))
    stamp(cv, 14, 7, HAMMER_HEAD)
    shaded(cv, segment((10, 8), (24, 22), 0.6) | segment((12, 7), (25, 20), 0.6), ("K0", "K3", "K5", "K6"))
    stamp(cv, 23, 20, TONG_JAWS)
    out.append(cv)

    cv = Canvas(D, D, None)
    splat(cv, 16, 16, 12, 9, 9, spikes=7)
    for x, y in ((14, 15), (18, 17), (16, 13)):
        cv.set(x, y, "K0")
        cv.set(x + 1, y, "K0")
    out.append(cv)

    cv = Canvas(D, D, None)
    leg = set()
    pts = [(6, 4), (9, 10), (13, 15), (17, 19)]
    for a, b in zip(pts, pts[1:]):
        leg |= segment(a, b, 1.5)
    leg |= segment((9, 10), (10, 11.5), 2.4)
    shaded(cv, leg, ("K0", "B0", "B1", "B2"))
    for x, y in ((8, 12), (9, 13)):
        cv.set(x, y, "K0")
    stamp(cv, 4, 1, [".0.0.", "0B0B0", "0nBN0"])
    stamp(cv, 14, 17, PAW)
    out.append(cv)

    cv = Canvas(D, D, None)
    for (cx, cy, rx, ry, seed) in ((13, 15, 6, 4, 41), (21, 20, 4, 3, 42), (9, 22, 3, 2, 43), (22, 11, 2.5, 2, 44)):
        lump = blob(cx, cy, rx, ry, seed, 0.25)
        shaded(cv, lump, ("K0", "K1", "K2", "K4"))
    for x, y in ((12, 15), (20, 20)):
        cv.set(x, y, "R1")
        cv.set(x + 1, y, "R0")
    cv.set(11, 13, "K5")
    cv.set(19, 19, "K5")
    out.append(cv)
    return [c.image() for c in out]


# Etna decals: a drift of ash, cinders, obsidian shards, a sulphur crust, a cooled lava tongue and a small
# glowing vent.
def etna_decals():
    out = []
    cv = Canvas(D, D, None)
    for y in range(D):
        for x in range(D):
            d = math.hypot((x + 0.5 - 16) / 13, (y + 0.5 - 17) / 8) + (fbm(x, y, 6, 51, 2) - 0.5) * 0.7
            if d < 0.45:
                cv.set(x, y, "K5" if bayer(x, y) < 0.5 else "K4")
            elif d < 0.75:
                cv.set(x, y, "K4" if bayer(x, y) < 0.6 else None)
            elif d < 1.0 and bayer(x, y) < (1.0 - d) * 1.4:
                cv.set(x, y, "K3")
    for x, y in ((13, 15), (19, 18), (16, 20)):
        cv.set(x, y, "K6")
        cv.set(x + 1, y, "K5")
    out.append(cv)

    cv = Canvas(D, D, None)
    rng = random.Random(17)
    spots = [(8, 10), (14, 7), (20, 12), (11, 18), (24, 20), (17, 23), (6, 22), (23, 6)]
    for n, (x, y) in enumerate(spots):
        lump = blob(x, y, 1.8 + rng.random(), 1.4 + rng.random() * 0.6, 60 + n, 0.2)
        shaded(cv, lump, ("K0", "K1", "K2", "K3"))
        if n in (1, 4):
            cv.set(x, y, "R2")
            cv.set(x - 1, y, "R1")
    out.append(cv)

    cv = Canvas(D, D, None)
    for pts in (((6, 18), (12, 10), (14, 19)), ((16, 22), (22, 14), (25, 23)), ((12, 26), (15, 23), (17, 27)),
                ((21, 9), (24, 5), (26, 10))):
        shard = polygon(pts)
        shaded(cv, shard, ("K0", "K0", "K1", "K3"))
        top = min(shard, key=lambda p: (p[1], p[0]))
        cv.set(top[0], top[1], "K6")
        cv.set(top[0], top[1] + 1, "V0")
    out.append(cv)

    cv = Canvas(D, D, None)
    for x, y in polyline([(4, 20), (9, 17), (14, 18), (19, 13), (24, 12), (28, 9)]):
        cv.set(x, y, "K1")
    for n, (cx, cy, rx, ry) in enumerate(((9, 16, 3.5, 2.5), (15, 18, 3, 2.2), (19, 12, 4, 3), (25, 11, 2.5, 2))):
        bloom = blob(cx, cy, rx, ry, 71 + n, 0.3)
        for x, y in bloom:
            r = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
            k = "N1" if r < 0.45 and y < cy else ("N0" if r < 0.75 else "G3")
            if r > 0.75 and bayer(x, y) < 0.35:
                continue
            cv.set(x, y, k)
        cv.set(int(cx) - 1, int(cy) - 1, "F2")
    out.append(cv)

    cv = Canvas(D, D, None)
    tongue = set()
    for n, (cx, cy, rx, ry) in enumerate(((9, 12, 6, 4), (15, 15, 6, 5), (21, 19, 6, 4.5), (25, 23, 4, 3.5),
                                          (18, 23, 3.5, 3))):
        tongue |= blob(cx, cy, rx, ry, 90 + n, 0.2)
    shaded(cv, tongue, ("K0", "K1", "K2", "A0"))
    for x, y in tongue:
        if cv.get(x, y) == "K2" and (round(math.hypot(x - 6, y - 8) * 0.9)) % 4 == 0:
            cv.set(x, y, "K1")
            if (x - 1, y - 1) in tongue and cv.get(x - 1, y - 1) == "K2":
                cv.set(x - 1, y - 1, "K3")
    out.append(cv)

    cv = Canvas(D, D, None)
    rim = blob(16, 16, 7, 5, 81, 0.2)
    shaded(cv, rim, ("K0", "K2", "A0", "E1"))
    hole = blob(16, 16.5, 3.5, 2.2, 82, 0.15)
    for x, y in hole:
        cv.set(x, y, "R1")
    for x, y in ((16, 16), (17, 16)):
        cv.set(x, y, "R3")
    cv.set(15, 17, "R2")
    cv.set(18, 17, "R2")
    for x, y in ((9, 13), (22, 20)):
        cv.set(x, y, "K2")
        cv.set(x + 1, y, "K2")
    out.append(cv)
    return [c.image() for c in out]


# Sea decals: a puddle, shells and a starfish, kelp, barnacles, a broken amphora, a drift of sand.
def sea_decals():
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
    return {"lemnos": lemnos_decals, "etna": etna_decals, "sea": sea_decals}[spec["name"]]()


# Polar coordinates of a pixel centre about the emblem centre.
def polar(x, y):
    dx, dy = x + 0.5 - E / 2, y + 0.5 - E / 2
    return math.hypot(dx, dy), math.atan2(dy, dx)


# Inlaid disc of the emblem: base fill, a thin rim and an ornament band (pattern rows, period count) between
# rings; returns the canvas.
def disc(base, rim, line, band_on, band_off, pattern, periods):
    cv = Canvas(E, E, None)
    for y in range(E):
        for x in range(E):
            r, a = polar(x, y)
            if r > ER:
                continue
            k = base
            if r > ER - 1:
                k = rim
            elif r > ER - 2:
                k = line
            elif ER - 10 <= r < ER - 2:
                v = int(ER - 3 - r)
                u = int((a + math.pi) / (2 * math.pi) * periods * 8) % 8
                k = band_on if pattern[min(v, 5)][u] == "1" else band_off
            elif ER - 11 <= r < ER - 10:
                k = line
            elif ER - 12 <= r < ER - 11:
                k = rim
            cv.set(x, y, k)
    return cv


# Silhouette of crossed hammer and tongs over an anvil (L image), plus the anvil face and hot-iron pixels.
def forge_mask():
    m = Image.new("L", (E, E), 0)
    d = ImageDraw.Draw(m)
    c = E // 2
    d.polygon([(c - 46, c + 6), (c + 34, c + 6), (c + 34, c + 18), (c + 14, c + 22), (c - 14, c + 22),
               (c - 26, c + 16), (c - 40, c + 11)], 255)
    d.polygon([(c - 12, c + 22), (c + 12, c + 22), (c + 8, c + 34), (c - 8, c + 34)], 255)
    d.polygon([(c - 10, c + 34), (c + 10, c + 34), (c + 24, c + 46), (c - 24, c + 46)], 255)
    d.rectangle((c - 28, c + 46, c + 28, c + 50), 255)
    d.line([(c + 22, c + 2), (c - 22, c - 42)], 255, 6)
    d.polygon([(c - 23, c - 56), (c - 12, c - 45), (c - 33, c - 24), (c - 44, c - 35)], 255)
    d.line([(c - 22, c + 2), (c + 16, c - 36)], 255, 4)
    d.line([(c - 18, c + 4), (c + 20, c - 34)], 255, 4)
    d.line([(c + 16, c - 36), (c + 22, c - 48), (c + 30, c - 50)], 255, 4)
    d.line([(c + 20, c - 34), (c + 32, c - 40), (c + 36, c - 46)], 255, 4)
    face = [(x, c + 7) for x in range(c - 38, c + 33)]
    iron = [(x, c + 4) for x in range(c - 8, c + 10)]
    return m, face, iron


# Lemnos emblem: a floor mosaic of hammer and tongs crossed over an anvil, inside a meander ring.
def lemnos_emblem():
    cv = disc("K3", "K2", "K4", "K4", "K2", GREEK_KEY, 56)
    mask, face, iron = forge_mask()
    mp = mask.load()
    for y in range(E):
        for x in range(E):
            if mp[x, y]:
                lit = not (mp[x, y - 1] and mp[x - 1, y])
                cv.set(x, y, "K4" if lit else "K2")
    for y in range(E):
        for x in range(E):
            if not mp[x, y] and cv.get(x, y) == "K3" and any(
                    mp[x + dx, y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                cv.set(x, y, "K1")
    for x, y in face:
        if mp[x, y]:
            cv.set(x, y, "B0")
    for x, y in iron:
        cv.set(x, y, "R0")
        cv.set(x, y + 1, "R1" if 2 < x - iron[0][0] < len(iron) - 3 else "R0")
    return cv.image()


TEETH = [
    "11111111",
    "11111111",
    ".111111.",
    "..1111..",
    "...11...",
    "........",
]
COIL_START = 22
COIL_END = 55
COIL_TURNS = 1.8
COIL_W = (4, 14)
HEAD_ANGLE = -math.pi / 2 - 0.35
HEAD_LEN, HEAD_W = 13, 9


# Pixels of Typhon's body, a spiral from the tail inside to the neck outside: maps (x, y) to (theta, side)
# where side runs -1..1 across the body; outer turns overlap inner ones.
def coil_pixels():
    span = COIL_TURNS * 2 * math.pi
    k = (COIL_END - COIL_START) / span
    phase = HEAD_ANGLE - span
    body = {}
    for y in range(E):
        for x in range(E):
            r, a = polar(x, y)
            base = (a - phase) % (2 * math.pi)
            for n in range(3):
                th = base + n * 2 * math.pi
                if th > span:
                    break
                w = COIL_W[0] + (COIL_W[1] - COIL_W[0]) * min(1.0, th / (span * 0.6))
                d = r - (COIL_START + k * th)
                if abs(d) < w / 2:
                    body[(x, y)] = (th, d / (w / 2))
    return body, k, span


# Etna emblem: Typhon's coils, a great serpent wound into a ring with its head raised at the top, inside a band
# of teeth, in basalt tones with a red eye.
def etna_emblem():
    cv = disc("E0", "K1", "A0", "K1", "E0", TEETH, 40)
    body, k, span = coil_pixels()

    def same(x, y, th):
        return (x, y) in body and abs(body[(x, y)][0] - th) < 1
    for (x, y), (th, side) in body.items():
        if not all(same(x + dx, y + dy, th) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            k_ = "K1"
        elif not same(x - 1, y - 1, th) or not same(x - 2, y - 2, th):
            k_ = "E1"
        elif not same(x + 1, y + 1, th) or not same(x + 2, y + 2, th):
            k_ = "K2"
        else:
            k_ = "A0"
        r = COIL_START + k * th
        if k_ == "A0" and abs(side) < 0.35 and int(th * r / 4) % 2 and th > 1.0:
            k_ = "R0"
        cv.set(x, y, k_)
    a = HEAD_ANGLE
    r = COIL_END
    hx, hy = E / 2 + math.cos(a) * r, E / 2 + math.sin(a) * r
    tx, ty = -math.sin(a), math.cos(a)
    head = set()
    for y in range(E):
        for x in range(E):
            dx, dy = x + 0.5 - hx, y + 0.5 - hy
            u, v = dx * tx + dy * ty, -dx * ty + dy * tx
            if u > -2 and (u / HEAD_LEN) ** 2 + (v / (HEAD_W * (1 - max(0.0, u) / (HEAD_LEN * 2.2)))) ** 2 < 1:
                head.add((x, y))
    for x, y in head:
        edge = any((x + dx, y + dy) not in head for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        lit = (x - 1, y - 1) not in head
        cv.set(x, y, "K1" if edge else ("E1" if lit else "A0"))
    nx, ny = -ty, tx
    for side in (-1, 1):
        ex, ey = round(hx + tx * 4 + nx * side * 4), round(hy + ty * 4 + ny * side * 4)
        cv.set(ex, ey, "R3")
        cv.set(ex, ey + 1, "R1")
    sx, sy = hx + tx * HEAD_LEN, hy + ty * HEAD_LEN
    fork = [(round(sx), round(sy)), (round(sx + tx * 4), round(sy + ty * 4))]
    for x, y in polyline(fork) + polyline([fork[1], (round(fork[1][0] + tx * 2 + nx * 2), round(fork[1][1] + ty * 2 + ny * 2))]) \
            + polyline([fork[1], (round(fork[1][0] + tx * 2 - nx * 2), round(fork[1][1] + ty * 2 - ny * 2))]):
        cv.set(x, y, "R1")
    return cv.image()


WAVE = [
    "..1111..",
    ".1....1.",
    "1..11..1",
    "1.1..1.1",
    "...1.1..",
    "1111.111",
]


# Sea emblem: inlaid disc with a whirlpool spiral ringed by a band of running waves, in seastone tones.
def sea_emblem():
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
    return {"lemnos": lemnos_emblem, "etna": etna_emblem, "sea": sea_emblem}[spec["name"]]()
