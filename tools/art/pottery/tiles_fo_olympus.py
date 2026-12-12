import math

from PIL import ImageDraw

from . import seed
from .palette import rgba
from .style import canvas, pattern, rect
from .tiles_fo_kit import (DECAL, EMBLEM, T, check, door_north, door_south, grid, line, mirror, put, ring, to_west,
                           tondo, top_corner, wall_top)

GROUND = "W1"
MARK = "W2"
GOLD = "F0"
MARKS = {"k": MARK, "o": GOLD}
FIELD = "K0"
INK = "W0"
LIP = ("K0", "C1", "K0")
BAND_Y = 3
BAND_H = 8
POCKET = (3, 3)
TOP_LINES = ("K0", GOLD, "K0")

ROSE = [
    ".k.",
    "k.k",
    ".k.",
]

CRACK = [
    "k.......",
    ".k......",
    ".k......",
    "..kk....",
    "....k...",
    "....k...",
    ".....k..",
]

DOTS = [
    "k..k",
    "....",
    "....",
    "k..k",
]

SALTIRE = [
    "kkkkkkkkkk",
    "kwwwwwwwwk",
    "kwkwwwwkwk",
    "kwwkwwkwwk",
    "kwwwkkwwwk",
    "kwwwkkwwwk",
    "kwwkwwkwwk",
    "kwkwwwwkwk",
    "kwwwwwwwwk",
    "kkkkkkkkkk",
]

ROSETTE = [
    "...oooo...",
    "..o.oo.o..",
    ".oo.oo.oo.",
    "o..oooo..o",
    "oooowwoooo",
    "oooowwoooo",
    "o..oooo..o",
    ".oo.oo.oo.",
    "..o.oo.o..",
    "...oooo...",
]


# Floor tile: marble with the course joint on row 0, a block joint on column 0 when joint, and marks.
def slab(joint, *marks):
    img = canvas(T, T, GROUND)
    rect(img, 0, 0, T, 1, MARK)
    if joint:
        rect(img, 0, 0, 1, T, MARK)
    for rows, x, y in marks:
        put(img, rows, x, y, MARKS)
    return img


# Floor frames: 0..3 long coursed marble slabs, 4..7 a small inlay, a hairline crack, four dots and a gold-dot inlay.
def floor():
    return [
        slab(True),
        slab(False),
        slab(False),
        slab(False),
        slab(False, (ROSE, 7, 7)),
        slab(True, (CRACK, 5, 5)),
        slab(False, (DOTS, 6, 6)),
        slab(False, (["k.k", ".o.", "k.k"], 9, 6)),
    ]


# North wall face: lip, meander band (with gold studs at the given pockets), trim and base.
def north_face(studs=(), metope=None):
    img = canvas(T, T, FIELD)
    for i, k in enumerate(LIP):
        rect(img, 0, i, T, 1, k)
    pattern(img, seed.MEANDER, 0, BAND_Y, T, BAND_H, INK)
    for s in studs:
        rect(img, s * 8 + POCKET[0], BAND_Y + POCKET[1], 1, 1, GOLD)
    if metope is not None:
        rect(img, 3, BAND_Y - 1, 10, BAND_H + 2, FIELD)
        img.alpha_composite(metope, (3, BAND_Y - 1))
    rect(img, 0, BAND_Y + BAND_H, T, 1, FIELD)
    rect(img, 0, 12, T, 1, GOLD)
    rect(img, 0, 13, T, 1, "K0")
    rect(img, 0, 14, T, 1, INK)
    rect(img, 0, 15, T, 1, "K0")
    return img


# North wall frames: meander with gold studs here and there, then a saltire square and a gold rosette.
def wall_north():
    return [north_face(), north_face((0,)), north_face(), north_face((1,)),
            north_face(metope=grid(SALTIRE)), north_face(metope=grid(ROSETTE))]


# Wall tops in south orientation: black field with the slip meander, gold studs varying by frame.
def tops():
    out = []
    for studs in ((), (0,), (1,)):
        band = canvas(T, BAND_H)
        pattern(band, seed.MEANDER, 0, 0, T, BAND_H, INK)
        for st in studs:
            rect(band, st * 8 + POCKET[0], POCKET[1], 1, 1, GOLD)
        out.append(wall_top(FIELD, TOP_LINES, band, band_y=5))
    return out


# South wall frames.
def wall_south():
    return tops()


# West wall frames.
def wall_west():
    return [to_west(t) for t in tops()]


