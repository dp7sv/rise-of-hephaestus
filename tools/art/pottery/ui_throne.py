from .ui_heph import DOTS, Pen, pattern_on
from .ui_kit import blank, grid, inked, pattern, put

HERA_HEAD = [
    "......oooooooo......",
    "......okokokoko.....",
    ".....oooooooooo.....",
    "....wwkkkkkkkkk.....",
    "...wwkkkkkkkkkkk....",
    "..wwkkkkkkkkwwwk....",
    "..wwkkkkkkkwwwwww...",
    "..wwkkkkkkwwkkkww...",
    "..wwkkkkkkwwwkwwww..",
    "..wwkkkkkkwwwwwwwww.",
    "..wwkkkkkkkwwwwwww..",
    "..wwwkkkkkkwwwkkww..",
    "..wwwkkkkkkkwwwww...",
    "..wwwwkkkkkkwwww....",
    "..wwwwwkkkkkwww.....",
    "..wwwwwww..wwww.....",
    ".wwwwwwww..wwww.....",
    ".wwwwwwwww.wwww.....",
]

FINIAL = [
    "o.o.o",
    ".ooo.",
    "ooooo",
]

FOOT_W = [
    "wwwww.....",
    "wwwwwwww..",
    "wwwwwwwwww",
]

PEACOCK = [
    ".kkk.",
    "kaaak",
    "kaoak",
    "kaaak",
    ".kkk.",
]

LINK_STEP = 4
SEAT_Y = 62
FLOOR_Y = 100


# A gold chain of alternating links along a straight run from a to b.
def chain(img, pen, a, b, skip=()):
    (x0, y0), (x1, y1) = a, b
    n = max(1, round(max(abs(x1 - x0), abs(y1 - y0)) / LINK_STEP))
    for i in range(n + 1):
        if i in skip:
            continue
        x, y = pen.at((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n))
        put(img, grid(["ooo", "o.o", "ooo"] if i % 2 else ["oo", "oo"]), x - 1, y - 1)


# Hera seated in profile facing right on her high-backed golden throne, crowned, veiled, sceptre in hand, in a red
# dotted peplos; gold chains bind her across the waist and to the throne, broken where the smith has struck.
def hera_on_throne(k=1.0, w=110, h=120, ox=4, oy=6):
    pen = Pen(k, ox=ox, oy=oy)
    out = blank(w, h)
    layer = blank(w, h)
    pen.poly(layer, [(6, 4), (18, 4), (18, 64), (6, 64)], "F0")
    pen.poly(layer, [(9, 10), (15, 10), (15, 58), (9, 58)], "K1")
    for y in (18, 34, 50):
        pen.part(layer, PEACOCK, (12, y), 0)
    pen.part(layer, FINIAL, (12, 1), 0)
    for x in (9, 53):
        pen.poly(layer, [(x, 66), (x + 6, 66), (x + 6, FLOOR_Y), (x, FLOOR_Y)], "F0")
        for y in (76, 90):
            pen.line(layer, [(x, y), (x + 6, y)], "K0")
    pen.poly(layer, [(15, 84), (53, 84), (53, 87), (15, 87)], "F0")
    pen.poly(layer, [(4, SEAT_Y), (62, SEAT_Y), (62, SEAT_Y + 6), (4, SEAT_Y + 6)], "F0")
    x0, y0 = pen.at((6, SEAT_Y + 3))
    pattern(layer, ["X.", ".."], x0, y0, round(54 * k), 1, "K0")
    pen.poly(layer, [(60, 94), (84, 94), (84, FLOOR_Y), (60, FLOOR_Y)], "F0")
    pen.line(layer, [(60, 96), (84, 96)], "K0")
    inked(out, layer)

    layer = blank(w, h)
    pen.line(layer, [(26, 30), (20, 44), (22, 52)], "W0", 4)
    inked(out, layer)
    layer = blank(w, h)
    pen.poly(layer, [(20, 26), (36, 26), (38, 40), (36, 54), (54, 54), (60, 62), (64, 94), (50, 94), (48, 64), (20, 64),
                     (18, 44)], "R1")
    pattern_on(layer, DOTS, "R1", "W0")
    for pts in (((50, 66), (52, 92)), ((56, 66), (60, 92)), ((24, 58), (46, 58))):
        pen.line(layer, list(pts), "K0")
    pen.line(layer, [(19, 46), (37, 46)], "K0", 2)
    inked(out, layer)
    layer = blank(w, h)
    pen.poly(layer, [(14, 16), (22, 14), (24, 30), (18, 50), (12, 60), (10, 40)], "W0")
    pen.line(layer, [(16, 22), (14, 50)], "K0")
    pen.line(layer, [(20, 24), (17, 46)], "K0")
    inked(out, layer)
    for x in (52, 60):
        layer = blank(w, h)
        pen.part(layer, FOOT_W, (x + 5, 93), 0)
        inked(out, layer)
    head = blank(w, h)
    pen.part(head, HERA_HEAD, (27, 14), 0)
    inked(out, head)
    layer = blank(w, h)
    chain(layer, pen, (16, 46), (38, 46))
    chain(layer, pen, (40, 48), (52, 60), skip=(2,))
    inked(out, layer)
    layer = blank(w, h)
    pen.line(layer, [(50, -2), (50, FLOOR_Y - 4)], "F0", 2)
    pen.part(layer, FINIAL, (50, -3), 0)
    pen.limb(layer, [(34, 28), (40, 40), (48, 36)], "W0", 4, 3)
    x, y = pen.at((49, 36))
    put(layer, grid(["wwww", "wwww", "www."]), x - 2, y - 1)
    inked(out, layer)
    layer = blank(w, h)
    chain(layer, pen, (70, FLOOR_Y - 2), (90, FLOOR_Y - 2), skip=(2, 3))
    inked(out, layer)
    return out
