from PIL import Image

from . import seed
from .ui_kit import blank, grid, inked, line, pattern, poly, put


HEAD = [
    ".......ccccccc........",
    ".....cckkkkkkkcc......",
    "...cckkkkkkkkkkkc.....",
    "..ckkkkkkkkkkkkkkc....",
    ".ckkkkkkkkkkkkkkkkc...",
    ".cRRRRRRRRRRRRRRRRc...",
    "ckkkkkkkkkkkkkkkkkc...",
    "ckkkkkkkkkkkkkcccc....",
    "ckkkkkkkkkkkkccccc....",
    "ckkkkkkkkkkkcccccc....",
    "ckkkkkkkkkkccckkkcc...",
    "ckkkkkkkkkckkcckcccc..",
    "ckkkkkkkkkcckccccccc..",
    "ckkkkkkkkkcckccccckcc.",
    ".ckkkkkkkkckkcccccc...",
    ".ckkkkkkkkccccccccc...",
    "..ckkkkkkkcccccckkcc..",
    "..ckkkkkkcccccccccc...",
    "...ckkkkkcccccccccc...",
    "....ckkkcccccccccc....",
    ".....ckccccccccc......",
    "......c..cccccc.......",
    ".........cccccc.......",
]

HEAD_SMALL = [
    "....cccccc......",
    "..cckkkkkkcc....",
    ".ckkkkkkkkkkc...",
    "ckkkkkkkkkkkkc..",
    "cRRRRRRRRRRRRc..",
    "ckkkkkkkkkcccc..",
    "ckkkkkkkkccccc..",
    "ckkkkkkkcckkcc..",
    "ckkkkkkckckcccc.",
    "ckkkkkkckccccccc",
    "ckkkkkkcccccckcc",
    ".ckkkkkccccccc..",
    ".ckkkkkcccccckc.",
    "..ckkkkccccccc..",
    "..ckkkccccccc...",
    "...ckkcccccc....",
    "......ccccc.....",
    "......ccccc.....",
]

HAND_UP = [
    "c..c.c..",
    "c.cccc.c",
    "cccccccc",
    "ccccccc.",
    ".ccccc..",
]

FIST = [
    ".cccc.",
    "cccccc",
    "cccccc",
    "cccccc",
    ".cccc.",
]

FOOT = [
    "ccccc.......",
    "cccccccc....",
    "cccccccccccc",
    "cccccccccccc",
]

HEM = [
    "X...",
    "....",
]

K = 1.25
FLAME_ORDER = ("lethe", "phlegethon", "acheron")

STRIDE = {
    "back_leg": [(40, 60), (33, 86), (22, 111)], "back_shin": [(32, 90), (23, 109)], "back_knee": [(30, 89), (36, 90)],
    "back_foot": (13, 110),
    "front_leg": [(47, 60), (58, 86), (64, 112)], "front_shin": [(59, 90), (63, 110)], "front_knee": [(56, 88), (62, 87)],
    "front_foot": (61, 110),
    "back_arm": [(38, 25), (31, 38), (28, 48)], "fist": (25, 45),
    "sword": [(27, 52), (31, 54), (22, 76), (19, 80), (20, 74)], "sword_ridge": [(28, 55), (21, 76)],
    "guard": [(24, 48), (33, 53)],
    "front_arm": [(49, 25), (61, 32), (73, 28)], "hand": (71, 24), "flames": (70, 12),
}

TRIUMPH = dict(STRIDE, **{
    "back_leg": [(40, 60), (38, 86), (35, 111)], "back_shin": [(38, 90), (35, 109)], "back_knee": [(35, 88), (41, 88)],
    "back_foot": (32, 110),
    "front_leg": [(47, 60), (60, 80), (64, 102)], "front_shin": [(60, 84), (63, 100)], "front_knee": [(57, 82), (63, 80)],
    "front_foot": (61, 100),
    "front_arm": [(49, 25), (62, 15), (68, 2)], "hand": (65, -4), "flames": (58, -14),
})

FALLEN = dict(STRIDE, **{
    "back_leg": [(40, 60), (39, 86), (38, 111)], "back_shin": [(39, 90), (38, 109)], "back_knee": [(36, 88), (42, 88)],
    "back_foot": (35, 110),
    "front_leg": [(47, 60), (52, 86), (50, 111)], "front_shin": [(52, 90), (50, 109)], "front_knee": [(49, 88), (55, 88)],
    "front_foot": (47, 110),
    "front_arm": [(49, 25), (58, 14), (60, 2)], "hand": (56, -4), "flames": None,
    "sword": None,
})


class Pen:
    # Draws design-grid coordinates scaled by k, shifted down by oy design units.
    def __init__(self, k=K, oy=0):
        self.k, self.oy = k, oy

    # Points scaled from the design grid.
    def sc(self, pts):
        return [(round(x * self.k), round((y + self.oy) * self.k)) for x, y in pts]

    # One scaled point.
    def at(self, pt):
        return self.sc([pt])[0]

    # Scaled polygon.
    def poly(self, img, pts, key):
        poly(img, self.sc(pts), key)

    # Scaled polyline with a scaled width.
    def line(self, img, pts, key, width=1):
        line(img, self.sc(pts), key, max(1, round(width * self.k)) if width > 1 else 1)

    # A limb: a thick polyline with a narrower end segment.
    def limb(self, img, pts, key, width, end_width=None):
        self.line(img, pts[:-1], key, width)
        self.line(img, pts[-2:], key, end_width or width)


