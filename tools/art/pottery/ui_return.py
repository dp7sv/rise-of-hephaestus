from PIL import Image

from .ui_heph import DOTS, FOOT, HAND, RIDE, Pen, hephaestus, pattern_on
from .ui_kit import blank, grid, inked, pattern, put

DIONYSUS_HEAD = [
    ".....ll..ll..ll.........",
    "....cllcllcllccc........",
    "....ckkkkkkkkkkkc.......",
    "...ckkkkkkkkkkkkkc......",
    "..ckkkkkkkkkkkkkkkc.....",
    "..cllkllkllkllkllc......",
    ".ckkkkkkkkkkcccccccc....",
    ".ckkkkkkkkcccccccccc....",
    ".ckkkkkkkkccccccccccc...",
    ".ckkkkkkkcccckkkkkccc...",
    ".ckkkkkkkccckcccckkcc...",
    ".ckkkkkkkcckcckkkcccc...",
    ".ckkkkkkkckcccccccccccc.",
    ".ckkkkkkkcckccccccccccc.",
    ".ckkkkkkkkcccccccccccc..",
    ".ckkkkkkkkkcccccccccc...",
    ".ckkkkkkkkkkkkkkkkkcc...",
    ".ckkkkkkkkkkkkkkkkkkkc..",
    ".ckkkkkkkckkkkkckkkkkc..",
    ".ckkkkkkkkckkkkkckkkkc..",
    "..ckkkkkkkkckkkkkckkc...",
    "..ckkkkkkkkkckkkkkkkc...",
    "...ckkkkkkkkkckkkkkc....",
    "...ckkkkkcckkkckkkkc....",
    "....ckkkc..ckkkkkkc.....",
    ".....ckc....ckkkkc......",
    "......c......ckkc.......",
    "..............cc........",
]

SATYR_HEAD = [
    "......cc................",
    ".....cCcc...............",
    ".....cCCc...cccccc......",
    "....ccCcc.ccccccccc.....",
    "....ckcccccccccccccc....",
    "...ckkkcccccccccccccc...",
    "..ckkkkkccccccccccccc...",
    "..ckkkkkkcccckkkkcccc...",
    "..ckkkkkkccckcccckcc....",
    "..ckkkkkkcckcckkkcccc...",
    "..ckkkkkkckccccccccccc..",
    "..ckkkkkkcckccccccccccc.",
    "..ckkkkkkkcccccccccccc..",
    "..ckkkkkkkkcccccccccc...",
    "..ckkkkkkkkkkkkkkkkkcc..",
    "..ckkkkkkkkkkkkkkkkkkkc.",
    "...ckkkkkkckkkkkckkkkc..",
    "....ckkkkkkckkkkkckkkc..",
    ".....ckkkkkkckkkkkckc...",
    "......ckkkkkkkkkkkc.....",
    ".......cckkkkkkkkc......",
    ".........cckkkcc........",
]

KANTHAROS = [
    "kkk..........kkk",
    "kCk..........kCk",
    "kCk..........kCk",
    "kCkkkkkkkkkkkkCk",
    "kCCCCCCCCCCCCCCk",
    "kkkkkkkkkkkkkkkk",
    ".kCCkCCkCCkCCkk.",
    "..kCkCCkCCkCCk..",
    "...kCCCCCCCCk...",
    "....kkkCCkkk....",
    "......kCCk......",
    "......kCCk......",
    "....kCCCCCCk....",
    "....kkkkkkkk....",
]

IVY_TIP = [
    "....ll....",
    "..lllll...",
    ".llGlllll.",
    "lllllGllll",
    ".llGllllll",
    "..llllGll.",
    "...lllll..",
    "....lll...",
    "..ll.C.ll.",
    ".lll.C.lll",
    "..l..C..l.",
]

MULE_K = 1.2
MULE_EAR = 22
RIDER_SEAT = (44, 40)
SATYR = {
    "back_leg": [(40, 58), (30, 80), (34, 102)], "back_knee": [(29, 78), (35, 78)], "back_foot": (38, 103),
    "front_leg": [(48, 58), (60, 76), (58, 100)], "front_knee": [(56, 74), (62, 74)], "front_foot": (62, 101),
    "back_arm": [(38, 27), (52, 34), (62, 22)], "back_hand": (62, 21),
    "front_arm": [(50, 27), (62, 30), (70, 20)], "front_hand": (70, 19),
}
DIONYSUS = {
    "back_arm": [(34, 27), (26, 38), (21, 46)], "back_hand": (21, 46),
    "front_arm": [(50, 26), (62, 34), (74, 28)], "front_hand": (74, 28),
    "thyrsus": [(26, 104), (16, -14)], "tip": (16, -16),
}


# A pack mule facing right, walking: barrel body, long neck and head with long ears, thin legs mid-stride, a tufted
# tail, a clay mane and a red saddle cloth with a dotted border.
def mule(w=160, h=150):
    oy = MULE_EAR
    pen = Pen(MULE_K, pivot=(0, 0), oy=oy)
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


