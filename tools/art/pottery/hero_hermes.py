from . import hero_kit as K
from .hero_kit import Part

FPS = 3
ANCHOR = (16, 45)
W, H = 32, 48


# Part from (y, x, run) strokes: each run of chars is drawn left to right starting at (x, y).
def strokes(runs, outline=False):
    x0 = min(x for _, x, _ in runs)
    y0 = min(y for y, _, _ in runs)
    w = max(x + len(s) for _, x, s in runs) - x0
    h = max(y for y, _, _ in runs) - y0 + 1
    g = [["."] * w for _ in range(h)]
    for y, x, s in runs:
        for i, ch in enumerate(s):
            if ch != ".":
                g[y - y0][x - x0 + i] = ch
    return Part(["".join(r) for r in g], x0, y0, outline)


HEAD = strokes([
    (10, 12, "CCCCC"),
    (11, 11, "kkkkkkk"),
    (12, 7, "CCCCCCCCCCCCCCC"),
    (13, 10, "hhhhccc"),
    (14, 10, "hhhcckkcc"),
    (15, 10, "hhhcccccc"),
    (16, 10, "hhhccccck"),
    (17, 10, "hhhchhhhh"),
    (18, 10, "hhhkhhhhh"),
    (19, 10, "hhhcc.hhh"),
    (20, 10, "hh.cc...h"),
])

HAT_WING = {
    0: strokes([(7, 8, "w"), (8, 7, "wkw"), (9, 7, "wkwkw"), (10, 8, "wkww")]),
    1: strokes([(5, 8, "w"), (6, 7, "ww"), (7, 7, "wkw"), (8, 7, "wkwkw"), (9, 8, "wkww"), (10, 10, "ww")]),
}

CHITON = strokes([
    (21, 11, "RRRRRR"),
    (22, 11, "RRRRRRR"),
    (23, 11, "RRkRRRR"),
    (24, 11, "RRkRRRR"),
    (25, 11, "RRkRRRR"),
    (26, 11, "kkkkkkk"),
    (27, 11, "RRkRRkRR"),
    (28, 10, "RRRkRRRkRR"),
    (29, 10, "RRkRRRRkRRR"),
    (30, 10, "kwkwkwkwkwk"),
])

CHLAMYS = strokes([
    (20, 12, "wwww"),
    (21, 10, "wwwwwk"),
    (22, 9, "wwwwwwk"),
    (23, 9, "wkwwwwk"),
    (24, 8, "wwkwwwk"),
    (25, 8, "wwkwwk"),
    (26, 8, "wwwkwk"),
    (27, 7, "wwwwkwk"),
    (28, 7, "wwwwkk"),
    (29, 7, "wkwkw"),
    (30, 6, "wwkwk"),
    (31, 6, "kk.kk"),
])

ARM = strokes([
    (21, 16, "cc"),
    (22, 16, "cc"),
    (23, 17, "cc"),
    (24, 17, "cc"),
    (25, 18, "cc"),
    (26, 19, "ccc"),
    (27, 20, "cccc"),
], True)

LEGS = strokes([
    (31, 12, "kcck.kcck"),
    (32, 12, "kcck.kcck"),
    (33, 12, "kcck.kcck"),
    (34, 12, "kCCk.kCCk"),
    (35, 12, "kCCk.kCCk"),
    (36, 12, "kCCk.kCCk"),
    (37, 12, "kCCk.kCCk"),
    (38, 12, "kcck.kcck"),
    (39, 12, "kcck.kcck"),
    (40, 12, "kcck.kcck"),
    (41, 12, "kcck.kcck"),
    (42, 12, "kccckkcccck"),
    (43, 12, "kkkkkkkkkkk"),
])

SANDAL_WINGS = {
    0: strokes([(38, 9, "w"), (39, 8, "wkw"), (40, 9, "www")], True),
    1: strokes([(37, 8, "w"), (38, 8, "ww"), (39, 8, "wkw"), (40, 9, "www")], True),
}
SANDAL_WINGS = {k: v.at(0, 1) for k, v in SANDAL_WINGS.items()}
SANDAL_WINGS_NEAR = {k: v.at(5, 0) for k, v in SANDAL_WINGS.items()}

STAFF = strokes([(y, 24, "C") for y in range(15, 44)])

KERYKEION = strokes([
    (6, 22, "o...o"),
    (7, 21, "o.o.o.o"),
    (8, 21, "o..o..o"),
    (9, 22, "o...o"),
    (10, 23, "o.o"),
    (11, 24, "o"),
    (12, 23, "o.o"),
    (13, 22, "o...o"),
    (14, 23, "o.o"),
])


# Hermes figure parts for idle frame i: breath lowers the upper body, the wings lift on frame 1.
def parts(i):
    b = i
    return [HAT_WING[i].at(0, b), CHLAMYS.at(0, b), LEGS, SANDAL_WINGS[i], CHITON.at(0, b), HEAD.at(0, b),
            SANDAL_WINGS_NEAR[i], STAFF, KERYKEION, ARM.at(0, b)]


# Hermes idle frames (2) as char grids.
def frames():
    return [K.figure(parts(i), 0, 1, W, H) for i in range(2)]
