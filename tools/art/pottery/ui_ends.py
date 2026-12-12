import math

from PIL import Image

from . import seed
from .ui_hero import TRIUMPH, Pen, hero, lying
from .ui_kit import MEANDER, RAYS, TONGUES, H, W, blank, band, grid, inked, line, oval, pattern, poly, put, rect

TOP_BAND = 6
SCENE_GROUND = 100
FLOOR = 376
FIG_K = 0.82
FIG_OY = 22
TRIPOD_W, TRIPOD_H = 44, 70
VASE_X = 216
BIER_X0, BIER_X1 = 166, 346

TRIDENT_HEAD = [
    "CC..............................",
    "CCC.............................",
    ".CCCCCCCCCC.....................",
    "..CCCCCCCCCCC...................",
    "..........CCC...................",
    "CC.........CC...................",
    "CCCCCCCCCCCCCCCCCCCCCCCCCCCCC.CC",
    "CCCCCCCCCCCCCCCCCCCCCCCCCCCC.CC.",
    "...........CC...................",
    "..........CCC...................",
    "..CCCCCCCCCCC...................",
    ".CCCCCCCCCC.....................",
    "CCC.............................",
    "CC..............................",
]

CROWN = [
    "o....o....o....o",
    "o....o....o....o",
    "oo..ooo..ooo..oo",
    "ooo.ooo.ooooo.oo",
    "oooooooooooooooo",
    "okkokkokkokkokko",
    "oooooooooooooooo",
    "oooooooooooooooo",
]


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


# Neck amphora standing upright: clay body with black rules, tongues on the shoulder, a meander belly band, rays below.
def amphora():
    w, h = 80, 116
    cx = w // 2
    profile = []
    for y in range(h):
        if y < 6:
            r = 13
        elif y < 22:
            r = 8
        elif y < 34:
            r = 8 + 26 * math.sin((y - 22) / 12 * math.pi / 2)
        elif y < 56:
            r = 34
        elif y < 100:
            r = 34 - 26 * ((y - 56) / 44) ** 1.3
        elif y < 106:
            r = 7
        else:
            r = 12
        profile.append(round(r))
    img = blank(w, h, "C1")
    for y in (2, 6, 21, 33, 35, 50, 52, 105, 109):
        rect(img, 0, y, w, 1, "K0")
    pattern(img, TONGUES, 0, 23, w, 6, "K0", ox=cx % 8)
    pattern(img, MEANDER, 0, 37, w, 12, "K0", ox=2)
    for x in range(cx - 36, cx + 37, 8):
        poly(img, [(x - 2, 92), (x + 2, 92), (x, 64)], "K0")
    rect(img, 0, 93, w, 1, "K0")
    for side in (-1, 1):
        line(img, [(cx + side * 9, 11), (cx + side * 21, 10), (cx + side * 24, 15), (cx + side * 21, 24)], "K0")
    clip = blank(w, h)
    clip.paste(img, (0, 0), _vase_mask(profile, w, h))
    return clip


# Mask of the amphora silhouette (body profile plus handles).
def _vase_mask(profile, w, h):
    m = blank(w, h)
    cx = w // 2
    for y, r in enumerate(profile):
        rect(m, cx - r, y, 2 * r + 1, 1, "W0")
    for side in (-1, 1):
        line(m, [(cx + side * 8, 9), (cx + side * 22, 8), (cx + side * 26, 14), (cx + side * 22, 27)], "W0", 5)
    return m.getchannel("A")


# Split an image along jagged top-to-bottom cracks into pieces; each crack edge gets a C0 broken-core line.
def shatter(img, cracks):
    w, h = img.size
    bounds = [[(0, 0), (0, h)]] + cracks + [[(w, 0), (w, h)]]
    pieces = []
    for top, bot in zip(bounds, bounds[1:]):
        mask = blank(w, h)
        poly(mask, top + bot[::-1], "W0")
        for crack in (top, bot):
            line(mask, crack, "W0")
        piece = blank(w, h)
        piece.paste(img, (0, 0), mask.getchannel("A"))
        for crack in cracks:
            if crack is top or crack is bot:
                edge = blank(w, h)
                line(edge, crack, "C0")
                keep = blank(w, h)
                keep.paste(edge, (0, 0), piece.getchannel("A"))
                piece.alpha_composite(keep)
        pieces.append(piece)
    return pieces


