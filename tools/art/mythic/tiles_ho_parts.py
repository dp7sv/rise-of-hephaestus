from hhart.color import bayer
from hhart.grid import mirror

from .style import Canvas

T = 16
DOOR_LONG = 80
JAMB = 6
FADE = 2

SPECS = {
    "lemnos": {
        "name": "lemnos",
        "base": "K3", "lit": "K4", "shade": "K2", "joint": "K1", "hi": "K5",
        "top": ("K2",), "top_edge": "K3", "top_joint": "K0",
        "lip_w": ("K4", "K3"), "lip_s": ("K5", "K4"),
        "cap": ("K5", "B1", "B0", "K1"), "brick": ("K5", "K4", "K3", "K1"), "foot": ("K2", "K1"),
        "jamb": ("K0", "K6", "K5", "K3"),
        "dark": ("K0", "K1", "K2"), "accent": ("R2", "F0", "F1", "F2"),
        "bar": ("K0", "B2", "B1", "B0"), "plate": ("K0", "B0", "B1", "B2"), "knob": "F2", "rivet": "B2",
        "crust": None,
    },
    "etna": {
        "name": "etna",
        "base": "E0", "lit": "A0", "shade": "K2", "joint": "K1", "hi": "E1",
        "top": ("K2",), "top_edge": "E0", "top_joint": "K0",
        "lip_w": ("E1", "A0"), "lip_s": ("E1", "A0"),
        "cap": ("E1", "A0", "K2", "K1"), "foot": ("K2", "K1"),
        "jamb": ("K0", "E1", "A0", "K2"),
        "dark": ("K0", "K1", "R0"), "accent": ("R2", "R3", "F0", "F1"),
        "bar": ("K0", "K5", "K4", "K2"), "plate": ("K0", "K2", "K4", "K5"), "knob": "R3", "rivet": "K6",
        "crust": None,
    },
    "sea": {
        "name": "sea",
        "base": "T1", "lit": "T2", "shade": "G0", "joint": "T0", "hi": "T3",
        "top": ("G0",), "top_edge": "T1", "top_joint": "K0",
        "lip_w": ("T2", "T1"), "lip_s": ("T3", "T2"),
        "cap": ("T3", "T2", "T1", "T0"), "brick": ("T3", "T2", "T1", "T0"), "foot": ("T1", "T0"),
        "jamb": ("K0", "T3", "T2", "T1"),
        "dark": ("K0", "D0", "T0"), "accent": ("D0", "D1", "D2", "L1"),
        "bar": ("K0", "B1", "B0", "E0"), "plate": ("K0", "B0", "B1", "B2"), "knob": "B2", "rivet": "B2",
        "crust": ("K6", "K5", "H1"),
    },
}

# Floor frames as (joint along the top edge, joint along the left edge). A tile owns the joints on its top
# and left edges, so slabs are unions of tiles: coursed rows of slabs of random length.
FLOOR_EDGES = [(True, True), (True, False), (True, True), (True, False),
               (True, True), (True, False), (False, True), (True, True)]

CRACK = (3, 5, ["j.......",
                ".jl.....",
                ".jl.....",
                "..jjl...",
                "....jl..",
                "....jl..",
                ".....jjl",
                ".......j"])
CHIP = (9, 2, ["....sj",
               "...sjl",
               "..sjl.",
               "sjjl..",
               "jll..."])
PUDDLE = (3, 6, ["..sss.....",
                 ".swwwss...",
                 "swwgwwwss.",
                 ".swwwwwwws",
                 "..sswwgws.",
                 "....ssss.."])
BARNACLES = (4, 5, ["..c.....",
                    ".cdc..c.",
                    "..c..cdc",
                    "......c.",
                    ".c......",
                    "cdc.....",
                    ".c......"])
HOLLOW = (4, 8, ["..sss...",
                 ".sssss..",
                 "ssssss..",
                 ".ssssl..",
                 "..lll..."])
SOOT = (3, 5, ["..s.s.s...",
               ".s.s.s.s..",
               "s.sssss.s.",
               ".sssssss.s",
               "s.sssss.s.",
               ".s.s.s.s..",
               "...s.s...."])
FLOOR_MARKS = {
    "lemnos": [CRACK, HOLLOW, CHIP, SOOT],
    "sea": [CRACK, BARNACLES, PUDDLE, CHIP],
}
# Worn pits on Lemnos' plain floor frames: (x, y) of a 2 px hollow with a lit lower edge.
LEMNOS_PITS = [[(10, 11)], [(5, 8)], [], [(12, 5), (4, 12)]]


