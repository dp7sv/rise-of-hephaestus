import math

from PIL import Image

from . import ui_fall as fall
from .ui_heph import SMITE, hephaestus
from .ui_kit import MEANDER, RAYS, H, W, blank, band, grid, inked, line, oval, pattern, poly, put, rect
from .ui_throne import hera_on_throne

TOP_BAND = 6
FLOOR = 376
TRIPOD_W, TRIPOD_H = 44, 70
TRIPOD_X = 64
SMITH_K = 0.8
SMITH_OY = 26
THRONE_X = 172
SMITH_X = 238

# Meander band across the top with clay rules, as on the title; returns the y below it.
def top_band(img):
    rect(img, 0, TOP_BAND - 2, W, 1, "C1")
    y = band(img, MEANDER, TOP_BAND, "K0", "C1")
    rect(img, 0, y + 1, W, 1, "C1")
    return y + 2


# Ground rule with a row of rays below it, closing the bottom band.
def floor_band(img, y):
    rect(img, 0, y, W, 1, "C1")
    rect(img, 0, y + 2, W, H - y - 2, "C1")
    pattern(img, RAYS[-(H - y - 3):], 0, y + 3, W, H - y - 3, "K0")


# The death screen: Hera on the clouds of Olympus by a colonnade, reaching after her son, and far below him
# Hephaestus falling headlong toward the sea; the middle is left calm for the summary.
def dead():
    img = blank(W, H, "K0")
    y = top_band(img)
    fall.hera(img, mourner)
    fall.clouds(img)
    fall.temple(img)
    fall.sea(img)
    fall.falling(img)
    return img


# The victory screen: two Nikai bringing a gold laurel wreath above; below, Hephaestus striking the gold chains
# from Hera on her throne, between two of his prize tripods.
def victory():
    img = blank(W, H, "K0")
    y = top_band(img)
    cx = W // 2
    wreath(img, cx, y + 34, 28)
    n = nike()
    put(img, n, cx - 78 - MOURNER_W // 2, y + 8)
    put(img, n.transpose(Image.Transpose.FLIP_LEFT_RIGHT), cx + 78 - MOURNER_W // 2, y + 8)
    rib = blank(W, H)
    line(rib, [(cx - 62, y + 25), (cx - 46, y + 30), (cx - 33, y + 38)], "R1", 2)
    line(rib, [(cx + 62, y + 25), (cx + 46, y + 30), (cx + 33, y + 38)], "R1", 2)
    inked(img, rib)

    floor_band(img, FLOOR)
    t = tripod()
    for x in (TRIPOD_X, W - TRIPOD_X - TRIPOD_W):
        inked(img, t, x, FLOOR - TRIPOD_H)
    throne = hera_on_throne()
    put(img, throne, THRONE_X, FLOOR - throne.height + 14)
    smith = hephaestus(SMITE, SMITH_K, oy=SMITH_OY, w=110, h=120).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    put(img, smith, SMITH_X, FLOOR - round(104 * SMITH_K) - SMITH_OY - 1)
    return img


# Gold laurel wreath: two branches of leaves around a circle meeting at the top, tied with a red ribbon at the bottom.
def wreath(img, cx, cy, r):
    leaves = blank(W, H)
    for side in (-1, 1):
        for i in range(14):
            a = math.radians(24 + i * 10.6)
            ox, oy = cx + side * r * math.sin(a), cy - r * math.cos(a)
            tx, ty = side * math.cos(a), math.sin(a)
            for out in (1, -1):
                nx, ny = side * math.sin(a) * out, -math.cos(a) * out
                bx, by = ox + nx * 2, oy + ny * 2
                tip = (bx + nx * 5 + tx * 3, by + ny * 5 + ty * 3)
                poly(leaves, [(bx - tx * 2, by - ty * 2), (bx + nx * 3 - tx * 1, by + ny * 3 - ty * 1), tip,
                              (bx + nx * 2 + tx * 3, by + ny * 2 + ty * 3)], "F0")
    stem = blank(W, H)
    for side in (-1, 1):
        pts = [(cx + side * r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a)))
               for a in range(18, 172, 6)]
        line(stem, pts, "F0", 2)
    inked(img, stem)
    inked(img, leaves)
    tie = blank(W, H)
    poly(tie, [(cx - 3, cy + r - 3), (cx + 3, cy + r - 3), (cx + 4, cy + r + 3), (cx - 4, cy + r + 3)], "R1")
    poly(tie, [(cx - 2, cy + r + 2), (cx - 10, cy + r + 16), (cx - 6, cy + r + 17), (cx, cy + r + 4)], "R1")
    poly(tie, [(cx + 2, cy + r + 2), (cx + 11, cy + r + 15), (cx + 7, cy + r + 17), (cx, cy + r + 4)], "R1")
    inked(img, tie)


