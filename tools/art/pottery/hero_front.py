from . import hero_kit as K
from .hero_kit import Part

AXIS = 11.5
FIG_X = 12
FIG_Y = 8

HEAD = Part([
    ".........hhhhhh.........",
    "........hhhhhhhh........",
    ".......hwwwwwwwwh.......",
    ".......hhcccccchh.......",
    ".......hckkcckkch.......",
    ".......hcccccccch.......",
    "........hcckkcch........",
    "..........cccc..........",
], 0, 1)

HEAD_JOY = Part([
    ".........hhhhhh.........",
    "........hhhhhhhh........",
    ".......hwwwwwwwwh.......",
    ".......hhcccccchh.......",
    ".......hckkcckkch.......",
    ".......hcccccccch.......",
    "........hckkkkch........",
    "..........cccc..........",
], 0, 1)

CHITON = Part([
    "......RRwwwccwwwRR......",
    ".......wwwkccwwww.......",
    ".......wwwwkkwwww.......",
    ".......wwwwwwwwww.......",
    ".......wwwwwwwwww.......",
    ".......wwwwwwwwww.......",
    ".......kkkkkkkkkk.......",
    ".......wwkwwwwkww.......",
    "......wwwkwwwwkwww......",
    "......wwkwwkwwwkww......",
    ".....wwwkwwkwwwkwww.....",
    ".....kkkkkkkkkkkkkk.....",
], 0, 9)

CLOAK = Part([
    ".....RRRRRRRRRRRRRR.....",
    "....RRRRRRRRRRRRRRRR....",
    "...RRRRRRRRRRRRRRRRRR...",
    "...RrRRRRRRRRRRRRRRrR...",
    "...RrRRRRRRRRRRRRRRrR...",
    "...RrRRRRRRRRRRRRRRrR...",
    "...RrRRRRRRRRRRRRRRrR...",
    "...RrRRRRRRRRRRRRRRrR...",
    "...RrRRRRRRRRRRRRRRrR...",
    "...RrRRRRRRRRRRRRRRrR...",
    "...RrRRRRRRRRRRRRRRrR...",
    "...Rr..............rR...",
], 0, 9)

ARM_L = Part([
    "cc",
    "cc",
    "cc",
    "cc",
    "cc",
    "cc",
    "cc",
    "cc",
    "cc",
], 5, 10, True)
ARM_R = ARM_L.mirror(AXIS)

ARM_UP_L = Part([
    "cc",
    "cc",
    "cc",
    "cc",
    "cc",
    "cc",
    "cc",
    "cc",
    "cc",
], 5, 1, True)
ARM_UP_R = ARM_UP_L.mirror(AXIS)

ARM_REACH_L = Part([
    "cc...",
    "cc...",
    ".cc..",
    ".ccc.",
    "..ccc",
    "...cc",
], 5, 10, True)

ARM_SWING_R = Part([
    "....cc",
    "...cc.",
    "..cc..",
    ".cc...",
    "cc....",
    "cc....",
], 12, 10, True)

LEG_L = Part([".ccc", ".ccc", ".ccc", ".ccc", ".CCC", ".CCC", ".CCC", ".CCC", ".ccc", ".ccc", "cccc"], 7, 20)
LEG_R = LEG_L.mirror(AXIS)


# Front figure parts; dy moves the upper body, legs lifts each leg, arms moves each arm.
def body(dy=0, legs=(0, 0), arms=(0, 0), arm_l=None, arm_r=None, head=HEAD, extra=()):
    al = arm_l if arm_l is not None else ARM_L.at(0, dy + arms[0])
    ar = arm_r if arm_r is not None else ARM_R.at(0, dy + arms[1])
    return [CLOAK.at(0, dy), LEG_L.at(0, legs[0]), LEG_R.at(0, legs[1]), CHITON.at(0, dy),
            head.at(0, dy), *extra, al, ar]


# Frame grid from parts with an optional spark (rows, radius, x, y) in figure coordinates.
def frame(parts, spark=None):
    g = K.figure(parts, FIG_X, FIG_Y)
    if spark:
        rows, r, x, y = spark
        g = K.overlay(g, rows, FIG_X + x - r, FIG_Y + y - r)
    return g


# Front-facing frames (down): idle 2, walk 4, cast 2, slash 2.
def frames():
    from . import hero as H
    from . import hero_side as S
    idle = [body(), body(1)]
    walk = [body(0, (-2, 0), (1, -1)), body(-1, (-1, 0)), body(0, (0, -2), (-1, 1)), body(-1, (0, -1))]
    cast = [frame(body(arm_l=ARM_UP_L.at(0, 2))),
            frame(body(arm_l=ARM_REACH_L), (S.SPARK, S.SPARK_R, 9, 17))]
    slash = [frame(body(arm_l=ARM_UP_L.at(0, 2), extra=[H.sword(5, 2, -1, -1, 8)])),
             frame(body(arm_r=ARM_SWING_R, extra=[H.sword(12, 15, -1, 1, 10)]))]
    return {
        "idle": [frame(f) for f in idle],
        "walk": [frame(f) for f in walk],
        "cast": cast,
        "slash": slash,
    }


# Item get: facing down, both arms raised overhead, beaming.
def itemget():
    return frame(body(arm_l=ARM_UP_L, arm_r=ARM_UP_R, head=HEAD_JOY))
