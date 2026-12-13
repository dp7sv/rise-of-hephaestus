from .ui_body import FOOT, FOOT_ANKLE, OPEN, Pen, inked_head, layer_of, pattern_on, skin
from .ui_kit import blank, grid, inked, pattern, put

HERA_HEAD = [
    "........oooooooo......",
    "........okkokkokko....",
    "........oooooooooo....",
    ".......oookoookoooo...",
    ".......oooooooooooo...",
    "......kkkkkkkkkkkkk...",
    ".....kkkkkkkkkkkwkw...",
    "....kkkkkkkkkkwwwwww..",
    "...kkkkkkkkkkwwkkkww..",
    "..kkkkkkkwwkwwwwkkwww.",
    ".kkkkkkkkwkwwwwwwwwwww",
    ".kkkkkkkkwwwwwwkwwwwww",
    ".kkkkkkkkkowwwwwwwwww.",
    "..kkkkkkkkkwwwwwwkwww.",
    "...kkkkkkkwwwwwwwwww..",
    "....kkkkkkkwwwwwwww...",
    "......kkkkkkwwwwww....",
    "...........wwwww......",
    "...........wwwww......",
]
HEAD_AT = (31, 18)

ROSETTE = [
    "..X...",
    ".XXX..",
    "..X...",
    "......",
    ".....X",
    "....XX",
]

FINIAL = [
    "o..o..o",
    ".o.o.o.",
    "..ooo..",
    "ooooooo",
]

SCEPTRE_TOP = [
    ".o.",
    "ooo",
    "oOo",
    "ooo",
    ".o.",
]

PEACOCK = [
    ".kkkk.",
    "kSSSSk",
    "kSaaSk",
    "kSaoSk",
    "kSSSSk",
    ".kkkk.",
]

LINK_STEP = 4
SEAT_Y = 70
FLOOR_Y = 112
BACK = (5, 21, 6)
VEIL = [(24, 8), (27, 9), (24, 20), (22, 32), (21, 46), (17, 58), (11, 54), (13, 34), (17, 18)]
VEIL_FOLDS = [[(21, 16), (16, 50)], [(18, 22), (14, 44)]]
VEIL_EDGE = [(17, 18), (13, 34), (11, 54)]
ROBE = [(23, 31), (27, 29), (35, 29), (39, 32), (42, 40), (40, 54), (42, SEAT_Y - 4), (64, SEAT_Y - 4), (70, SEAT_Y + 2), (73, FLOOR_Y - 8),
        (76, FLOOR_Y - 4), (56, FLOOR_Y - 4), (58, SEAT_Y + 8), (22, SEAT_Y + 8), (20, 50)]
OVERFOLD = [(23, 31), (27, 29), (35, 29), (39, 32), (42, 40), (41, 48), (21, 48)]
ROBE_FOLDS = [[(60, SEAT_Y + 9), (61, FLOOR_Y - 6)], [(66, SEAT_Y + 9), (69, FLOOR_Y - 6)], [(26, 62), (52, 62)]]
BACK_ARM = ((26, 33), (24, 48), (34, 58))
FRONT_ARM = ((35, 33), (44, 44), (56, 40))
SCEPTRE_X = 58
STOOL = (56, 90, 6)


# A gold chain of alternating links along a straight run from a to b, missing the links in skip.
def chain(img, pen, a, b, skip=()):
    (x0, y0), (x1, y1) = a, b
    n = max(1, round(max(abs(x1 - x0), abs(y1 - y0)) / LINK_STEP))
    for i in range(n + 1):
        if i in skip:
            continue
        x, y = pen.at((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n))
        put(img, grid(["ooo", "o.o", "ooo"] if i % 2 else ["oo", "oo"]), x - 1, y - 1)


