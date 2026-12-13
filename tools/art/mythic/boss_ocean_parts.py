CHARS = {
    "o": "K0", "d": "E0", "D": "W1",
    "r": "R1", "R": "R2", "f": "R3",
    "y": "F1", "Y": "F3",
    "w": "O3", "n": "R1",
    "l": "L0", "L": "L1", "s": "L2", "S": "L3",
}

# Letters shaded in code: body scale "b" and pale belly "v".
BODY, BELLY = "b", "v"

# Upper head, side view facing right: pointed ear, brow, eye, long snout with nostril bump, upper teeth and fang.
HEAD = [
    "..........b...............................................",
    ".........bb...............................................",
    "........bbbr..............................................",
    "........bbRr..............................................",
    ".......bbbRr..............................................",
    ".......bbbRRr.............................................",
    ".......bbbRRr.............................................",
    "......bbbbRfRr............................................",
    "......bbbbRfRr............................................",
    "......bbbbbRfRb...........................................",
    "......bbbbbbRRbb..........................................",
    "......bbbbbbbbRRbb........................................",
    "....bbbbbbbbbbbbbbbbbbbbbb................................",
    "...bbbbbbbbbbbbbbbbbddddddddbb............................",
    "..bbbbbbbbbbbbbbbbbdoyyYodbbbbbbbbbbb.....................",
    "..bbbbbbbbbbbbbbbbbbdooodbbbbbbbbbbbbbbbbbbb........bbb...",
    ".bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb.bbbbb..",
    ".bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbobb.",
    ".bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    ".bbbbbbbdbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    ".bbbbbbbbdbbbdbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    "..bbbbbbbbdbbbdbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    "..bbbbbbbbbdbbbdbbdddddddddddddddddddddddddddddddddddddddd",
    "...bbbbbbbbbdbbbbbwwnnnwwnnnwwnnnwwnnnwwnnnwwnnwwwnnnwwn..",
    "...bbbbbbbbbbdbbbbw....w....w....w....w....w...ww....w....",
    "....bbbbbbbbbbbbb...............................w.........",
    ".....bbbbbbbbbbb..........................................",
    "......bbbbbbbbb...........................................",
    "........bbbbb.............................................",
]

# Hinge of the lower jaw, joint where the neck enters the skull, and snout tip, in HEAD pixels.
HEAD_HINGE = (18, 23)
HEAD_NECK = (11, 22)
HEAD_TIP = (56, 22)

# Lower jaw, closed position, hinge at its top left: teeth, lip, jaw, pale underside and a beard of barbels.
JAW = [
    "...w....w....w....w....w....w...ww....",
    "nnwwnnnwwnnnwwnnnwwnnnwwnnnwwnnwwwnn..",
    "dddddddddddddddddddddddddddddddddddd..",
    "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb.",
    "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb..",
    "vvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvbb....",
    "vvvvvvvvvvvvvvvvvvvvvvvvvvvvbb........",
    "DdDDdDDdDDvvvvvvvvvvvvvvbb............",
    "DdDDdDDdDD.D..........................",
    "Dd.D.dD.dD............................",
    "d..D..d..D............................",
    "d.....d...............................",
]

# Gill frills fanning back from behind the cheek; right edge tucks under the skull.
GILL = [
    "ff............",
    "fRRf..........",
    ".fRrRf........",
    "..fRRrRf......",
    "ff.fRrRRrr....",
    "fRRffRRrRrr...",
    ".fRrRRrRRrrr..",
    "..fRRrRRrRrrr.",
    "...fRrRRrRrrrr",
    "ff..fRRrRRrrrr",
    "fRRffRrRRrrrr.",
    ".fRrRRrRrrr...",
    "..ffRRrrr.....",
    "....ffr.......",
]
GILL_AT = (-7, 14)

# Forked tail fin, rays fanning from the stalk at the bottom centre.
FLUKE = [
    "ff....................ff",
    "fRf..................fRf",
    ".fRR................fRr.",
    ".fRRr..............fRRr.",
    "..fRRr............fRRr..",
    "..fRrRr..........fRrRr..",
    "...fRrRr........fRrRr...",
    "...fRRrRr......fRrRRr...",
    "....fRrRrr....frRrRr....",
    "....fRRrRrr..frRrRRr....",
    ".....fRrRrRrrRrRrRr.....",
    ".....fRRrRrRrRrRRr......",
    "......fRrRrRrRrRr.......",
    ".......fRrRrRrRr........",
    "........RrRrRrr.........",
    ".........rRrRr..........",
    "..........rRr...........",
]
FLUKE_STALK = (11, 16)

# Pectoral fin, spread forward and down from its root at the top left.
FIN = [
    "rr..........",
    "rRRr........",
    "rRfRRr......",
    ".rRfRfRr....",
    ".rRRfRfRRr..",
    "..rRRfRRfRr.",
    "...rRRRrRRRr",
    "....rrRr.rRr",
    "......r....r",
]

# Glob of sea-spit held in the jaws.
GLOB = [
    "...lLLl...",
    "..lLsSsL..",
    ".lLssSSsL.",
    "lLsssSssLl",
    "lLLssssLLl",
    "llLLssLLLl",
    ".llLLLLLl.",
    "..llllll..",
]
