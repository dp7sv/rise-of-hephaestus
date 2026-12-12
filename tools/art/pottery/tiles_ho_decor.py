import math

from PIL import ImageDraw

from . import seed
from .palette import rgba
from .style import canvas, px, stamp
from .tiles_ho_walls import WAVE16

DECAL = 32
EMBLEM = 160
EMBLEM_C = EMBLEM / 2
RIM_OUT = 78
BAND = 8
RIM_GAP = 2

HADES_DECALS = [
    [
        "..........d.....",
        "..........d.....",
        ".........d......",
        ".........d......",
        "........dd......",
        ".......d..d.....",
        "......d....d....",
        "......d....dd...",
        ".....d.......d..",
        "....d...........",
        "....d...........",
        "...d............",
    ],
    [
        "...................",
        ".ee.........ee.....",
        "..eeeeeeeeeee......",
        ".ee.........ee.....",
        "...................",
        "..............e....",
        ".............ee....",
        "............ee.....",
        "...ee......ee......",
        "..eeee....ee.......",
        "...ee....ee........",
        ".........e.........",
        "........eee........",
        ".........e.........",
    ],
    [
        "......ddd......",
        ".....d...d.....",
        "..dd.d...d.dd..",
        ".d..dd...dd..d.",
        ".d...d.d.d...d.",
        "..dd..ddd..dd..",
        "dd..dd.d.dd..dd",
        "d...ddd.ddd...d",
        "dd..dd.d.dd..dd",
        "..dd..ddd..dd..",
        ".d...d.d.d...d.",
        ".d..dd...dd..d.",
        "..dd.d...d.dd..",
        ".....d...d.....",
        "......ddd......",
    ],
    [
        "....e.....e....",
        "...eee...eee...",
        "....e..e..e....",
        "....d.eee.d....",
        ".....d.e.d.....",
        "..d..d.d.d..d..",
        "...d.d.d.d.d...",
        "....dd.d.dd....",
        ".....d.d.d.....",
        "......ddd......",
        ".......d.......",
        ".......d.......",
        ".......d.......",
    ],
    [
        "dd.........",
        "..d........",
        "..d........",
        "...dd......",
        ".....d.....",
        ".....dd....",
        "......d.d..",
        ".......d...",
        "..........d",
    ],
    [
        "....eeeee....",
        "...eeeeeee...",
        "..eekkeekke..",
        "..eekkeekke..",
        "...eeekeee...",
        "....eeeee....",
        "....e.e.e....",
        ".............",
        "..e......ee..",
        ".eek....eeke.",
        "..e.......e..",
    ],
]

OCEAN_DECALS = [
    [
        "....SSSSS....",
        "...SeSeSeS...",
        "..SeSeSeSeS..",
        ".SeeSeSeSeeS.",
        ".SeeSeSeSeeS.",
        "..SeSeSeSeS..",
        "...SSeSeSS...",
        "..SSSSSSSSS..",
        "...SSSSSSS...",
    ],
    [
        "......b......",
        "......b......",
        ".....bbb.....",
        "bb...bbb...bb",
        ".bbbbbbbbbbb.",
        "...bbbSbbb...",
        "....bbbbb....",
        "...bbb.bbb...",
        "...bb...bb...",
        "..bb.....bb..",
        "..b.......b..",
    ],
    [
        "....S.......S...",
        "...S.......S....",
        "...S......S..S..",
        "....S.....S.S...",
        "....S..S..S.S...",
        "...S..S..S...S..",
        "...S..S..S...S..",
        "....S..S.S..S...",
        "....S..S..S.S...",
        "...S...S..S.S...",
        "...S..S...S..S..",
        "...S..S...S..S..",
        "....S.S...S.S...",
    ],
    [
        ".SS..............",
        "S..S.S...........",
        "....S.....SS.....",
        ".........S..S.S..",
        "...SS........S...",
        "..S..S.S.........",
        "......S..........",
    ],
    [
        "SS.........",
        "..S........",
        "..S........",
        "...SS......",
        ".....S.....",
        ".....SS....",
        "......S.S..",
        ".......S...",
        "..........S",
    ],
    [
        "...SSS.........",
        "..SeeeS........",
        "..SeSeS........",
        "...SSS.....S...",
        "..........SSS..",
        "...S.......S...",
        "..SSS..........",
        "...S.....SSS...",
        ".........SeeS..",
        ".........SSSS..",
    ],
]

HOUND_HEAD = [
    "..d...............",
    "..dd..............",
    ".dddd.............",
    ".ddddddd..........",
    "dddkdddddddd......",
    "ddddddddddddddd...",
    "dddddddddddddddd..",
    "ddddddddd.........",
    "dddddddd.dddddd...",
    ".ddddddddddd......",
    "..dddddd..........",
]


