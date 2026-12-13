import math
import random

from . import props_kit as kit
from .props_kit import black_figure, canvas, contour, ellipse, line, poly, rect

BUSH_W, BUSH_H = 80, 64
BUSH_LOBES = [
    (13, 50, 8), (26, 52, 8), (40, 52, 8), (54, 52, 8), (67, 50, 8),
    (10, 38, 7), (70, 38, 7), (12, 27, 7), (68, 27, 7),
    (22, 20, 10), (40, 15, 12), (58, 20, 10), (30, 10, 7), (50, 10, 7),
]
BUSH_CORE = (10, 22, 70, 56)
BUSH_LEAF_R, BUSH_LEAF_STEP = 5, 10


PINE_W, PINE_H = 64, 104
PINE_TOP, PINE_BOTTOM, PINE_TIER_STEP, PINE_NOTCH, PINE_HALF = 2, 87, 7, 5, 17
PINE_MOUND = (14, 88, 50, 100)
PINE_EARTH = ["X...", "....", "..X.", "...."]
PINE_ROOT_LINES = [((29, 95), (24, 97), (20, 97)), ((35, 95), (40, 97), (44, 97)), ((32, 96), (32, 98))]

TRUNK_W, TRUNK_H = 32, 44
OLIVE_LEAF = [
    "..ll",
    "lll.",
    "ll..",
]
SHOOT = [((9, 16), (7, 10), (8, 3)), ((7, 11), (3, 7))]
SHOOT_LEAVES = [((8, 1), False), ((3, 4), True), ((9, 6), False), ((1, 8), True), ((9, 10), False)]

ROCK_W, ROCK_H = 40, 32
ROCK_OUTLINE = [(4, 24), (5, 15), (10, 8), (19, 5), (28, 6), (35, 11), (36, 20), (34, 27), (28, 29), (9, 29)]
ROCK_TOP = [(9, 10), (19, 6), (28, 7), (32, 12), (23, 16), (11, 16)]
ROCK_SHADE = [(23, 16), (32, 12), (35, 11), (36, 20), (34, 27), (28, 29), (26, 22)]
ROCK_FACETS = [[(23, 16), (26, 22), (28, 29)], [(11, 16), (8, 22), (9, 28)], [(17, 21), (15, 25)]]
ROCK_KEYS = {
    "hades": ("C0", "C1", "C0"),
    "ocean": ("S2", "W0", "S1"),
    "forest": ("V2", "W1", "V1"),
    "olympus": ("W1", "W0", "W1"),
}
ROCK_HATCH = ["..X", ".X.", "X.."]
BASALT = ("R0", "C0", "K1")
CRACK = [(14, 12), (16, 16), (14, 19), (17, 23), (16, 26), (19, 29)]
CRACK_BRANCH = [(16, 16), (20, 18), (22, 17)]


# Union mask of discs and a rectangle as a K0 image.
def lobes(w, h, discs, core):
    img = canvas(w, h)
    rect(img, core[0], core[1], core[2] - core[0], core[3] - core[1], "K0")
    for cx, cy, r in discs:
        ellipse(img, (cx - r, cy - r, cx + r, cy + r), "K0")
    return img


