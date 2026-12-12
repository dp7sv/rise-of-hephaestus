import math

from hhart.grid import mirror

from .ui_hero import K, Pen
from .ui_kit import blank, grid, inked, line, oval, pattern, poly, px, put, rect

GOD_W, GOD_H = 140, 188

HEAD = [
    "...........................",
    ".....o...o...o...o.........",
    ".....o.o.o.o.o.o.o.........",
    ".....ooooooooooooo.........",
    "...cckkkkkkkkkkkkkc........",
    "..ckkkkkkkkkkkkkkkkc.......",
    ".ckkkkkkkkkkkkkkkkkkc......",
    ".ckkkkkkkkkkkkkkkkkkc......",
    "ckkkkkkkkkkkkkkkcccc.......",
    "ckkkkkkkkkkkkkkccccc.......",
    "ckkkkkkkkkkkkkcccccc.......",
    "ckkkkkkkkkkkkccckkkcc......",
    "ckkkkkkkkkckccccckcccc.....",
    "ckkkkkkkkkckcccccccccc.....",
    "ckkkkkkkkkkkcccccccckcc....",
    "ckkkkkkkkkkkcccccccccc.....",
    "ckkkkkkkkkkccccccckkkkc....",
    "ckkkkkkkkkcckcccckkkkkc....",
    ".ckkkkkkkkccckcccckcckkc...",
    ".ckkkkkkkcccckkcckkkkkkc...",
    ".ckkkkkkkccccckkkkkkkkkc...",
    ".ckkkkkkkccccckkkkkkkkkc...",
    "..ckkkkkkcccccckkckkkkc....",
    "..ckkkkkkccccccckkkkkkc....",
    "..ckkkkkccccccccckkkkc.....",
    "...ckkkkccccccccckkcc......",
    "...ckkkkccccccccckkc.......",
    "...ckkkcccccccccckc........",
    "....ccc..ccccccc.c.........",
    ".........ccccccc...........",
    ".........ccccccc...........",
]

FIST = [
    ".ccccc.",
    "ccccccc",
    "ccccccc",
    "ccccccc",
    "ccccccc",
    ".ccccc.",
]

TINES = [
    "C....C....C",
    "CC..CCC..CC",
    "C....C....C",
    "C....C....C",
    "C....C....C",
    "CC...C...CC",
    ".C...C...C.",
    ".CCCCCCCCC.",
    ".....C.....",
    ".....C.....",
]

HEM = [
    "X.X.",
    ".X..",
]


# Poseidon in red-figure, facing left: bare torso, red himation with a slip hem, trident upright in the forward hand.
def poseidon():
    pen = Pen(K)
    out = blank(GOD_W, GOD_H)

    layer = blank(GOD_W, GOD_H)
    pen.line(layer, [(79, 138), (79, 10)], "C2", 3)
    pen.line(layer, [(79, 138), (79, 11)], "K0")
    put(layer, grid(TINES), round(79 * K) - 5, 2)
    inked(out, layer)


    layer = blank(GOD_W, GOD_H)
    pen.poly(layer, [(34, 28), (62, 28), (64, 40), (60, 60), (62, 70), (36, 70), (38, 58), (33, 42)], "C1")
    pen.line(layer, [(39, 40), (44, 44), (49, 43)], "K0")
    pen.line(layer, [(51, 43), (56, 44), (61, 39)], "K0")
    pen.line(layer, [(50, 44), (50, 66)], "K0")
    for y in (50, 56, 62):
        pen.line(layer, [(45, y), (49, y)], "K0")
        pen.line(layer, [(51, y), (55, y)], "K0")
    pen.line(layer, [(42, 66), (47, 70)], "K0")
    pen.line(layer, [(58, 66), (53, 70)], "K0")
    inked(out, layer)

    layer = blank(GOD_W, GOD_H)
    pen.poly(layer, [(36, 26), (30, 30), (28, 44), (32, 62), (28, 74), (24, 140), (76, 140), (70, 74), (62, 64), (40, 72), (38, 52)], "R1")
    for x0, x1 in ((32, 30), (40, 38), (48, 49), (56, 60), (64, 70)):
        pen.line(layer, [(x0, 80), (x1, 136)], "K0")
    pen.line(layer, [(31, 36), (34, 60)], "K0")
    pen.line(layer, [(29, 74), (40, 72), (62, 64), (70, 74)], "K0")
    pen.line(layer, [(25, 126), (75, 126)], "K0")
    x0, y0 = pen.at((25, 128))
    pattern(layer, HEM, x0, y0, round(51 * K), 2, "W0")
    pen.line(layer, [(25, 131), (75, 131)], "K0")
    inked(out, layer)

    layer = blank(GOD_W, GOD_H)
    pen.line(layer, [(33, 31), (24, 45), (33, 57)], "C1", 7)
    put(layer, grid(FIST), *pen.at((32, 53)))
    inked(out, layer)

    head = blank(GOD_W, GOD_H)
    put(head, grid(HEAD), 46, 3)
    inked(out, head)

    layer = blank(GOD_W, GOD_H)
    pen.line(layer, [(60, 31), (70, 44), (76, 48)], "C1", 7)
    put(layer, grid(FIST), round(79 * K) - 3, round(45 * K))
    inked(out, layer)

    layer = blank(GOD_W, GOD_H)
    pen.line(layer, [(79, 138), (79, 55)], "C2", 3)
    pen.line(layer, [(79, 138), (79, 55)], "K0")
    inked(out, layer)
    return mirror(out)


