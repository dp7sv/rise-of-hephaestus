from PIL import Image

from hhart.grid import flip, mirror

from . import seed
from .style import canvas, contour, pattern, px, rect, stamp

T = 16
DOOR_LONG = 80
JAMB = 6
FRIEZE_Y = 3
FRIEZE_H = 8
SIDE_RING_Y = 3

WAVE16 = [
    "................",
    "........XXXXX...",
    "......XXXXXXXX..",
    ".....XXX....XXX.",
    "....XXX..XX..XX.",
    "...XXXX..X.XXX..",
    "XXXXXXXX..XXXXXX",
    "XXXXXXXXXXXXXXXX",
]

DENTILS = ["XX..", "XX.."]
DOTS = ["X...", "...."]

RAYS16 = [
    "...X.......X....",
    "...X.......X....",
    "..XXX.....XXX...",
    "..XXX.....XXX...",
    ".XXXXX...XXXXX..",
    "XXXXXXX.XXXXXXX.",
]

TONGUES16 = [
    ".X...X...X...X..",
    "XXX.XXX.XXX.XXX.",
    "XXX.XXX.XXX.XXX.",
    "XXX.XXX.XXX.XXX.",
    "XXX.XXX.XXX.XXX.",
]

POMEGRANATE = [
    "....kk....",
    "...kRRk...",
    "..kkRRkk..",
    ".kRRRRRRk.",
    ".kRRRRRRk.",
    ".kRRRRRRk.",
    "..kRRRRk..",
    "...kkkk...",
]

SALTIRE = [
    "kk......kk",
    ".kk....kk.",
    "..kkkkkk..",
    "..kkRRkk..",
    "..kkRRkk..",
    "..kkkkkk..",
    ".kk....kk.",
    "kk......kk",
]

DOLPHIN = [
    "......k.......",
    ".....kk.......",
    "...kkkkkkk....",
    "k.kkkkkkkkkk..",
    "kkkkkkkkkkwkkk",
    "k...kkkkkkk...",
    ".....kk.......",
    "..............",
]

SHELL = [
    "...kkkk...",
    "..kwkwwk..",
    ".kwkwkwwk.",
    ".kwkwkwwk.",
    "..kkwkwk..",
    "...kkkk...",
    "..kkkkkk..",
    "..........",
]

RING10 = [
    "...kkkk...",
    ".kk....kk.",
    ".k.kkkk.k.",
    "k.k....k.k",
    "k.k.aa.k.k",
    "k.k.aa.k.k",
    "k.k....k.k",
    ".k.kkkk.k.",
    ".kk....kk.",
    "...kkkk...",
]

ROSETTE10 = [
    "...kkkk...",
    "..k.kk.k..",
    ".kkk..kkk.",
    "k.k.kk.k.k",
    "kk.kaak.kk",
    "kk.kaak.kk",
    "k.k.kk.k.k",
    ".kkk..kkk.",
    "..k.kk.k..",
    "...kkkk...",
]

SPECS = {
    "hades": {
        "ground": "K0", "line": "K1", "accent": "R1", "deep": "R0",
        "frieze": seed.MEANDER, "lower": DENTILS, "foot": RAYS16,
        "metopes": (POMEGRANATE, SALTIRE), "ring": {"a": "R1"},
        "flame": ("F0", "F1"), "joints": True,
    },
    "ocean": {
        "ground": "S0", "line": "S1", "accent": "S2", "deep": "S1",
        "frieze": WAVE16, "lower": DOTS, "foot": TONGUES16,
        "metopes": (DOLPHIN, SHELL), "ring": {"a": "S2"},
        "flame": ("L1", "W0"), "joints": False,
    },
}


# The plain front face of the north wall: clay lip, black frieze, slip fillet, small band, accent and base line.
def north_face(spec):
    img = canvas(T, T, "C1")
    rect(img, 0, 0, T, 1, "K0")
    rect(img, 0, 1, T, 1, "C0")
    pattern(img, spec["frieze"], 0, FRIEZE_Y, T, FRIEZE_H, "K0")
    rect(img, 0, 11, T, 1, "W0")
    pattern(img, spec["lower"], 0, 12, T, 2, "K0")
    rect(img, 0, 14, T, 1, spec["accent"])
    rect(img, 0, 15, T, 1, "K0")
    return img


