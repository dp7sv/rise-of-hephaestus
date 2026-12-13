from PIL import Image

from .ui_body import DOTS, FIST, FOOT, FOOT_ANKLE, Pen, inked_head, layer_of, pattern_on
from .ui_heph import RIDE, body, body_pt, hephaestus
from .ui_kit import blank, grid, inked, pattern, put

DIONYSUS_HEAD = [
    "....l...l...l...l.......",
    "...lll.lll.lll.lll......",
    "..lllllllllllllllll.....",
    "..lGllGllGllGllGlll.....",
    "..kllkllkllkllkllkc.....",
    ".kkkkkkkkkkkkkcccccc....",
    ".kkkkkkkkkkccccccccc....",
    ".kkkkkkkkkcccccccccc....",
    ".kkkkkkkkcccccckkkkc....",
    ".kkkkkkkcckkcccckkkcc...",
    ".kkkkkkkckcckcccccccc...",
    ".kkkkkkkkcckcccccccccc..",
    ".kkkkkkkkkcccccccccccc..",
    ".kkkkkkkkkkcccccccccc...",
    ".kkkkkkkkkkkcccckkkkc...",
    ".kkkkkkkkkkkkkkkkkkkc...",
    ".kkkkkkkkkkkkkkkkkkcc...",
    ".kkkkkkkkbkkkkkkkkkkk...",
    ".kkkkkkkkkbkkkkbkkkkk...",
    ".kkkkkkkkkkbkkkkbkkkk...",
    ".kkkkkkkkkkkbkkkkbkkk...",
    "..kkkkkkkkkkkbkkkkbkk...",
    "..kkkkkkkkkkkkbkkkkkk...",
    "..kkkkkkk.kkkkkbkkkk....",
    "..kkkkkk...kkkkkkkk.....",
    "...kkkk.....kkkkkk......",
    "....kk.......kkkk.......",
    ".............kk.........",
]

SATYR_HEAD = [
    "....cc..................",
    "....cbc.................",
    "....cbbc..kkkkk.........",
    "....cbbckkkkkkkkk.......",
    "....kcbkkkkkkkkkkkk.....",
    "...kkkkkkkkkkkkkkkkk....",
    "..kkkkkkkkkkkkkccccc....",
    "..kkkkkkkkkkcccccccc....",
    "..kkkkkkkkcccccckkkcc...",
    "..kkkkkkkcckkccccckkc...",
    "..kkkkkkkckcckccccccc...",
    "..kkkkkkkkcckccccccccc..",
    "..kkkkkkkkkcccccccccccc.",
    "..kkkkkkkkkcccccccccccc.",
    "..kkkkkkkkkkcccckkkkcc..",
    "..kkkkkkkkkkkkkkkkkkkcc.",
    "...kkkkkkbkkkkkkkkkkkc..",
    "...kkkkkkkbkkkkbkkkkkk..",
    "....kkkkkkkbkkkkbkkkkk..",
    "....kkkkkkkkbkkkkbkkkk..",
    ".....kkkkkkkkbkkkkbkkk..",
    "......kkkkkkkkbkkkkkkk..",
    ".......kkkkkkkkbkkkkk...",
    "........kkkkkkkkkkkk....",
    "..........kkkkkkkk......",
    "............kkkk........",
]

KANTHAROS = [
    ".kkkk..............kkkk.",
    "kCCCCk............kCCCCk",
    "kCkkCCk..........kCCkkCk",
    "kCk.kCCk........kCCk.kCk",
    "kCk..kCkkkkkkkkkkCk..kCk",
    "kCk..kCRRRRRRRRRRCk..kCk",
    "kCk..kCCCCCCCCCCCCk..kCk",
    "kCCk.kkkkkkkkkkkkkk.kCCk",
    ".kCCkCkCCkCCkCCkCCkkCCk.",
    "..kCCkCCkCCkCCkCCkCCCk..",
    "...kkCCCCCCCCCCCCCCkk...",
    ".....kCCCCCCCCCCCCk.....",
    "......kkCCCCCCCCkk......",
    "........kkCCCCkk........",
    "..........kCCk..........",
    "..........kCCk..........",
    "........kkCCCCkk........",
    ".......kCCCCCCCCk.......",
    ".......kkkkkkkkkk.......",
]
KANTHAROS_GRIP = (12, 15)

