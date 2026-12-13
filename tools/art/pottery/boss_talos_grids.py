CHARS = {
    "k": "K0", "b": "C2", "c": "C1", "d": "C0", "r": "R0", "R": "R1",
    "w": "W0", "o": "F0", "O": "F1",
}

# Helmet-like head, front view: riveted dome with a centre seam, brow band, blank almond eyes,
# dark cheek guards and an archaic smile. Pivot is the chin.
HEAD = ([
    "........kkkkk........",
    ".....kkkbbbbbkkk.....",
    "...kkbbbbbkbbbbbkk...",
    "..kbbbbbbbkbbbbbbbk..",
    ".kbbbkbbbbkbbbbkbbbk.",
    ".kbbbbbbbbkbbbbbbbbk.",
    "kbbbbbbbbbkbbbbbbbbbk",
    "kkkkkkkkkkkkkkkkkkkkk",
    "kddbbbbbbbbbbbbbbbddk",
    "kddbkkkbbbbbbbkkkbddk",
    "kddkwwwkbkbkbkwwwkddk",
    "kddbkkkbbkbkbbkkkbddk",
    "kddbbbbbbkbkbbbbbbddk",
    "kddbbbbbbkkkbbbbbbddk",
    "kddbbbbbbbbbbbbbbbddk",
    ".kddbbbkbbbbbkbbbddk.",
    ".kddbbbbkkkkkbbbbddk.",
    "..kddbbbbbbbbbbbddk..",
    "...kddbbbbbbbbbddk...",
    "....kkkbbbbbbbkkk....",
    ".......kkkkkkk.......",
], (10, 20))

# Dazed head for the stun: eyes shut to lines, mouth slack and open.
DAZED = ([
    "........kkkkk........",
    ".....kkkbbbbbkkk.....",
    "...kkbbbbbkbbbbbkk...",
    "..kbbbbbbbkbbbbbbbk..",
    ".kbbbkbbbbkbbbbkbbbk.",
    ".kbbbbbbbbkbbbbbbbbk.",
    "kbbbbbbbbbkbbbbbbbbbk",
    "kkkkkkkkkkkkkkkkkkkkk",
    "kddbbbbbbbbbbbbbbbddk",
    "kddbbbbbbbbbbbbbbbddk",
    "kddkkkkkbkbkbkkkkkddk",
    "kddbbbbbbkbkbbbbbbddk",
    "kddbbbbbbkbkbbbbbbddk",
    "kddbbbbbbkkkbbbbbbddk",
    "kddbbbbbbbbbbbbbbbddk",
    ".kddbbbbbkkkbbbbbddk.",
    ".kddbbbbkdddkbbbbddk.",
    "..kddbbbbkkkbbbbbddk.",
    "...kddbbbbbbbbbddk...",
    "....kkkbbbbbbbkkk....",
    ".......kkkkkkk.......",
], (10, 20))

# Clenched fist hanging down, thumb over the knuckles. Pivot is the wrist.
FIST = ([
    ".kkkkkkkk.",
    "kbbbbbbbbk",
    "kbbbbbbbbk",
    "kkkbbbbbbk",
    "kbbkbbbbbk",
    "kbbbkkkkbk",
    "kbkbkbkbkk",
    "kbkbkbkbkk",
    ".kkkkkkkk.",
], (5, 0))

# Helmeted head ducked for the charge: the dome to the front, blank eyes glaring from under the brow.
# Pivot is the chin.
HEAD_DOWN = ([
    "........kkkkk........",
    ".....kkkbbbbbkkk.....",
    "...kkbbbbbkbbbbbkk...",
    "..kbbbbbbbkbbbbbbbk..",
    ".kbbbkbbbbkbbbbkbbbk.",
    ".kbbbbbbbbkbbbbbbbbk.",
    "kbbbbbbbbbkbbbbbbbbbk",
    "kbbbkbbbbbkbbbbbkbbbk",
    "kbbbbbbbbbkbbbbbbbbbk",
    "kbbbbbbbbbkbbbbbbbbbk",
    "kkkkkkkkkkkkkkkkkkkkk",
    "kddbbbbbbbbbbbbbbbddk",
    "kddbkkkbbbbbbbkkkbddk",
    "kddkwwwkbkbkbkwwwkddk",
    ".kdbkkkbbkbkbbkkkbdk.",
    "..kddbbbbkkkbbbbddk..",
    "....kkkkkkkkkkkkk....",
], (10, 16))

# Open hand, palm out, fingers up. Pivot is the wrist.
PALM = ([
    ".k.k.k.k...",
    "kbkbkbkbk..",
    "kbkbkbkbk..",
    "kbkbkbkbk.k",
    "kbbbbbbbkbk",
    "kbbbbbbbbbk",
    "kbbbbbbbbk.",
    ".kbbbbbbk..",
    "..kbbbbk...",
], (4, 8))

# Open hand reaching out sideways to the right, fingers spread. Pivot is the wrist.
REACH = ([
    "...kkkkk...",
    ".kkbbbbbkkk",
    "kbbbbbbbbbk",
    "kbbbbbkkkkk",
    "kbbbbbbbbbk",
    "kbbbbkkkkkk",
    "kbbbbbbbbbk",
    ".kbbbkkkkk.",
    "..kkk......",
], (0, 4))

# Front-view foot planted on the ground line, toes marked. Pivot is the ankle centre.
FOOT = ([
    "...kkkkkkk...",
    "..kbbbbbbbk..",
    ".kbbbbbbbbbk.",
    "kbbbbbbbbbbbk",
    "kbbkbkbkbkbbk",
    "kkkkkkkkkkkkk",
], (6, 0))

# Bare sole turned to the viewer, toes up and the round heel at the bottom. Pivot is the heel centre.
HEEL = ([
    ".kk.kk.k.",
    "kbbkbbkbk",
    "kbbkbbkbk",
    "kkkkkkkkk",
    "kdddddddk",
    "kdddddddk",
    ".kdddddk.",
    ".kdddddk.",
    ".kdddddk.",
    "kdddddddk",
    "kdddddddk",
    "kdddddddk",
    ".kdddddk.",
    "..kkkkk..",
], (4, 10))

# Gobbet of molten bronze, a drop with a hot core.
GOBBET = ([
    "...kkk...",
    "..kOOok..",
    ".kOOOOok.",
    "kOOOOOook",
    "kOOOOOook",
    "kOOOOoook",
    ".kOooook.",
    "..kkkkk..",
], (4, 4))

# Bronze nail head stopping the vein: a riveted boss with a glowing rim.
NAIL = ([
    ".kkk.",
    "koOok",
    "kOdOk",
    "koOok",
    ".kkk.",
], (2, 2))

# Big nail head for the stun, when the heel is the target.
NAIL_BIG = ([
    "..kkk..",
    ".kOOOk.",
    "kOObOOk",
    "kObdbOk",
    "kOObOOk",
    ".kOOOk.",
    "..kkk..",
], (3, 3))

# Four-point daze spark circling the head.
SPARK = ([
    "...k...",
    "..kOk..",
    ".koOok.",
    "kOOOOOk",
    ".koOok.",
    "..kOk..",
    "...k...",
], (3, 3))

# A molten drop flung off the gobbet.
DROP = ([
    ".kk.",
    "kOok",
    "kook",
    ".kk.",
], (1, 1))
