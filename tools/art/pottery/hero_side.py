from . import hero_kit as K
from .hero_kit import Part

FIG_X = 12
FIG_Y = 8
DEAD_DROP = 7
DEAD_HAMMER = (11, 19)

HEAD = Part([
    ".........RRRR...........",
    "........RRRRRR..........",
    ".......RRRRRRRR.........",
    ".......kkkkkkkkk........",
    ".......hhhcccccc........",
    ".......hhhcckkcc........",
    ".......hhhccccccc.......",
    ".......hhcccccck........",
    "........cchhhhhhh.......",
    "........cc.hhhhhh.......",
    "............hhhhh.......",
    ".............hhh........",
], 0, 0)

HEAD_BOW = Part([
    "........RRRR............",
    ".......RRRRRR...........",
    "......RRRRRRRR..........",
    "......kkkkkkkkk.........",
    ".......hhhcccccc........",
    ".......hhhccckkc........",
    ".......hhhcccccc........",
    "........hhcccccc........",
    ".........cchhhhhh.......",
    ".........c.hhhhhh.......",
    "............hhhhh.......",
    ".............hhh........",
], 0, 2)

TORSO = Part([
    "......wwwccccccc........",
    "......wwwwcccccc........",
    "......wwwwwkcccc........",
    "......wwwwwwkkcc........",
    "......wwkwwwwwkk........",
    "......wwkwwwwwww........",
    "......wwkwwwwwww........",
    "......RRRRRRRRRRR.......",
    "......wwkwwwwkwww.......",
    ".....wwkwwwwwkwwww......",
    ".....wkwwwwwwwkwwww.....",
    ".....RRRRRRRRRRRRRR.....",
], 0, 11)

ARM = {
    "carry": Part(["cc..", "cccc", "cccc", "cckc", "cckc", ".cc."], 10, 11, True),
    "hang": Part(["ccc.", "ccc.", "ccc.", "ccc.", "ccc.", "ccc.", "ccc.", ".ccc", ".ccc", ".ccc"], 10, 11, True),
    "raise": Part(["cc.....", "ccc....", ".ccc...", "..ccc..", "...cccc", "....ccc"], 4, 7, True),
    "strike": Part(["cccc....", ".cccc...", "..cccc..", "...ccccc", "....cccc"], 10, 11, True),
    "knee": Part(["ccc...", "ccc...", ".ccc..", ".ccc..", "..ccc.", "..cccc"], 10, 12, True),
}
HAND = {"carry": (12, 12), "hang": (12, 20), "raise": (4, 7), "strike": (17, 15), "knee": (14, 17)}

FAR_ARM = {
    "fwd": Part(["bbb...", ".bbb..", "..bbb.", "...bbb"], 12, 13, True),
    "back": Part(["..bbb", ".bbb.", "bbb..", "bbb.."], 5, 12, True),
    "drawn": Part(["...bbb", "..bbb.", ".bbb..", "bbbb..", "bbb..."], 3, 12, True),
    "thrust": Part(["bbbbbbbbb", "bbbbbbbbbb"], 12, 12, True),
}

