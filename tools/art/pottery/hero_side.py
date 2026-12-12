from .hero_kit import Part

HEAD = Part([
    "......hhhhh....",
    "......hhwwwwh..",
    "......hhhhcccc.",
    "......hhhckkccc",
    "......hhhcccccc",
    ".......hhcccck.",
    ".......hhcccc..",
    "........kccck..",
], 0, 1)

HEAD_BOW = Part([
    ".....hhhhh.....",
    ".....hhhwwwh...",
    ".....hhhhhccc..",
    ".....hhhhcccc..",
    ".....hhhccccc..",
    "......hhckkcc..",
    "......hhccccck.",
    ".......kcccckk.",
    "........kccck..",
], 0, 2)

CHITON = Part([
    ".......wwwwww.....",
    ".......wwkwwww....",
    ".......wwkwwww....",
    ".......wwkwwww....",
    ".......wwkwwww....",
    ".......wwkwwww....",
    ".......kkkkkkk....",
    ".......wwkwwkww...",
    "......wwkwwwkwww..",
    "......wwkwwwkwwww.",
    "......wkwwwwkwwwww",
    "......kkkkkkkkkkkk",
], 0, 9)

CLOAK = {
    "hang": Part([
        ".....RR",
        "....RRr",
        "....RRr",
        "....RrR",
        "....RrR",
        "....RrR",
        "....RrR",
        "....RrR",
        "...RrR.",
        "...RrR.",
        "...Rr..",
        "...R...",
    ], 0, 9),
    "sway": Part([
        ".....RR",
        "....RRr",
        "....RRr",
        "...RRrR",
        "...RrRR",
        "...RrRR",
        "...RrRR",
        "..RrRR.",
        "..RrRR.",
        "..Rr...",
        ".Rr....",
        ".R.....",
    ], 0, 9),
    "trail": Part([
        ".....RR",
        "....RRr",
        "...RRRr",
        "...RRrR",
        "..RRrRR",
        "..RrRRR",
        "..RrRR.",
        ".RrRR..",
        ".RrR...",
        ".Rr....",
        "Rr.....",
        "R......",
    ], 0, 9),
    "billow": Part([
        ".....RRR",
        "....RRRr",
        "...RRRrR",
        "...RRrRR",
        "..RRrRRR",
        "..RRrRR.",
        "..RrRRR.",
        "..RrRR..",
        ".RrRR...",
        ".RrR....",
        ".Rr.....",
        "Rr......",
    ], 0, 9),
}

ARM = {
    "hang": Part([
        "cc.",
        "cc.",
        "cc.",
        "cc.",
        "cc.",
        ".cc",
        "..c",
    ], 14, 11, True),
    "fwd": Part([
        "cc...",
        "cc...",
        ".cc..",
        ".cc..",
        "..cc.",
        "...cc",
        "....c",
    ], 14, 11, True),
    "back": Part([
        "...cc",
        "..cc.",
        "..cc.",
        ".cc..",
        ".cc..",
        "cc...",
        "c....",
    ], 10, 11, True),
    "thrust": Part([
        "ccccccc",
        ".cccccc",
    ], 14, 10, True),
    "drawn": Part([
        ".....cc",
        "....cc.",
        "...cc..",
        "..cc...",
        ".cc....",
        "cc.....",
    ], 8, 11, True),
    "raise": Part([
        "...cc",
        "..cc.",
        "..cc.",
        ".cc..",
        ".cc..",
        "cc...",
    ], 14, 5, True),
    "knee": Part([
        "cc....",
        "cc....",
        ".cc...",
        ".cc...",
        "..cc..",
        "..cc..",
        "...cc.",
        "...ccc",
    ], 14, 11, True),
}