# Floor canvas for one frame: base stone with optional top/left joints (dark line, lit line inside) whose
# ends fade so joints meet in worn corners.
def floor_base(spec, top, left):
    base, lit, shade, joint = spec["base"], spec["lit"], spec["shade"], spec["joint"]
    cv = Canvas(T, T, base)
    if top:
        for x in range(T):
            cv.set(x, 0, shade if x >= T - FADE or (x < FADE and not left) else joint)
            if 0 < x < T - 1:
                cv.set(x, 1, lit)
    if left:
        for y in range(T):
            cv.set(0, y, shade if y >= T - FADE or (y < FADE and not top) else joint)
            if 0 < y < T - 1:
                cv.set(1, y, lit)
    return cv


# Paint an overlay grid at (x0, y0) using the spec's floor keys.
def mark(cv, spec, x0, y0, rows):
    keys = {"j": spec["joint"], "s": spec["shade"], "l": spec["lit"], "h": spec["hi"],
            "w": "T0", "g": "T2", "c": "T2", "d": "T0"}
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != ".":
                cv.set(x0 + i, y0 + j, keys[c])


# The eight coursed floor frames of Lemnos or the Sea Cave: four plain, then four with a crack, chip, soot or
# similar mark.
def slab_floor_frames(spec):
    out = []
    marks = FLOOR_MARKS[spec["name"]]
    for i, (top, left) in enumerate(FLOOR_EDGES):
        cv = floor_base(spec, top, left)
        if i >= 4:
            mark(cv, spec, *marks[i - 4])
        elif spec["name"] == "lemnos":
            for x, y in LEMNOS_PITS[i]:
                mark(cv, spec, x, y, ["ss", "jl"])
        out.append(cv.image())
    return out


# Etna crack networks: cracks reach the tile edges only at the corners, where they meet the cracks of whichever
# neighbours have one, so any frame sits beside any other and plates span several tiles. Each frame lists its
# crack polylines; FISSURE is the frame whose crack glows faintly along FISSURE_SPAN of its pixels.
ETNA_CRACKS = [
    [[(0, 0), (9, 3), (15, 15)], [(9, 3), (13, 2)]],
    [[(15, 0), (13, 9), (0, 15)]],
    [[(0, 0), (3, 10), (15, 15)], [(3, 10), (8, 7)]],
    [],
    [[(15, 0), (6, 4), (0, 15)]],
    [[(0, 15), (7, 8), (15, 15)]],
    [[(0, 0), (9, 3), (15, 15)]],
    [],
]
FISSURE = 4
FISSURE_SPAN = (2, 10)
# Etna floor detail overlays at (x, y), one per detail frame (None for none): a loose pebble, cinders and ash,
# a vesicle cluster. "." keeps the stone.
ETNA_MARKS = [
    None,
    (9, 3, ["..pq..",
            ".pqqo.",
            "..pp..",
            "......",
            "pq...."]),
    (2, 10, ["..ac....",
             ".acc..o.",
             "..a..ao.",
             "....a...",
             ".o......"]),
    (5, 5, [".pq...",
            ".pq.pq",
            "......",
            "pq....",
            "......"]),
]
# Vesicle pits on Etna's plain frames.
ETNA_PITS = [[(11, 3)], [(11, 11), (3, 4)], [(3, 11)], [(5, 5), (11, 10)]]
ETNA_FLOOR_KEYS = {"a": "K4", "c": "K5", "o": "K2", "p": "K1", "q": "A0"}


# Pixels of a polyline drawn with 8-connected Bresenham steps.
def polyline(pts):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x1 > x0 else -1), (1 if y1 > y0 else -1)
        err = dx + dy
        x, y = x0, y0
        while True:
            out.append((x, y))
            if (x, y) == (x1, y1):
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy
    return out


# Etna floor: dark red-brown basalt broken by a crack network; the stone just below each crack catches the
# light; detail frames add a thin ember fissure, sulphur, cinders or vesicles.
def etna_floor_frames(spec):
    out = []
    for i, lines in enumerate(ETNA_CRACKS):
        cv = Canvas(T, T, spec["base"])
        crack = [p for ln in lines for p in polyline(ln)]
        for x, y in crack:
            cv.set(x, y, spec["joint"])
        for x, y in crack:
            if (x, y + 1) not in crack and y + 1 < T and (x - 1, y + 1) not in crack:
                cv.set(x, y + 1, spec["lit"])
        if i == FISSURE:
            lo, hi = FISSURE_SPAN
            for n, (x, y) in enumerate(crack[lo:hi]):
                cv.set(x, y, "R1" if n in (3, 4) else "R0")
        if i >= 4 and ETNA_MARKS[i - 4]:
            x0, y0, rows = ETNA_MARKS[i - 4]
            for j, row in enumerate(rows):
                for k, c in enumerate(row):
                    if c != ".":
                        cv.set(x0 + k, y0 + j, ETNA_FLOOR_KEYS[c])
        elif i < 4:
            for x, y in ETNA_PITS[i]:
                cv.set(x, y, "K1")
                cv.set(x + 1, y, "K1")
                cv.set(x, y + 1, spec["lit"])
                cv.set(x + 1, y + 1, spec["lit"])
        out.append(cv.image())
    return out