LEGS = {
    "stand": Part([
        "........bbbkcccc........",
        "........bbbkcccc........",
        "........bbbkcccc........",
        "........bbbkcccc........",
        "........bbbk.ccc........",
        "........bbbk.ccc........",
        "........bbbk.ccc........",
        "........bbbk.ccc........",
        "......bbbbbk.ccccc......",
        ".....bbbbbbk.cccccc.....",
    ], 0, 21),
    "stride": Part([
        ".........bbbbcccc.......",
        ".........bbbbcccc.......",
        "........bbbb..cccc......",
        ".......bbbb...cccc......",
        "......bbbb.....cccc.....",
        ".....bbbb.......ccc.....",
        "....bbbb........ccc.....",
        "...bbbb.........ccc.....",
        "..bbbb..........cccccc..",
        "..bb............ccccccc.",
    ], 0, 21),
    "pass": Part([
        "........bbbkcccc........",
        "........bbbkcccc........",
        ".........bbbkcccc.......",
        ".........bbbkcccc.......",
        "..........bbbk.ccc......",
        "..........bbbk.ccc......",
        "..........bbbk.ccc......",
        "..........bbb..ccc......",
        ".........bbbb..ccccc....",
        "...............cccccc...",
    ], 0, 21),
    "limp": Part([
        "........ccccbbbb........",
        "........cccc.bbbb.......",
        ".......cccc...bbbb......",
        "......cccc.....bbb......",
        ".....cccc......bbb......",
        "....cccc.......bbb......",
        "...cccc........bbb......",
        "..cccc.........bbb......",
        ".ccccc......bbbbbb......",
        ".cccc.......bbbbbb......",
    ], 0, 21),
    "lift": Part([
        "........bbbbcccc........",
        "........bbbbccccc.......",
        "........bbbb.ccccc......",
        "........bbb...ccccc.....",
        "........bbb...ccccc.....",
        "........bbb..ccccc......",
        "........bbb..cccc.......",
        "........bbb..ccccccc....",
        "......bbbbb.............",
        ".....bbbbbb.............",
    ], 0, 21),
    "lunge": Part([
        "........bbbbcccc........",
        ".......bbbb..cccc.......",
        "......bbbb....cccc......",
        ".....bbbb......cccc.....",
        "....bbbb........cccc....",
        "...bbbb.........cccc....",
        "..bbbb...........ccc....",
        ".bbbb............ccc....",
        "bbbbb............cccccc.",
        "bbbb.............cccccc.",
    ], 0, 21),
    "kneel": Part([
        "..........cccccccc......",
        "..........cccccccc......",
        "...bbbbb.........ccc....",
        "..bbbbbbb........ccc....",
        "..bbb..bbb.......ccc....",
        "........bbb......ccc....",
        "........bbb......ccc....",
        "........bbb......ccc....",
        "......bbbbb......ccccc..",
        "........bbbbb....cccccc.",
    ], 0, 21),
}

HAMMER_SHOULDER = Part([
    "kkkkk.......",
    "kwwwk.......",
    "kCCCk.......",
    "kCCCkbbb....",
    "kCCCk...bbb.",
    "kCCCk......b",
    "kwwwk.......",
    "kkkkk.......",
], -11, -5)
FIST = Part(["cc", "cc"], 0, 0, True)
HAMMER_BACK = Part([
    "kkkkk.....",
    "kwwwk.....",
    "kCCCk.....",
    "kCCCkb....",
    "kCCCk.b...",
    "kCCCk..b..",
    "kwwwk...b.",
    "kkkkk....b",
], -9, -7)
HAMMER_FWD = Part([
    ".......kkkkk",
    ".......kwwwk",
    ".......kCCCk",
    ".......kCCCk",
    "bbbbbbbkCCCk",
    ".......kCCCk",
    ".......kCCCk",
    ".......kwwwk",
    ".......kkkkk",
], -1, -4)

SEAT_LEGS = Part([
    ".......wwkwwwwkwwwwww...",
    ".......wkwwwwwkwwwwwww..",
    ".......RRRRRRRRRRRRRRR..",
    ".................bccc...",
    ".................bccc...",
    ".................bccc...",
    ".................bcccc..",
    "................bbccccc.",
], 0, 22)
CHAIR = Part([
    "kkkk............",
    "kyyk............",
    "kyyk............",
    "kyyk............",
    "kyyk............",
    "kyyk............",
    "kyyk............",
    "kyyk............",
    "kyyk............",
    "kyyk............",
    "kyyk............",
    "kyykkkkkkkkkk...",
    "kyyyyyyyyyyyyk..",
    "kykkkkkkkkkkkk..",
], 4, 12)
HUB = (10, 26)
SPEED = ["...wwwww", "........", "wwwwww..", "........", "..wwww.."]