# North wall frames: four plain faces with small joints and chips, then two with a metope panel in the frieze.
def wall_north_frames(spec):
    base = north_face(spec)
    plain = [base.copy() for _ in range(4)]
    rect(plain[1], 6, 1, 1, 2, "K0")
    px(plain[2], 11, 2, "C0")
    px(plain[2], 12, 2, "C0")
    rect(plain[3], 13, 1, 1, 2, "K0")
    px(plain[3], 3, 13, "C0")
    out = plain
    for motif in spec["metopes"]:
        img = base.copy()
        x0 = (T - len(motif[0]) - 2) // 2
        x1 = x0 + len(motif[0]) + 1
        rect(img, x0, FRIEZE_Y, x1 - x0 + 1, FRIEZE_H, "C1")
        rect(img, x0, FRIEZE_Y - 1, 1, FRIEZE_H + 1, "K0")
        rect(img, x1, FRIEZE_Y - 1, 1, FRIEZE_H + 1, "K0")
        rect(img, x0, FRIEZE_Y - 1, x1 - x0 + 1, 1, "K0")
        stamp(img, motif, x0 + 1, FRIEZE_Y)
        out.append(img)
    return out


# The south wall top seen from above: slip lip facing the floor, then the foot band of rays or scales.
def south_top(spec):
    img = canvas(T, T, "C1")
    rect(img, 0, 0, T, 1, "K0")
    rect(img, 0, 1, T, 1, "W0")
    rect(img, 0, 2, T, 1, "K0")
    foot = spec["foot"]
    pattern(img, foot, 0, 10 - len(foot), T, len(foot), "K0")
    rect(img, 0, 10, T, 1, "K0")
    rect(img, 0, 11, T, 1, spec["accent"])
    rect(img, 0, 12, T, 1, "K0")
    rect(img, 0, 13, T, 2, "C0")
    rect(img, 0, 15, T, 1, "K0")
    return img


# South wall frames: one band with two small variations.
def wall_south_frames(spec):
    base = south_top(spec)
    a, b = base.copy(), base.copy()
    rect(a, 7, 13, 1, 2, "K0")
    px(b, 12, 14, "K0")
    px(b, 11, 13, "C1")
    return [base, a, b]


# The west wall top seen from above: outer clay strip, a ring per tile, accent and slip lip facing the floor.
def west_top(spec, motif=RING10):
    img = canvas(T, T, "C1")
    rect(img, 0, 0, 1, T, "K0")
    rect(img, 1, 0, 2, T, "C0")
    rect(img, 3, 0, 1, T, "K0")
    stamp(img, motif, 4, SIDE_RING_Y, spec["ring"])
    rect(img, 13, 0, 1, T, "K0")
    rect(img, 14, 0, 1, T, "W0")
    rect(img, 15, 0, 1, T, "K0")
    return img


# West wall frames: rings with a joint or chip in the outer strip; east walls are these mirrored by the engine.
def wall_west_frames(spec):
    base = west_top(spec)
    a, b = base.copy(), base.copy()
    rect(a, 1, 0, 2, 1, "K0")
    px(b, 2, 9, "C1")
    px(b, 1, 10, "K0")
    return [base, a, b]


# A corner block: square plaque with a rosette, framed by the bands of both walls that meet there.
def corner_nw(spec):
    img = north_face(spec)
    rect(img, 0, FRIEZE_Y - 1, 13, FRIEZE_H + 2, "K0")
    rect(img, 1, FRIEZE_Y, 11, FRIEZE_H, "C1")
    rect(img, 0, 0, 1, T, "K0")
    rect(img, 1, 0, 2, 1, "K0")
    pattern(img, ["X.", ".X"], 2, FRIEZE_Y + 1, 9, FRIEZE_H - 2, "K0")
    rect(img, 4, FRIEZE_Y + 2, 5, 4, "K0")
    rect(img, 5, FRIEZE_Y + 3, 3, 2, spec["accent"])
    return img


