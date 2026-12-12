from . import seed
from .enemies_a_kit import frame, img, ring

CELL = (32, 44)
ANCHOR = (16, 29)
GROUND = 42
POS = (6, 13)
LEG_ROW = 24
WALK_BOB = (0, -1, 0, -1)

LEGS = [
    seed.SKELETON[LEG_ROW:],
    [
        ".C...kwkkwk.........",
        ".C...kwkkwk.........",
        ".C...kwkkwk.........",
        ".C...kwk.kwk........",
        ".C...kwk.kwk........",
        ".C..kwwk.kwwk.......",
        ".C..kkkk.kkkkk......",
    ],
    [
        ".C...kwk.kwk........",
        ".C...kwk..kwk.......",
        ".C..kwk....kwk......",
        ".C.kwk.....kwk......",
        ".C.kwk.....kwwk.....",
        ".C..k......kkkkk....",
    ],
    [
        ".C...kwkkwk.........",
        ".C...kwkkwwk........",
        ".C...kwk.kwwk.......",
        ".C...kwk..kwk.......",
        ".C...kwk.kwk........",
        ".C..kwwk.kkk........",
        ".C..kkkk............",
    ],
]

RISE_DROP = (17, 10, 4)
RISE_CUT = 40
CLODS_Y = 37
CLODS = [
    [
        "................................",
        "..........kk.....kk.............",
        ".........kbbk...kbbkk...........",
        "........kbbbbkkkbbbbbk..........",
        ".......kbbbbbbbbbbbbbbk.........",
        "........kkkkkkkkkkkkkk..........",
    ],
    [
        "......kk................kk......",
        ".....kbbk..............kbbk.....",
        "....kbbbbk.kk......kk.kbbbk.....",
        "...kbbbbbbkbbk....kbbkbbbbbk....",
        "...kbbbbbbbbbbkkkkbbbbbbbbbk....",
        "....kkkkkkkkkkkkkkkkkkkkkkk.....",
    ],
    [
        "................................",
        "...kk......................kk...",
        "..kbbk.....................kbk..",
        ".kbbbbk.kk..............kk.kbbk.",
        ".kbbbbbkbbk............kbbkbbbk.",
        "..kkkkkkkk..............kkkkkk..",
    ],
]

LUNGE_CELL = (48, 44)
LUNGE_UPPER_COLS = (2, 20)
LUNGE_POS = (10, 14)
LUNGE_LEAN = 3
LUNGE_LEGS_POS = (6, 37)
LUNGE_LEGS = [
    "....kwk...kwk.......",
    "...kwk.....kwk......",
    "..kwk.......kwk.....",
    ".kwk.........kwk....",
    "kwwk..........kwwk..",
    "kkkk..........kkkkk.",
]
LUNGE_SPEAR_POS = (2, 26)
LUNGE_SPEAR = [
    "......................................kk....",
    "......................................kwkk..",
    "CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCwwwwk.",
    "......................................kwkk..",
    "......................................kk....",
]
LUNGE_ARM_POS = (14, 23)
LUNGE_ARM = [
    "kk......",
    "kwkk....",
    ".kwwkkkk",
    "..kkwwwk",
    "....kkkk",
]

PILE_CELL = (32, 16)
PILE_ANCHOR = (16, 10)
PILE_BONES_POS = (3, 9)
PILE_BONES = [
    "....kk..............kk....",
    "...kwwk.kkkkkkkkk..kwwk...",
    "..kkwwkkwwwwwwwwwkkkwwkkk.",
    ".kwwkkwwkkwkkwkkwwkkwwwwwk",
    "kwwwwwkwwwwkwwwwkwwwwkwwwk",
    ".kkkkkkkkkkkkkkkkkkkkkkkk.",
]
PILE_HELMET_POS = (8, 1)
PILE_HELMET = [
    "...rrrrr...",
    "..rRRRRRr..",
    ".kkkkkkkkk.",
    "kCCCCCCCCCk",
    "kCCCkkkkCCk",
    "kCCCkwwkCCk",
    "kCCCCkwkCk.",
    ".kCCCCCCk..",
    "..kkkkkk...",
]
PILE_SHIELD_POS = (20, 4)
PILE_SHIELD = [
    "..kkkkk..",
    ".kccccck.",
    "kccckccck",
    "kcckwkcck",
    "kckwwwkck",
    "kcckwkcck",
    "kccckccck",
    ".kccccck.",
    "..kkkkk..",
]


# Spartos walk frames (4): stride, passing, stride, passing; on the passing frames the body rises a pixel
# and the legs carry an extra top row.
def walk_frames():
    upper = img(seed.SKELETON[:LEG_ROW], "spartos.upper")
    out = []
    for i, legs in enumerate(LEGS):
        f = frame(*CELL, (upper, POS[0], POS[1] + WALK_BOB[i]),
                  (img(legs, f"spartos.legs{i}"), POS[0], GROUND + 1 - len(legs)))
        out.append(ring(f))
    return out


# Spartos rise frames (3): helmet and hand breaking the ground, then to the waist, then nearly upright.
def rise_frames():
    body = img(seed.SKELETON, "spartos.stand")
    out = []
    for i, drop in enumerate(RISE_DROP):
        f = frame(*CELL, (body, POS[0], POS[1] + drop))
        f.paste((0, 0, 0, 0), (0, RISE_CUT, CELL[0], CELL[1]))
        f = ring(f)
        f.alpha_composite(img(CLODS[i], f"spartos.clods{i}"), (0, CLODS_Y))
        out.append(f)
    return out


# Spartos lunge frame: leaning in on a wide stance, spear thrust level to the right.
def lunge_frames():
    c0, c1 = LUNGE_UPPER_COLS
    rows = [r[c0:c1] for r in seed.SKELETON[:LEG_ROW]]
    h = len(rows)
    lean = [("." * round((h - 1 - y) * LUNGE_LEAN / (h - 1)) + r) for y, r in enumerate(rows)]
    f = frame(*LUNGE_CELL,
              (img(LUNGE_LEGS, "spartos.lunge.legs"), *LUNGE_LEGS_POS),
              (img(lean, "spartos.lunge.upper"), *LUNGE_POS),
              (img(LUNGE_SPEAR, "spartos.lunge.spear"), *LUNGE_SPEAR_POS),
              (img(LUNGE_ARM, "spartos.lunge.arm"), *LUNGE_ARM_POS))
    return [ring(f)]


# Spartos pile: bones heaped under the fallen helmet and shield.
def pile_frames():
    f = frame(*PILE_CELL, (img(PILE_BONES, "spartos.pile.bones"), *PILE_BONES_POS),
              (img(PILE_HELMET, "spartos.pile.helmet"), *PILE_HELMET_POS),
              (img(PILE_SHIELD, "spartos.pile.shield"), *PILE_SHIELD_POS))
    return [ring(f)]