MOURNER_HEAD = [
    "...cccccc....",
    "..ckkkkkkc...",
    ".ckkkkkkkkc..",
    "ckkkkkkkkkkc.",
    "ckkkkkkkkwwwc",
    "ckkkkkkkwwwwc",
    "ckkkkkkwwkkwc",
    "ckkkkkkwwwkwww",
    "ckkkkkwwwwwwww",
    ".ckkkkwwwwwwk.",
    ".ckkkwwwwwwkw.",
    "..ckkwwwwwww..",
    "...cwwwwwww...",
    "....wwwww.....",
    "....wwwww.....",
]

MOURNER_W, MOURNER_H = 34, 72


# A woman facing right in red-figure: slip skin, red peplos with fold lines and a hem band; arms as given
# (by default both hands at her head in mourning), with clay wings for a Nike.
def mourner(back_arm=((11, 20), (6, 11), (9, 4)), front_arm=((20, 19), (25, 11), (21, 3)), wings=False):
    out = blank(MOURNER_W, MOURNER_H)
    if wings:
        layer = blank(MOURNER_W, MOURNER_H)
        poly(layer, [(14, 19), (3, 0), (0, 6), (0, 16), (3, 26), (10, 32)], "C1")
        for pts in (((12, 20), (3, 4)), ((11, 22), (1, 12)), ((10, 25), (2, 20)), ((10, 28), (5, 27))):
            line(layer, pts, "K0")
        inked(out, layer)
    layer = blank(MOURNER_W, MOURNER_H)
    line(layer, back_arm, "W0", 3)
    inked(out, layer)
    layer = blank(MOURNER_W, MOURNER_H)
    poly(layer, [(10, 16), (22, 16), (24, 30), (22, 40), (27, 68), (5, 68), (9, 40), (8, 30)], "R1")
    for x0, x1 in ((12, 9), (16, 16), (20, 23)):
        line(layer, [(x0, 42), (x1, 64)], "K0")
    line(layer, [(9, 30), (23, 30)], "K0")
    line(layer, [(6, 62), (26, 62)], "K0")
    pattern(layer, ["X.", ".."], 7, 64, 19, 2, "W0")
    rect(layer, 19, 68, 6, 2, "W0")
    inked(out, layer)
    head = blank(MOURNER_W, MOURNER_H)
    put(head, grid(MOURNER_HEAD), 9, 2)
    inked(out, head)
    layer = blank(MOURNER_W, MOURNER_H)
    line(layer, front_arm, "W0", 3)
    inked(out, layer)
    return out


# Nike facing right: the woman's figure with clay wings, both arms reaching forward.
def nike():
    return mourner(((12, 19), (20, 24), (29, 22)), ((20, 18), (27, 20), (33, 17)), wings=True)


# Bronze prize tripod: a cauldron with ring handles on three splayed legs.
def tripod():
    img = blank(TRIPOD_W, TRIPOD_H)
    cx = TRIPOD_W // 2
    for side in (-1, 1):
        oval(img, [cx + side * 9 - 5, 0, cx + side * 9 + 5, 10], "C2")
        oval(img, [cx + side * 9 - 2, 3, cx + side * 9 + 2, 7], "K0")
    for x0, x1 in ((cx - 12, cx - 20), (cx, cx), (cx + 12, cx + 20)):
        line(img, [(x0, 20), (x1, TRIPOD_H - 3)], "C2", 3)
        rect(img, x1 - 2, TRIPOD_H - 3, 5, 3, "C2")
    poly(img, [(cx - 18, 8), (cx + 18, 8), (cx + 14, 20), (cx + 6, 25), (cx - 6, 25), (cx - 14, 20)], "C2")
    line(img, [(cx - 18, 11), (cx + 18, 11)], "K0")
    pattern(img, ["X.X.", "...."], cx - 14, 14, 28, 2, "K0")
    line(img, [(cx - 13, 30), (cx + 13, 30)], "K0")
    return img
