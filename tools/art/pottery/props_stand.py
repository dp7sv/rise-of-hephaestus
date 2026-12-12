import math

from PIL import Image

from . import props_kit as kit
from . import seed
from .props_kit import canvas, contour, ellipse, line, poly, px, rect

STATUE_W, STATUE_H = 48, 80
STEP_X, STEP_W, STEP_Y = 4, 40, 52
DIE_X, DIE_W, DIE_Y, DIE_BOTTOM = 12, 24, 37, 55
FIG_TOP = 2

FRIEZE = {"hades": seed.MEANDER, "ocean": seed.WAVE, "forest": seed.IVY, "olympus": seed.MEANDER}

SHELL = [
    "..kkk..",
    ".kCkCk.",
    "kCkCkCk",
    "kCkCkCk",
    ".kCCCk.",
    "..kkk..",
]

SNAIL = [
    ".kkkk..",
    "kwwwwk.",
    "kwkkwwk",
    "kwkwkwk",
    "kwwkkwk",
    ".kwwwwk",
    "..kkkk.",
]

HERM_HEAD = [
    "...kkkkkkkk...",
    "..kkkkkkkkkk..",
    ".kkwkwkwkwkkk.",
    ".kkwwwwwwwwkk.",
    ".kwkkwwwwkkwk.",
    ".kwwkwwwwkwwk.",
    ".kwwwwkkwwwwk.",
    "..kwwwkkwwwk..",
    "..kkwwwwwwkk..",
    "..kkkkkkkkkk..",
    "...kkkkkkkk...",
    "...kwkkkkwk...",
    "....kkkkkk....",
    ".....kkkk.....",
    "......kk......",
]

LEAF = [
    "k.k.",
    "lklk",
    "llll",
    ".ll.",
]

NIKE_GOLD_ROWS = {4: (12, 20), 20: (11, 21), 1: (0, 31), 2: (0, 31)}


# Pedestal shared by all statues: a broad stepped plinth over the footprint and a die with the area's frieze.
def pedestal(area):
    img = canvas(STATUE_W, STATUE_H)
    x0, w = STEP_X, STEP_W
    rect(img, x0, STEP_Y, w, 24, "K0")
    rect(img, x0 + 1, STEP_Y + 1, w - 2, 3, "C2")
    rect(img, x0 + 1, STEP_Y + 5, w - 2, 1, "W0")
    rect(img, x0 + 1, STEP_Y + 7, w - 2, 13, "C1")
    band = FRIEZE[area]
    by = STEP_Y + 7 + (13 - len(band)) // 2
    kit.style.pattern(img, band, x0 + 2, by, w - 4, len(band), "K0", ox=2)
    rect(img, x0 + 1, STEP_Y + 21, w - 2, 1, "W0")
    rect(img, x0 + 1, STEP_Y + 22, w - 2, 1, "C0")
    dx, dw = DIE_X, DIE_W
    rect(img, dx, DIE_Y, dw, DIE_BOTTOM - DIE_Y, "K0")
    rect(img, dx + 1, DIE_Y + 1, dw - 2, 1, "W0")
    rect(img, dx + 1, DIE_Y + 3, dw - 2, DIE_BOTTOM - DIE_Y - 6, "C1")
    rect(img, dx + 3, DIE_Y + 5, dw - 6, DIE_BOTTOM - DIE_Y - 10, "K0")
    kit.style.pattern(img, seed.MINI_MEANDER, dx + 4, DIE_Y + 6, dw - 8, DIE_BOTTOM - DIE_Y - 12, "C1", "K0", ox=1)
    rect(img, dx + 1, DIE_BOTTOM - 2, dw - 2, 1, "W0")
    return img


# Figure layer centred over the die so its lowest row touches the die top.
def on_die(img, fig):
    x = (STATUE_W - fig.width) // 2
    return Image.alpha_composite(img, _place(fig, x, DIE_Y - fig.height + 1))


# Full-size transparent layer with part pasted at (x, y).
def _place(part, x, y):
    lay = canvas(STATUE_W, STATUE_H)
    lay.paste(part, (x, y), part)
    return lay


# Hades: the approved black-figure Fury on her wings.
def fury():
    return seed.sprite(seed.STATUE[:30])


# Olympus: the same winged figure as a slip Nike with K0 line work and a gold diadem and belt.
def nike():
    rows = [r.replace("k", "w").replace("c", "k") for r in seed.STATUE[:30]]
    img = seed.sprite(rows)
    for y, (x0, x1) in NIKE_GOLD_ROWS.items():
        for x, ch in enumerate(rows[y]):
            if ch == "w" and x0 <= x <= x1:
                px(img, x, y, "F0")
    return img


