from hhart.color import bayer
from hhart.grid import mirror

from .style import Canvas

T = 16
DOOR_LONG = 80
JAMB = 6
FADE = 2

SPECS = {
    "hades": {
        "name": "hades",
        "base": "K3", "lit": "K4", "shade": "K2", "joint": "K1", "hi": "K5",
        "top": ("K2",), "top_edge": "K3", "top_joint": "K0",
        "lip_w": ("K4", "K3"), "lip_s": ("K5", "K4"),
        "cap": ("K5", "K4", "K2", "K1"), "brick": ("K5", "K4", "K3", "K1"), "foot": ("K2", "K1"),
        "jamb": ("K0", "K6", "K5", "K3"),
        "dark": ("K0", "K1", "K2"), "accent": ("R0", "R1", "R2", "R3"),
        "bar": ("K0", "K7", "K5", "K3"), "plate": ("K0", "B0", "B1", "B2"), "knob": "K8", "rivet": "K8",
        "crust": None,
    },
    "ocean": {
        "name": "ocean",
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
HOLLOW = (4, 8, ["..sss...",
                 ".sssss..",
                 "ssssss..",
                 ".ssss..."])
PEBBLES = (5, 7, ["..h.....",
                  ".hlj....",
                  "..jj..h.",
                  ".....lj."])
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
FLOOR_MARKS = {
    "hades": [CRACK, CHIP, HOLLOW, PEBBLES],
    "ocean": [CRACK, BARNACLES, PUDDLE, CHIP],
}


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


# The eight floor frames: four plain coursed layouts, then four with a crack, chip, hollow, puddle or similar;
def floor_frames(spec):
    out = []
    marks = FLOOR_MARKS[spec["name"]]
    for i, (top, left) in enumerate(FLOOR_EDGES):
        cv = floor_base(spec, top, left)
        if i >= 4:
            mark(cv, spec, *marks[i - 4])
        out.append(cv.image())
    return out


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


# North wall face: cap, two brick courses and a shadowed foot; joints differ per frame.
def wall_north_base(spec, i):
    cv = Canvas(T, T)
    for y, k in enumerate(spec["cap"]):
        cv.rect(0, y, T, y + 1, k)
    lit, mid, low, joint = spec["brick"]
    a, b = NORTH_JOINTS[i]
    fills = (mid, low) if spec["name"] == "hades" else (mid, mid)
    courses(cv, 0, T, 4, [(5, a), (5, b)], fills, lit, joint, low)
    f0, f1 = spec["foot"]
    cv.rect(0, 14, T, 15, f0)
    cv.rect(0, 15, T, 16, f1)
    return cv


WALL_KEYS = {
    "0": "K0", "1": "K1", "2": "K2", "3": "K3", "4": "K4", "5": "K5", "6": "K6", "7": "K7", "8": "K8",
    "a": "T0", "b": "T1", "c": "T2", "d": "T3", "r": "R1", "o": "C0", "O": "C1", "q": "R0",
    "h": "H0", "H": "H1", "g": "G1", "G": "G2", "n": "B1", "N": "B2", "m": "B0",
    "f": "F0", "F": "F1", "y": "F2", "Y": "F3", "e": "R2",
    "l": "L1", "L": "L2", "i": "L3", "t": "D2", "s": "T3",
}

SKULL_NICHE = (3, 4, [
    "1111111111",
    "1000000001",
    "1007887002",
    "1078888702",
    "1080880802",
    "1078878702",
    "1007878002",
    "1006060002",
    "1000000002",
    "2222222223",
])
CHAINED_RING = (4, 3, [
    "...00...",
    "..0760..",
    "..0650..",
    "..0000..",
    ".006700.",
    "06500760",
    "060..050",
    "050..040",
    "04500540",
    ".004400.",
    "..0000..",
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
DRIPS = [[], [(3, 4, 10), (11, 4, 7)], [(7, 4, 12)], [(5, 4, 8), (13, 4, 11)]]
NORTH_DECOR = {"hades": [SKULL_NICHE, CHAINED_RING], "ocean": [SHELL_RELIEF, CORAL]}


# Paint a WALL_KEYS grid at (x0, y0); "." leaves the pixel alone.
def stamp(cv, x0, y0, rows):
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != ".":
                cv.set(x0 + i, y0 + j, WALL_KEYS[c])


# Wet streaks running down an ocean wall face: each (x, top, bottom) darkens the face one step.
def drips(cv, spec, streaks):
    lit, mid, low, joint = spec["brick"]
    down = {lit: mid, mid: low}
    for x, y0, y1 in streaks:
        for y in range(y0, y1):
            k = cv.get(x, y)
            cv.set(x, y, down.get(k, k))


# Six north wall frames: four plain, then the area's two decorated blocks.
def wall_north_frames(spec):
    out = []
    for i in range(6):
        cv = wall_north_base(spec, i)
        if spec["name"] == "ocean":
            drips(cv, spec, DRIPS[i % 4])
            if i in (0, 2):
                stamp(cv, 2 + 8 * (i // 2), 12, ["g.gG", "gGgg"])
        if i >= 4:
            deco = NORTH_DECOR[spec["name"]][i - 4]
            if callable(deco):
                deco(cv, spec)
            else:
                stamp(cv, *deco)
        out.append(cv.image())
    return out


TOP_JOINTS = [[(8, (6,)), (8, (12,))], [(8, (3, 11)), (8, (7,))], [(8, (13,)), (8, (4, 9))]]


# Wall top seen from above in the box: two courses of dark blocks per tile, variant v.
def wall_top(cv, spec, x0, y0, x1, v, flip=False):
    rows = TOP_JOINTS[v]
    if flip:
        rows = rows[::-1]
    courses(cv, x0, x1, y0, rows, spec["top"], spec["top_edge"], spec["top_joint"])


# South wall top: blocks with a two-row lit lip along the top (the room edge).
def wall_south_frames(spec):
    out = []
    for v in range(3):
        cv = Canvas(T, T)
        wall_top(cv, spec, 0, 0, T, v)
        cv.rect(0, 0, T, 1, spec["lip_s"][0])
        cv.rect(0, 1, T, 2, spec["lip_s"][1])
        out.append(cv.image())
    return out


# West wall top: blocks with a two-column lit lip along the right (the room edge).
def wall_west_frames(spec):
    out = []
    for v in range(3):
        cv = Canvas(T, T)
        wall_top(cv, spec, 0, 0, T - 2, v, flip=True)
        cv.rect(T - 1, 0, T, T, spec["lip_w"][0])
        cv.rect(T - 2, 0, T - 1, T, spec["lip_w"][1])
        out.append(cv.image())
    return out


# Corners NW, NE, SW, SE: wall top; NW carries the west lip up to the north cap, SW the lips' meeting point.
def wall_corner_frames(spec):
    nw = Canvas(T, T)
    wall_top(nw, spec, 0, 0, T - 2, 1)
    nw.rect(T - 1, 0, T, T, spec["lip_w"][0])
    nw.rect(T - 2, 0, T - 1, T, spec["lip_w"][1])
    sw = Canvas(T, T)
    wall_top(sw, spec, 0, 0, T, 2)
    sw.rect(T - 2, 0, T, 1, spec["lip_s"][0])
    sw.rect(T - 2, 1, T, 2, spec["lip_s"][1])
    a, b = nw.image(), sw.image()
    return [a, mirror(a), b, mirror(b)]


SCONCE = {
    "hades": [
        "...0effFFffe0...",
        "..06555555430...",
        "...044444320....",
        "....0333320.....",
        ".....00420......",
        "......0420......",
        ".....054320.....",
        "......0000......",
    ],
    "ocean": [
        "...0tllLLllt0...",
        "..0h6h6h6h6h0...",
        "...06h6h6h50....",
        "....0565650.....",
        ".....00Nn0......",
        "......0Nn0......",
        ".....0NnNm0.....",
        "......0000......",
    ],
}
FLAMES = [
    [
        "................",
        "........f.......",
        ".......ff.......",
        ".......fFf......",
        "......fFFf......",
        "......fFyFf.....",
        ".....efyYyFe....",
        ".....eFyYYFe....",
    ],
    [
        "......y.........",
        "......f.........",
        "......ff........",
        ".....fFFf.......",
        ".....fFyFf......",
        ".....fFyyFf.....",
        ".....eFyYyFe....",
        ".....eFyYYFe....",
    ],
    [
        ".......f........",
        ".......f..f.....",
        "......ff.ff.....",
        "......fFfFf.....",
        "......fFFFf.....",
        ".....fFyyFf.....",
        ".....eFyYyFe....",
        ".....eFyYYFe....",
    ],
    [
        "..........y.....",
        ".........f......",
        "........ff......",
        "........fFf.....",
        ".......fFFf.....",
        "......fFyFFf....",
        ".....efyYyFe....",
        ".....eFyYYFe....",
    ],
]
COLD = {"e": "t", "f": "s", "F": "l", "y": "L", "Y": "i"}


# Four flickering frames of the area's wall sconce on a transparent 16x16 tile.
def torch_frames(spec):
    out = []
    for rows in FLAMES:
        cv = Canvas(T, T, None)
        if spec["name"] == "ocean":
            rows = ["".join(COLD.get(c, c) for c in r) for r in rows]
        stamp(cv, 0, 0, rows)
        stamp(cv, 0, 8, SCONCE[spec["name"]])
        out.append(cv.image())
    return out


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


# A horizontal gate rail at y from x0 to x1, outlined.
def rail_h(cv, spec, x0, x1, y):
    o, hi, mid, lo = spec["bar"]
    for x in range(x0, x1):
        cv.set(x, y - 1, o)
        cv.set(x, y, hi)
        cv.set(x, y + 1, lo)
        cv.set(x, y + 2, o)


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


# North door: front view of a doorway in the far wall; frame 0 open, frame 1 barred.
def door_north_frames(spec):
    out = []
    for shut in (False, True):
        cv = Canvas(DOOR_LONG, T)
        x0, x1 = JAMB, DOOR_LONG - JAMB
        passage_front(cv, spec, x0, x1, 3, T - 3, not shut)
        lintel(cv, spec, x0, x1)
        threshold_front(cv, spec, x0, x1)
        if shut:
            o, hi, mid, lo = spec["bar"]
            for y in (5, 10):
                cv.rect(x0, y, x1, y + 1, mid)
                cv.rect(x0, y + 1, x1, y + 2, o)
            for x in range(x0 + 3, x1 - 2, 6):
                bar_v(cv, spec, x, 3, T - 3)
                for y in (5, 10):
                    cv.set(x, y, spec["rivet"])
            lock_plate(cv, spec, DOOR_LONG // 2 - 4, 4, 8, 8)
            crust(cv, spec, x0, x1, 3, T - 3, 1)
        jamb_front(cv, spec, 0)
        jamb_front(cv, spec, DOOR_LONG - JAMB)
        out.append(cv.image())
    return out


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
        po, pd, pm, ph = spec["plate"]
        for u in range(DOOR_LONG // 2 - 3, DOOR_LONG // 2 + 3):
            for v in range(4, 11):
                edge = u in (DOOR_LONG // 2 - 3, DOOR_LONG // 2 + 2) or v in (4, 10)
                put(u, v, po if edge else (ph if v == 5 else pm))
        put(DOOR_LONG // 2 - 1, 7, po)
        put(DOOR_LONG // 2, 7, po)
        x0, y0 = to_xy(JAMB, 3)
        x1, y1 = to_xy(DOOR_LONG - JAMB, 11)
        crust(cv, spec, min(x0, x1), max(x0, x1) + 1, min(y0, y1), max(y0, y1) + 1, 2)
    o, hi, mid, lo = spec["jamb"]
    for u0 in (0, DOOR_LONG - JAMB):
        for u in range(u0, u0 + JAMB):
            for v in range(T):
                x, y = to_xy(u, v)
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
    return cv


# South door: a gap in the bottom wall top, room above; frame 0 open, frame 1 a row of bar tops.
def door_south_frames(spec):
    return [door_top(spec, s, DOOR_LONG, T, lambda u, v: (u, v), spec["lip_s"]).image() for s in (False, True)]


# West door: a gap in the left wall top, room to the right; frame 0 open, frame 1 a row of bar tops.
def door_west_frames(spec):
    return [door_top(spec, s, T, DOOR_LONG, lambda u, v: (T - 1 - v, u), spec["lip_w"]).image()
            for s in (False, True)]
