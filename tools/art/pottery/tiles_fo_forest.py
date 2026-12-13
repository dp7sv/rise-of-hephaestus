import math

from PIL import Image, ImageDraw, ImageFilter

from .palette import rgba
from .style import canvas, contour, px, rect
from .tiles_fo_kit import (DECAL, EMBLEM, T, check, door_north, door_south, grid, line, mirror, oval, put, ring,
                           to_west, tondo, top_corner, wall_top)

GROUND = "V0"
MARK = "V1"
ACCENT = "V2"
BAND_Y = 2
BAND_H = 11
TOP_LINES = ("K0", "W0", "K0")
MARKS = {"k": MARK, "l": ACCENT}

TICK = [
    "k.k",
    ".k.",
]

TUFT = [
    "k..k..k",
    ".k.k.k.",
    "..kkk..",
]

LEAF = [
    "...kk",
    "..kkk",
    ".kk.k",
    "kk.kk",
    "kkkk.",
    "k....",
]

LEAVES = [
    "kk.......",
    "kkk......",
    ".kkk..kkk",
    "..k..kk.k",
    ".....kkkk",
    "....k....",
]

PEBBLES = [
    ".kkk......",
    "kkkkk.....",
    ".kkk..kk..",
    "......kkk.",
    "..kk......",
    "..kk......",
]

FLOWER = [
    ".k.k.",
    "kklkk",
    ".kkk.",
    "..k..",
    "k.k.k",
    ".kkk.",
]

IVY_A = [
    "................",
    "...k............",
    "..kkk...........",
    ".kkkkk..........",
    ".kk.kk..........",
    "kkkkkkkkkkkkkkkk",
    "..........kk.kk.",
    "..........kkkkk.",
    "...........kkk..",
    "............k...",
    "................",
]

IVY_B = [
    "................",
    "...k.......k.k..",
    "..kkk.......k...",
    ".kkkkk.....k.k..",
    ".kk.kk......k...",
    "kkkkkkkkkkkkkkkk",
    "......k...kk.kk.",
    ".....k.k..kkkkk.",
    "......k....kkk..",
    ".....k.k....k...",
    "................",
]

IVY_C = [
    "................",
    "...........k....",
    "..........kkk...",
    ".........kkkkk..",
    ".........kk.kk..",
    "kkkkkkkkkkkkkkkk",
    "..kk.kk.........",
    "..kkkkk.........",
    "...kkk..........",
    "....k...........",
    "................",
]

PALMETTE = [
    "k.....kkk.....k.",
    "k..k..kkk..k..k.",
    "k.kkk..k..kkk.k.",
    "k.kkk..k..kkk.k.",
    "k..kkk.k.kkk..k.",
    "kkk..kkkkk..kkk.",
    "k.kkk.kkk.kkk.k.",
    "k...k.kkk.k...k.",
    "k..k..k.k..k..k.",
    "k..k.kk.kk.k..k.",
    "k...k.....k...k.",
]

OLIVE = [
    "................",
    "..kk......kk....",
    ".klk.....klk....",
    ".kllk.k..kllk.k.",
    "..kkkk....kkkk..",
    "kkkkkkkkkkkkkkkk",
    "....kkkk....kkkk",
    "..k.kllk..k.kllk",
    ".kkk.klk.kkk.klk",
    "..k...kk..k...kk",
    "................",
]

ROSETTE = [
    "...kkkk...",
    "..k.kk.k..",
    ".kk.kk.kk.",
    "k..kkkk..k",
    "kkkkllkkkk",
    "kkkkllkkkk",
    "k..kkkk..k",
    ".kk.kk.kk.",
    "..k.kk.k..",
    "...kkkk...",
]


# Floor tile: ground with one mark grid at (x, y), "k" in the line colour and "l" in the accent.
def floor_tile(rows=None, x=0, y=0):
    img = canvas(T, T, GROUND)
    if rows:
        put(img, rows, x, y, MARKS)
    return img


# Floor tile with several mark grids placed at (x, y).
def scatter(*marks):
    img = floor_tile()
    for rows, x, y in marks:
        put(img, rows, x, y, MARKS)
    return img