LEGS = {
    "stand": Part([
        "........kcck.kcck....",
        "........kcck.kcck....",
        "........kcck.kcck....",
        "........kCCk.kCCk....",
        "........kCCk.kCCk....",
        "........kCCk.kCCk....",
        "........kCCk.kCCk....",
        "........kcck.kcck....",
        "........kcck.kcck....",
        "........kccckkcccck..",
        "........kkkkkkkkkkk..",
    ], 0, 21),
    "stride": Part([
        "........kcck.kcck......",
        "........kcck..kcck.....",
        ".......kcck...kcck.....",
        ".......kCCk....kCCk....",
        "......kCCk.....kCCk....",
        "......kCCk......kCCk...",
        ".....kCCk.......kCCk...",
        ".....kcck........kcck..",
        "....kcck.........kcck..",
        "...kccck.........kcccck",
        "...kkkk..........kkkkkk",
    ], 0, 21),
    "pass": Part([
        "........kcck.kcck....",
        "........kcck.kcck....",
        "........kcck.kcck....",
        ".........kcckkcck....",
        ".........kCCkkCCk....",
        "........kCCk.kCCk....",
        ".......kCCk..kCCk....",
        "......kCCk...kCCk....",
        ".....kcck....kcck....",
        "....kccck....kcck....",
        "....kkkk.....kcccck..",
        ".............kkkkkk..",
    ], 0, 20),
    "lunge": Part([
        "......kcck...kcck.......",
        "......kcck....kcck......",
        ".....kcck......kcck.....",
        ".....kcck.......kcck....",
        "....kCCk.........kCCk...",
        "....kCCk.........kCCk...",
        "...kCCk...........kCCk..",
        "...kCCk...........kCCk..",
        "..kcck............kcck..",
        ".kccck............kcccck",
        ".kkkk.............kkkkkk",
    ], 0, 21),
    "kneel": Part([
        "..............kcccccck....",
        ".......kcck...kcccccck....",
        ".......kcck.......kcck....",
        "......kcck........kCCk....",
        "....kkCCkk........kCCk....",
        "kkkkCCCCck........kCCk....",
        "kccccccck.........kcccck..",
        "kkkkkkkkk.........kkkkkk..",
    ], 0, 24),
}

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
SPARK_R = 4


# Part from (y, x, run) strokes: each run of chars is drawn left to right starting at (x, y).
def strokes(runs, outline=False):
    x0 = min(x for _, x, _ in runs)
    y0 = min(y for y, _, _ in runs)
    w = max(x + len(r) for _, x, r in runs) - x0
    h = max(y for y, _, _ in runs) - y0 + 1
    g = [["."] * w for _ in range(h)]
    for y, x, r in runs:
        for i, ch in enumerate(r):
            if ch != ".":
                g[y - y0][x - x0 + i] = ch
    return Part(["".join(row) for row in g], x0, y0, outline)


DEAD_BODY = strokes([
    (3, 3, "cc"),
    (4, 2, "ccck"),
    (4, 15, "wwwww"),
    (5, 1, "hccccckwwwwwwkwwwwk"),
    (6, 1, "wckcccc"), (6, 8, "wwwwwwkwwwwwk"), (6, 21, "cccccccccc"),
    (7, 0, "hwckcccc"), (7, 8, "wwwwwwkwkkkkk"), (7, 21, "ccccCCCCccc"),
    (8, 0, "hwhccccc"), (8, 8, "wwwwwwkwwwwwk"), (8, 21, "kkkkkkkkkk"),
    (9, 0, "hwhhhhhk"), (9, 8, "wwwwwwkwwwwwk"), (9, 21, "ccccCCCCccc"),
    (10, 0, "hhhhhhh"), (10, 8, "wwwwwwkwwwwwk"), (10, 21, "cccccccccc"),
    (11, 0, "hhhhh"), (11, 8, "wwwwwwkwwwk"),
    (3, 31, "cc"), (4, 31, "cc"), (5, 31, "cc"), (6, 31, "cc"),
    (8, 31, "c"), (9, 31, "cc"),
])

DEAD_CLOAK = strokes([
    (11, 3, "RRRRR"), (11, 19, "RRR"),
    (12, 3, "RRrRRRRrRRRRrRRRRrRRRR"),
    (13, 5, "RRRrRRRRRrRRRRR"),
])

DEAD_ARM = strokes([
    (4, 10, "cc"),
    (3, 11, "cc"),
    (2, 12, "cc"),
    (1, 13, "cc"),
    (0, 14, "cc"),
], True)