IVY_TIP = [
    "......ll......",
    "....llllll....",
    "...lllGllll...",
    "..llllGlllll..",
    ".lllGlGlGllll.",
    "..lllGGGllll..",
    "...lllGlll....",
    "..ll..C..ll...",
    ".llll.C.llll..",
    "llGlllCllGlll.",
    ".llll.C.llll..",
    "..ll..C..ll...",
]

MULE_K = 1.2
MULE_EAR = 22
RIDER_SEAT = (44, 40)
SATYR = {
    "neck": (47, 26), "pelvis": (44, 60),
    "back_arm": ((40, 30), (52, 36), (60, 20)), "front_arm": ((54, 30), (62, 40), (68, 26)),
    "back_leg": ((39, 62), (30, 80), (19, 90)), "front_leg": ((48, 62), (60, 80), (58, 100)),
    "pipes": (((55, 17), (84, 33)), ((55, 17), (83, 24))),
}
SATYR_TORSO = [(-11, 3), (-6, -1), (6, -1), (11, 3), (12, 12), (13, 22), (11, 30), (8, 36), (-9, 36), (-10, 22),
               (-11, 12)]
SATYR_LINES = [[(-2, 5), (7, 4)], [(2, 12), (7, 14), (10, 12)], [(5, 20), (11, 25), (10, 30)], [(6, 27), (6, 28)],
               [(-6, 33), (5, 35)], [(-1, 16), (-1, 24)]]
TAIL = [(36, 56), (26, 58), (18, 66), (15, 78), (18, 90)]
TAIL_W = [5, 8, 9, 8, 4]
DIONYSUS = {
    "neck": (44, 26), "pelvis": (44, 60),
    "back_arm": ((35, 30), (28, 44), (26, 56)), "front_arm": ((52, 30), (64, 40), (76, 36)),
    "thyrsus": ((30, 106), (22, -22)), "tip": (21, -26),
}
CHITON = [(-12, 2), (-6, -1), (6, -1), (12, 2), (13, 14), (11, 30), (12, 54), (15, 74), (18, 80), (-16, 80), (-13, 60),
          (-12, 34), (-13, 14)]
CHITON_FOLDS = [(-11, -12), (-6, -7), (-1, -2), (4, 5), (9, 11), (13, 16)]
MANTLE = [(-14, 1), (-7, -1), (2, 12), (10, 30), (12, 42), (8, 48), (2, 46), (-4, 54), (-10, 50), (-15, 56), (-14, 30)]
MANTLE_FOLDS = [[(-8, 4), (4, 24)], [(-12, 12), (0, 34)], [(-13, 24), (-6, 46)], [(-6, 24), (6, 42)]]
MANTLE_EDGE = [(-7, -1), (2, 12), (10, 30), (12, 42)]


