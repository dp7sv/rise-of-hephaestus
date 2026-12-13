from PIL import Image, ImageDraw

from hhart.grid import flip, mirror

from . import seed
from .palette import rgba
from .style import canvas, contour, pattern, px, rect, stamp

T = 16
DOOR_LONG = 80
JAMB = 6
FRIEZE_Y = 3
FRIEZE_H = 8
SIDE_RING_Y = 3
TORCH_FPS = 10


# Straight 1 px line between two points in a palette key.
def line(img, a, b, key):
    ImageDraw.Draw(img).line([a, b], fill=rgba(key))


# Door frames for every side from the open and shut north doors.
def door_set(open_, shut):
    north = [open_, shut]
    return {
        "door.north": north,
        "door.south": [flip(f) for f in north],
        "door.west": [f.transpose(Image.Transpose.ROTATE_90) for f in north],
    }


# ---------------------------------------------------------------------------------------------
# Sea Cave
# ---------------------------------------------------------------------------------------------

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

DOTS = ["X...", "...."]

TONGUES16 = [
    ".X...X...X...X..",
    "XXX.XXX.XXX.XXX.",
    "XXX.XXX.XXX.XXX.",
    "XXX.XXX.XXX.XXX.",
    "XXX.XXX.XXX.XXX.",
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

SEA = {
    "ground": "S0", "line": "S1", "accent": "S2",
    "frieze": WAVE16, "lower": DOTS, "foot": TONGUES16,
    "metopes": (DOLPHIN, SHELL), "ring": {"a": "S2"},
    "flame": ("L1", "W0"),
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


# The south wall top seen from above: slip lip facing the floor, then the foot band of tongues.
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


TORCH_BRACKET = [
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


# Sconce frames: a contoured shell bracket with a hard-edged flame that changes shape each frame.
def torch_frames(spec):
    outer, inner = spec["flame"]
    out = []
    for rows in TORCH_FLAMES:
        img = canvas(T, T)
        fl = seed.sprite(rows, {"1": outer, "2": inner})
        fl = contour(fl)
        img.paste(fl, (0, TORCH_FLAME_Y), fl)
        stamp(img, TORCH_BRACKET, 0, TORCH_BRACKET_Y)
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
    lock_plate(img, DOOR_LONG // 2)
    jambs(img, spec)
    return img


# Red lock plate with a keyhole and four slip rivets, centred on column cx.
def lock_plate(img, cx):
    rect(img, cx - 5, 2, 10, 11, "K0")
    rect(img, cx - 4, 3, 8, 9, "R1")
    rect(img, cx - 4, 3, 8, 1, "R0")
    rect(img, cx - 1, 5, 2, 2, "K0")
    rect(img, cx - 1, 7, 2, 3, "K0")
    rect(img, cx - 2, 8, 4, 1, "K0")
    for x, y in ((cx - 3, 4), (cx + 2, 4), (cx - 3, 10), (cx + 2, 10)):
        px(img, x, y, "W0")


SEA_MARKS = [
    (5, 7, [".XX...", "X..X.X", "....X."]),
    (4, 4, [".XX...", "X..X.X", "....X.", "......", "......", "...XX.", "..X..X"]),
    (6, 7, [".X.", "X.X", ".X."]),
    (5, 7, [".XX...", "X..X.X", "....X."]),
]

CORNER_CROSS = ((0, 0), (1, 0), (0, 1), (T - 1, 0), (0, T - 1))
DETAIL_FRAMES = 4


# Sea floor frames: wet stone with a cross at every tile corner, plus faint wave marks on 4..7.
def sea_floor_frames(spec):
    out = []
    for i in range(2 * DETAIL_FRAMES):
        img = canvas(T, T, spec["ground"])
        for x, y in CORNER_CROSS:
            px(img, x, y, spec["line"])
        if i >= DETAIL_FRAMES:
            x, y, rows = SEA_MARKS[i - DETAIL_FRAMES]
            pattern(img, rows, x, y, len(rows[0]), len(rows), spec["line"])
        out.append(img)
    return out


# Every Sea Cave tile sprite by suffix: (frames, fps).
def sea_frames():
    s = SEA
    out = {
        "floor": (sea_floor_frames(s), 0),
        "wall.north": (wall_north_frames(s), 0),
        "wall.south": (wall_south_frames(s), 0),
        "wall.west": (wall_west_frames(s), 0),
        "wall.corner": (wall_corner_frames(s), 0),
        "wall.torch": (torch_frames(s), TORCH_FPS),
    }
    out.update({k: (v, 0) for k, v in door_set(door_open(s), door_shut(s)).items()})
    return out


# ---------------------------------------------------------------------------------------------
# Lemnos: Hephaestus' workshop of dressed clay masonry, meander frieze, tool racks, wall forges
# ---------------------------------------------------------------------------------------------

MEANDER6 = [
    "XXXXXXX.",
    "X.....X.",
    "X.XXX.X.",
    "X.X...X.",
    "X.XXXXX.",
    "X.......",
]

LM_BAND_Y = 3
LM_COURSE_Y = 10
LM_JOINTS = (3, 11)

TOOL_RACKS = [
    [
        "kkkkkkkkkkkkkkkk",
        "..C.........C...",
        ".kkk.......kkk..",
        ".k.k........k...",
        ".k.k........k...",
        "..k.........k...",
        ".kkk........k...",
        ".k.k........k...",
        "k...k....kkkkkkk",
        "k...k....kkkkkkk",
        ".k.k.....kk...kk",
        "................",
    ],
    [
        "kkkkkkkkkkkkkkkk",
        "...C........C.C.",
        "..kkk.......k.k.",
        "...k........k.k.",
        "...k........k.k.",
        "...k........k.k.",
        "...k.......kk.k.",
        "kkkkkkk....kk.k.",
        "kkkkkkk....kk.kk",
        "kkkkkkk.....k.kk",
        "kk...kk.......k.",
        "................",
    ],
]

FORGE_HOOD = [
    "................",
    "....kkkkkkkk....",
    "...kbbkbbkbbk...",
    "..kbbbkbbkbbbk..",
    "..kbbkkkkkkbbk..",
    ".kbbk......kbbk.",
    ".kbk........kbk.",
    ".kbk........kbk.",
    ".kbk........kbk.",
    ".kbk........kbk.",
    ".kbk........kbk.",
    ".kbk........kbk.",
    "kkkkkkkkkkkkkkkk",
    "kCCkCCCkkCCCkCCk",
    "kkkkkkkkkkkkkkkk",
    "................",
]

FORGE_FIRES = [
    [
        "..o.....",
        "..oo..o.",
        ".oOo..o.",
        ".oOO.oo.",
        "ooOOooOo",
        "oOOOOOOo",
        "RoRRoRRo",
    ],
    [
        "....o...",
        ".o..oo..",
        ".oo.oOo.",
        "oOo.oOo.",
        "oOOooOOo",
        "oOOOOOOo",
        "RRoRRoRR",
    ],
    [
        "........",
        ".....o..",
        "..o..oo.",
        ".oo.oOo.",
        ".oOooOOo",
        "oOOOOOOo",
        "oRRoRRoR",
    ],
    [
        "...o....",
        "...oo...",
        "o..oOo..",
        "oo.oOo.o",
        "oOooOOoo",
        "oOOOOOOo",
        "RoRRoRRo",
    ],
]

FORGE_FIRE_AT = (4, 5)

LM_PLAQUE_ANVIL = [
    "kkkkkkkkk",
    ".kkkkkkk.",
    "...kkk...",
    "...kkk...",
    "..kkkkk..",
]


# Lemnos north face: clay coping, a meander frieze, then a course of dressed blocks with drafted top edges.
def lemnos_face():
    img = canvas(T, T, "C1")
    rect(img, 0, 0, T, 1, "K0")
    rect(img, 0, 1, T, 1, "C0")
    rect(img, 0, 2, T, 1, "K0")
    pattern(img, MEANDER6, 0, LM_BAND_Y, T, len(MEANDER6), "K0")
    rect(img, 0, LM_BAND_Y + len(MEANDER6), T, 1, "K0")
    lemnos_course(img, LM_COURSE_Y)
    return img


# One course of dressed blocks at row y (rows y..y+4): slip draft line, clay face, joints, black base line.
def lemnos_course(img, y):
    rect(img, 0, y, T, 1, "W0")
    rect(img, 0, y + 1, T, 4, "C1")
    rect(img, 0, y + 4, T, 1, "C0")
    for x in LM_JOINTS:
        rect(img, x, y, 1, 5, "K0")
    rect(img, 0, y + 5, T, 1, "K0")


# Lemnos north frames: four faces with chips and cracks, then two racks of hanging tongs and hammers.
def lemnos_north_frames():
    base = lemnos_face()
    out = [base.copy() for _ in range(4)]
    px(out[1], 7, 12, "C0")
    px(out[1], 8, 13, "C0")
    rect(out[2], 13, 1, 1, 2, "K0")
    px(out[3], 6, 1, "K0")
    px(out[3], 14, 12, "K0")
    px(out[3], 15, 13, "K0")
    for rows in TOOL_RACKS:
        img = base.copy()
        rect(img, 0, LM_BAND_Y, T, T - LM_BAND_Y - 1, "C1")
        stamp(img, rows, 0, LM_BAND_Y)
        out.append(img)
    return out


# Lemnos south top from above: slip lip, a course of coping blocks pinned with bronze dowels, red fillet, clay foot.
def lemnos_south_top():
    img = canvas(T, T, "C1")
    rect(img, 0, 0, T, 1, "K0")
    rect(img, 0, 1, T, 1, "W0")
    rect(img, 0, 2, T, 1, "K0")
    for x in (7, 15):
        rect(img, x, 3, 1, 7, "K0")
    for x in (2, 10):
        rect(img, x, 5, 3, 3, "K0")
        px(img, x + 1, 6, "C2")
    rect(img, 0, 3, T, 1, "C2")
    rect(img, 0, 10, T, 1, "K0")
    rect(img, 0, 11, T, 1, "R1")
    rect(img, 0, 12, T, 1, "K0")
    rect(img, 0, 13, T, 2, "C0")
    rect(img, 0, 15, T, 1, "K0")
    return img


# Lemnos south frames: one coping course with a chipped and a cracked variant.
def lemnos_south_frames():
    base = lemnos_south_top()
    a, b = base.copy(), base.copy()
    rect(a, 4, 13, 1, 2, "K0")
    line(b, (11, 3), (13, 5), "K0")
    return [base, a, b]


# The south top turned so its floor-side lip faces east: the west wall seen from above.
def turn_west(img):
    return img.transpose(Image.Transpose.ROTATE_270)


# Lemnos west frames: the coping turned to face the floor.
def lemnos_west_frames():
    return [turn_west(f) for f in lemnos_south_frames()]


# Bands of the Lemnos wall top from the outer edge inwards, as the south top shows them bottom to top.
LM_TOP_BANDS = ["K0", "C0", "C0", "K0", "R1", "K0"] + ["C1"] * 6 + ["C2", "K0", "W0", "K0"]
LM_CORNER_DOWEL = (6, 5)


# Lemnos corners: a plaque with a black-figure anvil at NW, the wall-top bands mitred round a dowelled block at SW.
def lemnos_corner_frames():
    nw = lemnos_face()
    rect(nw, 0, LM_BAND_Y - 1, 13, 8, "K0")
    rect(nw, 1, LM_BAND_Y, 11, 6, "C1")
    stamp(nw, LM_PLAQUE_ANVIL, 2, LM_BAND_Y + 1)
    rect(nw, 0, 0, 1, T, "K0")
    sw = canvas(T, T)
    for y in range(T):
        for x in range(T):
            px(sw, x, y, LM_TOP_BANDS[min(x, T - 1 - y)])
    dx, dy = LM_CORNER_DOWEL
    rect(sw, dx, dy, 3, 3, "K0")
    px(sw, dx + 1, dy + 1, "C2")
    return [nw, mirror(nw), sw, mirror(sw)]


# Wall forge frames: a dark clay hood and bronze sill around a hearth whose fire and coals flicker.
def lemnos_forge_frames():
    out = []
    for rows in FORGE_FIRES:
        img = seed.sprite(FORGE_HOOD)
        rect(img, 4, 5, 8, 7, "K0")
        stamp(img, rows, *FORGE_FIRE_AT)
        out.append(img)
    return out


# Lemnos door jambs: clay posts of stacked blocks with a slip fillet and a red line on the opening side.
def lemnos_jambs(img):
    for x0, sign in ((0, 1), (DOOR_LONG - JAMB, -1)):
        cols = ["K0", "C1", "C1", "W0", "R1", "K0"]
        if sign < 0:
            cols = cols[::-1]
        for i, k in enumerate(cols):
            rect(img, x0 + i, 0, 1, T, k)
        inner = x0 + 1 if sign > 0 else x0 + JAMB - 4
        for y in (0, 5, 10, 15):
            rect(img, inner, y, 3, 1, "K0")


# Lemnos open door: a sooty passage with worn step lines, a clay threshold slab and block jambs.
def lemnos_door_open():
    img = canvas(DOOR_LONG, T, "K0")
    for y in (2, 5, 8):
        rect(img, JAMB + 2, y, DOOR_LONG - 2 * JAMB - 4, 1, "K1")
    rect(img, JAMB, 12, DOOR_LONG - 2 * JAMB, 1, "W0")
    rect(img, JAMB, 13, DOOR_LONG - 2 * JAMB, 2, "C1")
    for x in range(JAMB + 9, DOOR_LONG - JAMB, 17):
        rect(img, x, 13, 1, 2, "K0")
    rect(img, JAMB, 15, DOOR_LONG - 2 * JAMB, 1, "K0")
    lemnos_jambs(img)
    return img


LEMNOS_LEAF_W = 9


# Lemnos shut door: bronze-plated leaves with rivet rows, a black iron strap and the red lock plate.
def lemnos_door_shut():
    img = canvas(DOOR_LONG, T, "K0")
    x0, x1 = JAMB, DOOR_LONG - JAMB
    for x in range(x0 + 1, x1 - 1, LEMNOS_LEAF_W + 1):
        w = min(LEMNOS_LEAF_W, x1 - 1 - x)
        rect(img, x, 1, w, 14, "C2")
        rect(img, x, 1, w, 1, "W0")
        rect(img, x + w - 1, 2, 1, 13, "C1")
        for y in (3, 12):
            for rx in range(x + 1, x + w - 1, 3):
                px(img, rx, y, "K0")
    rect(img, x0, 6, x1 - x0, 3, "K0")
    rect(img, x0, 7, x1 - x0, 1, "C0")
    lock_plate(img, DOOR_LONG // 2)
    lemnos_jambs(img)
    return img


LEMNOS_MARKS = [
    (6, 6, [".XX.", "X..X", "X..X", ".XX."]),
    (4, 9, ["X.X"]),
    (8, 4, ["X...", ".X..", ".XX.", "...X", "...X"]),
    (9, 10, ["XX", "X."]),
]

LEMNOS_JOINTS = [(True, True), (True, False), (True, False), (True, False),
                 (True, False), (True, True), (True, False), (True, False)]


# Lemnos floor frames: black slabs with sooty joints; rare hammer dents, rivets, cracks and chips.
def lemnos_floor_frames():
    out = []
    for i, (top, left) in enumerate(LEMNOS_JOINTS):
        img = canvas(T, T, "K0")
        if top:
            rect(img, 0, 0, T, 1, "K1")
        if left:
            rect(img, 0, 0, 1, T, "K1")
        if i >= DETAIL_FRAMES:
            x, y, rows = LEMNOS_MARKS[i - DETAIL_FRAMES]
            pattern(img, rows, x, y, len(rows[0]), len(rows), "K1")
        out.append(img)
    return out


# Every Lemnos tile sprite by suffix: (frames, fps).
def lemnos_frames():
    out = {
        "floor": (lemnos_floor_frames(), 0),
        "wall.north": (lemnos_north_frames(), 0),
        "wall.south": (lemnos_south_frames(), 0),
        "wall.west": (lemnos_west_frames(), 0),
        "wall.corner": (lemnos_corner_frames(), 0),
        "wall.torch": (lemnos_forge_frames(), TORCH_FPS),
    }
    out.update({k: (v, 0) for k, v in door_set(lemnos_door_open(), lemnos_door_shut()).items()})
    return out


# ---------------------------------------------------------------------------------------------
# Etna: raw basalt inside the volcano, columnar walls, cracked floor, fire vents
# ---------------------------------------------------------------------------------------------

# Floor cracks meet the tile edges only at these ports, so any frame lines up with any other.
PORTS = {"n": (5, 0), "s": (5, T - 1), "w": (0, 10), "e": (T - 1, 10),
         "n2": (12, 0), "s2": (12, T - 1), "w2": (0, 3), "e2": (T - 1, 3)}

# Per frame: crack polylines (port names or points), an optional glowing segment, and vesicle pits.
ETNA_CRACKS = [
    ([["n", (7, 6), "e"]], None, []),
    ([["w", (6, 11), (9, 8), "n2"]], None, []),
    ([["n2", (11, 7), (8, 11), "s"], [(11, 7), "e"]], None, []),
    ([["w2", (5, 5), (8, 4)]], None, []),
    ([["w", (6, 9), (10, 10), "s2"]], ((6, 9), (10, 10)), []),
    ([["n", (5, 6), (9, 9), "s"]], None, [(12, 4), (13, 5), (11, 6)]),
    ([["e2", (10, 5), (4, 8), "w"]], None, [(3, 13)]),
    ([["s", (6, 11)]], None, [(10, 5), (11, 6), (9, 7), (12, 8)]),
]


# Etna floor frames: brown-black basalt plates parted by sparse black cracks; one rare crack glows red.
def etna_floor_frames():
    out = []
    for cracks, glow, pits in ETNA_CRACKS:
        img = canvas(T, T, "K1")
        for path in cracks:
            pts = [PORTS[p] if isinstance(p, str) else p for p in path]
            for a, b in zip(pts, pts[1:]):
                line(img, a, b, "K0")
        if glow:
            p, q = glow
            line(img, p, q, "R0")
            px(img, (p[0] + q[0]) // 2, (p[1] + q[1]) // 2, "R1")
        for x, y in pits:
            px(img, x, y, "K0")
        out.append(img)
    return out


# Column specs for the north face: (x of left joint, width, cap row, fracture row or None).
ETNA_COLUMNS = [
    [(0, 5, 2, None), (5, 6, 4, 10), (11, 5, 1, None)],
    [(0, 6, 4, None), (6, 5, 1, 7), (11, 5, 3, None)],
    [(0, 5, 1, 9), (5, 5, 3, None), (10, 6, 2, None)],
    [(0, 6, 3, None), (6, 5, 2, None), (11, 5, 4, 9)],
]

ETNA_BASE_Y = 13
CAP_H = 2


# One prismatic basalt column: pale cap, a clay face and a dark face split by a hard edge, black joint and an optional fracture.
def basalt_column(img, x, w, top, fracture):
    shaft = top + 1 + CAP_H
    lit = (w - 1) // 2 + 1
    rect(img, x, top, 1, ETNA_BASE_Y - top, "K0")
    rect(img, x + 1, top, w - 1, 1, "K0")
    rect(img, x + 1, top + 1, w - 1, CAP_H, "C1")
    rect(img, x + 1, shaft, lit - 1, ETNA_BASE_Y - shaft, "C0")
    rect(img, x + lit, shaft, w - lit, ETNA_BASE_Y - shaft, "K1")
    if fracture:
        rect(img, x + 1, fracture, lit - 1, 1, "K0")
        rect(img, x + lit, fracture + 1, w - lit, 1, "K0")


# Etna north face: prismatic basalt columns of uneven height over a strip of black rubble.
def etna_face(cols):
    img = canvas(T, T, "K0")
    for x, w, top, fr in cols:
        basalt_column(img, x, w, top, fr)
    rect(img, 0, ETNA_BASE_Y, T, 1, "K0")
    rect(img, 0, ETNA_BASE_Y + 1, T, 1, "K1")
    for x in (2, 7, 12):
        px(img, x, ETNA_BASE_Y + 1, "K0")
    rect(img, 0, T - 1, T, 1, "K0")
    return img


ETNA_SEAM = [(5, y) for y in range(6, 13)]
SEAM_CORE = [(5, 9), (5, 10)]
SULPHUR = [(2, 6), (3, 6), (2, 7), (11, 9), (12, 9), (11, 10)]


# Etna north frames: four column runs, then one whose joint glows with a lava seam and one crusted with sulphur.
def etna_north_frames():
    out = [etna_face(c) for c in ETNA_COLUMNS]
    seam = etna_face(ETNA_COLUMNS[0])
    for x, y in ETNA_SEAM:
        px(seam, x, y, "R1")
    for x, y in SEAM_CORE:
        px(seam, x, y, "F0")
    out.append(seam)
    sul = etna_face(ETNA_COLUMNS[2])
    for x, y in SULPHUR:
        px(sul, x, y, "V2")
    out.append(sul)
    return out


# Hexagonal column tops seen from above, 16 wide; "k" joints, "b" faces, "c" lighter facet, "d" rubble.
ETNA_TOPS = [
    "kkkkkkkkkkkkkkkk",
    "cccccccccccccccc",
    "kkkkkkkkkkkkkkkk",
    "kkcccckkkkccccck",
    "kccccbbkkccccbbk",
    "kcbbbbbkkcbbbbbk",
    "kbbbbbbkkbbbbbbk",
    "kkbbbbkkdkbbbbkk",
    "dkkkkkkddkkkkkkd",
    "ddkdddkddkddkddd",
    "dddddddddddddddd",
    "kkkkkkkkkkkkkkkk",
    "bbbbbbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbb",
    "dddddddddddddddd",
    "kkkkkkkkkkkkkkkk",
]


# Etna south top from above: a row of hexagonal column heads behind a pale lip, over a rubble foot.
def etna_south_top():
    return seed.sprite(ETNA_TOPS, {"b": "C0", "c": "C1", "d": "K1"})


# Etna south frames: the column heads with a cracked and a split variant.
def etna_south_frames():
    base = etna_south_top()
    a, b = base.copy(), base.copy()
    line(a, (3, 4), (5, 6), "K0")
    line(b, (11, 4), (12, 7), "K0")
    px(b, 4, 13, "K0")
    return [base, a, b]


# Etna west frames: the column heads turned to face the floor.
def etna_west_frames():
    return [turn_west(f) for f in etna_south_frames()]


ETNA_BOULDER = [
    "..kkkkkkkk..",
    ".kccccccbbk.",
    "kccccccbbbbk",
    "kcccbbbbkbbk",
    "kbbbbbbkbbbk",
    "kbbbbbbbbbdk",
    "kbbkbbbbbddk",
    ".kbbkbbbddk.",
    "..kkkkkkkk..",
]


# Etna corners: a squat boulder over rubble at NW, a boulder on the rubble foot at SW, mirrored for the east.
def etna_corner_frames():
    nw = etna_face(ETNA_COLUMNS[1])
    rect(nw, 0, 0, 14, ETNA_BASE_Y, "K0")
    stamp(nw, ETNA_BOULDER, 1, 3, {"b": "C0", "c": "C1", "d": "K1"})
    sw = canvas(T, T, "K0")
    tops = etna_south_top()
    sw.paste(tops.crop((0, 11, T, T)), (0, 11))
    stamp(sw, ETNA_BOULDER, 1, 1, {"b": "C0", "c": "C1", "d": "K1"})
    rect(sw, 14, 0, 1, 11, "C1")
    return [nw, mirror(nw), sw, mirror(sw)]


VENT_MOUTH = [
    "....kkk..kkk....",
    "...kRRRkkRRRk...",
    "..kRoooRRoooRk..",
    "..kRoOOOOOOoRk..",
    "...kRRooooRRk...",
    "....kkRRRRkk....",
    "......kkkk......",
]

VENT_FLAMES = [
    [
        "......1.........",
        "......11...1....",
        ".....121..11....",
        ".....1221.1.....",
        "....12221.......",
        "....122221......",
        ".....12221......",
        "......121.......",
    ],
    [
        "..........1.....",
        "....1....11.....",
        "....11..121.....",
        ".....1.1221.....",
        "......12221.....",
        ".....122221.....",
        "......12221.....",
        "......121.......",
    ],
    [
        "........1.......",
        ".......11.......",
        ".......121......",
        "...1..1221......",
        "...11.12221.....",
        "....1122221.....",
        ".....12221......",
        "......121.......",
    ],
    [
        "................",
        "....1...........",
        "....11...1......",
        ".....1..121.....",
        ".....1.12221....",
        "......1222211...",
        "......12221.....",
        "......121.......",
    ],
]

VENT_FLAME_Y = 1
VENT_MOUTH_Y = 8


# Etna vent frames: a jagged glowing fissure rimmed in red, and a hard-edged jet of fire that gutters.
def etna_vent_frames():
    out = []
    for rows in VENT_FLAMES:
        img = canvas(T, T)
        fl = contour(seed.sprite(rows, {"1": "F0", "2": "F1"}))
        img.paste(fl, (0, VENT_FLAME_Y - 1), fl)
        stamp(img, VENT_MOUTH, 0, VENT_MOUTH_Y)
        out.append(img)
    return out


# Etna door jambs: rough basalt columns with a lighter cap edge facing the opening.
def etna_jambs(img):
    for x0, sign in ((0, 1), (DOOR_LONG - JAMB, -1)):
        cols = ["K0", "C0", "C0", "K1", "C1", "K0"]
        if sign < 0:
            cols = cols[::-1]
        for i, k in enumerate(cols):
            rect(img, x0 + i, 0, 1, T, k)
        for y, dx in ((4, 1), (11, 2)):
            line(img, (x0 + dx, y), (x0 + dx + 2, y + 1), "K0")


# Etna open door: a cave throat with rubble lines and a lip of column heads.
def etna_door_open():
    img = canvas(DOOR_LONG, T, "K0")
    for y, inset in ((2, 10), (5, 8), (8, 6)):
        for x in range(JAMB + inset, DOOR_LONG - JAMB - inset, 7):
            rect(img, x, y, 4, 1, "K1")
    rect(img, JAMB, 12, DOOR_LONG - 2 * JAMB, 1, "C1")
    rect(img, JAMB, 13, DOOR_LONG - 2 * JAMB, 2, "C0")
    for x in range(JAMB + 4, DOOR_LONG - JAMB, 8):
        rect(img, x, 12, 1, 3, "K0")
    rect(img, JAMB, 15, DOOR_LONG - 2 * JAMB, 1, "K0")
    etna_jambs(img)
    return img


# Etna shut door: heavy bronze bars with dark lines, two black cross straps and the red lock plate.
def etna_door_shut():
    img = canvas(DOOR_LONG, T, "K0")
    x0, x1 = JAMB, DOOR_LONG - JAMB
    for x in range(x0 + 1, x1 - 1, 5):
        rect(img, x, 0, 4, T, "C2")
        rect(img, x + 3, 0, 1, T, "C0")
        rect(img, x + 1, 0, 1, T, "C1")
    for y in (3, 11):
        rect(img, x0, y, x1 - x0, 2, "K0")
    lock_plate(img, DOOR_LONG // 2)
    etna_jambs(img)
    return img


# Every Etna tile sprite by suffix: (frames, fps).
def etna_frames():
    out = {
        "floor": (etna_floor_frames(), 0),
        "wall.north": (etna_north_frames(), 0),
        "wall.south": (etna_south_frames(), 0),
        "wall.west": (etna_west_frames(), 0),
        "wall.corner": (etna_corner_frames(), 0),
        "wall.torch": (etna_vent_frames(), TORCH_FPS),
    }
    out.update({k: (v, 0) for k, v in door_set(etna_door_open(), etna_door_shut()).items()})
    return out


AREA_FRAMES = {"sea": sea_frames, "lemnos": lemnos_frames, "etna": etna_frames}