# The amphora broken: the standing body with a hole knocked out of its belly, the neck lying beside it, sherds around.
def broken_vase(img, x, floor):
    vase = amphora()
    w, h = vase.size
    crack = [(0, 16), (20, 16), (31, 14), (35, 18), (40, 13), (45, 17), (49, 15), (60, 17), (80, 16)]
    hole = [(46, 38), (56, 34), (68, 42), (66, 54), (58, 60), (50, 52), (52, 45)]
    above = blank(w, h)
    poly(above, [(0, 0), (w, 0)] + crack[::-1], "W0")
    neck = blank(w, h)
    neck.paste(vase, (0, 0), above.getchannel("A"))
    body = vase.copy()
    body.paste((0, 0, 0, 0), (0, 0), above.getchannel("A"))
    gap = blank(w, h)
    poly(gap, hole, "W0")
    chunk = blank(w, h)
    chunk.paste(body, (0, 0), gap.getchannel("A"))
    poly(body, hole, "K0")
    line(body, hole + hole[:1], "C0")
    edge = blank(w, h)
    line(edge, crack, "C0")
    body.paste(edge, (0, 0), Image.composite(edge, blank(w, h), body.getchannel("A")).getchannel("A"))
    inked(img, body, x, floor - h)
    neck = neck.crop(neck.getbbox()).transpose(Image.Transpose.ROTATE_90)
    inked(img, neck, x - neck.width - 10, floor - neck.height)
    chunk = chunk.crop(chunk.getbbox()).transpose(Image.Transpose.ROTATE_270)
    inked(img, chunk, x + w + 8, floor - chunk.height)
    for sx, pts in ((x + w + 34, [(0, 6), (5, 0), (11, 2), (9, 6)]), (x - 66, [(0, 5), (4, 0), (8, 5)]),
                    (x + w - 4, [(0, 4), (6, 0), (7, 4)])):
        sherd = blank(16, 10)
        poly(sherd, pts, "C1")
        line(sherd, [pts[0], pts[1]], "K0")
        inked(img, sherd, sx, floor - 7)


# The death screen: the hero laid out on a bier between two mourners with his shade rising, and a broken amphora below.
def dead():
    img = blank(W, H, "K0")
    top_band(img)
    bier = blank(W, H)
    top = SCENE_GROUND - 14
    poly(bier, [(BIER_X0, top), (BIER_X1, top), (BIER_X1 - 4, top + 11), (BIER_X0 + 4, top + 11)], "R0")
    for x in range(BIER_X0 + 10, BIER_X1 - 8, 10):
        line(bier, [(x, top + 2), (x + (1 if x > W // 2 else -1), top + 9)], "K0")
    pattern(bier, ["X.", ".."], BIER_X0 + 5, top + 9, BIER_X1 - BIER_X0 - 10, 1, "W0")
    for x in (BIER_X0 + 6, BIER_X1 - 10):
        rect(bier, x, top + 11, 4, SCENE_GROUND - top - 11, "C1")
        rect(bier, x - 1, SCENE_GROUND - 3, 6, 2, "C1")
    inked(img, bier)
    rect(img, BIER_X0 - 2, top - 1, BIER_X1 - BIER_X0 + 4, 1, "K0")
    figure = lying()
    put(img, figure, W // 2 - figure.width // 2, top - figure.height + 1)
    put(img, seed.sprite(seed.SHADE), W // 2 - 30, 28)
    m = mourner()
    put(img, m, BIER_X0 - MOURNER_W - 6, SCENE_GROUND - MOURNER_H)
    put(img, m.transpose(Image.Transpose.FLIP_LEFT_RIGHT), BIER_X1 + 6, SCENE_GROUND - MOURNER_H)
    rect(img, 0, SCENE_GROUND, W, 1, "C1")

    floor_band(img, FLOOR)
    broken_vase(img, VASE_X, FLOOR)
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


# The victory screen: two Nikai bringing a gold laurel wreath above; below, the hero raising his flames with one
# foot on Poseidon's broken trident, his crown in the dust, between two prize tripods.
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
    for x in (96, W - 96 - TRIPOD_W):
        inked(img, t, x, FLOOR - TRIPOD_H)
    pen = Pen(FIG_K, FIG_OY)
    figure = hero(TRIUMPH, FIG_K, FIG_OY, 100, 136)
    fx = cx - 40
    fy = FLOOR - (pen.at(TRIUMPH["back_foot"])[1] + 4)
    foot_x, foot_y = pen.at(TRIUMPH["front_foot"])
    tr = blank(W, H)
    head = grid(TRIDENT_HEAD)
    tx = fx + foot_x - 14
    put(tr, head, tx, FLOOR - head.height)
    poly(tr, [(tx + 38, FLOOR - 5), (tx + 41, FLOOR - 8), (tx + 100, FLOOR - 4), (tx + 100, FLOOR), (tx + 36, FLOOR)], "C2")
    line(tr, [(tx + 40, FLOOR - 3), (tx + 100, FLOOR - 2)], "K0")
    inked(img, tr)
    inked(img, grid(CROWN), fx - 36, FLOOR - len(CROWN))
    put(img, figure, fx, fy)
    return img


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