# Leaf clusters on a jittered lattice wherever the shape mask is solid, drawn top to bottom so lower ones
# overlap upper ones; each is a disc in its key ringed in K0 with a leaf vein. Returns the new image.
def clusters(shape, r, step, seed, keys=("V1",)):
    rng = random.Random(seed)
    img = canvas(shape.width, shape.height)
    n = 0
    for j, y in enumerate(range(0, shape.height, step - 2)):
        for x in range(-(j % 2) * step // 2, shape.width, step):
            cx, cy = x + rng.randint(-1, 1), y + rng.randint(-1, 0)
            if kit.key_at(shape, cx, cy) is None:
                continue
            leaf = [(cx, cy - r - 2), (cx + r, cy - 1), (cx + r - 1, cy + r - 1), (cx, cy + r),
                    (cx - r + 1, cy + r - 1), (cx - r, cy - 1)]
            poly(img, leaf, keys[n % len(keys)])
            line(img, leaf + [leaf[0]], "K0")
            line(img, [(cx, cy + r - 1), (cx, cy - r + 1)], "K0")
            n += 1
    return img


# Dense thicket: overlapping olive leaf clusters over a black lobed mass, with a clay contour.
def bush():
    shape = lobes(BUSH_W, BUSH_H, BUSH_LOBES, BUSH_CORE)
    leaves = clusters(shape, BUSH_LEAF_R, BUSH_LEAF_STEP, 4)
    img = shape.copy()
    img.paste(leaves, (0, 0), leaves)
    return kit.checked([black_figure(img)], "prop.bush")


# Half width of the cypress crown at height y: a flame that swells low and rounds off at the bottom.
def crown_half(y):
    t = (y - PINE_TOP) / (PINE_BOTTOM - PINE_TOP)
    if t < 0 or t > 1:
        return -1
    return PINE_HALF * math.sin(t * math.pi * 0.62) ** 1.4 * min(1.0, (1 - t) * 3.5) ** 0.6


# Cypress: a flame-shaped olive crown with stacked K0 chevrons, over a black trunk and root mound.
def pine():
    roots = canvas(PINE_W, PINE_H)
    ellipse(roots, PINE_MOUND, "C0", "K0")
    kit.pattern_on(roots, PINE_EARTH, ("C0",), "K1")
    stem = canvas(PINE_W, PINE_H)
    rect(stem, 29, 82, 7, 14, "K0")
    for pts in PINE_ROOT_LINES:
        line(stem, pts, "K0")
    stem = contour(stem, "C1")
    roots.paste(stem, (0, 0), stem)
    crown = canvas(PINE_W, PINE_H)
    cx = PINE_W / 2
    for y in range(PINE_TOP, PINE_BOTTOM + 1):
        hw = crown_half(y)
        if hw >= 0.5:
            rect(crown, round(cx - hw), y, round(2 * hw), 1, "V1")
    for y in range(PINE_TOP + 6, PINE_BOTTOM - 2, PINE_TIER_STEP):
        hw = crown_half(y + PINE_NOTCH)
        line(crown, [(cx - hw + 1, y + PINE_NOTCH), (cx - 0.5, y), (cx + hw - 2, y + PINE_NOTCH)], "K0")
    crown = contour(crown, "C1")
    img = roots
    img.paste(crown, (0, 0), crown)
    return kit.checked([contour(img, "K0")], "prop.pine")


# Olive stump: a gnarled black trunk with clay bark lines, a cut top showing rings and a fresh shoot.
def trunk():
    img = canvas(TRUNK_W, TRUNK_H)
    poly(img, [(6, 41), (9, 36), (9, 22), (8, 17), (24, 17), (23, 22), (23, 36), (26, 41)], "K0")
    poly(img, [(4, 41), (9, 37), (12, 41)], "K0")
    poly(img, [(20, 41), (24, 37), (28, 41)], "K0")
    for pts in ([(12, 23), (11, 29), (13, 34), (12, 39)], [(17, 24), (19, 30), (18, 36)], [(21, 22), (20, 27)]):
        line(img, pts, "C1")
    ellipse(img, (7, 13, 25, 21), "K0")
    ellipse(img, (8, 14, 24, 20), "C2")
    ellipse(img, (11, 15, 21, 19), None, "C0")
    rect(img, 15, 17, 2, 1, "C0")
    shoot = canvas(TRUNK_W, TRUNK_H)
    for pts in SHOOT:
        line(shoot, pts, "K0")
    for (lx, ly), flip in SHOOT_LEAVES:
        kit.stamp(shoot, OLIVE_LEAF, lx, ly, {"l": "V2"}, flip=flip)
    img.paste(shoot, (0, 0), shoot)
    img = contour(contour(img, "C1"), "K0")
    return kit.checked([img], "prop.trunk")


# One boulder in the given fill, top and shade colours: flat fill, a light top facet, a shade facet and hard facet lines.
def rock(keys):
    fill, top, shade = keys
    img = canvas(ROCK_W, ROCK_H)
    poly(img, ROCK_OUTLINE, fill)
    side = canvas(ROCK_W, ROCK_H)
    poly(side, ROCK_SHADE, shade)
    kit.pattern_on(side, ROCK_HATCH, (shade,), "K0")
    img.paste(side, (0, 0), side)
    poly(img, ROCK_TOP, top)
    line(img, ROCK_TOP + [ROCK_TOP[0]], "K0")
    for pts in ROCK_FACETS:
        line(img, pts, "K0")
    img = contour(img, "K0")
    return img


# Etna: a basalt boulder split by a thin glowing crack, molten gold with a bright core.
def basalt():
    img = rock(BASALT)
    for pts in (CRACK, CRACK_BRANCH):
        line(img, [(x + 1, y) for x, y in pts], "F0")
        line(img, pts, "F1")
    return img


# The boulders in the game's area order (Sea, Lemnos, Etna, Road, Olympus).
def rocks():
    keys = ROCK_KEYS
    return kit.checked([rock(keys["ocean"]), rock(keys["hades"]), basalt(), rock(keys["forest"]),
                        rock(keys["olympus"])], "prop.rock")


