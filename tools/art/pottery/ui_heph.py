import math

from .ui_body import FIST, FOOT, FOOT_ANKLE, OPEN, REACH, Pen, inked_head, layer_of
from .ui_kit import blank, grid, inked, put

HEAD = [
    "........RRRRR.........",
    "......RRRRRRRRR.......",
    ".....RRRRRRRRRRR......",
    "....RRRRRRRRRRRRR.....",
    "....RRRRRRRRRRRRRR....",
    "...kkkkkkkkkkkkkkkk...",
    "...kkkkcccccccccccc...",
    "..kkkkkcccccccccccc...",
    "..kkkkccccccckkkkcc...",
    "..kkkkcckkcccckkkccc..",
    "..kkkkckcckccccccccc..",
    "..kkkkkcckcccccccccccc",
    "..kkkkkkckcccccccccccc",
    "..kkkkkkkcccccccccccc.",
    "..kkkkkkkkcccckkkkcc..",
    "..kkkkkkkkkkkkkkkkkc..",
    "...kkkkbkkkkkkkkkkc...",
    "...kkkkkbkkkkbkkkkk...",
    "....kkkkkbkkkkbkkkk...",
    "....kkkkkkbkkkkbkkk...",
    ".....kkkkkkbkkkkbkk...",
    "......kkkkkkbkkkkk....",
    ".......kkkkkkkkkkk....",
    "........kkkkkkkk......",
    "..........kkkk........",
]
HEAD_AT = (44, 13)

HAMMER_HEAD = (16, 7)

STAND = {
    "neck": (44, 24), "pelvis": (44, 60),
    "back_arm": ((36, 28), (31, 42), (30, 54)), "back_hand": (OPEN, 1),
    "front_arm": ((51, 28), (62, 40), (69, 30)), "front_hand": (FIST, 0),
    "back_leg": ((39, 62), (37, 82), (35, 100)), "front_leg": ((49, 62), (55, 82), (58, 100)),
    "hammer": ((69, 33), (71, 6)),
}

RIDE = dict(STAND, **{
    "back_leg": None, "front_leg": ((46, 60), (64, 62), (62, 84)), "lame": True,
    "lap": [(31, 56), (52, 56), (64, 57), (67, 62), (52, 66), (32, 64)],
    "front_arm": ((51, 28), (59, 42), (66, 33)),
    "hammer": ((66, 36), (64, 8)),
    "back_arm": ((36, 28), (44, 43), (57, 47)), "back_hand": (OPEN, 0),
})

SMITE = dict(STAND, **{
    "front_arm": ((51, 28), (61, 18), (59, 6)), "front_hand": (FIST, 3),
    "hammer": ((59, 9), (24, 3)), "hammer_behind": True,
    "back_arm": ((36, 28), (47, 40), (61, 38)), "back_hand": (OPEN, 0),
    "back_leg": ((39, 62), (32, 81), (27, 100)), "front_leg": ((49, 62), (60, 80), (63, 100)),
})

FALL = dict(STAND, **{
    "neck": (52, 28), "pelvis": (35, 58),
    "back_arm": ((44, 30), (42, 16), (44, 3)), "back_hand": (REACH, 3),
    "front_arm": ((59, 34), (70, 26), (80, 18)), "front_hand": (REACH, 0),
    "back_leg": ((30, 58), (14, 62), (2, 76)), "front_leg": ((38, 62), (40, 80), (30, 96)),
    "hammer": None,
})

TORSO = [(-13, 3), (-7, -1), (7, -1), (13, 3), (14, 10), (13, 18), (10, 24), (11, 36), (-10, 36), (-10, 22), (-13, 12)]
CHEST_LINES = [[(-2, 5), (8, 4)], [(2, 12), (8, 14), (10, 12)], [(4, 18), (5, 26)], [(1, 28), (8, 29)]]
TUNIC = [(-14, 2), (-8, -1), (5, 16), (11, 24), (12, 40), (-13, 40), (-11, 24), (-14, 12)]
TUNIC_FOLDS = [[(-6, 4), (0, 14)], [(-7, 27), (-8, 37)], [(-2, 27), (-2, 37)], [(3, 27), (4, 37)], [(8, 27), (10, 37)]]
BELT_Y = 23