# Floor frames: 0..3 earth with sparse grass ticks, 4..7 a leaf, two leaves, flat stones and a flowering tuft.
def floor():
    return [
        scatter((TICK, 3, 4), (TICK, 11, 11)),
        scatter((TICK, 9, 2)),
        scatter((TICK, 6, 9)),
        scatter((TICK, 13, 6), (TICK, 1, 13)),
        scatter((LEAF, 6, 5)),
        scatter((LEAVES, 4, 6)),
        scatter((PEBBLES, 3, 5)),
        scatter((FLOWER, 6, 3), (TUFT, 8, 11)),
    ]


# North wall face: clay lip, a frieze band and a black base with an olive trim line.
def north_face(band):
    img = canvas(T, T, "C1")
    rect(img, 0, 0, T, 1, "C0")
    rect(img, 0, 1, T, 1, "K0")
    put(img, band, 0, BAND_Y, {"l": ACCENT})
    rect(img, 0, 13, T, 1, "K0")
    rect(img, 0, 14, T, 1, ACCENT)
    rect(img, 0, 15, T, 1, "K0")
    return img


# North wall frames: four ivy variants, then a palmette and an olive spray.
def wall_north():
    return [north_face(b) for b in (IVY_A, IVY_B, IVY_C, [r[::-1] for r in IVY_B], PALMETTE, OLIVE)]


# Ivy band image for a wall top.
def top_band(rows):
    return grid(rows, {"l": ACCENT})


# Wall tops in south orientation: ivy variants on clay.
def tops():
    return [wall_top("C1", TOP_LINES, top_band(b), band_y=4) for b in (IVY_A, IVY_B, IVY_C)]


# South wall frames.
def wall_south():
    return tops()


# West wall frames.
def wall_west():
    return [to_west(t) for t in tops()]


# North corner: the face's lip and base around a rosette metope framed by black rules.
def north_corner():
    img = north_face(["." * T] * BAND_H)
    rect(img, 0, 0, 1, T, "K0")
    rect(img, 13, BAND_Y, 1, BAND_H, "K0")
    put(img, ROSETTE, 2, BAND_Y + 1, {"l": ACCENT})
    return img


# Corners NW, NE, SW, SE.
def wall_corner():
    nw = north_corner()
    sw = top_corner("C1", TOP_LINES, grid(ROSETTE, {"l": ACCENT}))
    return [nw, mirror(nw), sw, mirror(sw)]


LAMP = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "....kkkk..kk....",
    "...kCCCCkkCk....",
    ".kkCCkkCCCk.....",
    ".kCkCCCCCCk.....",
    "..kkCCCCCk......",
    "....kkkkk.......",
    "......k.........",
    "....kkkkk.......",
    "................",
]

FLAMES = [
    ["..k..", ".kok.", ".kOk.", "kOOok", "kOwOk", ".kOk."],
    [".k...", ".kok.", "kOok.", "kOOok", "kOwOk", ".kOk."],
    ["...k.", "..kok", ".kOOk", "kOOok", "kOwOk", ".kOk."],
    [".....", "..k..", ".kok.", "kOOok", "kOwOk", ".kOk."],
]

FLAME_X = 9
FLAME_Y = 1


# Torch frames: a clay oil lamp on a black bracket, its flame flickering; a clay ring keeps it clear of the frieze.
def torch():
    out = []
    for f in FLAMES:
        img = grid(LAMP)
        put(img, f, FLAME_X, FLAME_Y)
        out.append(ring(img, "C1"))
    return out


DOOR_LOOK = {
    "lip": ("C0", "K0"), "cap": "C2", "post": "C1", "leaf": "K1", "bar": "C2", "sill": "C2", "step": "K1",
}

HANG = [
    "k.k",
    "kkk",
    ".k.",
]

GRASS = [
    "k...k",
    ".k.k.",
    ".kkk.",
]