# One wave-scroll crest: a solid clay disc leaning forward over a tail, with a K0 spiral incised in it.
def crest(layer, ink, x, base, r):
    cx, cy = x + r, base - r + 2
    oval(layer, [cx - r, cy - r, cx + r, cy + r], "C1")
    poly(layer, [(x - r, base + 1), (cx, cy - r + 2), (cx, base + 1)], "C1")
    pts = []
    steps = 48
    turns = 1.75
    for i in range(steps + 1):
        t = i / steps * turns * 2 * math.pi
        rr = 0.6 + (r - 2.2) * i / steps
        pts.append((cx + rr * math.sin(t), cy - rr * math.cos(t)))
    line(ink, pts, "K0")


# A sea of wave-scroll crests on a clay body from base down to bottom, sloping in at the left end.
def sea(img, x0, x1, base, bottom, p=30, r=9):
    layer = blank(img.width, img.height)
    ink = blank(img.width, img.height)
    poly(layer, [(x0, bottom), (x0 + p, base), (x1, base), (x1, bottom)], "C1")
    for x in range(x0 + p, x1 + p, p):
        crest(layer, ink, x, base, r)
    for y in (base + 6, base + 11):
        pts = [(x, y + round(1.5 * math.sin(x * 2 * math.pi / p))) for x in range(x0 + p + 4, x1 + 1)]
        line(ink, pts, "K0")
    layer.alpha_composite(ink)
    clip = blank(img.width, img.height)
    clip.paste(layer.crop((0, 0, x1, img.height)), (0, 0))
    inked(img, clip)


DOLPHIN_LEN = 54


# A leaping dolphin facing right in clay: an arched tapering body filled column by column, fins, eye, mouth and belly line.
def dolphin():
    w, h = DOLPHIN_LEN + 6, 26
    layer = blank(w, h)
    ink = blank(w, h)
    x0 = 5
    belly = []
    for i in range(DOLPHIN_LEN):
        t = i / (DOLPHIN_LEN - 1)
        yc = 19 - 13 * math.sin(math.pi * (0.08 + 0.84 * t))
        th = 1.2 + 6.0 * math.sin(math.pi * t * 0.82) ** 0.7
        top, bot = round(yc - th * 0.55), round(yc + th * 0.45)
        rect(layer, x0 + i, top, 1, bot - top + 1, "C1")
        belly.append((x0 + i, round(yc + th * 0.1)))
    poly(layer, [(x0 + 1, 15), (x0 - 4, 9), (x0 - 2, 15), (x0 - 4, 21), (x0 + 1, 17)], "C1")
    poly(layer, [(x0 + 14, 8), (x0 + 17, 0), (x0 + 22, 6)], "C1")
    poly(layer, [(x0 + 26, 12), (x0 + 24, 19), (x0 + 30, 12)], "C1")
    hx, hy = belly[-1]
    poly(layer, [(hx - 1, hy - 2), (hx + 4, hy + 1), (hx + 3, hy + 2), (hx - 1, hy + 2)], "C1")
    line(ink, belly[14:DOLPHIN_LEN - 9], "K0")
    ex, ey = belly[-6]
    px(ink, ex, ey - 2, "K0")
    line(ink, [(hx - 3, hy), (hx + 2, hy + 1)], "K0")
    layer.alpha_composite(ink)
    return layer