# Decal frames for an area: sparse floor details centred in 32x32 cells.
def decal_frames(spec, area):
    grids = HADES_DECALS if area == "hades" else OCEAN_DECALS
    out = []
    for rows in grids:
        img = canvas(DECAL, DECAL)
        rows = seed.even(rows)
        stamp(img, rows, (DECAL - len(rows[0])) // 2, (DECAL - len(rows)) // 2)
        out.append(img)
    return out


# Ring band of a tondo: a tiled pattern bent around the circle between radii r_out - BAND and r_out.
def polar_band(img, rows, r_out, key, repeats):
    pw = len(rows[0])
    for y in range(EMBLEM):
        for x in range(EMBLEM):
            dx, dy = x + 0.5 - EMBLEM_C, y + 0.5 - EMBLEM_C
            r = math.hypot(dx, dy)
            if r_out - BAND <= r < r_out:
                row = min(BAND - 1, int(r_out - r))
                t = (math.atan2(dy, dx) / (2 * math.pi)) % 1.0
                col = int(t * repeats * pw) % pw
                if rows[row][col] == "X":
                    px(img, x, y, key)


# Circle of 1 px at radius r (pixels whose centres lie within half a pixel of it).
def ring(img, r, key, width=1.0):
    for y in range(EMBLEM):
        for x in range(EMBLEM):
            d = math.hypot(x + 0.5 - EMBLEM_C, y + 0.5 - EMBLEM_C)
            if r - width / 2 <= d < r + width / 2:
                px(img, x, y, key)


# The tondo frame shared by both emblems: rim line, a bent pattern band and an inner line.
def tondo(rows, line, repeats):
    img = canvas(EMBLEM, EMBLEM)
    ring(img, RIM_OUT, line, 1.6)
    polar_band(img, rows, RIM_OUT - RIM_GAP, line, repeats)
    ring(img, RIM_OUT - RIM_GAP - BAND - 1.5, line, 1.6)
    return img


HOUND_BODY = [(48, 72), (60, 68), (80, 68), (96, 64), (104, 72), (106, 84), (100, 94), (88, 96),
              (74, 90), (62, 88), (52, 94), (44, 88), (42, 78)]
HOUND_LEGS = [
    [(92, 90), (100, 90), (104, 104), (106, 110), (111, 111), (111, 114), (101, 114), (99, 106)],
    [(84, 92), (91, 92), (89, 104), (88, 111), (92, 111), (92, 114), (83, 114), (83, 104)],
    [(46, 80), (58, 84), (62, 98), (58, 104), (60, 111), (64, 111), (64, 114), (55, 114), (53, 104), (54, 96)],
    [(42, 82), (50, 88), (44, 100), (41, 104), (40, 111), (44, 111), (44, 114), (35, 114), (36, 104), (38, 98)],
]
HOUND_NECKS = [
    [(98, 66), (106, 60), (112, 64), (110, 76), (104, 80)],
    [(90, 66), (94, 46), (104, 46), (102, 66)],
    [(86, 68), (74, 48), (82, 44), (96, 64)],
]
HOUND_HEADS = [(106, 56, False), (95, 37, False), (62, 39, True)]
HOUND_TAIL = [(44, 76), (36, 70), (32, 60), (33, 50), (38, 45)]
HOUND_CUTS = [
    [(66, 72), (92, 70)], [(70, 76), (68, 84)], [(76, 75), (74, 83)], [(82, 74), (80, 82)],
    [(52, 76), (56, 86)], [(98, 74), (102, 86)], [(100, 64), (108, 62)], [(92, 58), (102, 58)],
    [(78, 52), (86, 60)], [(58, 98), (56, 104)], [(42, 94), (40, 100)],
]
GROUND_Y = 115


# Disc of the ground colour that hides the floor joints under a tondo.
def disc(img, r, key):
    for y in range(EMBLEM):
        for x in range(EMBLEM):
            if math.hypot(x + 0.5 - EMBLEM_C, y + 0.5 - EMBLEM_C) < r:
                px(img, x, y, key)


# Three-headed hound striding right on an exergue line, drawn in K1 with K0 incisions inside a meander ring.
def hades_emblem():
    img = canvas(EMBLEM, EMBLEM)
    disc(img, RIM_OUT + 1, "K0")
    frame = tondo(seed.MEANDER, "K1", 52)
    img.paste(frame, (0, 0), frame)
    d = ImageDraw.Draw(img)
    k1, k0 = rgba("K1"), rgba("K0")
    for poly in [HOUND_BODY] + HOUND_LEGS + HOUND_NECKS:
        d.polygon(poly, fill=k1)
    d.line(HOUND_TAIL, fill=k1, width=3, joint="curve")
    d.polygon([(37, 42), (44, 42), (46, 45), (40, 48), (36, 46)], fill=k1)
    for hx, hy, back in HOUND_HEADS:
        stamp(img, HOUND_HEAD, hx, hy, {"d": "K1", "k": "K0"}, flip=back)
    for a, b in HOUND_CUTS:
        d.line([a, b], fill=k0)
    d.line([(36, GROUND_Y + 1), (124, GROUND_Y + 1)], fill=k1)
    d.line([(40, GROUND_Y + 3), (120, GROUND_Y + 3)], fill=k1)
    for x in range(44, 118, 6):
        d.line([(x, GROUND_Y + 5), (x + 2, GROUND_Y + 5)], fill=k1)
    return img


# Whirlpool: three spiral arms winding into a small eye, inside a wave-scroll ring, in S1 on S0.
def ocean_emblem():
    img = canvas(EMBLEM, EMBLEM)
    disc(img, RIM_OUT + 1, "S0")
    frame = tondo(WAVE16, "S1", 26)
    img.paste(frame, (0, 0), frame)
    r_in = RIM_OUT - RIM_GAP - BAND - 5
    arms, twist, width = 5, 3.0, 0.2
    for y in range(EMBLEM):
        for x in range(EMBLEM):
            dx, dy = x + 0.5 - EMBLEM_C, y + 0.5 - EMBLEM_C
            r = math.hypot(dx, dy)
            if 7 < r < r_in:
                a = math.atan2(dy, dx) + twist * math.log(r)
                f = (a * arms / (2 * math.pi)) % 1.0
                if f < width * (0.6 + 0.6 * r / r_in):
                    px(img, x, y, "S1")
    ring(img, 5, "S1", 2.0)
    px(img, 79, 79, "S2")
    px(img, 80, 80, "S2")
    px(img, 79, 80, "S2")
    px(img, 80, 79, "S2")
    return img


# The boss-room emblem for an area.
def emblem(area):
    return hades_emblem() if area == "hades" else ocean_emblem()