# The way through the thicket behind an open doorway: two vines hanging from the lintel and grass at the foot.
def thicket(img, x, y, w, h):
    for dx, drop in ((9, 4), (w - 12, 2)):
        rect(img, x + dx + 1, y, 1, drop, MARK)
        put(img, HANG, x + dx, y + drop, MARKS)
    for dx in range(7, w - 5, 13):
        put(img, GRASS, x + dx, y + h - 3, MARKS)


# North door frames: open doorway into the thicket, then shut leaves.
def doors_north():
    return [door_north(DOOR_LOOK, False, thicket), door_north(DOOR_LOOK, True)]


# Grass at the far end of an open south passage.
def far_grass(img, x, y, w, h):
    for dx in range(5, w - 5, 11):
        put(img, GRASS, x + dx, y + h - 4, MARKS)


# South door frames.
def doors_south():
    return [door_south(DOOR_LOOK, False, far_grass), door_south(DOOR_LOOK, True)]


# West door frames: the south door turned, with plain steps in the open passage.
def doors_west():
    return [to_west(door_south(DOOR_LOOK, False)), to_west(door_south(DOOR_LOOK, True))]


DRIFT = [
    "........................",
    "...kk...................",
    "..kkkk.............kk...",
    ".kkkkk............kkkk..",
    ".kkk.k...........kkkkk..",
    "..kk.k...........kk.kk..",
    "....k............k.kk...",
    "...k.............kk.....",
    "........................",
    "..........kk............",
    ".........kkkk...........",
    "........kkk.kk..........",
    "........kk.kkk..........",
    ".........kkkk...........",
    "...........k............",
    "............k...........",
]

MUSHROOMS = [
    "......kkkkk.........",
    "....kkkkkkkkk.......",
    "...kkllkkkkllk......",
    "..kkkkkkkkkkkkk.....",
    "..k.k.k.k.k.k.k.....",
    "......kkk...........",
    "......kkk.....kkk...",
    "......kkk...kkkllkk.",
    "......kkk..kkkkkkkkk",
    "......kkk..k.k.k.k.k",
    ".....kkkkk....kk....",
    "..kkk.........kk....",
    ".kklkk.......kkkk...",
    "kkkkkkk.............",
    "k.k.k.k.............",
    "..kk................",
    ".kkkk...............",
]

FERN = [
    "..............k.......",
    ".............kk.......",
    "..........k.k.k.......",
    "...........kk.kk......",
    "........k.k.k.k.......",
    ".........kk.k.kk......",
    "......k.k..k..k.......",
    ".......kk.k..kk.......",
    ".....k...k...k........",
    "......kk.k..k.........",
    "....k...k..kk.........",
    ".....kkk..k...........",
    "...k...k.k............",
    "....kkk.k.............",
    "......kk..............",
    ".....k................",
    "...kk.................",
]

TUFTS = [
    "....l.....l.........",
    "...lkl...lkl........",
    "....k.....k.........",
    "k...k..k..k...k.....",
    ".k..k.k..k...k......",
    "..k.kk..k...k.......",
    "...kkkkkk..k........",
    ".............l......",
    "............lkl..k..",
    ".......k..k..k..k...",
    "........k.k.k..k....",
    ".........kkkkkk.....",
]


# A gnarled root snaking across the earth, forking, with rootlets.
def roots():
    img = canvas(DECAL, DECAL)
    main = ((1, 20), (6, 17), (11, 18), (16, 15), (22, 15), (26, 11), (30, 10))
    fork = ((16, 15), (19, 20), (24, 22), (28, 26))
    for pts, thick in ((main, True), (fork, False)):
        line(img, pts, MARK)
        if thick:
            line(img, [(x, y + 1) for x, y in pts], MARK)
    for a, b in (((6, 18), (4, 23)), ((11, 19), (12, 23)), ((22, 15), (21, 11)), ((24, 22), (23, 26))):
        line(img, [a, b], MARK)
    return img