# The golden throne: a tall back with a dark panel of peacock eyes and a finial, the seat with a dot band, turned
# legs, a stretcher and a footstool.
def throne(pen, out):
    layer = layer_of(out)
    x0, x1, top = BACK
    pen.poly(layer, [(x0, top), (x1, top), (x1, SEAT_Y + 2), (x0, SEAT_Y + 2)], "F0")
    pen.poly(layer, [(x0 + 3, top + 6), (x1 - 3, top + 6), (x1 - 3, SEAT_Y - 4), (x0 + 3, SEAT_Y - 4)], "K1")
    for y in (top + 14, top + 30, top + 46):
        pen.part(layer, PEACOCK, ((x0 + x1) // 2, y))
    pen.part(layer, FINIAL, ((x0 + x1) // 2, top - 2))
    for x in (8, 54):
        pen.poly(layer, [(x, SEAT_Y + 6), (x + 7, SEAT_Y + 6), (x + 6, FLOOR_Y), (x + 1, FLOOR_Y)], "F0")
        for y in (SEAT_Y + 16, SEAT_Y + 30):
            pen.line(layer, [(x, y), (x + 7, y)], "K0")
    pen.poly(layer, [(15, SEAT_Y + 24), (54, SEAT_Y + 24), (54, SEAT_Y + 27), (15, SEAT_Y + 27)], "F0")
    pen.poly(layer, [(3, SEAT_Y), (64, SEAT_Y), (64, SEAT_Y + 7), (3, SEAT_Y + 7)], "F0")
    x, y = pen.at((5, SEAT_Y + 3))
    pattern(layer, ["X.", ".."], x, y, round(58 * pen.k), 2, "K0")
    sx0, sx1, sh = STOOL
    pen.poly(layer, [(sx0, FLOOR_Y - sh), (sx1, FLOOR_Y - sh), (sx1, FLOOR_Y), (sx0, FLOOR_Y)], "F0")
    pen.line(layer, [(sx0, FLOOR_Y - sh + 2), (sx1, FLOOR_Y - sh + 2)], "K0")
    inked(out, layer)


# Hera seated in profile facing right on her golden throne: tall crown, white veil with a red border falling behind,
# red robe with white rosettes, gold sceptre; gold chains bind her waist to the throne, broken where the smith struck.
def hera_on_throne(k=1.0, w=120, h=130, ox=4, oy=10):
    pen = Pen(k, ox=ox, oy=oy)
    out = blank(w, h)
    throne(pen, out)
    layer = layer_of(out)
    pen.arm(layer, *BACK_ARM, key="W0", scale=0.8)
    inked(out, layer)
    layer = layer_of(out)
    pen.poly(layer, VEIL, "W0")
    for pts in VEIL_FOLDS:
        pen.line(layer, pts, "K0")
    pen.line(layer, VEIL_EDGE, "R1", 2)
    inked(out, layer)
    for x in (60, 68):
        layer = layer_of(out)
        pen.part(layer, skin(FOOT, "w"), (x, FLOOR_Y - 9), anchor=FOOT_ANKLE)
        inked(out, layer)
    layer = layer_of(out)
    pen.poly(layer, ROBE, "R1")
    pattern_on(layer, ROSETTE, "R1", "W0")
    pen.poly(layer, OVERFOLD, "R1")
    pen.line(layer, [(21, 48), (41, 48)], "K0")
    x, y = pen.at((22, 46))
    pattern(layer, ["X.", ".."], x, y, round(19 * k), 1, "W0")
    for pts in ROBE_FOLDS:
        pen.line(layer, pts, "K0")
    pen.line(layer, [(57, FLOOR_Y - 6), (75, FLOOR_Y - 6)], "K0")
    inked(out, layer)
    head = layer_of(out)
    pen.part(head, HERA_HEAD, HEAD_AT)
    inked_head(out, head)
    layer = layer_of(out)
    chain(layer, pen, (19, 52), (42, 52))
    chain(layer, pen, (44, 54), (60, 70), skip=(2,))
    inked(out, layer)
    layer = layer_of(out)
    pen.line(layer, [(SCEPTRE_X, 0), (SCEPTRE_X, FLOOR_Y - 2)], "F0", 2)
    pen.part(layer, SCEPTRE_TOP, (SCEPTRE_X, -2))
    pen.arm(layer, *FRONT_ARM, key="W0", scale=0.8)
    pen.part(layer, skin(OPEN, "w"), FRONT_ARM[2], 3, anchor=(0, 2))
    inked(out, layer)
    layer = layer_of(out)
    chain(layer, pen, (80, FLOOR_Y - 2), (104, FLOOR_Y - 2), skip=(2, 3))
    inked(out, layer)
    return out