# A pack mule facing right, walking: barrel body, long neck and head with long ears, thin legs mid-stride, a tufted
# tail, a clay mane and a red saddle cloth with a dotted border.
def mule(w=160, h=150):
    oy = MULE_EAR
    pen = Pen(MULE_K, oy=oy)
    out = blank(w, h)
    for legs in (((20, 60), (16, 82), (22, 104)), ((70, 60), (78, 82), (84, 104))):
        layer = blank(w, h)
        pen.limb(layer, legs, "C0", 6, 4)
        inked(out, layer)
    layer = blank(w, h)
    pen.line(layer, [(8, 42), (4, 60), (6, 76)], "C1", 3)
    pen.poly(layer, [(3, 72), (9, 72), (10, 84), (6, 88), (2, 84)], "C0")
    inked(out, layer)
    layer = blank(w, h)
    body = [(8, 42), (18, 36), (40, 38), (66, 36), (76, 30), (88, 14), (94, 8), (100, 9), (106, 16), (116, 32),
            (115, 37), (108, 39), (100, 32), (90, 44), (84, 60), (66, 66), (30, 66), (12, 62), (6, 52)]
    pen.poly(layer, body, "C1")
    pen.poly(layer, [(78, 30), (90, 14), (96, 8), (98, 12), (90, 22), (82, 34)], "C0")
    for x, y in ((84, 26), (89, 20), (93, 14)):
        pen.line(layer, [(x, y), (x + 2, y + 3)], "K0")
    pen.line(layer, [(70, 44), (74, 58)], "K0")
    pen.line(layer, [(20, 46), (24, 56), (22, 62)], "K0")
    pen.line(layer, [(98, 14), (102, 26), (108, 34)], "K0")
    pen.line(layer, [(104, 24), (112, 28)], "K0")
    pen.line(layer, [(110, 35), (115, 34)], "K0")
    x, y = pen.at((99, 15))
    put(layer, grid(["kkk", "kkk"]), x, y)
    pen.poly(layer, [(30, 36), (58, 36), (60, 56), (28, 56)], "R1")
    pen.line(layer, [(30, 52), (59, 52)], "K0")
    x0, y0 = pen.at((31, 54))
    pattern(layer, ["X.", ".."], x0, y0, round(28 * MULE_K), 1, "W0")
    inked(out, layer)
    for dx in (0, 5):
        layer = blank(w, h)
        pen.poly(layer, [(93 + dx, 10), (88 + dx, -2), (88 + dx, -14), (92 + dx, -9), (98 + dx, 7)], "C1")
        pen.line(layer, [(91 + dx, -6), (94 + dx, 5)], "K0")
        inked(out, layer)
    for legs in (((26, 60), (32, 82), (28, 104)), ((76, 58), (70, 82), (74, 104))):
        layer = blank(w, h)
        pen.limb(layer, legs, "C1", 7, 4)
        pen.line(layer, [(legs[1][0] - 3, legs[1][1]), (legs[1][0] + 3, legs[1][1])], "K0")
        hx, hy = pen.at(legs[2])
        put(layer, grid(["kkkkkk", "kCCCCk"]), hx - 3, hy - 1)
        inked(out, layer)
    return out


# Draw one part of a figure on a fresh layer and ink it onto out.
def inked_part(out, draw):
    layer = layer_of(out)
    draw(layer)
    inked(out, layer)


# A dancing satyr facing right playing the double pipes: horse ears and tail, snub nose, bald brow, bushy beard;
# nude, with red-figure anatomy lines, the back foot kicked up on its toes.
def satyr(k=1.0, w=110, h=140, oy=10):
    pen = Pen(k, oy=oy)
    out = blank(w, h)
    p = SATYR
    tail = layer_of(out)
    pen.taper(tail, TAIL, TAIL_W, "K0")
    for d in (-2, 1):
        pen.line(tail, [(x + d, y + abs(d)) for x, y in TAIL[1:]], "C0")
    inked_head(out, tail)
    inked_part(out, lambda l: (pen.arm(l, *p["back_arm"]), pen.part(l, FIST, p["back_arm"][2], anchor=(0, 2))))

    def back_leg(l):
        pen.leg(l, *p["back_leg"])
        pen.part(l, FOOT, p["back_leg"][2], 1, anchor=FOOT_ANKLE)
    inked_part(out, back_leg)

    def trunk(l):
        pen.poly(l, body(p, SATYR_TORSO), "C1")
        pen.poly(l, body(p, [(-3, -6), (5, -6), (6, 2), (-3, 2)]), "C1")
        for pts in SATYR_LINES:
            pen.line(l, body(p, pts), "K0")
    inked_part(out, trunk)

    def front_leg(l):
        pen.leg(l, *p["front_leg"])
        pen.part(l, FOOT, p["front_leg"][2], anchor=FOOT_ANKLE)
    inked_part(out, front_leg)
    head = layer_of(out)
    pen.part(head, SATYR_HEAD, body_pt(p, 0, -11))
    inked_head(out, head)
    inked_part(out, lambda l: [pen.line(l, list(pipe), "C2", 2) for pipe in p["pipes"]])
    inked_part(out, lambda l: (pen.arm(l, *p["front_arm"]), pen.part(l, FIST, p["front_arm"][2], anchor=(0, 2))))
    return out


