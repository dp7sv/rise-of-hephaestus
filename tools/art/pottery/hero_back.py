from . import hero_front as F
from . import hero_kit as K
from .hero_kit import Part

AXIS = F.AXIS

HEAD = Part([
    ".........RRRRRR.........",
    "........RRRRRRRR........",
    ".......RRRRRRRRRR.......",
    ".......RRRRRRRRRR.......",
    ".......kkkkkkkkkk.......",
    ".......hhhhhhhhhh.......",
    "......chhhhhhhhhhc......",
    ".......hhhhhhhhhh.......",
    "........hhhhhhhh........",
    ".........cccccc.........",
], 0, 0)

TORSO = Part([
    ".....wwwwcccccccccc.....",
    ".....wwwwwccccccccc.....",
    ".....wwwwwwkcccccck.....",
    ".....wwwwwwwkccccck.....",
    ".....wwkwwwwwkccckc.....",
    ".....wwkwwwwwwkcccc.....",
    ".....wwkwwwwwwwkccc.....",
    ".....RRRRRRRRRRRRRR.....",
    ".....wwwkwwwwwwkwww.....",
    "....wwwkwwwwwwwwkwww....",
    "....wwkwwwwwwwwwwkww....",
    "....RRRRRRRRRRRRRRRR....",
], 0, 11)

ARM_L = {
    "hang": F.ARM_R["hang"].mirror(AXIS),
    "fwd": F.ARM_R["fwd"].mirror(AXIS),
    "back": F.ARM_R["back"].mirror(AXIS),
    "low": Part(["..cc", ".ccc", ".ccc", "ccc.", "ccc.", "ccc.", "cc..", "cc.."], 1, 11, True),
    "up": Part(["ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc", ".cc"], 2, 1, True),
}
ARM_R = {
    "carry": Part(["cc.", "ccc", "ccc", "ccc", "ccc", ".cc"], 19, 11, True),
    "back": Part(["cc..", "ccc.", "ccc.", "ccc.", ".ccc", ".ccc", ".ccc", ".ccc", ".ccc"], 19, 11, True),
    "up": Part(["ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "ccc", "cc."], 19, 2, True),
}

LEG_GOOD = F.LEG_GOOD.mirror(AXIS)
LEG_LAME = F.LEG_LAME.mirror(AXIS)

HAMMER_CARRY = Part([
    "kkkkk",
    "kwwwk",
    "kCCCk",
    "kCCCk",
    "kCCCk",
    "kCCCk",
    "kwwwk",
    "kkkkk",
], 15, 5)
HAMMER_LOW = Part(["..b..", "..b..", "..b..", "..b..", "..b..", "kkkkk", "kwwwk", "kCCCk", "kCCCk", "kCCCk",
                   "kwwwk", "kkkkk"], 19, 17)
HAMMER_HIGH = Part(["kkkkkkk", "kwCCCwk", "kwCCCwk", "kwCCCwk", "kkkkkkk", "...b...", "...b...", "...b...",
                    "...b..."], 17, -7)
CHAIR_BACK = Part([
    "kkkkkkkkkkkkkkkk",
    "kyyyyyyyyyyyyyyk",
    "kykkkkkkkkkkkkyk",
    "kykRkRkRkRkRkkyk",
    "kykkkkkkkkkkkkyk",
    "kyyyyyyyyyyyyyyk",
    "kyyyyyyyyyyyyyyk",
    "kyyyyyyyyyyyyyyk",
    "kyyyyyyyyyyyyyyk",
    "kyyyyyyyyyyyyyyk",
    "kkkkkkkkkkkkkkkk",
], 4, 17)
SEAT_DY = 4
FIST_LOW = Part(["cc", "cc"], 20, 19, True)
FIST_HIGH = Part(["cc", "cc"], 20, 1, True)


# Back figure parts: body offset (dx, dy), leg lifts (good, lame), arm poses (free arm, hammer arm), hammer.
def body(dx=0, dy=0, legs=(0, 0), arms=("hang", "carry"), extra=()):
    parts = [LEG_GOOD.at(0, -legs[0]), LEG_LAME.at(0, -legs[1]), TORSO.at(dx, dy)]
    ham = arms[1]
    if ham == "carry":
        parts.append(HAMMER_CARRY.at(dx, dy))
    parts += [HEAD.at(dx, dy), *extra, ARM_L[arms[0]].at(dx, dy), ARM_R[ham].at(dx, dy)]
    if ham == "back":
        parts += [HAMMER_LOW.at(dx, dy), FIST_LOW.at(dx, dy)]
    if ham == "up":
        parts += [HAMMER_HIGH.at(dx, dy), FIST_HIGH.at(dx, dy)]
    return parts


# Back-facing frames (up): idle 2, walk 4, cast 2, slash 2.
def frames():
    from . import hero_side as S
    fr = F.frame
    idle = [body(), body(dy=1)]
    walk = [body(legs=(0, 2), arms=("fwd", "carry")),
            body(dy=-1, legs=(0, 1)),
            body(dx=-1, dy=1, legs=(3, 0), arms=("back", "carry")),
            body(legs=(1, 0))]
    cast = [fr(body(arms=("low", "carry")), [(S.EMBER, 0, 19)]),
            fr(body(dy=-1, arms=("up", "carry")), [(S.SPARK, -1, -6)])]
    slash = [fr(body(dx=1, arms=("hang", "back"))),
             fr(body(dy=-1, arms=("hang", "up")))]
    return {
        "idle": [fr(f) for f in idle],
        "walk": [fr(f) for f in walk],
        "cast": cast,
        "slash": slash,
        "dash": [dash(K.WING_UP, K.WING_UP_HUB), dash(K.WING_FOLD, K.WING_FOLD_HUB, (2, -4))],
    }


# Seated on the winged chair rushing away: the chair back hides the body, a wing on each wheel hub.
def dash(wing, hub, nudge=(0, 0)):
    wheels = [K.WHEEL_EDGE.at(x, F.WHEEL_Y) for x in F.WHEEL_X]
    wings = K.wing_pair(wing, hub, F.HUB[0] + nudge[0], F.HUB[1] + nudge[1], AXIS)
    seated = body(dy=SEAT_DY)[2:]
    arms = [ARM_L["hang"].at(0, SEAT_DY)]
    return F.frame(wings + wheels + seated + arms + [CHAIR_BACK])
