import math

from PIL import Image

from .palette import rgba
from .ui_kit import blank, grid, inked, line, poly, put

HEAD = [
    "........cccccc..........",
    "......ccRRRRRRcc........",
    ".....cRRRRRRRRRRc.......",
    "....cRRRRRRRRRRRRc......",
    "...cRRRRRRRRRRRRRRc.....",
    "...cRRRRRRRRRRRRRRRc....",
    "..ckkkkkkkkkkkkkkkkkc...",
    "..ckkkkkkcccccccccccc...",
    "..ckkkkkccccccccccccc...",
    "..ckkkkkcccckkkkkcccc...",
    "..ckkkkkccckcccckkccc...",
    "..ckkkkkcckcckkkcccccc..",
    "..ckkkkkckccccccccccccc.",
    "..ckkkkkcckcccccccccccc.",
    "..ckkkkkkcccccccccccc...",
    "..ckkkkkkkkcccccccccc...",
    "..ckkkkkkkkkkkkkkkkcc...",
    "..ckkkkkkkkkkkkkkkkkkc..",
    "...ckkkkkkckkkkkckkkkc..",
    "....ckkkkkkckkkkkckkkc..",
    ".....ckkkkkkckkkkkckc...",
    "......ckkkkkkckkkkkc....",
    ".......ckkkkkkkkkkc.....",
    "........cckkkkkkc.......",
    "..........cckkc.........",
]