# The hero in red-figure facing right in a pose, drawn back to front with each part inked: cloak, legs, sword arm,
# chiton, head, the forward arm, and the three flames over its hand when the pose has them.
def hero(pose=STRIDE, k=K, oy=0, w=124, h=146, cloak="R1"):
    pen = Pen(k, oy)
    out = blank(w, h)
    layer = blank(w, h)
    pen.poly(layer, [(37, 20), (30, 22), (22, 36), (10, 62), (6, 70), (18, 66), (26, 60), (34, 44), (40, 26)], cloak)
    pen.line(layer, [(30, 28), (20, 50), (13, 64)], "K0")
    pen.line(layer, [(34, 32), (26, 52), (21, 62)], "K0")
    pen.line(layer, [(37, 36), (31, 52)], "K0")
    inked(out, layer)

    for side in ("back", "front"):
        if side == "front":
            layer = blank(w, h)
            if pose["sword"]:
                pen.poly(layer, pose["sword"], "C2")
                pen.line(layer, pose["sword_ridge"], "K0")
                pen.line(layer, pose["guard"], "K0", 2)
            pen.limb(layer, pose["back_arm"], "C1", 6, 5)
            put(layer, seed.sprite(FIST), *pen.at(pose["fist"]))
            inked(out, layer)
        layer = blank(w, h)
        pen.limb(layer, pose[side + "_leg"], "C1", 8, 6)
        pen.line(layer, pose[side + "_shin"], "C2", 4)
        pen.line(layer, pose[side + "_knee"], "K0")
        put(layer, seed.sprite(FOOT), *pen.at(pose[side + "_foot"]))
        inked(out, layer)

    layer = blank(w, h)
    pen.poly(layer, [(34, 21), (52, 21), (53, 34), (50, 46), (58, 66), (28, 66), (35, 46), (33, 34)], "W0")
    for x0 in (40, 44, 48):
        pen.line(layer, [(x0, 24), (x0, 42)], "K0")
    for x0, x1 in ((38, 34), (43, 42), (48, 50), (53, 55)):
        pen.line(layer, [(x0, 48), (x1, 61)], "K0")
    pen.line(layer, [(34, 45), (51, 45)], "K0", 2)
    pen.line(layer, [(29, 62), (57, 62)], "K0")
    x0, y0 = pen.at((30, 64))
    pattern(layer, HEM, x0, y0, round(27 * k), 2, "K0")
    inked(out, layer)

    head = blank(w, h)
    rows = HEAD if k >= 1.1 else HEAD_SMALL
    hx, hy = pen.at((32, 2)) if k >= 1.1 else pen.at((33, 2))
    put(head, grid(rows), hx, hy)
    inked(out, head)

    layer = blank(w, h)
    pen.limb(layer, pose["front_arm"], "C1", 6, 5)
    put(layer, seed.sprite(HAND_UP), *pen.at(pose["hand"]))
    inked(out, layer)
    if pose["flames"]:
        fx, fy = pen.at(pose["flames"])
        for i, name in enumerate(FLAME_ORDER):
            flame = blank(w, h)
            put(flame, seed.sprite(seed.FLAME_ICON, seed.FLAMES[name]), fx + i * 11, fy + (0 if i == 1 else 8))
            inked(out, flame)
    return out


# The title's striding hero.
def stride():
    return hero(STRIDE)


LYING_W, LYING_H = 124, 38


# The hero laid out for burial, head left and face up, in red-figure: chiton, arm along his side, greaved legs.
def lying(k=K):
    pen = Pen(k)
    out = blank(round(LYING_W * k), round(LYING_H * k))
    w, h = out.size
    layer = blank(w, h)
    pen.limb(layer, [(64, 29), (90, 30), (110, 30)], "C1", 7, 6)
    pen.line(layer, [(90, 30), (108, 30)], "C2", 4)
    pen.line(layer, [(86, 27), (86, 33)], "K0")
    put(layer, seed.sprite(FOOT).transpose(Image.Transpose.ROTATE_90), *pen.at((109, 20)))
    inked(out, layer)
    layer = blank(w, h)
    pen.poly(layer, [(19, 21), (58, 23), (66, 24), (66, 34), (19, 34)], "W0")
    for y in (25, 28, 31):
        pen.line(layer, [(22, y), (44, y)], "K0")
    pen.line(layer, [(44, 23), (44, 34)], "K0", 2)
    pen.line(layer, [(62, 24), (62, 34)], "K0")
    pen.line(layer, [(48, 26), (60, 26)], "K0")
    pen.line(layer, [(48, 30), (60, 30)], "K0")
    inked(out, layer)
    head = blank(w, h)
    rows, at = (HEAD, (2, 15)) if k >= 1.1 else (HEAD_SMALL, (3, 18))
    put(head, grid(rows).transpose(Image.Transpose.ROTATE_90), *pen.at(at))
    inked(out, head)
    layer = blank(w, h)
    pen.limb(layer, [(22, 25), (36, 29), (48, 29)], "C1", 5, 4)
    put(layer, seed.sprite(FIST), *pen.at((47, 27)))
    inked(out, layer)
    return out