# The area's eight floor frames.
def floor_frames(spec):
    return etna_floor_frames(spec) if spec["name"] == "etna" else slab_floor_frames(spec)


# Running-bond courses inside a box: each course (height, joint xs) gets a lit top row and a dark joint row.
# Blocks touching the tile edge use the first fill so neighbouring tiles always match.
def courses(cv, x0, x1, y0, rows, fills, lit, joint, low=None):
    y = y0
    for h, joints in rows:
        cuts = sorted(joints)
        for x in range(x0, x1):
            inner = any(a < x < b for a, b in zip(cuts, cuts[1:]))
            fill = fills[1] if inner and len(fills) > 1 else fills[0]
            for ly in range(h):
                k = fill
                if ly == h - 1:
                    k = joint
                elif ly == 0:
                    k = lit
                elif low and ly == h - 2:
                    k = low
                if x in cuts and ly < h - 1:
                    k = joint
                elif x - 1 in cuts and 0 < ly < h - 1:
                    k = lit
                cv.set(x, y + ly, k)
        y += h


NORTH_JOINTS = [((5,), (12,)), ((9,), (2,)), ((3, 13), (8,)), ((12,), (6,)), ((6,), (13,)), ((2,), (10,))]
BAND_RIVETS = (3, 11)


# North wall face of coursed masonry: cap, two brick courses and a shadowed foot; joints differ per frame.
# Lemnos' cap is a riveted bronze band.
def wall_north_base(spec, i):
    cv = Canvas(T, T)
    for y, k in enumerate(spec["cap"]):
        cv.rect(0, y, T, y + 1, k)
    lit, mid, low, joint = spec["brick"]
    a, b = NORTH_JOINTS[i]
    courses(cv, 0, T, 4, [(5, a), (5, b)], (mid, mid), lit, joint, low)
    f0, f1 = spec["foot"]
    cv.rect(0, 14, T, 15, f0)
    cv.rect(0, 15, T, 16, f1)
    if spec["name"] == "lemnos":
        for x in BAND_RIVETS:
            cv.set(x, 1, "B2")
            cv.set(x, 2, "K1")
    return cv


WALL_KEYS = {
    "0": "K0", "1": "K1", "2": "K2", "3": "K3", "4": "K4", "5": "K5", "6": "K6", "7": "K7", "8": "K8",
    "a": "T0", "b": "T1", "c": "T2", "d": "T3", "r": "R1", "o": "C0", "O": "C1", "q": "R0",
    "h": "H0", "H": "H1", "g": "G1", "G": "G2", "n": "B1", "N": "B2", "m": "B0",
    "f": "F0", "F": "F1", "y": "F2", "Y": "F3", "e": "R2",
    "l": "L1", "L": "L2", "i": "L3", "t": "D2", "s": "T3",
    "w": "E1", "W": "E2", "A": "A0", "u": "E0", "v": "G3", "R": "R3",
}

SHELL_RELIEF = (2, 4, [
    "...ddddd...",
    "..dbdbdbd..",
    ".bdbdbdbdc.",
    ".bdbdbdbdc.",
    "..dbdbdbc..",
    "..abdbdba..",
    "...adbca...",
    "..dddccca..",
    "..aaaaaaa..",
])
CORAL = (3, 5, [
    ".o.......o",
    ".rr...o..r",
    "..r..rr.rr",
    "..rrr...r.",
    ".o.rr..rr.",
    "..rrr.rr..",
    "..qrr.rq..",
    "...qq.q...",
    "..gGgg.gg.",
])
# Tool rack: a wooden peg rail with a hammer hanging head down and a pair of tongs.
RACK_HAMMER = (0, 4, [
    "...0N0.....0N0..",
    "...0W0....0610..",
    "...0w0...061.610",
    "...0w0...061.610",
    "...0w0....0610..",
    ".0000000..0710..",
    ".0776650..0610..",
    ".0655440.061.610",
    ".0000000.061.610",
    "..........01.10.",
])
# Tool rack: a peg rail with tongs, a chisel and a flat file.
RACK_CHISEL = (0, 4, [
    "..0N0..0N0..0N0.",
    "..0W0..0W0..0W0.",
    "..0w0..0w0..0w0.",
    "..000..0w0..0w0.",
    "..070..000..0w0.",
    "..070..070.00000",
    "..060..060.07760",
    "..060..050.06540",
    "...0...060.00000",
    ".......00.......",
])
DRIPS = [[], [(3, 4, 10), (11, 4, 7)], [(7, 4, 12)], [(5, 4, 8), (13, 4, 11)]]
NORTH_DECOR = {"lemnos": [RACK_HAMMER, RACK_CHISEL], "sea": [SHELL_RELIEF, CORAL]}


# Paint a WALL_KEYS grid at (x0, y0); "." leaves the pixel alone.
def stamp(cv, x0, y0, rows):
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != ".":
                cv.set(x0 + i, y0 + j, WALL_KEYS[c])