# Fluted column drum lying in the grass, seen from above, with a broken chip beside it.
def drum():
    img = canvas(DECAL, DECAL)
    cx, cy, r = 14, 14, 10
    oval(img, (cx - r, cy - r, cx + r, cy + r), MARK)
    for i in range(16):
        a = i * math.pi / 8
        px(img, round(cx + math.cos(a) * r), round(cy + math.sin(a) * r), GROUND)
    oval(img, (cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3), GROUND)
    oval(img, (cx - 2, cy - 2, cx + 2, cy + 2), MARK)
    line(img, [(cx + 3, cy - 6), (cx + 1, cy - 3), (cx + 4, cy + 1)], MARK)
    put(img, ["..kk.", ".kkkk", "kkkk."], 22, 25, MARKS)
    return img


# Decal frames: leaf drift, mushrooms, roots, a column drum, a fern and grass tufts.
def decals():
    out = []
    for rows in (DRIFT, MUSHROOMS):
        img = canvas(DECAL, DECAL)
        put(img, rows, (DECAL - len(rows[0])) // 2, (DECAL - len(rows)) // 2, MARKS)
        out.append(img)
    out += [roots(), drum()]
    for rows in (FERN, TUFTS):
        img = canvas(DECAL, DECAL)
        put(img, rows, (DECAL - len(rows[0])) // 2, (DECAL - len(rows)) // 2, MARKS)
        out.append(img)
    return out


KANTHAROS = [
    "..GGGGG.................................GGGGG..",
    ".GGGGGGG...............................GGGGGGG.",
    "GGG...GGG.............................GGG...GGG",
    "GG.....GGG...........................GGG.....GG",
    "GG.....GGG...........................GGG.....GG",
    "GG.....GGG...........................GGG.....GG",
    "GG.....GGG...........................GGG.....GG",
    "GG.....GGG...........................GGG.....GG",
    "GG.....GGG...........................GGG.....GG",
    "GG.....GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG.....GG",
    "GG......GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG......GG",
    "GG.......ggggggggggggggggggggggggggggg.......GG",
    "GG.......GGGGGGGGGGGGGGGGGGGGGGGGGGGGG.......GG",
    "GG.......ggggggggggggggggggggggggggggg.......GG",
    "GG.......GGGGGGGGGGGGGGGGGGGGGGGGGGGGG.......GG",
    "GG.......GGgGGGgGGGgGGGgGGGgGGGgGGGgGG.......GG",
    "GG.......GGgGGGgGGGgGGGgGGGgGGGgGGGgGG.......GG",
    ".GG.......GGGGGGGGGGGGGGGGGGGGGGGGGGG.......GG.",
    ".GGG......ggggggggggggggggggggggggggg......GGG.",
    "..GGG......GGGGGGGGGGGGGGGGGGGGGGGGG......GGG..",
    "...GGGG....GGGgGGgGGgGGgGGgGGgGGgGGG....GGGG...",
    ".....GGGGGGGGGgGGgGGgGGgGGgGGgGGgGGGGGGGGG.....",
    ".............GGGGgGGgGGgGGgGGgGGGG.............",
    "..............GGGgGGgGGgGGgGGgGGG..............",
    "...............GGGGGGGGGGGGGGGGG...............",
    ".................GGGGGGGGGGGGG.................",
    "...................GGGGGGGGG...................",
    ".....................GGGGG.....................",
    ".....................GGGGG.....................",
    "....................GGGGGGG....................",
    ".....................GGGGG.....................",
    ".....................GGGGG.....................",
    ".....................GGGGG.....................",
    "...................GGGGGGGGG...................",
    "................GGGGGGGGGGGGGGG................",
    "..............GGGGGGGGGGGGGGGGGGG..............",
    "..............GGGGGGGGGGGGGGGGGGG..............",
    "...............ggggggggggggggggg...............",
    "..............GGGGGGGGGGGGGGGGGGG..............",
]

VINE_R = 57
VINE_W = 2
LEAVES_N = 18
LEAF_L = 10
GRAPES = (2, 5, 8, 11, 14, 17)
THYRSUS = ((36, 126), (104, 58))
CONE_L = 13
CONE_W = 6
CUP_POS = (57, 61)
TIE = 5


# Ivy leaf polygon whose stalk starts at (x, y), pointing along angle a, l pixels long.
def ivy_leaf(x, y, a, l):
    fx, fy = math.cos(a), math.sin(a)
    nx, ny = -fy, fx
    pts = [(0, 0), (0.25, 0.1), (0.2, 0.5), (0.5, 0.45), (0.6, 0.25), (1, 0), (0.6, -0.25), (0.5, -0.45),
           (0.2, -0.5), (0.25, -0.1)]
    return [(x + fx * u * l + nx * v * l, y + fy * u * l + ny * v * l) for u, v in pts]


# Ring of vine: a round stem with ivy leaves turning in and out and grape clusters between them.
def vine_ring(img):
    d = ImageDraw.Draw(img)
    c = EMBLEM / 2 - 0.5
    d.ellipse((c - VINE_R, c - VINE_R, c + VINE_R, c + VINE_R), outline=rgba(MARK), width=VINE_W)
    for i in range(LEAVES_N):
        a = (i + 0.5) * 2 * math.pi / LEAVES_N
        out = i % 2 == 0
        x, y = c + math.cos(a) * VINE_R, c + math.sin(a) * VINE_R
        d.polygon(ivy_leaf(x, y, a + (0.6 if out else math.pi - 0.6), LEAF_L), fill=rgba(MARK))
        if i in GRAPES:
            ga = a + math.pi / LEAVES_N
            gx, gy = c + math.cos(ga) * (VINE_R - 4), c + math.sin(ga) * (VINE_R - 4)
            ux, uy = -math.cos(ga), -math.sin(ga)
            for k, (u, v) in enumerate(((0, -2), (0, 2), (3, 0), (6, 0), (3, -3), (3, 3))):
                bx, by = gx + ux * u - uy * v, gy + uy * u + ux * v
                rect(img, round(bx) - 1, round(by) - 1, 2, 2, ACCENT if k in (0, 3) else MARK)


# Thyrsus behind the cup: a staff with a scaled pine-cone tip, two ivy leaves and a tied band.
def thyrsus(img):
    d = ImageDraw.Draw(img)
    (x0, y0), (x1, y1) = THYRSUS
    d.line([(x0, y0), (x1, y1)], fill=rgba(MARK), width=3)
    L = math.hypot(x1 - x0, y1 - y0)
    fx, fy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -fy, fx
    a = math.atan2(fy, fx)
    for side in (1, -1):
        d.polygon(ivy_leaf(x1, y1, a + side * 1.25, LEAF_L), fill=rgba(MARK))
    cx, cy = x1 + fx * CONE_L, y1 + fy * CONE_L
    cone = [(cx + fx * CONE_L * math.cos(t) + nx * CONE_W * math.sin(t),
             cy + fy * CONE_L * math.cos(t) + ny * CONE_W * math.sin(t))
            for t in [k * math.pi / 16 for k in range(32)]]
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(cone, fill=255)
    img.paste(Image.new("RGBA", img.size, rgba(MARK)), (0, 0), mask)
    inner = mask.filter(ImageFilter.MinFilter(5))
    m = inner.load()
    for y in range(img.height):
        for x in range(img.width):
            if m[x, y] and (x + y) % 4 == 0 and (x - y) % 4 == 0:
                img.putpixel((x, y), rgba(GROUND))
    tx, ty = x1 - fx * TIE, y1 - fy * TIE
    d.line([(tx - nx * 2, ty - ny * 2), (tx + nx * 2, ty + ny * 2)], fill=rgba(ACCENT), width=2)
    d.ellipse((x0 - 3, y0 - 3, x0 + 3, y0 + 3), fill=rgba(MARK))


# The kantharos in front of the staff, set off from it by a ring of ground colour.
def kantharos(img):
    cup = contour(contour(grid(KANTHAROS), GROUND), GROUND)
    img.alpha_composite(cup, (CUP_POS[0] - 2, CUP_POS[1] - 2))


# Boss emblem of Dionysus: a thyrsus crossed with a kantharos inside a ring of vine and ivy, olive on the dark ground.
def emblem():
    img = tondo(MARK, GROUND)
    vine_ring(img)
    thyrsus(img)
    kantharos(img)
    return img


# All forest sprites as (name, frames, fps).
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
    return [(n, check(f, f"forest.{n}"), fps) for n, f, fps in out]
