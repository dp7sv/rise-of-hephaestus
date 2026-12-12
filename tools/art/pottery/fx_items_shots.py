from hhart.grid import blank, paste

from . import seed, style

SHOT_W, SHOT_H = 32, 16
CORE = (22, 8)
SHOT_FRAMES = 4
BOLT_X, BOLT_Y = 5, 3
HEAD_X = 14
TAIL_END = 13
CORE_ROWS = (4, 5)
STREAK_LEN = 5

BOLT_HEAD = [
    "..222...",
    "2222222.",
    "21111122",
    "11www112",
    "1wwww112",
    "1wwww112",
    "11www112",
    "21111122",
    "2222222.",
    "..222...",
]

# Per frame: first column of the flame run in rows 1..8 of the bolt (rows 3 and 6 are the gaps between tongues).
TAIL_STARTS = [
    [9, 5, 12, 1, 3, 12, 6, 10],
    [7, 3, 12, 3, 0, 12, 4, 8],
    [10, 6, 12, 0, 2, 12, 7, 11],
    [8, 4, 12, 2, 1, 12, 5, 9],
]

FEATHER = [
    "...CkCCkCCkC..",
    ".CCkCCkCCkCC..",
    "cccccccccccCCC",
    ".CCkCCkCCkCC..",
    "...CkCCkCCkC..",
]

FEATHER_W, FEATHER_H, FEATHER_Y = 16, 8, 2
SPIKE_N = 10
SPIKE_ARM = [(4, 0), (4, 1), (5, 1), (4, 2), (5, 2), (4, 3), (5, 3), (3, 3), (6, 3)]
SPIKE_PIN = [(4, 4), (5, 5)]


# Bolt grid of one frame: the approved flame head with three tongues of frame-specific length behind it.
def bolt_rows(f):
    rows = [["."] * (HEAD_X + len(BOLT_HEAD[0])) for _ in BOLT_HEAD]
    for y, row in enumerate(BOLT_HEAD):
        for i, ch in enumerate(row):
            rows[y][HEAD_X + i] = ch
    for j, x0 in enumerate(TAIL_STARTS[f]):
        y = j + 1
        for x in range(x0, TAIL_END + 1):
            rows[y][x] = "2"
        if y in CORE_ROWS:
            for x in range(max(x0 + 2, TAIL_END - STREAK_LEN + (y - CORE_ROWS[0]) * 2), TAIL_END + 1):
                rows[y][x] = "1"
    return ["".join(r) for r in rows]


# One flame bolt frame in a flame's two colours, with a K0 ring, core on CORE.
def bolt(kind, f):
    img = seed.sprite(bolt_rows(f), seed.FLAMES[kind], f"shot.{kind}")
    out = paste(blank(SHOT_W, SHOT_H), img, BOLT_X, BOLT_Y)
    return style.contour(out)


# Bronze feather dart pointing right, with K0 barbs and ring.
def feather():
    img = seed.sprite(FEATHER, name="shot.feather")
    return style.contour(paste(blank(FEATHER_W, FEATHER_H), img, 1, FEATHER_Y))


# Slip caltrop: four leaning points around a K0-pinned hub, a pinwheel that reads as spinning, with a K0 ring.
def spike():
    n = SPIKE_N
    cells = set(SPIKE_ARM)
    for _ in range(3):
        cells |= {(n - 1 - y, x) for x, y in cells}
    rows = [["w" if (x, y) in cells else "." for x in range(n)] for y in range(n)]
    for x, y in SPIKE_PIN:
        rows[y][x] = "k"
    img = seed.sprite(["".join(r) for r in rows], name="shot.spike")
    return style.contour(paste(blank(n + 2, n + 2), img, 1, 1))