# Corners NW, NE, SW, SE: the north face around a gold rosette, and the wall tops turning about one.
def wall_corner():
    nw = north_face()
    rect(nw, 0, BAND_Y - 1, T, BAND_H + 1, FIELD)
    nw.alpha_composite(grid(ROSETTE), (2, BAND_Y - 1))
    rect(nw, 0, 0, 1, T, "K0")
    rect(nw, 13, BAND_Y - 1, 1, BAND_H + 1, INK)
    sw = top_corner(FIELD, TOP_LINES, grid(ROSETTE))
    return [nw, mirror(nw), sw, mirror(sw)]


TRIPOD = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "...kkkkkkkkkk...",
    "...kOOOOOOOOk...",
    "....koooooook...",
    ".....kkkkkk.....",
    "......kook......",
    "......kook......",
    ".....kooook.....",
    "....kok..kok....",
    "...kok....kok...",
]

FLAMES = [
    ["..k..", ".kok.", ".kOk.", "kOOok", "kOwOk", ".kOk."],
    [".k...", ".kok.", "kOok.", "kOOok", "kOwOk", ".kOk."],
    ["...k.", "..kok", ".kOOk", "kOOok", "kOwOk", ".kOk."],
    [".....", "..k..", ".kok.", "kOOok", "kOwOk", ".kOk."],
]

FLAME_X = 5
FLAME_Y = 1


# Torch frames: a gold tripod brazier with a flickering flame, ringed in the wall colour.
def torch():
    out = []
    for f in FLAMES:
        img = grid(TRIPOD)
        put(img, f, FLAME_X, FLAME_Y)
        out.append(ring(img, FIELD))
    return out


DOOR_LOOK = {
    "lip": LIP, "cap": GOLD, "post": "W0", "leaf": "W1", "bar": GOLD, "sill": "W1", "step": "K1",
}

CLOUD = [
    "...kkk......kk...",
    "..k...k...kk..k..",
    ".k..k..kkk..k..k.",
    "k..k.k.......k..k",
]


# Clouds drifting at the foot of an open doorway.
def clouds(img, x, y, w, h):
    for dx in range(3, w - 16, 22):
        put(img, CLOUD, x + dx, y + h - len(CLOUD) - 1, MARKS)


# North door frames: open doorway onto cloud, then shut gold-barred leaves.
def doors_north():
    return [door_north(DOOR_LOOK, False, clouds), door_north(DOOR_LOOK, True)]


# South door frames.
def doors_south():
    return [door_south(DOOR_LOOK, False, clouds), door_south(DOOR_LOOK, True)]


# West door frames: the south door turned, with plain steps in the open passage.
def doors_west():
    return [to_west(door_south(DOOR_LOOK, False)), to_west(door_south(DOOR_LOOK, True))]


WISP = [
    ".......kkk...............",
    ".....kk...k..............",
    "...kk...k..k..kkkk.......",
    "kkk.....kk.k.k....kk.....",
    "..........k..k..k...kkkkk",
    "..............kk.........",
    ".....kkkkkk.........kkk..",
    "...........kkkkkkkkk.....",
]

LAUREL = [
    "..................kk.",
    "...............kk.kkk",
    "..............kkkk.k.",
    "..........kk...kk.k..",
    ".........kkkk....k...",
    "......kk..kk....k....",
    ".....kkkk....kkk.....",
    "......kk...kkkk......",
    "..........k.kk.......",
    ".....kk..k...........",
    "....kkkk.k...........",
    ".....kk.k............",
    "........k............",
    ".......k.............",
    "......k..............",
]

FEATHER = [
    "..........kk",
    "........kkkk",
    "......kk.kk.",
    ".....k.kkk..",
    "....kkk.k...",
    "...k.kkk....",
    "..kkk.k.....",
    "..kkkk......",
    ".k..........",
    "k...........",
]

PETALS = [
    ".kk.............",
    "kkk.......kk....",
    ".k.......kkk....",
    "..........k.....",
    "................",
    "....kk..........",
    "...kkk......kk..",
    "....k......kkk..",
    "............k...",
]


LEAF = [
    ".kk",
    "kkk",
    "kk.",
]


# Fallen wreath: a ring of laurel leaves pointing round the circle, with three gold berries.
def wreath():
    img = canvas(DECAL, DECAL)
    c, r = 15, 9
    for i in range(12):
        a = i * 2 * math.pi / 12
        x, y = c + math.cos(a) * r, c + math.sin(a) * r * 0.75
        rows = LEAF if (math.cos(a) > 0) == (math.sin(a) > 0) else [row[::-1] for row in LEAF]
        put(img, rows, round(x) - 1, round(y) - 1, MARKS)
    for a in (0.5, 2.6, 4.4):
        rect(img, round(c + math.cos(a) * (r - 3)), round(c + 1 + math.sin(a) * (r - 3) * 0.75), 1, 1, GOLD)
    return img