# Wet streaks running down a sea wall face: each (x, top, bottom) darkens the face one step.
def drips(cv, spec, streaks):
    lit, mid, low, joint = spec["brick"]
    down = {lit: mid, mid: low}
    for x, y0, y1 in streaks:
        for y in range(y0, y1):
            k = cv.get(x, y)
            cv.set(x, y, down.get(k, k))


# Soot smudge darkening the Lemnos masonry one step above x0..x1, fading downwards from the cap.
def soot(cv, x0, x1, depth):
    down = {"K5": "K4", "K4": "K3", "K3": "K2"}
    for y in range(4, 4 + depth):
        for x in range(x0, x1):
            if bayer(x, y) < 1 - (y - 4) / depth:
                k = cv.get(x, y)
                cv.set(x, y, down.get(k, k))


# Etna basalt columns per north wall frame: (left x, width, top row, cross-fracture rows). Column faces run to
# the foot; the last pixel of each frame is a gap so frames meet in any order.
ETNA_COLUMNS = [
    [(0, 4, 1, (8,)), (5, 4, 0, (11,)), (10, 5, 2, (7,))],
    [(0, 3, 0, (10,)), (4, 5, 2, (6,)), (10, 5, 1, (12,))],
    [(0, 5, 2, (9,)), (6, 4, 0, (5, 12)), (11, 4, 1, ())],
    [(0, 4, 0, (6,)), (5, 5, 1, (10,)), (11, 4, 3, (8,))],
    [(0, 4, 1, (8,)), (5, 4, 0, (11,)), (10, 5, 2, (7,))],
    [(0, 5, 2, (9,)), (6, 4, 0, (5, 12)), (11, 4, 1, ())],
]
ETNA_FOOT = 13
# Etna north wall details: an ember seam glowing in a gap, and a sulphur crust on a column.
ETNA_SEAM = (8, 3, [
    ".R.",
    "eR.",
    "e..",
    "Re.",
    ".e.",
    ".R.",
    "eR.",
    ".e.",
])
ETNA_SULPHUR = (2, 6, [
    ".n.....",
    "nNn...n",
    ".vyN.nN",
    "..v...v",
])


# Etna north wall: columnar basalt, each column with a lit left face, a shaded right face, a pale top and a
# few cross fractures, above a dark rubble foot.
def etna_wall_north(spec, i):
    cv = Canvas(T, T, "K1")
    for y in range(3):
        cv.rect(0, y, T, y + 1, "K0" if y < 2 else "K1")
    for x0, w, top, fractures in ETNA_COLUMNS[i]:
        for y in range(top, ETNA_FOOT + 1):
            for dx in range(w):
                k = "A0"
                if dx == 0:
                    k = "E1"
                elif dx == w - 1:
                    k = "K2"
                elif dx == w - 2 and w > 3:
                    k = "E0"
                if y == top:
                    k = "E2" if dx < w - 1 else "E1"
                elif y == top + 1:
                    k = "E1" if dx < w - 1 else "E0"
                if y in fractures:
                    k = "K1"
                elif y - 1 in fractures and dx < w - 1:
                    k = "E1"
                cv.set(x0 + dx, y, k)
    cv.rect(0, ETNA_FOOT + 1, T, ETNA_FOOT + 2, "K2")
    cv.rect(0, ETNA_FOOT + 2, T, T, "K1")
    for x in (2, 3, 9, 12):
        cv.set(x, ETNA_FOOT + 1, "E0")
    if i == 4:
        stamp(cv, *ETNA_SEAM)
    elif i == 5:
        stamp(cv, *ETNA_SULPHUR)
    return cv


