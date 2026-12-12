import math

from hhart.grid import blank, pad

from .enemies_a_kit import frame, img, reoutline, strip_outline, swap

CELL = (32, 40)
ANCHOR = (16, 22)
FLOAT_POS = (2, 2)
BOB = (0, -1, -1, 0)
RIPPLE_TOP = 16

FLOAT = """
........00000000........
......00uuuuuVVV00......
.....0uuuuVVVVVVVv0.....
....0uuuVVVVVVVVVvv0....
....0uuVV11111111Vv40...
...0uuV11000000001vv40..
...0uV1000000000000v40..
...0uV10FY00000FY00v40..
...0uV10EF00000EF00v40..
...0uV1000000000000v440.
...0uVV100000000001vv40.
..0uuVVv11000000011vv440
..0uVVVVvv1111111vvvv440
.0uuVVVVVVvvvvvvvvvvv440
0uuVVVVvVVVVVVVVVVVvvv40
0uVVvvv0VVVVVVVVVVvvv440
0vv000.0uVVVVVVVVVvvv40.
070.70.0uVVvVVVVVvvv440.
070.70.0uVVvVVVVVvvv440.
.0...0.0uVVvVVVVvvvv440.
.......0uVVvVVVVvvvv440.
.......0uVVvVVVVvVvv440.
.......0uVVvVVVVvVvv40..
.......0uVVvVVVVvVv440..
.......0VVvvVVVvVvv440..
.......0VVv0VVVvVvv40...
.......0Vv00VVvvVvv40...
.......0v0.0VVv0Vvv40...
........0..0Vv00vvv40...
...........0v0.0vVv40...
...........00..0vvv40...
...............0vv40....
................0v40....
................0v0.....
.................0......
"""

SWOOP_POS = (0, 6)
SWOOP_RIPPLE_TOP = 15

SWOOP = """
...............00000000.........
.............00uuuuuVVV00.......
............0uuuuVVVVVVVv0......
...........0uuuVVVVVVVVVvv0.....
..........0uuVVV1111111Vvv0.....
..........0uVV110000000011v0....
.........0uVV10000000000001v0...
.........0uV100FY00000FY0001v0..
........0uVV100EF00000EF0001v0..
........0uVV10000000000000v40...
.......0uuVVV10000000000vv40....
......0uuVVVVV11111111vvvv40....
.....0uuVVVVVVVvvvvvvvvvv440....
....0uVVVVVVVVVVVVVVVVvvv44000..
...0uVVVVVVVVVVVVVVVVVVvvuuVV70.
..0uVVVVVVVVVVVVVVVVvvvvvvvv0780
.0uVVVVVVvVVVVVVVVvvvvv44444070.
0uVVvvVVVVvvVVVVVvvvv4440..070..
0VV00VVVVVVvvvVVvvv4440.....0...
.00.0VvVVVVVVvvvvvv440..........
....0vv0VVVVVvvvvv4440..........
...0v00VVVVvvvvv44400...........
..0v0.0VVvvvvv44400.............
.0v0..0vvvv444000...............
.00..0vvv44000..................
....0vv400......................
...0v400........................
..0v40..........................
.0v0............................
.00.............................
"""


# The float frame with rows below RIPPLE_TOP shifted sideways by a travelling wave for phase t.
def ripple(base, t, top=RIPPLE_TOP):
    base = pad(strip_outline(base), 2)
    out = blank(*base.size)
    for y in range(base.height):
        row = base.crop((0, y, base.width, y + 1))
        d = max(0, y - 2 - top)
        amp = min(1.6, d * 0.12)
        dx = round(amp * math.sin(2 * math.pi * t - d * 0.45))
        out.paste(row, (dx, y))
    return reoutline(out)


# Shade float frames (4) in the 32x40 cell.
def float_frames():
    base = img(FLOAT, "shade.float")
    return [frame(*CELL, (ripple(base, i / 4), FLOAT_POS[0], FLOAT_POS[1] + BOB[i])) for i in range(4)]


# Shade swoop frames (2): leaning into the dive, tail streaming behind.
def swoop_frames():
    base = img(SWOOP, "shade.swoop")
    return [frame(*CELL, (ripple(base, i / 2, SWOOP_RIPPLE_TOP), SWOOP_POS[0] - 2, SWOOP_POS[1] - 2)) for i in range(2)]


FOREST_SWAP = {"U0": "SG2", "V1": "SG1", "V0": "SG0", "K4": "G1"}
IVY_FLOAT = [(5, 2), (13, 1), (18, 11), (2, 13)]
IVY_SWOOP = [(13, 1), (21, 0), (24, 11), (3, 14)]

IVY = """
.00..
0JJ0.
0xJx0
.0xx0
..00.
"""


# Forest variant of shade frames: moss-green palette swap with ivy leaves at the given spots (frame-relative, before bob).
def forest(frames, spots, base_pos, bobs):
    leaf = img(IVY, "shade.ivy")
    out = []
    for f, bob in zip(frames, bobs):
        g = swap(f, FOREST_SWAP)
        for x, y in spots:
            g.alpha_composite(leaf, (base_pos[0] + x, base_pos[1] + y + bob))
        out.append(g)
    return out


# Forest shade float frames (4).
def forest_float_frames():
    return forest(float_frames(), IVY_FLOAT, (FLOAT_POS[0] + 2, FLOAT_POS[1] + 2), BOB)


# Forest shade swoop frames (2).
def forest_swoop_frames():
    return forest(swoop_frames(), IVY_SWOOP, SWOOP_POS, (0, 0))


# Sprites of this file by name, for previews.
def sprites():
    return {"shade.float": float_frames(), "shade.swoop": swoop_frames(),
            "shade.forest.float": forest_float_frames(), "shade.forest.swoop": forest_swoop_frames()}
