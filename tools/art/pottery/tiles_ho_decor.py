import math

from PIL import ImageDraw

from . import seed
from .palette import rgba
from .style import canvas, contour, px, stamp
from .tiles_ho_walls import WAVE16

DECAL = 32
EMBLEM = 160
EMBLEM_C = EMBLEM / 2
RIM_OUT = 78
BAND = 8
RIM_GAP = 2
DECAL_EXTRA = {"x": "W2"}

SEA_DECALS = [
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

INGOT = [
    "b.........b",
    "bbbbbbbbbbb",
    ".bbbbbbbbb.",
    ".bbrrrrrbb.",
    ".bbbbbbbbb.",
    "bbbbbbbbbbb",
    "b.........b",
]

HAMMER_LYING = [
    ".bbb..........",
    ".bbbdddddddddd",
    ".bbb..........",
    ".bbb..........",
]

TONGS_LYING = [
    "b.........",
    ".b........",
    "..b.......",
    "...bb...bb",
    ".....bbb..",
    "....bbb...",
    "...b...bb.",
    "..b.......",
    ".b........",
    "b.........",
]

# Lemnos decals: each a grid, or parts (grid, x, y) laid in order, each parted from the last by a black line.
LEMNOS_DECALS = [
    [(INGOT, 0, 0), (INGOT, 6, 4), (INGOT, 2, 9)],
    [
        ".dddddddddddddddddddd.",
        "ddkkkkkkkkkkkkkkkkkkdd",
        "dksssssssssssssssssskd",
        "dkssSSSsssssssSSSssskd",
        "dksssssssSSSSssssssskd",
        "dksssssssssssssssssskd",
        "ddkkkkkkkkkkkkkkkkkkdd",
        ".dd................dd.",
        ".dd................dd.",
    ],
    [(TONGS_LYING, 9, 0), (HAMMER_LYING, 0, 7)],
    [
        "..........d.........",
        "...d......d......d..",
        "....d.....d.....d...",
        ".....d...ddd...d....",
        "......dddddddd......",
        ".....ddddddddddd....",
        "dddddddddddddddddddd",
        ".....ddddddddddd....",
        "......dddddddd......",
        ".....d...ddd...d....",
        "....d.....d.....d...",
        "...d......d......d..",
        "..........d.........",
    ],
    [
        "..b.bb..........",
        "..bbbb..........",
        "...bbd..........",
        "...bbd..........",
        "....bbd.........",
        "....bbd.........",
        ".....bbd........",
        ".....bbd........",
        "......bbd.......",
        "......bbd.......",
        ".......bbd......",
        "......bbbbd.....",
        ".....bbbbbbd....",
        ".....bdbdbdd....",
        "................",
        "..........ddd...",
        ".........d...d..",
        ".........d...d..",
        "..........ddd...",
    ],
    [
        "...dd...........",
        "..dddd......b...",
        "..ddrd.....b....",
        "...dd.....b.....",
        "..........bb....",
        "......d.........",
        ".....ddd....dd..",
        "......d....drdd.",
        "...........ddd..",
        ".b..............",
        "..b....dd.......",
        "...bb..drd......",
        "........d.......",
    ],
]

ETNA_DECALS = [
    [
        "......k...x.......",
        "...kk.kkk.........",
        "..kkxkk.kkk..x....",
        ".kk.kkkkxkkk......",
        "kkkkkk.kkk.kk.....",
        ".kk.kxkkk.kkxk....",
        "..kkk.kkkkk.kkk...",
        "...k.kkxk.kkk..x..",
        ".x....kk.kk.......",
        ".........k........",
    ],
    [
        "...kkk..........",
        "..kkRkk.........",
        "..kkkk......kk..",
        "...........kkkk.",
        "......kk...kkk..",
        ".....kkkk.......",
        "......kk...kkk..",
        "..k.......kkokk.",
        ".kkk.......kkk..",
        "..k.............",
    ],
    [
        "........k.......",
        ".......kxk......",
        "......kkxk......",
        "......kkkxk.....",
        ".....kkkkkk.....",
        "................",
        "..k.........k...",
        ".kxk.......kxk..",
        ".kkxk.....kkkxk.",
        "kkkkk......kkkk.",
    ],
    [
        "..ll.........",
        ".lol...ll....",
        "..ll..llll...",
        "......lkkl...",
        "..l...lkkll..",
        ".lll...ll.lol",
        "..l.......ll.",
        "......ll.....",
        ".....lol.....",
        "......l......",
    ],
    [
        ".kkkk...............",
        "kkdkkkk.............",
        "kkkdkkkkkk..........",
        ".kkdkkdkkkkkk.......",
        "..kkdkkdkkdkkkkk....",
        "...kkdkkdkkdkkdkkk..",
        "....kkkdkkdkkdkkdkk.",
        ".....kkkkkkkdkkdkkkk",
        ".......kkkkkkkkkkkk.",
        "..........kkkkkkk...",
    ],
    [
        "....l.......",
        "..ll.kkkk...",
        "...kkrrrrkk.",
        "..krrkkkkrrk",
        "..krkkkkkkrk",
        "..krrkkkkrrk",
        "...kkrrrrkk.",
        ".l...kkkk.l.",
        "......l.....",
    ],
]


# Decal frames for an area: sparse floor details centred in 32x32 cells.
def decal_frames(area):
    grids = {"sea": SEA_DECALS, "lemnos": LEMNOS_DECALS, "etna": ETNA_DECALS}[area]
    out = []
    for rows in grids:
        art = layered(rows) if isinstance(rows[0], tuple) else seed.sprite(rows, DECAL_EXTRA)
        img = canvas(DECAL, DECAL)
        img.paste(art, ((DECAL - art.width) // 2, (DECAL - art.height) // 2), art)
        out.append(img)
    return out


# Parts (grid, x, y) pasted in order, each with a black contour that parts it from those beneath; trimmed.
def layered(parts):
    w = max(x + len(rows[0]) for rows, x, _ in parts) + 2
    h = max(y + len(rows) for rows, _, y in parts) + 2
    img = canvas(w, h)
    for rows, x, y in parts:
        part = contour(seed.sprite(rows, DECAL_EXTRA))
        img.paste(part, (x, y), part)
    return img.crop(img.getbbox())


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


# The tondo frame shared by the emblems: rim line, a bent pattern band and an inner line.
def tondo(rows, line, repeats):
    img = canvas(EMBLEM, EMBLEM)
    ring(img, RIM_OUT, line, 1.6)
    polar_band(img, rows, RIM_OUT - RIM_GAP, line, repeats)
    ring(img, RIM_OUT - RIM_GAP - BAND - 1.5, line, 1.6)
    return img


# Disc of the ground colour that hides the floor joints under a tondo.
def disc(img, r, key):
    for y in range(EMBLEM):
        for x in range(EMBLEM):
            if math.hypot(x + 0.5 - EMBLEM_C, y + 0.5 - EMBLEM_C) < r:
                px(img, x, y, key)


# Whirlpool: three spiral arms winding into a small eye, inside a wave-scroll ring, in S1 on S0.
def sea_emblem():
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


ANVIL = [(42, 80), (50, 78), (60, 77), (110, 77), (110, 86), (104, 87), (96, 92), (96, 101), (106, 107),
         (106, 112), (54, 112), (54, 107), (64, 101), (64, 92), (58, 88), (48, 84)]
ANVIL_CUTS = [[(60, 81), (108, 81)], [(64, 95), (96, 95)], [(64, 98), (96, 98)], [(57, 108), (103, 108)]]
HOT_BAR = (68, 74, 94, 76)
HAMMER = ((106, 106), (62, 42))
HAMMER_HEAD = (13, 6)
TONGS = [((52, 106), (88, 50)), ((60, 108), (90, 52))]
TONGS_JAWS = [((88, 50), (91, 41), (97, 34)), ((90, 52), (98, 47), (101, 40), (98, 34))]
DOT_RING = 62
DOT_STEP = 12


# Rectangle of half-sizes (hl along u, hw along v) centred on c, as a polygon.
def oriented_box(c, u, hl, hw):
    v = (-u[1], u[0])
    return [(c[0] + su * hl * u[0] + sv * hw * v[0], c[1] + su * hl * u[1] + sv * hw * v[1])
            for su, sv in ((1, 1), (1, -1), (-1, -1), (-1, 1))]


# Hammer and tongs crossed behind an anvil carrying a hot bar, in K1 on black inside a meander ring and dot row.
def lemnos_emblem():
    img = canvas(EMBLEM, EMBLEM)
    disc(img, RIM_OUT + 1, "K0")
    frame = tondo(seed.MEANDER, "K1", 52)
    img.paste(frame, (0, 0), frame)
    for i in range(0, 360, DOT_STEP):
        a = math.radians(i)
        x, y = EMBLEM_C + DOT_RING * math.cos(a), EMBLEM_C + DOT_RING * math.sin(a)
        px(img, int(x), int(y), "K1")
        px(img, int(x) - 1, int(y), "K1")
        px(img, int(x), int(y) - 1, "K1")
        px(img, int(x) - 1, int(y) - 1, "K1")
    d = ImageDraw.Draw(img)
    k1, k0, r0 = rgba("K1"), rgba("K0"), rgba("R0")
    (hx0, hy0), (hx1, hy1) = HAMMER
    d.line(HAMMER, fill=k1, width=4)
    n = math.hypot(hx1 - hx0, hy1 - hy0)
    u = ((hx1 - hx0) / n, (hy1 - hy0) / n)
    head = oriented_box((hx1, hy1), (-u[1], u[0]), HAMMER_HEAD[0], HAMMER_HEAD[1])
    d.polygon(head, fill=k1)
    d.line([(hx1 - u[1] * 4 + u[0] * 3, hy1 + u[0] * 4 + u[1] * 3),
            (hx1 + u[1] * 4 + u[0] * 3, hy1 - u[0] * 4 + u[1] * 3)], fill=k0)
    for seg in TONGS + TONGS_JAWS:
        d.line(seg, fill=k1, width=3, joint="curve")
    d.ellipse([86, 47, 93, 54], fill=k1)
    px(img, 89, 50, "K0")
    d.polygon(ANVIL, fill=k1)
    for seg in ANVIL_CUTS:
        d.line(seg, fill=k0)
    d.rectangle(HOT_BAR, fill=r0)
    d.line([(36, 115), (124, 115)], fill=k1)
    d.line([(42, 118), (118, 118)], fill=k1)
    return img


RAYS8 = [
    "XXXXXXXX",
    ".XXXXXX.",
    ".XXXXXX.",
    "..XXXX..",
    "..XXXX..",
    "...XX...",
    "...XX...",
    "........",
]

COIL_R = 46
COIL_WAVE = 4
COIL_WAVES = 6
COIL_EXTRA = 0.9
COIL_STEPS = 900
COIL_TAIL_PART = 0.2
COIL_W = (2.0, 11.0)
SCUTE_EVERY = 14

SERPENT_HEAD = [
    "....kkkkkk.......",
    "..kkkkkkkkkkk....",
    ".kkkkkkkkkkkkkk..",
    "kkkkkkkkkrRkkkkk.",
    "kkkkkkkkkkkkkkkkk",
    "kkkkkkkkkkkkkkkkk",
    "kkkrrrrrrrrrrrrr.",
    "kkkkkkkkkkkkkk.Rk",
    ".kkkkkkkkkkkk.R..",
    "...kkkkkkkkk.....",
]
HEAD_AT = (78, 26)


# Point and body width of the coil at t in 0..1, tail to head, wound clockwise to end at the top.
def coil_point(t):
    end = -math.pi / 2
    a = end - (1 - t) * (2 * math.pi + COIL_EXTRA)
    r = COIL_R + COIL_WAVE * math.sin(COIL_WAVES * a)
    w = COIL_W[0] + (COIL_W[1] - COIL_W[0]) * t ** 0.6
    return EMBLEM_C + r * math.cos(a), EMBLEM_C + r * math.sin(a), w


# Body of the coil between t0 and t1: black discs with a ground-coloured edge to part it from coils beneath,
# and oxblood belly scutes across it.
def coil_run(img, t0, t1):
    d = ImageDraw.Draw(img)
    k0, k1, r0 = rgba("K0"), rgba("K1"), rgba("R0")
    steps = int(COIL_STEPS * (t1 - t0))
    pts = [coil_point(t0 + (t1 - t0) * i / steps) for i in range(steps + 1)]
    for x, y, w in pts:
        r = w / 2 + 1
        d.ellipse([x - r, y - r, x + r, y + r], fill=k1)
    for x, y, w in pts:
        r = w / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=k0)
    for i in range(SCUTE_EVERY // 2, len(pts) - 1, SCUTE_EVERY):
        x, y, w = pts[i]
        nx, ny = pts[i + 1][0] - x, pts[i + 1][1] - y
        n = math.hypot(nx, ny) or 1
        ox, oy = -ny / n * w * 0.3, nx / n * w * 0.3
        d.line([(x - ox, y - oy), (x + ox, y + oy)], fill=r0)


# Typhon's coils: a great black serpent wound into a wavy ring, head over its own tail, inside a ray band.
def etna_emblem():
    img = canvas(EMBLEM, EMBLEM)
    disc(img, RIM_OUT + 1, "K1")
    frame = tondo(RAYS8, "K0", 48)
    img.paste(frame, (0, 0), frame)
    coil_run(img, 0.0, COIL_TAIL_PART)
    coil_run(img, COIL_TAIL_PART, 1.0)
    head = contour(seed.sprite(SERPENT_HEAD), "K1")
    img.paste(head, (HEAD_AT[0] - 1, HEAD_AT[1] - 1), head)
    return img


EMBLEMS = {"sea": sea_emblem, "lemnos": lemnos_emblem, "etna": etna_emblem}


# The boss-room emblem for an area.
def emblem(area):
    return EMBLEMS[area]()
