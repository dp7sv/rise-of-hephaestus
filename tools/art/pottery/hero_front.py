from . import hero_kit as K
from .hero_kit import Part

FIG_X = 12
FIG_Y = 8
AXIS = 11.5

HEAD = Part([
    ".........RRRRRR.........",
    "........RRRRRRRR........",
    ".......RRRRRRRRRR.......",
    ".......kkkkkkkkkk.......",
    ".......hcccccccch.......",
    ".......hckkcckkch.......",
    ".......hcccccccch.......",
    ".......hhckkkkchh.......",
    ".......hhhhhhhhhh.......",
    "........hhchhchh........",
    ".........hhhhhh.........",
    "..........hhhh..........",
], 0, 0)

HEAD_JOY = Part([
    ".........RRRRRR.........",
    "........RRRRRRRR........",
    ".......RRRRRRRRRR.......",
    ".......kkkkkkkkkk.......",
    ".......hcccccccch.......",
    ".......hckkcckkch.......",
    ".......hcccccccch.......",
    ".......hhckkkkchh.......",
    ".......hhckkkkchh.......",
    "........hhchhchh........",
    ".........hhhhhh.........",
    "..........hhhh..........",
], 0, 0)

TORSO = Part([
    ".....ccccccccccwwww.....",
    ".....ccccccccckwwww.....",
    ".....cccccccckwwwww.....",
    ".....ccccccckwwwwww.....",
    ".....ckkkcckwwwwwww.....",
    ".....ccccckwwwwwwww.....",
    ".....cccckwwwwwkwww.....",
    ".....RRRRRRRRRRRRRR.....",
    ".....wwwkwwwwwwkwww.....",
    "....wwwkwwwwwwwwkwww....",
    "....wwkwwwwwwwwwwkww....",
    "....RRRRRRRRRRRRRRRR....",
], 0, 11)