# Ocean: a broken fluted column crusted with coral and shells.
def column():
    w, h = 30, 31
    img = canvas(w, h)
    sx0, sx1 = 9, 20
    poly(img, [(sx0, 6), (sx0 + 3, 3), (sx0 + 5, 5), (sx0 + 8, 1), (sx1, 7), (sx1, h - 4), (sx0, h - 4)], "W0")
    for fx in range(sx0 + 2, sx1, 3):
        top = next(y for y in range(h) if kit.key_at(img, fx, y))
        line(img, [(fx, top + 2), (fx, h - 6)], "K0")
    rect(img, sx0 - 2, h - 4, sx1 - sx0 + 5, 3, "W0")
    rect(img, sx0 - 2, h - 5, sx1 - sx0 + 5, 1, "K0")
    rect(img, sx0 - 3, h - 1, sx1 - sx0 + 7, 1, "W0")
    img = contour(img, "K0")
    coral = canvas(w, h)
    for pts in (
        [(6, h - 2), (6, 18), (3, 13), (3, 9)],
        [(6, 20), (9, 15), (9, 11)],
        [(4, 15), (1, 13)],
        [(23, h - 2), (23, 22), (26, 17), (26, 13)],
        [(23, 24), (21, 20)],
    ):
        line(coral, pts, "R1")
        line(coral, [(x + 1, y) for x, y in pts], "R1")
    coral = contour(coral, "K0")
    img.paste(coral, (0, 0), coral)
    kit.stamp(img, SHELL, 11, h - 7)
    kit.stamp(img, SNAIL, 16, 13)
    return img


# Forest: a bearded herm with arm stubs, wound with an ivy vine.
def herm():
    w, h = 26, 34
    img = canvas(w, h)
    rect(img, 7, 12, 12, h - 13, "W0")
    rect(img, 4, 15, 18, 3, "W0")
    img = contour(img, "K0")
    kit.stamp(img, HERM_HEAD, 6, 0)
    rect(img, 12, 21, 2, 2, "K0")
    vine = []
    for y in range(13, h - 1):
        vine.append((round(13 + 6 * math.sin((y - 13) * 0.42)), y))
    line(img, vine, "K0")
    for i, (x, y) in enumerate(vine[2::5]):
        flip = i % 2 == 1
        kit.stamp(img, LEAF, x - (4 if flip else 0), y - 1, {"l": "V2"}, flip=flip)
    return img


# The four statues in area order, each on the shared pedestal.
def statues():
    figs = {"hades": fury(), "ocean": column(), "forest": herm(), "olympus": nike()}
    out = []
    for area in kit.AREAS:
        img = pedestal(area)
        fig = figs[area]
        if area == "hades":
            fig = contour(fig, "K0")
        img = on_die(img, fig)
        out.append(contour(img, "K0"))
    return kit.checked(out, "prop.statue")


CHEST_BIG = dict(w=64, h=52, x0=2, x1=61, top=5, lid_top=6, lid_front=7, body=22, plinth=3, strap=(9, 52),
                 band=seed.TONGUE, panel=seed.MEANDER, lock=(8, 11))
CHEST_SMALL = dict(w=32, h=28, x0=1, x1=30, top=4, lid_top=3, lid_front=4, body=10, plinth=2, strap=(5, 25),
                   band=None, panel=seed.MINI_MEANDER, lock=(4, 6))