# Dionysus facing right: ivy-wreathed, long-haired and long-bearded, in a red dotted chiton to the ankles with a
# slip mantle over one shoulder falling in zigzag folds, holding out the kantharos and carrying the ivy-tipped thyrsus.
def dionysus(k=1.0, w=110, h=170, oy=34):
    pen = Pen(k, oy=oy)
    out = blank(w, h)
    p = DIONYSUS

    def thyrsus(l):
        pen.line(l, list(p["thyrsus"]), "C2", 2)
        pen.part(l, IVY_TIP, p["tip"])
    inked_part(out, thyrsus)
    inked_part(out, lambda l: (pen.arm(l, *p["back_arm"], scale=0.85),
                               pen.part(l, FIST, p["back_arm"][2], 3, anchor=(0, 2))))
    for x in (40, 54):
        inked_part(out, lambda l, x=x: pen.part(l, FOOT, (x, 101), anchor=FOOT_ANKLE))

    def chiton(l):
        pen.poly(l, body(p, CHITON), "R1")
        pattern_on(l, DOTS, "R1", "W0")
        for b0, b1 in CHITON_FOLDS:
            pen.line(l, body(p, [(b0, 50), (b0 + (b1 - b0) * 0.4, 64), (b1, 77)]), "K0")
        pen.line(l, body(p, [(-15, 77), (17, 77)]), "K0")
    inked_part(out, chiton)

    def mantle(l):
        pen.poly(l, body(p, MANTLE), "W0")
        for pts in MANTLE_FOLDS:
            pen.line(l, body(p, pts), "K0")
        pen.line(l, body(p, MANTLE_EDGE), "R1", 2)
    inked_part(out, mantle)
    head = layer_of(out)
    nx, ny = p["neck"]
    pen.part(head, DIONYSUS_HEAD, (nx, ny - 12))
    inked_head(out, head)

    def front_arm(l):
        pen.arm(l, *p["front_arm"], scale=0.85)
        pen.part(l, FIST, p["front_arm"][2], anchor=(0, 2))
        wx, wy = p["front_arm"][2]
        pen.part(l, KANTHAROS, (wx + 3, wy - 1), anchor=KANTHAROS_GRIP)
    inked_part(out, front_arm)
    return out


# The Return of Hephaestus as a frieze standing on ground y: a satyr piping, the smith riding his mule with hammer in
# hand, and Dionysus turned back to him with the kantharos; human figures drawn at scale k.
def procession(img, ground, x_satyr, x_mule, x_god, k=1.0):
    put(img, satyr(k), x_satyr, ground - round(103 * k) - 10)
    top = ground - round(104 * MULE_K) - MULE_EAR - 1
    put(img, mule(), x_mule, top)
    rider = hephaestus(RIDE, k, oy=36)
    sx, sy = round(RIDER_SEAT[0] * MULE_K), round(RIDER_SEAT[1] * MULE_K)
    put(img, rider, x_mule + sx - round(44 * k), top + MULE_EAR + sy - round(60 * k) - 36)
    put(img, dionysus(k).transpose(Image.Transpose.FLIP_LEFT_RIGHT), x_god, ground - round(105 * k) - 34)