# Design point at local (b across, a along) on the body axis from neck to pelvis, scaled to its length.
def body_pt(pose, b, a):
    (nx, ny), (px, py) = pose["neck"], pose["pelvis"]
    L = math.hypot(px - nx, py - ny)
    ux, uy = (px - nx) / L, (py - ny) / L
    s = L / 34
    return (nx + ux * a * s + uy * b, ny + uy * a * s - ux * b)


# Local points mapped onto the body axis.
def body(pose, pts):
    return [body_pt(pose, b, a) for b, a in pts]


# A hand grid at the wrist end of an arm, its wrist anchor on the wrist point.
def hand(pen, img, pose, side):
    rows, turns = pose[side + "_hand"]
    pen.part(img, rows, pose[side + "_arm"][2], turns, anchor=(0, 2))


# A leg with its foot; the lame foot is turned back and points down when the pose says so.
def leg(pen, img, pose, side):
    hip, knee, ankle = pose[side + "_leg"]
    pen.leg(img, hip, knee, ankle)
    rows = FOOT
    if pose.get("lame") and side == "front":
        pen.part(img, rows, ankle, 1, anchor=FOOT_ANKLE)
    else:
        pen.part(img, rows, ankle, anchor=FOOT_ANKLE)


# Hephaestus in red-figure facing right in a pose: stocky, bearded, red cap, short one-shouldered tunic with a red
# belt and hem, his smith's hammer; parts drawn back to front, each inked so they read against each other.
def hephaestus(pose=STAND, k=1.0, w=130, h=150, ox=0, oy=36):
    pen = Pen(k, ox=ox, oy=oy)
    out = blank(w, h)
    layer = layer_of(out)
    pen.arm(layer, *pose["back_arm"])
    hand(pen, layer, pose, "back")
    inked(out, layer)
    if pose["back_leg"]:
        layer = layer_of(out)
        leg(pen, layer, pose, "back")
        inked(out, layer)
    layer = layer_of(out)
    pen.poly(layer, body(pose, TORSO), "C1")
    pen.poly(layer, body(pose, [(-3, -6), (4, -6), (5, 2), (-3, 2)]), "C1")
    for pts in CHEST_LINES:
        pen.line(layer, body(pose, pts), "K0")
    inked(out, layer)
    layer = layer_of(out)
    skirt = 40 if pose["back_leg"] else 35
    tunic = [(b, min(a, skirt)) for b, a in TUNIC]
    pen.poly(layer, body(pose, tunic), "W0")
    for pts in TUNIC_FOLDS:
        pen.line(layer, body(pose, [(b, min(a, skirt - 2)) for b, a in pts]), "K0")
    pen.line(layer, body(pose, [(-10, BELT_Y), (10, BELT_Y)]), "R1", 3)
    pen.line(layer, body(pose, [(-11, skirt - 1), (11, skirt - 1)]), "R1", 2)
    inked(out, layer)
    if pose["front_leg"]:
        layer = layer_of(out)
        leg(pen, layer, pose, "front")
        inked(out, layer)
    if pose.get("lap"):
        layer = layer_of(out)
        lap = pose["lap"]
        pen.poly(layer, lap, "W0")
        pen.line(layer, [lap[-1], lap[-2], lap[-3]], "R1", 2)
        for x in (40, 48, 56):
            pen.line(layer, [(x, 57), (x + 1, 63)], "K0")
        inked(out, layer)
    if pose["hammer"] and pose.get("hammer_behind"):
        layer = layer_of(out)
        pen.hammer(layer, pose["hammer"], *HAMMER_HEAD)
        inked(out, layer)
    head = layer_of(out)
    hx, hy = pen.at(body_pt(pose, HEAD_AT[0] - 44, HEAD_AT[1] - 24))
    g = grid(HEAD)
    put(head, g, hx - g.width // 2, hy - g.height // 2)
    inked_head(out, head)
    if pose["hammer"] and not pose.get("hammer_behind"):
        layer = layer_of(out)
        pen.hammer(layer, pose["hammer"], *HAMMER_HEAD)
        inked(out, layer)
    layer = layer_of(out)
    pen.arm(layer, *pose["front_arm"])
    hand(pen, layer, pose, "front")
    inked(out, layer)
    return out