# One chest frame from a layout: clay box, lid, slip trims, straps, frieze panel, gold lock; open shows gold inside.
def chest(spec, opened):
    s = spec
    img = canvas(s["w"], s["h"])
    x0, x1 = s["x0"], s["x1"]
    bw = x1 - x0 + 1
    y = s["top"]
    lid_y = y
    if opened:
        lid_h = s["lid_top"] + s["lid_front"] + 1
        rect(img, x0 + 2, y - lid_h + 3, bw - 4, lid_h, "K0")
        rect(img, x0 + 3, y - lid_h + 4, bw - 6, lid_h - 2, "C0")
        rect(img, x0 + 5, y - lid_h + 6, bw - 10, lid_h - 6, "K1")
        y += 1
        rect(img, x0, y, bw, s["lid_top"] + s["lid_front"] + 2, "K0")
        iy = y + 1
        ih = s["lid_top"] + s["lid_front"]
        rect(img, x0 + 1, iy, bw - 2, ih, "K1")
        gold_y = iy + max(2, ih // 3)
        rect(img, x0 + 2, gold_y, bw - 4, iy + ih - gold_y, "F0")
        for i, cx in enumerate(range(x0 + 4, x1 - 2, 5)):
            cy = gold_y + 1 + (i % 2) * 2
            if cy + 2 < iy + ih:
                ellipse(img, (cx - 1, cy, cx + 2, cy + 2), "F1", "K0")
        for i, cx in enumerate(range(x0 + 4, x1 - 2, 9)):
            px(img, cx, gold_y - 1, "F0")
            px(img, cx + 1, gold_y - 1, "F0")
        y = iy + ih
    else:
        rect(img, x0 + 1, y, bw - 2, 1, "K0")
        y += 1
        rect(img, x0, y, bw, s["lid_top"] + 1, "K0")
        rect(img, x0 + 1, y, bw - 2, s["lid_top"], "C2")
        y += s["lid_top"]
        rect(img, x0, y, bw, 1, "K0")
        y += 1
        rect(img, x0, y, bw, s["lid_front"], "K0")
        rect(img, x0 + 1, y, bw - 2, s["lid_front"], "C1")
        if s["band"]:
            kit.style.pattern(img, s["band"], x0 + 2, y + 1, bw - 4, len(s["band"]), "K0")
        else:
            for dx in range(x0 + 3, x1 - 1, 3):
                px(img, dx, y + s["lid_front"] // 2, "K0")
        y += s["lid_front"]
    rect(img, x0, y, bw, 1, "K0")
    rect(img, x0, y + 1, bw, 1, "K0")
    rect(img, x0 + 1, y + 1, bw - 2, 1, "W0")
    y += 2
    rect(img, x0, y, bw, 1, "K0")
    y += 1
    body_y = y
    rect(img, x0, y, bw, s["body"], "K0")
    rect(img, x0 + 1, y, bw - 2, s["body"], "C1")
    panel = s["panel"]
    ph = len(panel)
    pw = bw - 2 * (s["strap"][0] - x0) - 8
    px0 = x0 + (bw - pw) // 2
    py0 = y + (s["body"] - ph - 2) // 2
    rect(img, px0 - 1, py0 - 1, pw + 2, ph + 2, "K0")
    kit.style.pattern(img, panel, px0, py0, pw, ph, "K0", "C1", ox=1)
    y += s["body"]
    rect(img, x0, y, bw, 1, "K0")
    rect(img, x0 + 1, y + 1, bw - 2, 1, "W0")
    rect(img, x0, y + 1, 1, 1, "K0")
    rect(img, x0 + bw - 1, y + 1, 1, 1, "K0")
    if s["plinth"] > 2:
        rect(img, x0, y + 2, bw, 1, "C0")
        rect(img, x0, y + 2, 1, 1, "K0")
        rect(img, x0 + bw - 1, y + 2, 1, 1, "K0")
    rect(img, x0, y + s["plinth"], bw, 1, "K0")
    bottom = y + s["plinth"]
    strap_top = lid_y + 1 if not opened else body_y - 3
    for sx in s["strap"]:
        rect(img, sx, strap_top, 2, bottom - strap_top, "K0")
        for sy in range(strap_top + 2, bottom - 1, 4):
            px(img, sx, sy, "C2")
    lw, lh = s["lock"]
    lx = x0 + (bw - lw) // 2
    ly = body_y - lh // 2 - 1
    rect(img, lx, ly, lw, lh, "K0")
    rect(img, lx + 1, ly + 1, lw - 2, lh - 2, "F0")
    kx = lx + lw // 2 - 1
    rect(img, kx, ly + lh // 2 - 1, 2, 2, "K0")
    rect(img, kx + (1 if lw % 2 else 0), ly + lh // 2 + 1, 1, max(1, lh // 2 - 2), "K0")
    return contour(img, "K0")


# Great chest: closed, then open.
def chests_big():
    return kit.checked([chest(CHEST_BIG, False), chest(CHEST_BIG, True)], "prop.chest")


# Small coffer: closed, then open.
def chests_small():
    return kit.checked([chest(CHEST_SMALL, False), chest(CHEST_SMALL, True)], "prop.chest.small")


BRAZIER_W, BRAZIER_H = 32, 80
BRAZIER_FRAMES = 4
BASE_Y, BASE_X, BASE_W = 62, 5, 22
COL_X, COL_W, COL_Y = 12, 8, 35
BOWL_Y = 22
FLAME_BASE = 24
TONGUES = [
    [(-8, 3, 10, -1), (-3, 5, 20, 1), (4, 4, 15, 2), (9, 3, 8, 1)],
    [(-8, 3, 9, -2), (-2, 5, 18, 0), (4, 4, 19, 2), (9, 3, 9, 2)],
    [(-9, 3, 8, -1), (-3, 5, 22, -1), (4, 4, 13, 1), (8, 3, 10, 2)],
    [(-7, 3, 11, -2), (-2, 5, 19, 1), (5, 4, 14, 1), (10, 2, 7, 1)],
]


# Pointed flame tongue polygon rising from (cx, by): half width hw, height ht, tip lean dx.
def tongue(cx, by, hw, ht, dx):
    return [(cx - hw, by), (cx - hw, by - ht * 0.35), (cx - hw // 2 + dx // 2, by - ht * 0.7),
            (cx + dx, by - ht), (cx + hw // 2 + dx, by - ht * 0.6), (cx + hw, by - ht * 0.3), (cx + hw, by)]


# The flame for one frame: F0 tongues, F1 inner tongues and a W0 heart, ringed in K0.
def flame(i):
    img = canvas(BRAZIER_W, BRAZIER_H)
    cx = BRAZIER_W // 2
    for ox, hw, ht, dx in TONGUES[i]:
        poly(img, tongue(cx + ox, FLAME_BASE, hw, ht, dx), "F0")
    for ox, hw, ht, dx in TONGUES[i]:
        if ht >= 9:
            poly(img, tongue(cx + ox, FLAME_BASE, max(1, hw - 2), ht - 7, dx), "F1")
    ellipse(img, (cx - 3, FLAME_BASE - 5, cx + 2, FLAME_BASE), "W0")
    return contour(img, "K0")


# Bronze bowl on a fluted column over a stepped base, without the flame.
def brazier_stand():
    img = canvas(BRAZIER_W, BRAZIER_H)
    bx, bw = BASE_X, BASE_W
    rect(img, bx, BASE_Y, bw, 15, "K0")
    rect(img, bx + 1, BASE_Y + 1, bw - 2, 3, "C2")
    rect(img, bx + 1, BASE_Y + 5, bw - 2, 1, "W0")
    rect(img, bx + 1, BASE_Y + 7, bw - 2, 6, "C2")
    kit.style.pattern(img, seed.TONGUE, bx + 1, BASE_Y + 8, bw - 2, 4, "K0", ox=1)
    rect(img, bx + 1, BASE_Y + 13, bw - 2, 1, "C0")
    rect(img, COL_X + 3, BASE_Y - 2, COL_W - 6, 3, "K0")
    rect(img, COL_X, COL_Y, COL_W, BASE_Y - COL_Y - 1, "K0")
    rect(img, COL_X + 1, COL_Y, COL_W - 2, BASE_Y - COL_Y - 2, "C2")
    for fx in range(COL_X + 2, COL_X + COL_W - 1, 2):
        line(img, [(fx, COL_Y + 2), (fx, BASE_Y - 5)], "K0")
    rect(img, COL_X - 3, BASE_Y - 4, COL_W + 6, 3, "K0")
    rect(img, COL_X - 2, BASE_Y - 3, COL_W + 4, 1, "C2")
    rect(img, COL_X - 2, COL_Y - 4, COL_W + 4, 5, "K0")
    rect(img, COL_X - 1, COL_Y - 3, COL_W + 2, 3, "C2")
    poly(img, [(2, BOWL_Y), (29, BOWL_Y), (25, BOWL_Y + 8), (6, BOWL_Y + 8)], "K0")
    poly(img, [(3, BOWL_Y + 1), (28, BOWL_Y + 1), (24, BOWL_Y + 7), (7, BOWL_Y + 7)], "C2")
    rect(img, 3, BOWL_Y + 1, 26, 1, "W0")
    rect(img, 4, BOWL_Y + 3, 24, 1, "K0")
    for dx in range(6, 26, 3):
        rect(img, dx, BOWL_Y + 4, 2, 2, "K0")
    rect(img, 9, BOWL_Y + 8, 14, 2, "K0")
    rect(img, 11, BOWL_Y + 8, 10, 1, "C2")
    return img


# Four flicker frames of the burning brazier.
def braziers():
    stand = brazier_stand()
    out = []
    for i in range(BRAZIER_FRAMES):
        f = flame(i)
        img = Image.alpha_composite(f, stand)
        out.append(contour(img, "K0"))
    return kit.checked(out, "prop.brazier")
