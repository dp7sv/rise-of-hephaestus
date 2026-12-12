from . import hero_front as F
from .hero_kit import Part

AXIS = F.AXIS

HEAD = Part([
    ".........hhhhhh.........",
    "........hhhhhhhh........",
    ".......hwwwwwwwwh.......",
    ".......hhhhhhhhhh.......",
    ".......hhhhhhhhhh.......",
    ".......hhhhhhhhhh.......",
    "........hchchchh........",
    "..........cccc..........",
], 0, 1)

CHITON = Part([
    "......wwwwwwwwwwww......",
    ".......wwwwwwwwww.......",
    ".......wwwwwwwwww.......",
    ".......wwwwwwwwww.......",
    ".......wwwwwwwwww.......",
    ".......wwwwwwwwww.......",
    ".......kkkkkkkkkk.......",
    ".......wwkwwwwkww.......",
    "......wwwkwwwwkwww......",
    "......wwkwwwwwwkww......",
    ".....wwwkwwwwwwkwww.....",
    ".....kkkkkkkkkkkkkk.....",
], 0, 9)

CLOAK = Part([
    "......RRRRRRRRRRRR......",
    ".....RRRRRRRRRRRRRR.....",
    ".....RRRrRRRRRRrRRR.....",
    ".....RRRrRRRRRRrRRR.....",
    ".....RRrRRRrrRRRrRR.....",
    ".....RRrRRRrrRRRrRR.....",
    ".....RRrRRrRRrRRrRR.....",
    "....RRrRRRrRRrRRRrRR....",
    "....RRrRRRrRRrRRRrRR....",
    "....RrRRRrRRRRrRRRrR....",
    "....RrRRRrRRRRrRRRrR....",
    "....RrRRrRRRRRRrRRrR....",
    "....kkkkkkkkkkkkkkkk....",
    "....RwRwRwRwRwRwRwRw....",
    "....kkkkkkkkkkkkkkkk....",
], 0, 9)

LEG_L = Part(["ccc", "ccc", "ccc", "ccc", "CCC", "CCC", "CCC", "CCC", "ccc", "ccc", "ccc"], 8, 20)
LEG_R = LEG_L.mirror(AXIS)
ARM_L = F.ARM_L.at(-1, 0)
ARM_R = ARM_L.mirror(AXIS)
ARM_UP_R = F.ARM_UP_R.at(1, 0)


# Back figure parts; dy moves the upper body, legs lifts each leg, arms moves each arm.
def body(dy=0, legs=(0, 0), arms=(0, 0), arm_l=None, arm_r=None, extra=()):
    al = arm_l if arm_l is not None else ARM_L.at(0, dy + arms[0])
    ar = arm_r if arm_r is not None else ARM_R.at(0, dy + arms[1])
    return [LEG_L.at(0, legs[0]), LEG_R.at(0, legs[1]), CHITON.at(0, dy), CLOAK.at(0, dy),
            HEAD.at(0, dy), *extra, al, ar]


# Back-facing frames (up): idle 2, walk 4, cast 2, slash 2.
def frames():
    from . import hero as H
    from . import hero_side as S
    fr = F.frame
    idle = [body(), body(1)]
    walk = [body(0, (-2, 0), (1, -1)), body(-1, (-1, 0)), body(0, (0, -2), (-1, 1)), body(-1, (0, -1))]
    cast = [fr(body(arm_r=ARM_R.at(1, -1))),
            fr(body(arm_r=ARM_UP_R), (S.SPARK, S.SPARK_R, 18, -2))]
    slash = [fr(body(arm_r=ARM_R.at(1, 0), extra=[H.sword(19, 18, 1, 1, 8)])),
             fr(body(arm_r=ARM_UP_R, extra=[H.sword(18, 1, 0, -1, 8)]))]
    return {
        "idle": [fr(f) for f in idle],
        "walk": [fr(f) for f in walk],
        "cast": cast,
        "slash": slash,
    }