# Broken rosette tile: a cracked square inlay with petals.
def tile():
    img = canvas(DECAL, DECAL)
    rect(img, 8, 8, 16, 16, MARK)
    rect(img, 9, 9, 14, 14, GROUND)
    put(img, ["..k..", ".kkk.", "kk.kk", ".kkk.", "..k.."], 14, 14, MARKS)
    line(img, [(8, 20), (12, 18), (14, 21), (18, 23)], GROUND)
    line(img, [(8, 21), (12, 19), (14, 22), (18, 24)], GROUND)
    return img


# Decal frames: a cloud wisp, a laurel sprig, a fallen wreath, a feather, petals and a cracked inlay.
def decals():
    out = []
    for item in (WISP, LAUREL, None, FEATHER, PETALS, "tile"):
        if item is None:
            out.append(wreath())
        elif item == "tile":
            out.append(tile())
        else:
            img = canvas(DECAL, DECAL)
            put(img, item, (DECAL - len(item[0])) // 2, (DECAL - len(item)) // 2, MARKS)
            out.append(img)
    return out


LINE_W = 2
CROWN_W = 27
CROWN_TOP = 84
CROWN_BAND = 104
CROWN_LOW = 116
PRONG = 20


# Barbed point of a prong at (x, y) pointing up.
def point(img, x, y):
    ImageDraw.Draw(img).polygon([(x, y - 7), (x + 4, y), (x + 1, y - 1), (x + 1, y + 2), (x - 1, y + 2),
                                 (x - 1, y - 1), (x - 4, y)], fill=rgba(MARK))


# Boss emblem: a crown over the shaft of a trident in a ringed tondo, drawn in grey slip lines on the marble.
def emblem():
    img = tondo(MARK, GROUND)
    d = ImageDraw.Draw(img)
    c = EMBLEM // 2
    k = rgba(MARK)
    d.rectangle((c - 1, 24, c + 1, 142), fill=k)
    d.ellipse((c - 3, 138, c + 3, 144), fill=k)
    d.line([(c - PRONG, 30), (c - PRONG, 46), (c - 14, 54), (c - 2, 56)], fill=k, width=LINE_W + 1)
    d.line([(c + PRONG, 30), (c + PRONG, 46), (c + 14, 54), (c + 2, 56)], fill=k, width=LINE_W + 1)
    for x in (c - PRONG, c, c + PRONG):
        point(img, x if x == c else x + (1 if x > c else 0), 22 if x == c else 30)
    d.ellipse((c - 4, 58, c + 4, 64), fill=k)
    pts = [(c - CROWN_W, CROWN_BAND)]
    for i in range(5):
        x0 = c - CROWN_W + i * CROWN_W * 2 / 5
        pts += [(x0 + CROWN_W / 5, CROWN_TOP + (6 if i in (1, 3) else 0)), (x0 + CROWN_W * 2 / 5, CROWN_BAND - 6)]
    pts[-1] = (c + CROWN_W, CROWN_BAND)
    poly_pts = pts + [(c + CROWN_W, CROWN_LOW), (c - CROWN_W, CROWN_LOW)]
    d.polygon(poly_pts, fill=rgba(GROUND))
    d.line(poly_pts + [poly_pts[0]], fill=k, width=LINE_W)
    d.line([(c - CROWN_W, CROWN_BAND), (c + CROWN_W, CROWN_BAND)], fill=k, width=LINE_W)
    for i in range(5):
        x0 = c - CROWN_W + i * CROWN_W * 2 / 5 + CROWN_W / 5
        y0 = CROWN_TOP + (6 if i in (1, 3) else 0)
        d.ellipse((x0 - 2, y0 - 5, x0 + 2, y0 - 1), fill=k)
    for x in range(c - CROWN_W + 5, c + CROWN_W - 3, 6):
        d.rectangle((x, CROWN_BAND + 5, x + 1, CROWN_BAND + 6), fill=k)
    for x in (c - 12, c, c + 12):
        d.rectangle((x - 1, CROWN_BAND + 4, x + 1, CROWN_BAND + 7), fill=rgba(GOLD))
    return img


# All olympus sprites as (name, frames, fps).
def sprites():
    out = [
        ("floor", floor(), 0),
        ("wall.north", wall_north(), 0),
        ("wall.south", wall_south(), 0),
        ("wall.west", wall_west(), 0),
        ("wall.corner", wall_corner(), 0),
        ("wall.torch", torch(), 10),
        ("door.north", doors_north(), 0),
        ("door.south", doors_south(), 0),
        ("door.west", doors_west(), 0),
        ("decal", decals(), 0),
        ("emblem", [emblem()], 0),
    ]
    return [(n, check(f, f"olympus.{n}"), fps) for n, f, fps in out]