HAND = [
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

HAMMER_LEN = 18
HAMMER_THICK = 8

DOTS = ["X...", "....", "..X.", "...."]

STAND = {
    "back_leg": [(40, 60), (37, 82), (35, 102)], "back_knee": [(34, 82), (40, 82)], "back_foot": (38, 103),
    "front_leg": [(49, 60), (56, 82), (59, 102)], "front_knee": [(53, 81), (59, 80)], "front_foot": (62, 103),
    "back_arm": [(36, 27), (30, 40), (28, 52)], "back_hand": (28, 54),
    "front_arm": [(52, 27), (62, 40), (70, 32)], "front_hand": (70, 30),
    "hammer": [(70, 36), (72, 6)],
}

RIDE = dict(STAND, **{
    "back_leg": None, "back_knee": None, "back_foot": None,
    "front_leg": [(44, 58), (62, 60), (60, 86)], "front_knee": [(60, 56), (60, 64)], "front_foot": (64, 87),
    "front_arm": [(52, 27), (60, 42), (68, 34)], "front_hand": (68, 32),
    "hammer": [(68, 38), (66, 8)],
    "back_arm": [(36, 28), (44, 44), (58, 50)], "back_hand": (59, 50), "lame": True,
})

SMITE = dict(STAND, **{
    "front_arm": [(52, 27), (58, 14), (60, 2)], "front_hand": (60, 0),
    "hammer": [(61, 4), (44, -18)],
    "back_arm": [(36, 27), (48, 40), (62, 38)], "back_hand": (63, 38),
})

FALL = dict(STAND, **{
    "back_leg": [(40, 60), (28, 74), (36, 94)], "back_knee": [(28, 70), (33, 76)], "back_foot": (40, 95),
    "front_leg": [(49, 60), (64, 72), (70, 92)], "front_knee": [(60, 70), (66, 74)], "front_foot": (74, 93),
    "back_arm": [(36, 27), (24, 20), (14, 8)], "back_hand": (13, 6),
    "front_arm": [(52, 27), (66, 18), (76, 8)], "front_hand": (77, 6),
    "hammer": None,
})


# Tile a two-symbol pattern over the pixels of img that are exactly palette key on, drawing "X" in fg.
def pattern_on(img, rows, on, fg):
    src, col, ink = img.load(), rgba(on), rgba(fg)
    ph, pw = len(rows), len(rows[0])
    for y in range(img.height):
        for x in range(img.width):
            if src[x, y] == col and rows[y % ph][x % pw] == "X":
                src[x, y] = ink


class Pen:
    # Draws design coordinates rotated by angle degrees about pivot, scaled by k and shifted by (ox, oy) pixels.
    def __init__(self, k=1.0, angle=0, pivot=(45, 56), ox=0, oy=0):
        self.k, self.ox, self.oy, self.pivot = k, ox, oy, pivot
        self.c, self.s = math.cos(math.radians(angle)), math.sin(math.radians(angle))

    # Points transformed from the design grid.
    def sc(self, pts):
        px, py = self.pivot
        out = []
        for x, y in pts:
            dx, dy = x - px, y - py
            rx, ry = px + dx * self.c - dy * self.s, py + dx * self.s + dy * self.c
            out.append((round(rx * self.k + self.ox), round(ry * self.k + self.oy)))
        return out

    # One transformed point.
    def at(self, pt):
        return self.sc([pt])[0]

    # Transformed polygon.
    def poly(self, img, pts, key):
        poly(img, self.sc(pts), key)

    # Transformed polyline with a scaled width.
    def line(self, img, pts, key, width=1):
        line(img, self.sc(pts), key, max(1, round(width * self.k)) if width > 1 else 1)

    # A limb: a thick polyline narrowing on its last segment.
    def limb(self, img, pts, key, width, end_width=None):
        self.line(img, pts[:-1], key, width)
        self.line(img, pts[-2:], key, end_width or width)

    # Smith's hammer: a handle from the hand along pts and a bronze head across its far end, banded in K0.
    def hammer(self, img, pts):
        (x0, y0), (x1, y1) = pts
        L = math.hypot(x1 - x0, y1 - y0)
        fx, fy = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = -fy, fx
        self.line(img, pts, "C0", 3)
        a, t = HAMMER_LEN / 2, HAMMER_THICK / 2
        corner = [(x1 + nx * u * a + fx * v * t, y1 + ny * u * a + fy * v * t) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.poly(img, corner, "C2")
        for u in (-0.6, 0.6):
            self.line(img, [(x1 + nx * u * a - fx * t, y1 + ny * u * a - fy * t),
                            (x1 + nx * u * a + fx * t, y1 + ny * u * a + fy * t)], "K0")

    # A grid part centred on a design point, turned to suit the pen's rotation in quarter turns.
    def part(self, img, rows, pt, turns=None):
        spr = grid(rows)
        if turns is None:
            turns = round(math.degrees(math.atan2(self.s, self.c)) / 90) % 4
        for _ in range(turns):
            spr = spr.transpose(Image.Transpose.ROTATE_270)
        x, y = self.at(pt)
        put(img, spr, x - spr.width // 2, y - spr.height // 2)


# Hephaestus in red-figure facing right in a pose: stocky, bearded, red cap, short one-shouldered tunic with a red
# belt and hem, his smith's hammer, the lame foot turned back when the pose says so; parts drawn back to front, each
# inked so they read against each other.
def hephaestus(pose=STAND, k=1.0, angle=0, w=130, h=150, ox=0, oy=36):
    pen = Pen(k, angle, ox=ox, oy=oy)
    out = blank(w, h)
    layer = blank(w, h)
    pen.limb(layer, pose["back_arm"], "C1", 8, 7)
    pen.part(layer, HAND, pose["back_hand"])
    inked(out, layer)
    if pose["back_leg"]:
        layer = blank(w, h)
        pen.limb(layer, pose["back_leg"], "C1", 10, 8)
        pen.line(layer, pose["back_knee"], "K0")
        pen.part(layer, FOOT, pose["back_foot"])
        inked(out, layer)
    layer = blank(w, h)
    pen.poly(layer, [(30, 22), (58, 22), (60, 34), (55, 48), (35, 48), (29, 34)], "C1")
    pen.line(layer, [(46, 30), (52, 34)], "K0")
    pen.line(layer, [(48, 38), (52, 44)], "K0")
    inked(out, layer)
    layer = blank(w, h)
    skirt = 63 if pose["back_leg"] else 60
    pen.poly(layer, [(29, 24), (37, 22), (50, 40), (55, 48), (59, skirt), (29, skirt), (33, 46), (28, 34)], "W0")
    for x0, x1 in ((36, 34), (41, 40), (46, 47), (51, 54)):
        pen.line(layer, [(x0, 50), (x1, skirt - 3)], "K0")
    pen.line(layer, [(34, 30), (40, 40)], "K0")
    pen.line(layer, [(32, 47), (54, 47)], "R1", 3)
    pen.line(layer, [(30, skirt - 2), (58, skirt - 2)], "R1", 2)
    inked(out, layer)
    layer = blank(w, h)
    pen.limb(layer, pose["front_leg"], "C1", 10, 8)
    pen.line(layer, pose["front_knee"], "K0")
    foot = [r[::-1] for r in FOOT] if pose.get("lame") else FOOT
    fx, fy = pose["front_foot"]
    pen.part(layer, foot, (fx - 10, fy) if pose.get("lame") else (fx, fy))
    inked(out, layer)
    head = blank(w, h)
    pen.part(head, HEAD, (44, 10))
    inked(out, head)
    layer = blank(w, h)
    if pose["hammer"]:
        pen.hammer(layer, pose["hammer"])
    inked(out, layer)
    layer = blank(w, h)
    pen.limb(layer, pose["front_arm"], "C1", 8, 7)
    pen.part(layer, HAND, pose["front_hand"])
    inked(out, layer)
    return out