SPARK = [
    "....k....",
    "...kOk...",
    "...kOk...",
    ".kkOwOkk.",
    "kOOwwwOOk",
    ".kkOwOkk.",
    "...kOk...",
    "...kOk...",
    "....k....",
]
EMBER = [
    ".k.",
    "kOk",
    ".k.",
]


# Side figure parts: legs pose, near and far arm, body offset, hammer kind; far arm sits behind the torso.
def body(legs="stand", arm="carry", far=None, dx=0, dy=0, head=HEAD, ham=HAMMER_SHOULDER, extra=()):
    parts = []
    if far:
        parts.append(FAR_ARM[far].at(dx, dy))
    hx, hy = HAND[arm]
    behind = ham is HAMMER_BACK
    parts += [LEGS[legs], TORSO.at(dx, dy)]
    if behind:
        parts.append(ham.at(hx + dx, hy + dy))
    parts += [head.at(dx, dy), *extra, ARM[arm].at(dx, dy)]
    if ham is not None:
        parts += ([] if behind else [ham.at(hx + dx, hy + dy)]) + [FIST.at(hx + dx, hy + dy)]
    return parts


# Frame grid from side parts with overlays (rows, x, y) in figure coordinates.
def frame(parts, overlays=()):
    return K.hero_frame(parts, FIG_X, FIG_Y, [(r, FIG_X + x, FIG_Y + y) for r, x, y in overlays])


# Right-profile frames: idle 2, walk 4, cast 2, slash 2.
def frames():
    idle = [body(), body(dy=1)]
    walk = [body("stride", far="back"),
            body("pass", dy=-1),
            body("limp", far="fwd", dx=1, dy=2),
            body("lift", dy=0)]
    cast = [frame(body("lunge", far="drawn", dx=-1), [(EMBER, 3, 15)]),
            frame(body("lunge", far="thrust", dx=1), [(SPARK, 22, 9)])]
    slash = [frame(body("lunge", "raise", dx=-1, ham=HAMMER_BACK)),
             frame(body("lunge", "strike", dx=1, dy=1, ham=HAMMER_FWD))]
    return {
        "idle": [frame(f) for f in idle],
        "walk": [frame(f) for f in walk],
        "cast": cast,
        "slash": slash,
        "dash": [dash(K.WING_UP, K.WING_UP_HUB), dash(K.WING_BACK, K.WING_BACK_HUB, True)],
    }


# Seated on the winged chair, leaning into the lunge with the hammer thrust ahead; the wing grows from the wheel hub.
def dash(wing, hub, streaks=False):
    dx, dy = 1, 3
    hx, hy = HAND["strike"]
    wheel = K.WHEEL.at(HUB[0] - 4, HUB[1] - 4)
    parts = [CHAIR, wing.at(HUB[0] - hub[0], HUB[1] - hub[1]), wheel, SEAT_LEGS,
             Part(TORSO.rows[:8], 0, 11).at(dx, dy), HEAD.at(dx + 1, dy + 1), ARM["strike"].at(dx, dy),
             HAMMER_FWD.at(hx + dx, hy + dy), FIST.at(hx + dx, hy + dy)]
    lines = [(SPEED, -8, 14)] if streaks else []
    return frame(parts, lines)


# Kneeling on one knee in profile, head bowed, a hand on the raised knee, the hammer laid on the ground behind.
def kneel():
    return frame([HAMMER_FWD.at(-3, 27)] + body("kneel", "knee", dy=4, head=HEAD_BOW, ham=None))


# Lying dead on his back: the standing figure turned head-left and face-up, hammer fallen beside his hand.
def dead():
    g = K.stack(body("stand", "hang", ham=None), FIG_X, FIG_Y)
    g = K.shift(K.turn_left(g), 0, DEAD_DROP)
    ham = K.stack([HAMMER_FWD.at(*DEAD_HAMMER)])
    return K.hero_ring(K.overlay(ham, g, 0, 0))