# The south-west corner from above: a plaque with a rosette inside the outer strip and the floor-side lip.
def corner_sw(spec):
    img = canvas(T, T, "C1")
    rect(img, 0, 0, 1, T, "K0")
    rect(img, 1, 0, 2, T - 3, "C0")
    rect(img, 3, 0, 1, T - 3, "K0")
    rect(img, 0, 13, T, 2, "C0")
    rect(img, 0, 12, T, 1, "K0")
    rect(img, 0, 15, T, 1, "K0")
    rect(img, 13, 0, 1, 3, "K0")
    rect(img, 14, 0, 1, 2, "W0")
    rect(img, 15, 0, 1, 3, "K0")
    rect(img, 14, 2, 2, 1, "K0")
    px(img, 15, 1, "W0")
    rect(img, 3, 3, 10, 9, "K0")
    rect(img, 4, 4, 8, 7, "C1")
    stamp(img, ["..k..", ".kak.", "kaaak", ".kak.", "..k.."], 5, 5, spec["ring"])
    return img


# Corner frames NW, NE, SW, SE.
def wall_corner_frames(spec):
    nw, sw = corner_nw(spec), corner_sw(spec)
    return [nw, mirror(nw), sw, mirror(sw)]


TORCH_BRACKET_HADES = [
    "....kkkkkkkk....",
    "....kCCCCCCk....",
    ".....kCCCCk.....",
    "......kCCk......",
    ".....kkCCkk.....",
    ".....kCCCCk.....",
    "......kkkk......",
]

TORCH_BRACKET_OCEAN = [
    "....kkkkkkkk....",
    "....kwkwwkwk....",
    ".....kwkkwk.....",
    "......kwwk......",
    ".....kkCCkk.....",
    ".....kCCCCk.....",
    "......kkkk......",
]

TORCH_FLAMES = [
    [
        "................",
        "........1.......",
        ".......11.......",
        ".......121..1...",
        "......1221.11...",
        "......12221.....",
        ".....1122211....",
        ".....12222221...",
        "................",
    ],
    [
        "................",
        ".......1........",
        ".......11...1...",
        "......121..11...",
        "......1221.1....",
        ".....122211.....",
        ".....1122221....",
        "....11222221....",
        "................",
    ],
    [
        "................",
        "................",
        "........1.......",
        "...1...121......",
        "...11..1221.....",
        "....1.12221.....",
        ".....1222211....",
        ".....12222221...",
        "................",
    ],
    [
        "................",
        "........1.......",
        "........11......",
        "...1...1221.....",
        "....1..12221....",
        "....1112221.....",
        ".....1222211....",
        "....112222211...",
        "................",
    ],
]

TORCH_FLAME_Y = 0
TORCH_BRACKET_Y = 8


# Torch frames: a contoured bracket with a hard-edged flame that changes shape each frame.
def torch_frames(spec, area):
    bracket = TORCH_BRACKET_HADES if area == "hades" else TORCH_BRACKET_OCEAN
    outer, inner = spec["flame"]
    out = []
    for rows in TORCH_FLAMES:
        img = canvas(T, T)
        fl = seed.sprite(rows, {"1": outer, "2": inner})
        fl = contour(fl)
        img.paste(fl, (0, TORCH_FLAME_Y), fl)
        stamp(img, bracket, 0, TORCH_BRACKET_Y)
        out.append(img)
    return out


# Open north doorway: black passage with step lines, clay jambs with slip and accent fillets, and a threshold slab.
def door_open(spec):
    img = canvas(DOOR_LONG, T, "K0")
    for y in (2, 5, 8):
        rect(img, JAMB + 2, y, DOOR_LONG - 2 * JAMB - 4, 1, spec["line"])
    rect(img, JAMB, 11, DOOR_LONG - 2 * JAMB, 1, "K0")
    rect(img, JAMB, 12, DOOR_LONG - 2 * JAMB, 1, "W0")
    rect(img, JAMB, 13, DOOR_LONG - 2 * JAMB, 2, "C1")
    pattern(img, ["X...", "...."], JAMB + 2, 13, DOOR_LONG - 2 * JAMB - 4, 1, "K0")
    rect(img, JAMB, 15, DOOR_LONG - 2 * JAMB, 1, "K0")
    jambs(img, spec)
    return img