# Six north wall frames: four plain, then the area's two decorated blocks.
def wall_north_frames(spec):
    out = []
    for i in range(6):
        if spec["name"] == "etna":
            out.append(etna_wall_north(spec, i).image())
            continue
        cv = wall_north_base(spec, i)
        if spec["name"] == "sea":
            drips(cv, spec, DRIPS[i % 4])
            if i in (0, 2):
                stamp(cv, 2 + 8 * (i // 2), 12, ["g.gG", "gGgg"])
        elif i in (1, 3):
            soot(cv, 2 + 5 * (i // 2), 9 + 5 * (i // 2), 5)
        if i >= 4:
            stamp(cv, *NORTH_DECOR[spec["name"]][i - 4])
        out.append(cv.image())
    return out


TOP_JOINTS = [[(8, (6,)), (8, (12,))], [(8, (3, 11)), (8, (7,))], [(8, (13,)), (8, (4, 9))]]


# Wall top seen from above in the box: two courses of dark blocks per tile, variant v.
def wall_top(cv, spec, x0, y0, x1, v, flip=False):
    rows = TOP_JOINTS[v]
    if flip:
        rows = rows[::-1]
    courses(cv, x0, x1, y0, rows, spec["top"], spec["top_edge"], spec["top_joint"])


# Etna wall tops: the ends of basalt columns seen from above, polygons outlined in black with a lit upper edge.
# Each variant lists its joint polylines; joints cross the edges only at the ports (x=4, x=11, y=5, y=12).
ETNA_TOPS = [
    [[(4, 0), (5, 3), (2, 5), (0, 5)], [(5, 3), (9, 4), (11, 0)], [(9, 4), (10, 8), (6, 10), (4, 15)],
     [(10, 8), (13, 11), (15, 12)], [(6, 10), (2, 11), (0, 12)], [(13, 11), (11, 15)], [(9, 4), (13, 5), (15, 5)]],
    [[(4, 0), (3, 4), (0, 5)], [(3, 4), (7, 6), (11, 3), (11, 0)], [(11, 3), (15, 5)], [(7, 6), (6, 10), (0, 12)],
     [(6, 10), (10, 11), (11, 15)], [(10, 11), (13, 9), (15, 12)], [(6, 10), (4, 15)], [(13, 9), (12, 6), (11, 3)]],
    [[(4, 0), (6, 4), (11, 0)], [(6, 4), (3, 7), (0, 5)], [(6, 4), (10, 6), (15, 5)], [(3, 7), (4, 11), (0, 12)],
     [(4, 11), (4, 15)], [(4, 11), (9, 12), (11, 15)], [(9, 12), (12, 9), (10, 6)], [(12, 9), (15, 12)]],
]


# One Etna wall top variant in a 16x16 canvas (column ends lit on their upper edges).
def etna_top(cv, v):
    cv.rect(0, 0, T, T, "K2")
    crack = {p for ln in ETNA_TOPS[v] for p in polyline(ln)}
    for x, y in crack:
        cv.set(x, y, "K0")
    for x, y in crack:
        if y + 1 < T and (x, y + 1) not in crack:
            cv.set(x, y + 1, "E0")
        if x + 1 < T and (x + 1, y) not in crack and cv.get(x + 1, y) == "K2":
            cv.set(x + 1, y, "K3" if (x + y) % 2 else "K2")


# The area's wall top (south variant v) before the room-edge lip is drawn.
def top_canvas(spec, v, flip=False, w=T):
    cv = Canvas(T, T)
    if spec["name"] == "etna":
        etna_top(cv, v)
    else:
        wall_top(cv, spec, 0, 0, w, v, flip)
    return cv


# South wall top: blocks with a two-row lit lip along the top (the room edge).
def wall_south_frames(spec):
    out = []
    for v in range(3):
        cv = top_canvas(spec, v)
        cv.rect(0, 0, T, 1, spec["lip_s"][0])
        cv.rect(0, 1, T, 2, spec["lip_s"][1])
        out.append(cv.image())
    return out


# West wall top: blocks with a two-column lit lip along the right (the room edge).
def wall_west_frames(spec):
    out = []
    for v in range(3):
        cv = top_canvas(spec, v, flip=True, w=T - 2)
        cv.rect(T - 1, 0, T, T, spec["lip_w"][0])
        cv.rect(T - 2, 0, T - 1, T, spec["lip_w"][1])
        out.append(cv.image())
    return out


# Corners NW, NE, SW, SE: wall top; NW carries the west lip up to the north cap, SW the lips' meeting point.
def wall_corner_frames(spec):
    nw = top_canvas(spec, 1, w=T - 2)
    nw.rect(T - 1, 0, T, T, spec["lip_w"][0])
    nw.rect(T - 2, 0, T - 1, T, spec["lip_w"][1])
    sw = top_canvas(spec, 2)
    sw.rect(T - 2, 0, T, 1, spec["lip_s"][0])
    sw.rect(T - 2, 1, T, 2, spec["lip_s"][1])
    a, b = nw.image(), sw.image()
    return [a, mirror(a), b, mirror(b)]


# Vertical stone jamb seen from the front at x, full height, with a capital and a plinth.
def jamb_front(cv, spec, x):
    o, hi, mid, lo = spec["jamb"]
    for y in range(T):
        for i, k in enumerate([o, hi, mid, mid, lo, o]):
            cv.set(x + i, y, k)
    for y in (0, 1, T - 2):
        for i in range(JAMB):
            cv.set(x + i, y, hi if y != 1 else mid)
    for i in range(JAMB):
        cv.set(x + i, 2, o)
        cv.set(x + i, T - 3, o)
        cv.set(x + i, T - 1, lo)
    cv.set(x, 0, o)
    cv.set(x + JAMB - 1, 0, o)


# Bronze plates riveted onto a Lemnos jamb: a plate on the shaft between capital and plinth.
def jamb_plate(cv, x):
    for y in range(4, T - 4):
        cv.set(x + 1, y, "B2" if y == 4 else "B1")
        cv.set(x + 2, y, "B1")
        cv.set(x + 3, y, "B1" if y < T - 5 else "B0")
        cv.set(x + 4, y, "B0")
    cv.set(x + 2, 6, "F2")
    cv.set(x + 2, T - 6, "B2")


# Rough basalt jamb of an Etna doorway: two stacked column blocks with a lit left face.
def jamb_rock(cv, x):
    for y in range(T):
        for i, k in enumerate(["K0", "E1", "A0", "A0", "K2", "K0"]):
            cv.set(x + i, y, k)
    for y, k in ((0, "E2"), (1, "E1"), (7, "K0"), (8, "E1")):
        for i in range(1, JAMB - 1):
            cv.set(x + i, y, k)
    cv.rect(x, T - 2, x + JAMB, T, "K1")


# Dark passage x0..x1, y0..y1 seen from the front: shadowed sides, receding step edges and, when lit, the
# area's light glowing at the far end and catching the step edges.
def passage_front(cv, spec, x0, x1, y0, y1, glow):
    k0, k1, k2 = spec["dark"]
    a0, a1, a2, _ = spec["accent"]
    mid = (x0 + x1 - 1) / 2
    for y in range(y0, y1):
        near = (y - y0) / (y1 - 1 - y0)
        inset = round(4 * (1 - near))
        for x in range(x0, x1):
            k = k0
            edge = (y1 - y) % 3 == 1 and y > y0 + 1
            if edge and x0 + inset < x < x1 - 1 - inset:
                k = k2 if near > 0.6 else k1
                if glow and abs(x - mid) < 14 - 6 * near:
                    k = a0 if near > 0.4 else a1
            if glow and y < y0 + 4:
                d = abs(x - mid) / 18 + (y - y0) / 5
                if d < 0.55:
                    k = a2 if d < 0.25 and y == y0 + 1 else a1
                elif d < 1.0 and bayer(x, y) < (1.0 - d) * 1.6:
                    k = a0
            cv.set(x, y, k)


# Lintel beam across the top of a front-view doorway.
def lintel(cv, spec, x0, x1):
    c0, c1, c2, c3 = spec["cap"]
    for x in range(x0, x1):
        cv.set(x, 0, c0)
        cv.set(x, 1, c1)
        cv.set(x, 2, spec["jamb"][0])


# Threshold step at the bottom of a front-view doorway.
def threshold_front(cv, spec, x0, x1):
    for x in range(x0, x1):
        cv.set(x, T - 3, spec["dark"][0])
        cv.set(x, T - 2, spec["lip_s"][0])
        cv.set(x, T - 1, spec["lip_s"][1])


# A vertical gate bar at x from y0 to y1 (exclusive), outlined.
def bar_v(cv, spec, x, y0, y1):
    o, hi, mid, lo = spec["bar"]
    for y in range(y0, y1):
        cv.set(x - 1, y, o)
        cv.set(x, y, hi)
        cv.set(x + 1, y, mid)
        cv.set(x + 2, y, o)


# Lock plate with a keyhole, top-left at (x, y), w x h.
def lock_plate(cv, spec, x, y, w, h):
    o, dark, mid, hi = spec["plate"]
    cv.rect(x, y, x + w, y + h, o)
    cv.rect(x + 1, y + 1, x + w - 1, y + h - 1, mid)
    cv.rect(x + 1, y + 1, x + w - 1, y + 2, hi)
    cv.rect(x + 1, y + 1, x + 2, y + h - 1, hi)
    cv.rect(x + 2, y + h - 2, x + w - 1, y + h - 1, dark)
    cx = x + w // 2
    cv.set(cx, y + h // 2 - 1, o)
    cv.set(cx, y + h // 2, o)


# Barnacle clumps and verdigris crusting a bronze gate at deterministic spots on bar pixels.
def crust(cv, spec, x0, x1, y0, y1, seed):
    if not spec["crust"]:
        return
    c0, c1, c2 = spec["crust"]
    bar = set(spec["bar"][1:])
    for y in range(y0, y1):
        for x in range(x0, x1):
            h = (x * 73 + y * 151 + seed * 37) % 101
            if cv.get(x, y) not in bar:
                continue
            if h < 4 and cv.get(x + 1, y) in bar and cv.get(x, y + 1) in bar:
                cv.set(x, y, c2)
                cv.set(x + 1, y, c0)
                cv.set(x, y + 1, c0)
                cv.set(x + 1, y + 1, c1)
            elif h < 12 and cv.get(x, y) == spec["bar"][2]:
                cv.set(x, y, "T2")


PLATE_W = 11


# Shut Lemnos door from the front: two leaves of riveted bronze plates meeting at a central lock plate.
def bronze_leaves(cv, spec, x0, x1, y0, y1):
    for y in range(y0, y1):
        for x in range(x0, x1):
            u = (x - x0) % PLATE_W
            k = "B1"
            if u == 0:
                k = "K0"
            elif u == 1 or y == y0:
                k = "B2"
            elif u == PLATE_W - 1 or y == y1 - 1:
                k = "B0"
            if y == (y0 + y1) // 2:
                k = "K0" if u else k
            elif y == (y0 + y1) // 2 + 1 and u:
                k = "B2"
            if u in (2, PLATE_W - 2) and y in (y0 + 1, y1 - 2):
                k = "F2"
            cv.set(x, y, k)
    lock_plate(cv, spec, DOOR_LONG // 2 - 4, y0, 8, y1 - y0)


# Shut Etna door from the front: a barrier of basalt columns held by a black iron band and an iron lock.
def basalt_barrier(cv, spec, x0, x1, y0, y1):
    for x in range(x0, x1):
        u = (x - x0) % 5
        for y in range(y0, y1):
            k = ("K0", "E1", "A0", "A0", "K2")[u]
            if y == y0 and u:
                k = "E2" if u < 4 else "E1"
            cv.set(x, y, k)
    o, hi, mid, lo = spec["bar"]
    for y in ((y0 + y1) // 2 - 1,):
        for x in range(x0, x1):
            cv.set(x, y - 1, o)
            cv.set(x, y, hi if (x - x0) % 10 else spec["rivet"])
            cv.set(x, y + 1, lo)
            cv.set(x, y + 2, o)
    lock_plate(cv, spec, DOOR_LONG // 2 - 4, y0 + 1, 8, y1 - y0 - 1)
    cv.set(DOOR_LONG // 2, y0 + (y1 - y0) // 2 - 1, spec["knob"])
    cv.set(DOOR_LONG // 2, y0 + (y1 - y0) // 2, "R2")


# Shut sea gate from the front: bronze bars on two rails with a lock plate, crusted with barnacles.
def sea_bars(cv, spec, x0, x1, y0, y1):
    o, hi, mid, lo = spec["bar"]
    for y in (5, 10):
        cv.rect(x0, y, x1, y + 1, mid)
        cv.rect(x0, y + 1, x1, y + 2, o)
    for x in range(x0 + 3, x1 - 2, 6):
        bar_v(cv, spec, x, y0, y1)
        for y in (5, 10):
            cv.set(x, y, spec["rivet"])
    lock_plate(cv, spec, DOOR_LONG // 2 - 4, 4, 8, 8)
    crust(cv, spec, x0, x1, y0, y1, 1)


SHUT_FRONT = {"lemnos": bronze_leaves, "etna": basalt_barrier, "sea": sea_bars}


# North door: front view of a doorway in the far wall; frame 0 open, frame 1 shut.
def door_north_frames(spec):
    out = []
    name = spec["name"]
    for shut in (False, True):
        cv = Canvas(DOOR_LONG, T)
        x0, x1 = JAMB, DOOR_LONG - JAMB
        passage_front(cv, spec, x0, x1, 3, T - 3, not shut)
        lintel(cv, spec, x0, x1)
        threshold_front(cv, spec, x0, x1)
        if shut:
            SHUT_FRONT[name](cv, spec, x0, x1, 3, T - 3)
        for x in (0, DOOR_LONG - JAMB):
            if name == "etna":
                jamb_rock(cv, x)
            else:
                jamb_front(cv, spec, x)
                if name == "lemnos":
                    jamb_plate(cv, x)
        out.append(cv.image())
    return out


# The shut leaf of a sea gate seen from above in door coordinates: a bronze rail with round bar tops.
def sea_leaf_top(spec, put):
    o, hi, mid, lo = spec["bar"]
    for u in range(JAMB, DOOR_LONG - JAMB):
        put(u, 4, o)
        put(u, 5, hi)
        for v in range(6, 10):
            put(u, v, mid if v < 8 else lo)
        put(u, 10, o)
    for u in range(JAMB + 3, DOOR_LONG - JAMB - 3, 6):
        for du in range(4):
            for dv in range(4):
                edge = du in (0, 3) or dv in (0, 3)
                corner = du in (0, 3) and dv in (0, 3)
                if corner:
                    continue
                k = o if edge else (spec["knob"] if (du, dv) == (1, 1) else hi)
                put(u + du, 5 + dv, k)
    plate_top(spec, put)


# The shut Lemnos door seen from above: the top edges of two bronze leaves with rivet heads.
def bronze_leaf_top(spec, put):
    for u in range(JAMB, DOOR_LONG - JAMB):
        for v in range(4, 11):
            k = "B1"
            if v in (4, 10):
                k = "K0"
            elif v == 5:
                k = "B2"
            elif v == 9:
                k = "B0"
            if (u - JAMB) % PLATE_W == 0 and 4 < v < 10:
                k = "B0"
            if (u - JAMB) % PLATE_W == 5 and v == 7:
                k = "F2"
            put(u, v, k)
    plate_top(spec, put)


# The shut Etna door seen from above: a row of basalt column ends bound by an iron band.
def basalt_leaf_top(spec, put):
    for u in range(JAMB, DOOR_LONG - JAMB):
        w = (u - JAMB) % 5
        for v in range(3, 12):
            k = ("K0", "E1", "A0", "A0", "K2")[w]
            if v in (3, 11):
                k = "K0"
            elif v == 4 and w:
                k = "E2"
            put(u, v, k)
        put(u, 7, "K0")
        put(u, 8, spec["bar"][1] if (u - JAMB) % 10 else spec["rivet"])
        put(u, 9, "K0")
    plate_top(spec, put)


# The lock plate in the middle of a shut door seen from above.
def plate_top(spec, put):
    po, pd, pm, ph = spec["plate"]
    for u in range(DOOR_LONG // 2 - 3, DOOR_LONG // 2 + 3):
        for v in range(4, 11):
            edge = u in (DOOR_LONG // 2 - 3, DOOR_LONG // 2 + 2) or v in (4, 10)
            put(u, v, po if edge else (ph if v == 5 else pm))
    put(DOOR_LONG // 2 - 1, 7, po)
    put(DOOR_LONG // 2, 7, po)


SHUT_TOP = {"lemnos": bronze_leaf_top, "etna": basalt_leaf_top, "sea": sea_leaf_top}


# Top-view door in a wall top: u runs along the door (0..79), v from the room (0) outwards (0..15).
# to_xy maps (u, v) to canvas pixels; lip is the room-edge colour pair.
def door_top(spec, shut, w, h, to_xy, lip):
    cv = Canvas(w, h)
    k0, k1, k2 = spec["dark"]
    a0, a1, a2, _ = spec["accent"]

    def put(u, v, k):
        x, y = to_xy(u, v)
        cv.set(x, y, k)
    for u in range(JAMB, DOOR_LONG - JAMB):
        for v in range(T):
            depth = v / (T - 1)
            k = k2 if depth < 0.25 else (k1 if depth < 0.55 else k0)
            if not shut and depth > 0.45:
                g = (1 - abs(u - DOOR_LONG / 2) / (DOOR_LONG / 2 - JAMB)) * depth - 0.2
                if g > 0.35 and bayer(u, v) < (g - 0.35) * 2.5:
                    k = a1
                elif g > 0 and bayer(u, v) < g * 1.6:
                    k = a0
            if u in (JAMB, DOOR_LONG - JAMB - 1):
                k = k0
            put(u, v, k)
        put(u, 0, lip[0])
        put(u, 1, lip[1])
    if shut:
        SHUT_TOP[spec["name"]](spec, put)
        x0, y0 = to_xy(JAMB, 3)
        x1, y1 = to_xy(DOOR_LONG - JAMB, 11)
        crust(cv, spec, min(x0, x1), max(x0, x1) + 1, min(y0, y1), max(y0, y1) + 1, 2)
    o, hi, mid, lo = spec["jamb"]
    for u0 in (0, DOOR_LONG - JAMB):
        for u in range(u0, u0 + JAMB):
            for v in range(T):
                put(u, v, mid)
        xs = [to_xy(u, v)[0] for u in range(u0, u0 + JAMB) for v in range(T)]
        ys = [to_xy(u, v)[1] for u in range(u0, u0 + JAMB) for v in range(T)]
        bx0, bx1, by0, by1 = min(xs), max(xs), min(ys), max(ys)
        for y in range(by0, by1 + 1):
            for x in range(bx0, bx1 + 1):
                k = mid
                if x == bx0 or y == by0:
                    k = hi
                if x == bx1 or y == by1:
                    k = lo
                cv.set(x, y, k)
        for y in range(by0, by1 + 1):
            cv.set(bx0 - 1, y, o) if bx0 > 0 else None
            cv.set(bx1 + 1, y, o) if bx1 + 1 < w else None
        for x in range(bx0, bx1 + 1):
            cv.set(x, by0 - 1, o) if by0 > 0 else None
            cv.set(x, by1 + 1, o) if by1 + 1 < h else None
        if spec["name"] == "lemnos":
            cx, cy = (bx0 + bx1) // 2, (by0 + by1) // 2
            cv.set(cx, cy, "B2")
            cv.set(cx + 1, cy, "B1")
            cv.set(cx, cy + 1, "B1")
            cv.set(cx + 1, cy + 1, "B0")
    return cv


# South door: a gap in the bottom wall top, room above; frame 0 open, frame 1 shut.
def door_south_frames(spec):
    return [door_top(spec, s, DOOR_LONG, T, lambda u, v: (u, v), spec["lip_s"]).image() for s in (False, True)]


# West door: a gap in the left wall top, room to the right; frame 0 open, frame 1 shut.
def door_west_frames(spec):
    return [door_top(spec, s, T, DOOR_LONG, lambda u, v: (T - 1 - v, u), spec["lip_w"]).image()
            for s in (False, True)]