ARM_L = {
    "carry": Part([".cc..", "ccc..", "ccc..", "ccccc", "cccc.", ".cc.."], 2, 11, True),
    "up": Part(["ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc", ".cc"], 2, 2, True),
    "raise": Part(["..cc", "..cc", ".ccc", ".ccc", "ccc.", "ccc.", "ccc.", "ccc.", ".cc."], 2, 3, True),
    "smite": Part([".cc..", "ccc..", "cccc.", ".cccc", "..ccc", "..ccc"], 2, 11, True),
}
ARM_R = {
    "hang": Part(["cc.", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc"], 19, 11, True),
    "fwd": Part([".cc.", ".ccc", ".ccc", ".ccc", "ccc.", "ccc.", "ccc.", "ccc."], 18, 11, True),
    "back": Part(["cc..", "ccc.", "ccc.", "ccc.", "ccc.", ".ccc", ".ccc", ".ccc", ".ccc", ".ccc"], 19, 11, True),
    "wind": Part(["cc..", "ccc.", "ccc.", "cccc", ".ccc", ".ccc", ".ccc"], 19, 5, True),
    "reach": Part(["cc...", "ccc..", ".ccc.", ".cccc", "..ccc", "...cc"], 19, 11, True),
    "up": Part(["ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "cc."], 19, 2, True),
}
HAND_L = {"carry": (6, 13), "raise": (4, 3), "smite": (6, 16)}
FIST = Part(["cc", "cc"], 0, 0, True)

LEG_GOOD = Part(["cccc", "cccc", "cccc", "cccc", "cccc", "cccc", "cccc", ".cc.", "cccc", "cccc"], 7, 21)
LEG_LAME = Part(["cccc..", "cccc..", "cccc..", "cccc..", "cccc..", "cccc..", "cccc..", ".cc...", "ccccc.",
                 "cccccc"], 13, 21)

SEAT_LEGS = Part([
    ".....wwkwwwwwwwwkww.....",
    ".....RRRRRRRRRRRRRR.....",
    ".......cccc..cccc.......",
    ".......cccc..cccc.......",
    ".......cccc..cccc.......",
    ".......cccc..cccc.......",
    ".......cccc..cccccc.....",
], 0, 23)
SEAT_DY = 4
WHEEL_X = (0, 19)
WHEEL_Y = 22
HUB = (2, 26)

HAMMER = {
    "carry": Part([
        "kkkkk...",
        "kwwwk...",
        "kCCCk...",
        "kCCCk...",
        "kCCCk...",
        "kwwwk...",
        "kkkkk...",
        "...bb...",
        "....bb..",
        ".....b..",
    ], -5, -10),
    "raise": Part(["kkkkkkk", "kwCCCwk", "kwCCCwk", "kwCCCwk", "kkkbkkk", "...b...", "...b...",
                   "...b...", "...b..."], -3, -9),
    "smite": Part(["...b...", "...b...", "...b...", "...b...", "kkkkkkk", "kwwwwwk", "kCCCCCk",
                   "kCCCCCk", "kCCCCCk", "kkkkkkk"], -3, 1),
}


# Front figure parts: body offset (dx, dy), leg lifts (good, lame), arm poses (hammer arm, free arm), extras.
def body(dx=0, dy=0, legs=(0, 0), arms=("carry", "hang"), head=HEAD, hammer=True, extra=()):
    parts = [LEG_GOOD.at(0, -legs[0]), LEG_LAME.at(0, -legs[1]), TORSO.at(dx, dy)]
    hx, hy = HAND_L.get(arms[0], (0, 0))
    ham = hammer and arms[0] in HAMMER
    if ham and arms[0] == "carry":
        parts.append(HAMMER["carry"].at(hx + dx, hy + dy))
    parts += [head.at(dx, dy), *extra, ARM_L[arms[0]].at(dx, dy), ARM_R[arms[1]].at(dx, dy)]
    if ham and arms[0] != "carry":
        parts.append(HAMMER[arms[0]].at(hx + dx, hy + dy))
    if ham:
        parts.append(FIST.at(hx + dx, hy + dy))
    return parts


# Frame grid from front parts with overlays (rows, x, y) in figure coordinates.
def frame(parts, overlays=()):
    return K.hero_frame(parts, FIG_X, FIG_Y, [(r, FIG_X + x, FIG_Y + y) for r, x, y in overlays])


# Front-facing frames (down): idle 2, walk 4, cast 2, slash 2.
def frames():
    from . import hero_side as S
    idle = [body(), body(dy=1)]
    walk = [body(legs=(0, 2), arms=("carry", "fwd")),
            body(dy=-1, legs=(0, 1)),
            body(dx=1, dy=1, legs=(3, 0), arms=("carry", "back")),
            body(legs=(1, 0))]
    cast = [frame(body(arms=("carry", "wind")), [(S.EMBER, 21, 3)]),
            frame(body(dy=1, legs=(0, 1), arms=("carry", "reach")), [(S.SPARK, 19, 13)])]
    slash = [frame(body(dy=-1, arms=("raise", "back"))),
             frame(body(dy=2, legs=(0, 0), arms=("smite", "back")))]
    return {
        "idle": [frame(f) for f in idle],
        "walk": [frame(f) for f in walk],
        "cast": cast,
        "slash": slash,
        "dash": [dash(K.WING_UP, K.WING_UP_HUB), dash(K.WING_FOLD, K.WING_FOLD_HUB, (2, -4))],
    }


# Seated on the winged chair rushing toward the viewer: wheels at both sides, a wing on each hub.
def dash(wing, hub, nudge=(0, 0)):
    wheels = [K.WHEEL_EDGE.at(x, WHEEL_Y) for x in WHEEL_X]
    wings = K.wing_pair(wing, hub, HUB[0] + nudge[0], HUB[1] + nudge[1], AXIS)
    seated = [Part(TORSO.rows[:8], 0, 11).at(0, SEAT_DY)] + body(dy=SEAT_DY)[3:]
    return frame(wings + wheels + [SEAT_LEGS] + seated)


# Item get: facing down, both arms raised overhead, beaming.
def itemget():
    return frame(body(arms=("up", "up"), head=HEAD_JOY, hammer=False))