# Both door jambs: clay posts with a slip fillet and an accent line on the opening side.
def jambs(img, spec):
    for x0, sign in ((0, 1), (DOOR_LONG - JAMB, -1)):
        cols = ["K0", "C1", "C1", "W0", spec["accent"], "K0"]
        if sign < 0:
            cols = cols[::-1]
        for i, k in enumerate(cols):
            rect(img, x0 + i, 0, 1, T, k)
        rect(img, x0 + 1, 0, JAMB - 2, 1, "K0")
        rect(img, x0 + 1, 3, 2, 1, "K0")


# Shut north door: vertical clay bars with slip spear points, a bronze cross strap and a red lock plate.
def door_shut(spec):
    img = canvas(DOOR_LONG, T, "K0")
    x0, x1 = JAMB, DOOR_LONG - JAMB
    for x in range(x0 + 1, x1 - 1, 4):
        rect(img, x, 1, 3, 14, "C1")
        rect(img, x + 2, 1, 1, 14, "C0")
        rect(img, x, 13, 3, 1, "W0")
        px(img, x + 1, 14, "W0")
        px(img, x, 14, "K0")
        px(img, x + 2, 14, "K0")
    rect(img, x0, 5, x1 - x0, 1, "K0")
    rect(img, x0, 6, x1 - x0, 2, "C2")
    rect(img, x0, 8, x1 - x0, 1, "K0")
    pattern(img, ["X...", "...."], x0 + 2, 6, x1 - x0 - 4, 1, "K0")
    cx = DOOR_LONG // 2
    rect(img, cx - 5, 2, 10, 11, "K0")
    rect(img, cx - 4, 3, 8, 9, "R1")
    rect(img, cx - 4, 3, 8, 1, "R0")
    rect(img, cx - 1, 5, 2, 2, "K0")
    rect(img, cx - 1, 7, 2, 3, "K0")
    rect(img, cx - 2, 8, 4, 1, "K0")
    for x, y in ((cx - 3, 4), (cx + 2, 4), (cx - 3, 10), (cx + 2, 10)):
        px(img, x, y, "W0")
    jambs(img, spec)
    return img


# North door frames: open, shut.
def door_north_frames(spec):
    return [door_open(spec), door_shut(spec)]


# South door frames: the north door flipped so the threshold faces the floor above it.
def door_south_frames(spec):
    return [flip(f) for f in door_north_frames(spec)]


# West door frames: the north door turned so its outer edge lies on the left.
def door_west_frames(spec):
    return [f.transpose(Image.Transpose.ROTATE_90) for f in door_north_frames(spec)]


TILE_MARKS = {
    "hades": [
        (7, 7, [".X.", "XXX", ".X."]),
        (5, 6, ["XX...", "..XXX"]),
        (10, 9, ["XX", "X."]),
        (7, 7, [".X.", "XXX", ".X."]),
    ],
    "ocean": [
        (5, 7, [".XX...", "X..X.X", "....X."]),
        (4, 4, [".XX...", "X..X.X", "....X.", "......", "......", "...XX.", "..X..X"]),
        (6, 7, [".X.", "X.X", ".X."]),
        (5, 7, [".XX...", "X..X.X", "....X."]),
    ],
}

FLOOR_JOINTS = [(True, True), (True, False), (True, False), (True, False),
                (True, False), (True, True), (True, False), (True, False)]


CORNER_CROSS = ((0, 0), (1, 0), (0, 1), (T - 1, 0), (0, T - 1))


# Floor frames: ground with slab joints (Hades) or a cross at every tile corner (Ocean), plus faint marks on 4..7.
def floor_frames(spec, area):
    out = []
    for i, (top, left) in enumerate(FLOOR_JOINTS):
        img = canvas(T, T, spec["ground"])
        if spec["joints"]:
            if top:
                rect(img, 0, 0, T, 1, spec["line"])
            if left:
                rect(img, 0, 0, 1, T, spec["line"])
        else:
            for x, y in CORNER_CROSS:
                px(img, x, y, spec["line"])
        if i >= 4:
            x, y, rows = TILE_MARKS[area][i - 4]
            pattern(img, rows, x, y, len(rows[0]), len(rows), spec["line"])
        out.append(img)
    return out
