from . import seed
from .enemies_a_kit import frame, hatch, img, ring

CELL = (32, 40)
ANCHOR = (16, 22)
FLOAT_POS = (4, 3)
BOB = (0, -1, -1, 0)
HEM_ROW = 24
HEM_ORDER = (0, 1, 0, 2)
SWOOP_POS = (1, 9)
SWOOP_TAIL_ROW = 17
HATCH = "C0"
IVY_HATCH = "V1"

SWOOP = """
...................www..........
.................wwhhhw.........
...............wwhhhhhhw........
..............whhhhhhhhhw.......
.............whhhhwwwwwhhw......
............whhhhwkkkkkwhw......
...........whhhhwkkkkkkkwhw.....
..........whhhhhwkRkkkRkwhw.....
.........whhhhhhwkkkkkkkwhw.....
........whhhhhhhhwkkkkkwhhw.....
.......whhhhhhhhhhwwwwwhhhwwww..
......whhhhhhhhhhhhhhhhhhhhhhhw.
.....whhhhhhhhhhhhhhhhwwwwwwwhhw
....whhhhhhhhhhhhhhhhw......whw.
...whhhhhhhhhhhhhhhhw.......w.w.
..whhhhhhhhhhhhhhhhw.......w...w
..whhhhhhhhhhhhhhhw.............
.whhhhhwhhhhhhhhhw..............
.whhhhw.whhhhhhhw...............
whhhhw..whhhhhw.................
whhhw...whhhw.whw...............
whhw...whhw....ww...............
whw...whhw......w...............
ww....whw.......................
w.....ww........................
......w.........................
"""

HEMS = [
    seed.SHADE[HEM_ROW:],
    [
        "....whhhwhhhhwhhhhhw....",
        "....whhw.whhw.whhhhw....",
        "....whhw..whhw.whhhhw...",
        "....whw...whhw..whhhw...",
        "....whw....whw...whhw...",
        "...whw.....ww.....whw...",
        "...ww.......w......ww...",
        "...w................w...",
    ],
    [
        "....whhhwhhhhwhhhhhw....",
        "...whhhw.whhw.whhhhw....",
        "..whhhw.whhw..whhhw.....",
        "..whhw..whw...whhw......",
        ".whhw..whw....whw.......",
        ".whw...ww....whw........",
        "ww....w......ww.........",
        "w............w..........",
    ],
]

SWOOP_TAIL_B = [
    ".whhhhhwhhhhhhhhhw..............",
    ".whhhhw.whhhhhhhw...............",
    ".whhhw..whhhhhw.................",
    "whhhw..whhhhw.whw...............",
    "whhw...whhw....whw..............",
    "whw...whhw......ww..............",
    "whw...whw........w..............",
    "ww...whw........................",
    "w....ww.........................",
]

IVY_FLOAT = [
    "........................",
    "........................",
    "............kk..........",
    "...........kllk.........",
    "............klll........",
    "................l.......",
    "................l.......",
    "................l.......",
    "................l.......",
    "................l.......",
    "................l.......",
    "................l.......",
    "...............l........",
    "............ll.l........",
    "..........ll..kk........",
    ".....kk..l...kllk.......",
    "....kllkl.....kll.......",
    ".....kll................",
    "........l...............",
    ".........ll.............",
    "...........ll...........",
    ".............l..kk......",
    "..............lkllk.....",
    "................kll.....",
]
IVY_FLOAT_ROW = 0

IVY_SWOOP = [
    "...................kk.........",
    "..................kllk........",
    "..................kll.........",
    "...................l..........",
    "..................l...........",
    ".................l............",
    "...............ll.............",
    ".............ll...............",
    "...........ll.................",
    ".........ll...................",
    ".......ll.....kk..............",
    "......l......kllk.............",
    "......l......kll..............",
    ".......l....l.................",
    "........llll..................",
    "........l.....................",
    "...kk..l......................",
    "..kllkl.......................",
    "...kll........................",
]
IVY_SWOOP_ROW = 1


# Finished frame: contour on the solid figure, then the see-through hatch.
def _finish(f, key):
    return hatch(ring(f), key)


# Shade float frames (4): bobbing a pixel while the hem tatters sway.
def float_frames(key=HATCH, ivy=None):
    out = []
    for i in range(4):
        rows = seed.SHADE[:HEM_ROW] + HEMS[HEM_ORDER[i]]
        x, y = FLOAT_POS[0], FLOAT_POS[1] + BOB[i]
        parts = [(img(rows, "shade.float", hatch_key=key), x, y)]
        if ivy:
            parts.append((img(ivy, "shade.ivy"), x, y + IVY_FLOAT_ROW))
        f = frame(*CELL, *parts)
        out.append(_finish(f, key))
    return out


# Shade swoop frames (2): stretched forward with claws out, the trailing tatters flicking.
def swoop_frames(key=HATCH, ivy=None):
    rows = SWOOP.strip("\n").splitlines()
    out = []
    for tail in (rows[SWOOP_TAIL_ROW:], SWOOP_TAIL_B):
        parts = [(img(rows[:SWOOP_TAIL_ROW] + tail, "shade.swoop", hatch_key=key), *SWOOP_POS)]
        if ivy:
            parts.append((img(ivy, "shade.ivy"), SWOOP_POS[0], SWOOP_POS[1] + IVY_SWOOP_ROW))
        f = frame(*CELL, *parts)
        out.append(_finish(f, key))
    return out


# Forest shade float frames (4): olive hatch, wound with ivy.
def forest_float_frames():
    return float_frames(IVY_HATCH, IVY_FLOAT)


# Forest shade swoop frames (2): olive hatch, wound with ivy.
def forest_swoop_frames():
    return swoop_frames(IVY_HATCH, IVY_SWOOP)
