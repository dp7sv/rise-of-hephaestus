from . import enemies_b_kit as kit

W, H = 40, 36
BODY_AT = (5, 12)
SHOULDER = (21, 17)
FAR = (3, 0)
BEAK_AT = (32, 14)

BODY = [
    ".....................kkkk...",
    "...................kkkkkkk..",
    "..................kkkkwkkkk.",
    "..................kcckkkkkk.",
    "..........kkkkkkkkkkkkkkkk..",
    "......kkkkkkkkkkkkkkckkkk...",
    "....kkkkkkkkkkkkkkkckkkkk...",
    "CkkkkkkkkkkkkkkkkkckkkkkC...",
    ".CckkkkkkkkkkkkkkkkckkkC....",
    "CkkkkkkkkkkkkkkkkkkkckC.....",
    ".Cckkkkkkkkkkkkkkkkkkc......",
    "...kkk..kkkkkkkkkkkkk.......",
    ".........kkkkkkkkkk.........",
    "..........kk...kk...........",
    ".........CC...CC............",
]

BEAK = [
    "CCCC..",
    "CCCCCC",
    "CCC...",
]

WING_UP = [
    ".CC.CC.CC.CC.",
    ".kk.kk.kk.kk.",
    ".kk.kk.kk.kk.",
    ".kkckkckkckk.",
    ".kkckkckkckk.",
    "..kkckkckkckk",
    "..kkckkckkckk",
    "..kkckkckkckk",
    "..kkkkkkkkkkk",
    "...kcckcckcck",
    "...kkkkkkkkkk",
    "....kkkkkkkkk",
    "....kcckcckck",
    ".....kkkkkkkk",
    "......kkkkkkk",
    ".......kkkkk.",
    "........kkk..",
]
UP_JOINT = (10, 15)
WING_DOWN = WING_UP[::-1]
DOWN_JOINT = (10, 1)
WING_LEVEL = [
    "C.C.C.C..........kkk...",
    "kckckckkkkkkkkkkkkkkkk.",
    "kkkkkkkcckcckcckkkkkkkk",
    ".kkkkkkkkkkkkkkkkkkkkk.",
    "...kkkkkkkkkkkkkkkkk...",
]
LEVEL_JOINT = (19, 2)

WING_SWEPT = [
    "CC..................",
    "kkkC................",
    ".kckkkC.............",
    "..kkckkkkC..........",
    "...kkkckkkkkC.......",
    "....kkkkckkkkkkk....",
    ".....kkkkkcckkkkkk..",
    "......kkkkkkkkkkkkk.",
    "........kkkkkkkkkkkk",
    "..........kkkkkkkkkk",
    "............kkkkkkkk",
    "..............kkkkk.",
]
SWEPT_JOINT = (17, 9)
DIVE_FAR = (4, -3)

WINGS = {"up": (WING_UP, UP_JOINT), "level": (WING_LEVEL, LEVEL_JOINT), "down": (WING_DOWN, DOWN_JOINT),
         "swept": (WING_SWEPT, SWEPT_JOINT)}
FLY = ["level", "up", "level", "down"]
BOB = [0, 1, 0, -1]
WING_DY = [0, 0, 1, 0]


# A grid placed in a full cell and given its clay contour.
def _layer(rows, x, y):
    img = kit.put(kit.new(W, H), kit.g(rows), x, y)
    return kit.contour(img, "C1")


# A wing pose placed so its joint sits on the shoulder.
def _wing(pose, dx=0, dy=0, oy=0):
    rows, (jx, jy) = WINGS[pose]
    return _layer(rows, SHOULDER[0] - jx + dx, SHOULDER[1] - jy + dy + oy)


# Bronze beak with its black outline.
def _beak(oy):
    return kit.contour(kit.put(kit.new(W, H), kit.g(BEAK), BEAK_AT[0], BEAK_AT[1] + oy))


# Flight frame: level, wings up, level, wings down; the body bobs against the beat.
def fly(phase):
    pose, oy, wy = FLY[phase], BOB[phase], WING_DY[phase]
    img = kit.new(W, H)
    far = (FAR[0], -2) if pose == "level" else FAR
    img = kit.put(img, _wing(pose, far[0], far[1] + wy, oy))
    img = kit.put(img, _layer(BODY, BODY_AT[0], BODY_AT[1] + oy))
    img = kit.put(img, _beak(oy))
    return kit.put(img, _wing(pose, dy=wy, oy=oy))


# Dive frame: both wings swept back in a stoop.
def dive():
    img = kit.put(kit.new(W, H), _wing("swept", *DIVE_FAR))
    img = kit.put(img, _layer(BODY, BODY_AT[0], BODY_AT[1]))
    img = kit.put(img, _beak(0))
    return kit.put(img, _wing("swept"))