# A dancing satyr facing right playing the double pipes: horse ears and tail, snub nose, black beard.
def satyr(k=1.0, w=110, h=140, oy=10):
    pen = Pen(k, oy=oy)
    out = blank(w, h)
    layer = blank(w, h)
    pen.line(layer, [(30, 56), (20, 60), (14, 72)], "C0", 4)
    pen.poly(layer, [(12, 68), (18, 70), (16, 84), (10, 80)], "C0")
    inked(out, layer)
    for side in ("back", "front"):
        layer = blank(w, h)
        pen.limb(layer, SATYR[side + "_leg"], "C1", 8, 6)
        pen.line(layer, SATYR[side + "_knee"], "K0")
        pen.part(layer, FOOT, SATYR[side + "_foot"])
        inked(out, layer)
        if side == "back":
            layer = blank(w, h)
            pen.limb(layer, SATYR["back_arm"], "C1", 6, 5)
            pen.part(layer, HAND, SATYR["back_hand"])
            inked(out, layer)
    layer = blank(w, h)
    pen.poly(layer, [(32, 22), (52, 22), (56, 32), (59, 44), (55, 54), (48, 60), (36, 60), (34, 48), (30, 34)], "C1")
    pen.line(layer, [(44, 28), (52, 32)], "K0")
    pen.line(layer, [(50, 36), (56, 44), (53, 52)], "K0")
    pen.line(layer, [(38, 54), (48, 56)], "K0")
    inked(out, layer)
    head = blank(w, h)
    pen.part(head, SATYR_HEAD, (44, 10))
    inked(out, head)
    layer = blank(w, h)
    pen.line(layer, [(54, 12), (80, 20)], "C2", 2)
    pen.line(layer, [(54, 13), (78, 26)], "C2", 2)
    inked(out, layer)
    layer = blank(w, h)
    pen.limb(layer, SATYR["front_arm"], "C1", 6, 5)
    pen.part(layer, HAND, SATYR["front_hand"])
    inked(out, layer)
    return out


# Dionysus facing right: ivy-wreathed, long-haired and long-bearded, in a red dotted chiton to the ankles with a
# slip mantle, holding out the kantharos and carrying the ivy-tipped thyrsus.
def dionysus(k=1.0, w=110, h=160, oy=24):
    pen = Pen(k, oy=oy)
    out = blank(w, h)
    layer = blank(w, h)
    layer = blank(w, h)
    pen.poly(layer, [(32, 22), (54, 22), (58, 40), (56, 60), (60, 100), (62, 104), (28, 104), (30, 60), (28, 40)],
             "R1")
    for x0, x1 in ((36, 34), (42, 42), (48, 50), (54, 57)):
        pen.line(layer, [(x0, 64), (x1, 100)], "K0")
    pattern_on(layer, DOTS, "R1", "W0")
    pen.line(layer, [(28, 101), (61, 101)], "K0")
    inked(out, layer)
    layer = blank(w, h)
    pen.poly(layer, [(30, 24), (40, 22), (46, 40), (52, 58), (44, 64), (32, 66), (28, 46)], "W0")
    for pts in (((34, 28), (38, 48)), ((40, 34), (44, 56)), ((32, 50), (44, 62))):
        pen.line(layer, list(pts), "K0")
    inked(out, layer)
    layer = blank(w, h)
    pen.line(layer, DIONYSUS["thyrsus"], "C2", 2)
    pen.part(layer, IVY_TIP, DIONYSUS["tip"])
    inked(out, layer)
    layer = blank(w, h)
    pen.limb(layer, DIONYSUS["back_arm"], "C1", 6, 5)
    pen.part(layer, HAND, DIONYSUS["back_hand"])
    inked(out, layer)
    for x, y in ((40, 104), (54, 104)):
        layer = blank(w, h)
        pen.part(layer, FOOT, (x + 4, y + 1))
        inked(out, layer)
    head = blank(w, h)
    pen.part(head, DIONYSUS_HEAD, (44, 11))
    inked(out, head)
    layer = blank(w, h)
    pen.limb(layer, DIONYSUS["front_arm"], "C1", 6, 5)
    pen.part(layer, HAND, DIONYSUS["front_hand"])
    pen.part(layer, KANTHAROS, (DIONYSUS["front_hand"][0], DIONYSUS["front_hand"][1] - 9))
    inked(out, layer)
    return out


# The Return of Hephaestus as a frieze standing on ground y: a satyr piping, the smith riding his mule with hammer in
# hand, and Dionysus turned back to him with the kantharos; human figures drawn at scale k.
def procession(img, ground, x_satyr, x_mule, x_god, k=1.0):
    put(img, satyr(k), x_satyr, ground - round(103 * k) - 10)
    top = ground - round(104 * MULE_K) - MULE_EAR - 1
    put(img, mule(), x_mule, top)
    rider = hephaestus(RIDE, k, oy=36)
    sx, sy = round(RIDER_SEAT[0] * MULE_K), round(RIDER_SEAT[1] * MULE_K)
    put(img, rider, x_mule + sx - round(44 * k), top + MULE_EAR + sy - round(58 * k) - 36)
    put(img, dionysus(k).transpose(Image.Transpose.FLIP_LEFT_RIGHT), x_god, ground - round(105 * k) - 24)
