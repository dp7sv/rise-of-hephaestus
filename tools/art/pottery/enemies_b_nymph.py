import math

from . import enemies_b_kit as kit

W, H = 32, 44
CAST_H, CAST_PAD = 48, 4
BODY_AT = (7, 4)

UPPER = [
    ".......cccc......",
    "......ckkkkc.....",
    ".....ckkkkkkk....",
    "....ckkRRRRRRk...",
    "...ckkkkwwwwwwk..",
    "...ckkkwwwwkkwk..",
    "...ckkkwwwwwwwwk.",
    "....ckkwwwwwwwk..",
    "....ckkkwwwwkk...",
    ".....ckkkwwwk....",
    ".....ckkkwwk.....",
    ".....ckkRRRRRk...",
    "....ckkRRRRRRRk..",
    "....ckRRkRRRRwwk.",
    "....ckRRkRRRkwwwk",
    ".....kRRRkRRkkwwk",
    ".....kRRRkRRk.kk.",
    ".....kwkwkwkwk...",
    ".....kRRkRRkRk...",
    "....kRRRkRRkRRk..",
    "....kRRkRRRkRRk..",
]

UPPER_CAST = [
    ".......cccc......",
    "......ckkkkc.....",
    ".....ckkkkkkk....",
    "....ckkRRRRRRk...",
    "...ckkkkwwwwwwk..",
    "...ckkkwwwwkkwk..",
    "...ckkkwwwwwwwwk.",
    "....ckkwwwwwwwk..",
    "....ckkkwwwwkk...",
    ".....ckkkwwwk....",
    ".....ckkkwwk.....",
    ".....ckkRRRRRk...",
    "....ckkRRRRRRRk..",
    "....ckRRkRRRRRk..",
    "....ckRRkRRRRRk..",
    ".....kRRRkRRRk...",
    ".....kRRRkRRRk...",
    ".....kwkwkwkwk...",
    ".....kRRkRRkRk...",
    "....kRRRkRRkRRk..",
    "....kRRkRRRkRRk..",
]

LOBES = [
    [(16, 27, 5), (10, 31, 5), (22, 31, 5), (16, 34, 5), (13, 38, 3), (9, 40, 1)],
    [(16, 27, 5), (10, 30, 5), (22, 32, 5), (16, 34, 5), (14, 38, 3), (11, 41, 1)],
]
VOLUTES = [[(10, 31, 1, 0.0), (22, 31, -1, 0.0)], [(10, 30, 1, 1.2), (22, 32, -1, 1.2)]]
SHADE_Y = 35
SPIRAL_TURNS = 1.6
ARM = [(20, 16), (26, 11), (26, 5)]
ARM_BACK = [(16, 16), (13, 10), (17, 3)]
ORB_AT = (22, 1)


# Cloud skirt: slip lobes with a cream-grey lower band and two vase-style volutes.
def _cloud(frame, oy):
    img = kit.new(W, H + CAST_PAD)
    for x, y, r in LOBES[frame]:
        kit.disc(img, x, y + oy, r, "W0")
    for y in range(SHADE_Y + oy, img.height):
        for x in range(W):
            if kit.key_at(img, x, y) == "W0":
                kit.dot(img, x, y, "W1")
    for cx, cy, d, rot in VOLUTES[frame]:
        pts = []
        steps = 40
        for i in range(steps + 1):
            t = i / steps
            a = rot + d * t * SPIRAL_TURNS * 2 * math.pi
            r = 0.6 + t * 4.2
            pts.append((cx + math.cos(a) * r * d, cy + oy + math.sin(a) * r))
        kit.line(img, pts, "K0")
    return img


# Idle frame: the cloud turns its volutes and the upper body bobs one pixel.
def idle(phase):
    img = kit.new(W, H)
    img = kit.put(img, kit.g(UPPER), BODY_AT[0], BODY_AT[1] + phase)
    img = kit.put(img, _cloud(phase, 0).crop((0, 0, W, H)))
    return kit.contour(img)


# Bright orb: black ring, frost blue, pale blue, slip core; size 0 small, 1 large.
def _orb(img, cx, cy, size):
    r = 3 if size == 0 else 4
    kit.disc(img, cx, cy, r, "L0")
    kit.disc(img, cx, cy, r - 1, "L1")
    kit.disc(img, cx, cy, r - 2, "W0")


# A raised slip arm along a shoulder-elbow-hand polyline, outlined in black.
def _arm(pts, oy):
    img = kit.new(W, CAST_H)
    p = [(x, y + oy) for x, y in pts]
    kit.line(img, p, "W0")
    kit.line(img, [(x + 1, y) for x, y in p], "W0")
    return kit.contour(img)


# Cast frame: both arms raised around an orb that grows from small to large.
def cast(phase):
    oy = CAST_PAD
    img = kit.new(W, CAST_H)
    img = kit.put(img, _arm(ARM_BACK, oy))
    img = kit.put(img, kit.g(UPPER_CAST), BODY_AT[0], BODY_AT[1] + oy)
    img = kit.put(img, _cloud(phase, oy))
    img = kit.put(img, _arm(ARM, oy))
    _orb(img, ORB_AT[0], ORB_AT[1] + oy - phase, phase)
    return kit.contour(img)
