"""Hell or Highwater style sample: a Hades combat room as Greek-pottery pixel art."""

import os
import random

from PIL import Image, ImageDraw, ImageFont

random.seed(7)

# ---------------------------------------------------------------- palette
PALETTE = {
    "k": (26, 18, 16),      # glaze black
    "d": (66, 36, 26),      # dark glaze (floor lines, shadows)
    "b": (146, 66, 36),     # dark clay
    "c": (204, 104, 54),    # clay
    "C": (234, 152, 94),    # light clay
    "w": (240, 226, 192),   # cream / bone
    "r": (112, 26, 24),     # oxblood
    "R": (198, 46, 38),     # red
    "o": (246, 160, 32),    # Phlegethon gold
    "O": (255, 226, 120),   # Phlegethon light
    "u": (56, 124, 220),    # Lethe blue
    "U": (176, 220, 255),   # Lethe light
    "m": (196, 40, 160),    # Acheron magenta
    "M": (250, 150, 228),   # Acheron light
}
FLAMES = {"orange": ("o", "O"), "blue": ("u", "U"), "magenta": ("m", "M")}

W, H = 512, 384
TILE = 16
WALL = 32
DOOR = 64
SCALE_ROOM = 2
SCALE_SHEET = 4
SHEET_BG = (112, 106, 100)
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(HERE, "..", "..", "..", "..", "resources", "fonts", "start2p.ttf")

TOP_DOOR_X = (W - DOOR) // 2
SIDE_DOOR_Y = (H - DOOR) // 2

LAVA_BIG = [(108, 104, 38, 34), (80, 86, 22, 20), (136, 80, 20, 16), (140, 122, 16, 22), (98, 134, 24, 14), (70, 116, 12, 14)]
LAVA_SMALL = [(370, 300, 26, 18), (352, 292, 12, 12), (392, 310, 12, 12), (384, 290, 12, 9)]
STATUE_POS = [(424, 76), (424, 236)]
CHEST_POS = (62, 296)
HERO_POS = (244, 176)
FIREBALL_POS = (276, 184)
SKELETON_POS = (118, 184)
SHADE_POS = (330, 54)
URCHIN_POS = (236, 270)
HEART_POS = (178, 306)
COIN_POS = [(300, 244), (312, 252), (196, 118)]
SHADE_EYE = (12, 12)
HERO_CHEST = (12, 11)
TELEGRAPH_REACH = 0.9

# ---------------------------------------------------------------- sprites
HERO_CAST = [
    "......bbbbb.............",
    ".....bkkkkkbb...........",
    ".....bkkwwwwk...........",
    ".....bkkkkcccc..........",
    ".....bkkkckkccc.........",
    ".....bkkkcccccc.........",
    "......bkkcccck.......o..",
    "......bkkcccc.....o.oO..",
    "........kccck.....oOOwo.",
    ".....RRRwwwwwk.....OOwOo",
    "....RRRrwwkwwwwccccccwOo",
    "...RRRrRwwkwwwwkcccccOOo",
    "...RRrRRwwkwwwwk...oOOo.",
    "..RRrRRRwwkwwwwk....oo..",
    "..RRrRRwwwkwwwwk........",
    "..RrRRRkkkkkkkkk........",
    "..RrRRwwkwwkwwwwk.......",
    ".RrRRwwwkwwwkwwwwk......",
    ".RrR.wwkwwwwkwwwwk......",
    ".Rr..wkwwwwwkwwwwwk.....",
    "Rr...kkkkkkkkkkkkkk.....",
    "......kcck...kcck.......",
    "......kcck....kcck......",
    ".....kcck......kcck.....",
    ".....kcck.......kcck....",
    "....kCCk.........kCCk...",
    "....kCCk.........kCCk...",
    "...kCCk...........kCCk..",
    "...kCCk...........kCCk..",
    "..kcck............kcck..",
    ".kccck............kcccck",
    ".kkkk.............kkkkkk",
]

HERO_IDLE = [
    "......bbbbb.............",
    ".....bkkkkkbb...........",
    ".....bkkwwwwk...........",
    ".....bkkkkcccc..........",
    ".....bkkkckkccc.........",
    ".....bkkkcccccc.........",
    "......bkkcccck..........",
    "......bkkcccc...........",
    "........kccck...........",
    ".....RRwwwwwwk..........",
    "....RRrwwkwwwwk.........",
    "....RRrwwkwwwkck........",
    "....RrRwwkwwwkcck.......",
    "....RrRwwkwwwkcck.......",
    "....RrRwwkwwwkcck.......",
    "....RrRkkkkkkkcck.......",
    "....RrRwwkwwkwkcck......",
    "...RrRwwkwwwkwwkOk......",
    "...RrRwwkwwwkwwwk.......",
    "...Rr.wkwwwwkwwwwk......",
    "...R..kkkkkkkkkkkk......",
    "........kcck.kcck.......",
    "........kcck.kcck.......",
    "........kcck.kcck.......",
    "........kCCk.kCCk.......",
    "........kCCk.kCCk.......",
    "........kCCk.kCCk.......",
    "........kCCk.kCCk.......",
    "........kcck.kcck.......",
    "........kcck.kcck.......",
    "........kccckkcccck.....",
    "........kkkkkkkkkkk.....",
]

SKELETON = [
    ".w..rrrrrr..........",
    ".w.rRRRRRRr.........",
    "kwkRrrrrrRRr........",
    ".C.r.kkkkkkr........",
    ".C..kCCCCCCk........",
    ".C.kCCCCCCCCk.......",
    ".C.kkkkkkkkkk.......",
    ".C.kCwwwwwwwk.......",
    ".C.kCwwwkkwwk.......",
    ".C..kwwwkkwwk.......",
    ".C..kwwwwwkwk.......",
    ".C...kwkwkwk........",
    ".C....kwwk..........",
    ".C..kwwwwkkkkk......",
    ".C.kwkwwkwwwwwkk....",
    ".Ckwkwwkwcccccwwk...",
    ".Cwkwwkwccckcccwk...",
    ".Cwkwkwwcckkkccwk...",
    ".Ck.kwwkcckwkccwk...",
    ".C..kwkwcckkkccwk...",
    ".C..kwwkwccckccwk...",
    ".C..kwkkwwcccccwk...",
    ".C...kwkkwwwwwwk....",
    ".C...kwwwkkkkkk.....",
    ".C...kwk.kwk........",
    ".C...kwk..kwk.......",
    ".C..kwk....kwk......",
    ".C..kwk....kwk......",
    ".C.kwwk....kwwk.....",
    ".C.kkkk....kkkkk....",
]

SHADE = [
    "...........ww...........",
    "..........whhw..........",
    ".........whhhhw.........",
    "........whhhhhhw........",
    ".......whhhhhhhhw.......",
    "......whhhwwwwhhhw......",
    "......whhwkkkkwhhw......",
    ".....whhwkkkkkkwhhw.....",
    ".....whhwkRkkRkwhhw.....",
    ".....whhwkkkkkkwhhw.....",
    "....whhhwkkkkkkwhhhw....",
    "....whhhhwkkkkwhhhhw....",
    "...whhhhhhwwwwhhhhhhw...",
    "..whhwhhhhhhhhhhhhwhhw..",
    ".whhw.whhhhhhhhhhw.whhw.",
    "whhw..whhhhhhhhhhw..whhw",
    "ww....whhhhhhhhhhw....ww",
    "......whhhhhhhhhhw......",
    "......whhhhhhhhhhw......",
    ".....whhhhhhhhhhhhw.....",
    ".....whhhhhhhhhhhhw.....",
    ".....whhhhhhhhhhhhw.....",
    "....whhhhhhhhhhhhhhw....",
    "....whhhhhhhhhhhhhhw....",
    "....whhhwhhhhwhhhhhw....",
    "...whhhw.whhw.whhhhhw...",
    "...whhw..whhw..whhhw....",
    "...whw...whw....whw.....",
    "..whw....whw.....ww.....",
    "..ww.....ww.......w.....",
    ".w.......w..............",
    "w.......................",
]

URCHIN = [
    "............................",
    "............................",
    ".............ww.............",
    ".............ww.............",
    "........w....ww....w........",
    "........ww...ww...ww........",
    "........wwwkkkkkkwww........",
    ".........kkcccccckk.........",
    "....www.kcccccccccck.www....",
    ".....wwkccckkkkkkccckww.....",
    "......wkcckcccccckcckw......",
    "......kcckcccccccckcck......",
    "......kcckcckkkkcckcck......",
    "..wwwwkcckckwkkwkckcckwwww..",
    "..wwwwkcckckwkkwkckcckwwww..",
    "......kcckcckkkkcckcck......",
    "......kcckcccccccckcck......",
    "......wkcckcccccckcckw......",
    ".....wwkccckkkkkkccckww.....",
    "....www.kcccccccccck.www....",
    ".........kkcccccckk.........",
    "........wwwkkkkkkwww........",
    "........ww...ww...ww........",
    "........w....ww....w........",
    ".............ww.............",
    ".............ww.............",
    "............................",
    "............................",
]

STATUE = [
    "cc............................cc",
    "ckc..........................ckc",
    "ckkc........................ckkc",
    "ckckc..........ccc.........ckckc",
    ".ckckc........ckkkc.......ckckc.",
    ".ckkckc......ckkkkkc.....ckckkc.",
    "..ckkckc.....ckckkkkc...ckckkc..",
    "..ckkkckc....kkkkkkkc..ckckkkc..",
    "..cckkkckc...ckkkkkc..ckckkkcc..",
    "..ckckkkckc...ckkkc..ckckkkckc..",
    "...cckkkkckc..ckkkc.ckckkkkcc...",
    "...ckckkkkckcckkkkkckckkkkckc...",
    "....cckkkkkkckkkkkkkckkkkkcc....",
    "....ckckkkkkckkkkkkkckkkkckc....",
    ".....cc.ckkkckckkkckckkc.cc.....",
    "........cckkckkcccckckcc........",
    "............ckkkkkkkc...........",
    "............ckkkckkkc...........",
    "............ckkkckkkc...........",
    "............ckkkckkkc...........",
    "...........ckkkkckkkkc..........",
    "...........ckkkckkkkkc..........",
    "...........ckkkckkckkc..........",
    "...........ckkkckkckkc..........",
    "..........ckkkkckkckkkc.........",
    "..........ckkkkckkkckkc.........",
    "..........ckkkckkkkckkc.........",
    "..........ckkkckkkkckkc.........",
    "..........ckkkkkkkkkkkc.........",
    "..........ccccccccccccc.........",
    "....kkkkkkkkkkkkkkkkkkkkkkkk....",
    "....kwwwwwwwwwwwwwwwwwwwwwwk....",
    "....kkkkkkkkkkkkkkkkkkkkkkkk....",
    ".....kccccccccccccccccccccck....",
    ".....kckkkkkkckkkkkkckkkkkck....",
    ".....kckcccckckcccckckccccck....",
    ".....kckckkckckckkckckckkcck....",
    ".....kckckcckckckcckckckccck....",
    ".....kckckkkkckckkkkckckkkck....",
    ".....kckcccccckcccccckccccck....",
    ".....kckkkkkkkkkkkkkkkkkkkck....",
    ".....kccccccccccccccccccccck....",
    "....kkkkkkkkkkkkkkkkkkkkkkkkk...",
    "....kwwwwwwwwwwwwwwwwwwwwwwwk...",
    "...kbbbbbbbbbbbbbbbbbbbbbbbbbk..",
    "...kbbbbbbbbbbbbbbbbbbbbbbbbbk..",
    "...kkkkkkkkkkkkkkkkkkkkkkkkkkk..",
    "................................",
]

CHEST = [
    "...kkkkkkkkkkkkkkkkkk...",
    "..kccccccccccccccccccck.",
    ".kcckccccccccccccccckcck",
    ".kcckccccccccccccccckcck",
    ".kwwwwwwwwwwwwwwwwwwwwwk",
    ".kkkkkkkkkkkkkkkkkkkkkkk",
    ".kcckccccckwwwkccccckcck",
    ".kcckccccckwkwkccccckcck",
    ".kkkkkkkkkkwwwkkkkkkkkkk",
    ".kcckccccckkwkkccccckcck",
    ".kcckcckcccccccckckckcck",
    ".kcckckckcccccckckckkcck",
    ".kcckkcccccccccccckckcck",
    ".kcckccccccccccccccckcck",
    ".kcckccccccccccccccckcck",
    ".kwwwwwwwwwwwwwwwwwwwwwk",
    ".kkkkkkkkkkkkkkkkkkkkkkk",
    "..kk................kk..",
    "........................",
    "........................",
]

HEART = [
    "..kk..kk..",
    ".kRRkkRRk.",
    "kRwRRRRRRk",
    "kRwRRRRRRk",
    "kRRRRRRRRk",
    ".kRRRRRRk.",
    "..kRRRRk..",
    "...kRRk...",
    "....kk....",
]

COIN = [
    "..kkk..",
    ".kOOok.",
    "kOOkOok",
    "kOOkOok",
    "kOOkOok",
    ".kooob.",
    "..kkk..",
]

FIREBALL = [
    "..........222...",
    "....2...2222222.",
    "..22..2221111122",
    "22..222211www112",
    "..2222221wwww112",
    "..2222221wwww112",
    "22..222211www112",
    "..22..2221111122",
    "....2...2222222.",
    "..........222...",
]

FLAME_ICON = [
    "....2....",
    "....22...",
    "...222...",
    "...2122..",
    "..21122..",
    "..21w12.2",
    ".221w122.",
    ".21www12.",
    "221www112",
    ".21www12.",
    "..22222..",
]

HAND_FLAME = [
    "..2..",
    ".212.",
    "21w12",
    ".212.",
]

LAVA_MOTIF = [
    "....OOOO....",
    "..OO....OO..",
    ".O..kkkk..O.",
    "..kk....kk..",
    "kk........kk",
    "............",
    "............",
    "..kk........",
    ".kOOk.......",
    "..kk........",
    "............",
    "............",
]

MEANDER = [
    "XXXXXXX.",
    "X.....X.",
    "X.XXX.X.",
    "X.X.X.X.",
    "X.X...X.",
    "X.XXXXX.",
    "X.......",
    "XXXXXXXX",
]

MINI_MEANDER = [
    "XXXXX.",
    "X...X.",
    "X.X.X.",
    "X.XXX.",
    "X.....",
    "XXXXXX",
]

WAVE = [
    "............",
    "......XXX...",
    "....XX...X..",
    "...X..XX..X.",
    "..X..X..X.X.",
    ".X...X.XX.X.",
    "X.....X..X..",
    "XXXXXXXXXXXX",
]

RINGS = [
    "....kkkk....",
    "..kk....kk..",
    ".k..kkkk..k.",
    ".k.k....k.k.",
    "k.k..ww..k.k",
    "k.k.wwww.k.k",
    "k.k.wwww.k.k",
    "k.k..ww..k.k",
    ".k.k....k.k.",
    ".k..kkkk..k.",
    "..kk....kk..",
    "....kkkk....",
]

SPIKE = [
    "..kk",
    ".kww",
    "kwww",
    ".kww",
    "..kk",
]

TONGUE = [
    "XX.XX.XX",
    "XX.XX.XX",
    "XX.XX.XX",
    ".X..X..X",
]


# ---------------------------------------------------------------- helpers
# Fill a rectangle with one palette colour.
def rect(img, x, y, w, h, key):
    ImageDraw.Draw(img).rectangle([x, y, x + w - 1, y + h - 1], fill=PALETTE[key])


# Set one pixel to a palette colour if it is inside the image.
def px(img, x, y, key):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), PALETTE[key])


# Draw an ASCII sprite; `remap` swaps characters (used for flame colours), `flip` mirrors it.
def blit(img, grid, x, y, remap=None, flip=False):
    for j, row in enumerate(grid):
        cells = row[::-1] if flip else row
        for i, ch in enumerate(cells):
            if remap and ch in remap:
                ch = remap[ch]
            if ch == "h":
                ch = "b" if (i + j) % 3 == 0 else "."
            if ch in PALETTE:
                px(img, x + i, y + j, ch)


# Tile a 2-symbol pattern ('X' = fg, '.' = bg) over a rectangle.
def pattern(img, grid, x, y, w, h, fg, bg=None, ox=0, oy=0):
    ph, pw = len(grid), len(grid[0])
    for j in range(h):
        for i in range(w):
            ch = grid[(j + oy) % ph][(i + ox) % pw]
            if ch == "X":
                px(img, x + i, y + j, fg)
            elif bg:
                px(img, x + i, y + j, bg)


# Flame-template remap for one of the three river flames.
def flame_map(name):
    main, light = FLAMES[name]
    return {"2": main, "1": light}


# Flat oval drop shadow in dark glaze.
def shadow(img, cx, cy, rx, ry):
    ImageDraw.Draw(img).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=PALETTE["d"])


# Render text with the 8px pixel font, no antialiasing, optional 1px black drop.
def text(img, s, x, y, key, drop=True):
    font = ImageFont.truetype(FONT_PATH, 8)
    mask = Image.new("L", (len(s) * 8 + 2, 10), 0)
    d = ImageDraw.Draw(mask)
    d.fontmode = "1"
    d.text((0, 0), s, font=font, fill=255)
    for j in range(mask.height):
        for i in range(mask.width):
            if mask.getpixel((i, j)) > 127:
                if drop:
                    px(img, x + i + 1, y + j + 1, "k")
    for j in range(mask.height):
        for i in range(mask.width):
            if mask.getpixel((i, j)) > 127:
                px(img, x + i, y + j, key)


# ---------------------------------------------------------------- environment
# Black floor with staggered dark slab joints, a rosette per slab and a few cracks.
def draw_floor(img):
    rect(img, WALL, WALL, W - 2 * WALL, H - 2 * WALL, "k")
    slab = 32
    for row, y in enumerate(range(WALL, H - WALL, slab)):
        off = 16 if row % 2 else 0
        for x in range(WALL, W - WALL):
            px(img, x, y, "d")
        for x in range(WALL - off, W - WALL, slab):
            for yy in range(y, min(y + slab, H - WALL)):
                if x >= WALL:
                    px(img, x, yy, "d")
            cx, cy = x + slab // 2, y + slab // 2
            if WALL < cx < W - WALL and (row + (x // slab)) % 2 == 0:
                for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    px(img, cx + dx, cy + dy, "d")
    cracks = [[(150, 228), (154, 232), (155, 237), (159, 240)],
              [(318, 330), (322, 327), (327, 328), (330, 324)],
              [(400, 150), (403, 155), (402, 160)]]
    for pts in cracks:
        ImageDraw.Draw(img).line(pts, fill=PALETTE["d"])


# Top wall: wall-top strip then a frieze face (meander band over a tongue band).
def draw_top_wall(img):
    rect(img, 0, 0, W, WALL, "c")
    rect(img, 0, 0, W, 6, "b")
    rect(img, 0, 6, W, 1, "k")
    rect(img, 0, 8, W, 1, "k")
    pattern(img, MEANDER, 0, 10, W, 8, "k", "c")
    rect(img, 0, 19, W, 1, "k")
    rect(img, 0, 20, W, 1, "w")
    rect(img, 0, 21, W, 1, "k")
    pattern(img, TONGUE, 0, 22, W, 4, "k", "c")
    rect(img, 0, 27, W, 2, "k")
    rect(img, 0, 29, W, 1, "b")
    rect(img, 0, 30, W, 2, "k")


# Side and bottom walls seen from above: clay tops with a wave band and cream inner edge.
def draw_other_walls(img):
    rect(img, 0, WALL, WALL, H - WALL, "c")
    rect(img, W - WALL, WALL, WALL, H - WALL, "c")
    rect(img, 0, H - WALL, W, WALL, "c")
    for x0 in (0, W - WALL):
        rect(img, x0 + 5, WALL, 1, H - 2 * WALL, "k")
        rect(img, x0 + 26, WALL, 1, H - 2 * WALL, "k")
        for cy in range(WALL + 8, H - WALL, 16):
            blit(img, RINGS, x0 + 10, cy - 6)
    pattern(img, WAVE, 0, H - 14, W, 8, "k", "c")
    rect(img, 0, H - WALL + 7, W, 1, "k")
    for x in range(1, W, 6):
        rect(img, x, H - WALL + 10, 2, 2, "k")
    rect(img, 0, H - WALL + 14, W, 1, "k")
    for x0 in (0, W - 2):
        rect(img, x0, WALL, 2, H - WALL, "k")
    rect(img, 0, H - 2, W, 2, "k")
    rect(img, WALL - 3, WALL, 1, H - 2 * WALL, "w")
    rect(img, WALL - 2, WALL, 2, H - 2 * WALL, "k")
    rect(img, W - WALL + 2, WALL, 1, H - 2 * WALL, "w")
    rect(img, W - WALL, WALL, 2, H - 2 * WALL, "k")
    rect(img, WALL, H - WALL + 2, W - 2 * WALL, 1, "w")
    rect(img, WALL - 2, H - WALL, W - 2 * WALL + 4, 2, "k")


# Doorways: ember-framed open top door, dark left/bottom openings, barred right gate.
def draw_doors(img):
    x0 = TOP_DOOR_X
    rect(img, x0, 0, DOOR, WALL, "k")
    for y in range(0, WALL, 4):
        rect(img, x0 + 8, y, DOOR - 16, 1, "d")
    for jx in (x0 - 6, x0 + DOOR):
        rect(img, jx, 0, 6, WALL, "R")
        rect(img, jx + 2, 0, 2, WALL, "o")
        for y in range(1, WALL, 6):
            px(img, jx + 2, y, "O")
            px(img, jx + 3, y + 1, "O")
    rect(img, x0 - 6, WALL - 2, DOOR + 12, 2, "R")
    for i in range(x0, x0 + DOOR, 8):
        blit(img, HAND_FLAME, i + 2, WALL - 6, flame_map("orange"))

    rect(img, x0, H - WALL, DOOR, WALL, "k")
    for y in range(H - WALL + 4, H, 4):
        rect(img, x0 + 4, y, DOOR - 8, 1, "d")
    for jx in (x0 - 2, x0 + DOOR):
        rect(img, jx, H - WALL, 2, WALL, "w")

    y0 = SIDE_DOOR_Y
    rect(img, 0, y0, WALL, DOOR, "k")
    for x in range(4, WALL, 4):
        rect(img, x, y0 + 4, 1, DOOR - 8, "d")
    for jy in (y0 - 2, y0 + DOOR):
        rect(img, 0, jy, WALL, 2, "w")

    rect(img, W - WALL, y0, WALL, DOOR, "k")
    for jy in (y0 - 2, y0 + DOOR):
        rect(img, W - WALL, jy, WALL, 2, "w")
    for y in range(y0 + 3, y0 + DOOR - 2, 7):
        rect(img, W - WALL + 3, y, WALL - 3, 3, "c")
        rect(img, W - WALL + 3, y, WALL - 3, 1, "C")
        rect(img, W - WALL + 3, y + 2, WALL - 3, 1, "b")
        blit(img, SPIKE, W - WALL, y - 1)
    for x in (W - WALL + 10, W - WALL + 22):
        rect(img, x, y0, 3, DOOR, "k")
        rect(img, x + 1, y0, 1, DOOR, "r")
    rect(img, W - WALL + 13, y0 + 26, 7, 11, "k")
    rect(img, W - WALL + 14, y0 + 27, 5, 9, "R")
    rect(img, W - WALL + 16, y0 + 30, 1, 4, "k")


# True if (x, y) lies in the union of ellipses.
def in_blob(blob, x, y):
    for cx, cy, rx, ry in blob:
        if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
            return True
    return False


# Lava pool: flat gold with tiled wave crests and bubbles, cream inner rim, clay stone lip.
def draw_lava(img, blob):
    xs = [cx - rx - 6 for cx, cy, rx, ry in blob] + [cx + rx + 6 for cx, cy, rx, ry in blob]
    ys = [cy - ry - 6 for cx, cy, rx, ry in blob] + [cy + ry + 6 for cx, cy, rx, ry in blob]
    x0, x1, y0, y1 = int(min(xs)), int(max(xs)), int(min(ys)), int(max(ys))
    inside = {(x, y) for y in range(y0, y1) for x in range(x0, x1) if in_blob(blob, x, y)}

    def dist_out(x, y, r):
        return any((x + dx, y + dy) not in inside for dx in range(-r, r + 1) for dy in range(-r, r + 1)
                   if abs(dx) + abs(dy) <= r)

    def near_in(x, y, r):
        return any((x + dx, y + dy) in inside for dx in range(-r, r + 1) for dy in range(-r, r + 1)
                   if abs(dx) + abs(dy) <= r)

    for y in range(y0, y1):
        for x in range(x0, x1):
            if (x, y) in inside:
                if dist_out(x, y, 1):
                    px(img, x, y, "w")
                elif dist_out(x, y, 2):
                    px(img, x, y, "k")
                else:
                    band = (y // 12) % 2
                    ch = LAVA_MOTIF[y % 12][(x + band * 6) % 12]
                    px(img, x, y, ch if ch in PALETTE else "o")
            else:
                d = next((r for r in range(1, 5) if near_in(x, y, r)), None)
                if d == 1:
                    px(img, x, y, "k")
                elif d is not None:
                    px(img, x, y, "c" if d < 4 else "b")


# ---------------------------------------------------------------- HUD
# Panel: black field, cream rule, clay mini-meander along top and bottom edges.
def panel(img, x, y, w, h):
    rect(img, x, y, w, h, "k")
    rect(img, x + 1, y + 1, w - 2, h - 2, "w")
    rect(img, x + 2, y + 2, w - 4, h - 4, "k")
    pattern(img, MINI_MEANDER, x + 3, y + 3, w - 6, 6, "c", "k")
    pattern(img, MINI_MEANDER, x + 3, y + h - 9, w - 6, 6, "c", "k")


# Horizontal bar with cream frame and partial fill.
def bar(img, x, y, w, h, frac, key):
    rect(img, x, y, w, h, "w")
    rect(img, x + 1, y + 1, w - 2, h - 2, "k")
    rect(img, x + 1, y + 1, int((w - 2) * frac), h - 2, key)


# Top-left status panel: HP, XP/level, coin count.
def draw_status(img):
    x, y = 4, 4
    panel(img, x, y, 124, 50)
    bar(img, x + 6, y + 11, 64, 11, 1.0, "R")
    text(img, "13/13", x + 18, y + 13, "w")
    bar(img, x + 6, y + 25, 64, 6, 0.55, "C")
    text(img, "LV 4", x + 76, y + 24, "w")
    blit(img, COIN, x + 77, y + 12)
    text(img, "7", x + 87, y + 12, "O")


# Bottom-left flame selector: three flame icons, orange highlighted, with its name.
def draw_selector(img):
    x, y = 4, H - 38
    panel(img, x, y, 140, 34)
    for i, name in enumerate(("orange", "blue", "magenta")):
        bx = x + 6 + i * 15
        if i == 0:
            rect(img, bx - 1, y + 9, 15, 16, "o")
            rect(img, bx, y + 10, 13, 14, "k")
        blit(img, FLAME_ICON, bx + 2, y + 11, flame_map(name))
    text(img, "Phlegethon", x + 54, y + 13, "O")


# Top-right minimap: connected rooms, current room highlighted.
def draw_minimap(img):
    mw, mh = 76, 60
    x, y = W - mw - 4, 4
    panel(img, x, y, mw, mh)
    rooms = [(1, 1), (2, 1), (1, 2), (0, 2), (3, 1), (2, 0), (1, 3)]
    cur = (1, 2)
    gx, gy = x + 10, y + 10
    cw, ch = 14, 10
    links = [((1, 1), (2, 1)), ((1, 1), (1, 2)), ((0, 2), (1, 2)), ((2, 1), (3, 1)),
             ((2, 1), (2, 0)), ((1, 2), (1, 3))]
    for (a, b) in links:
        ax, ay = gx + a[0] * cw + 5, gy + a[1] * ch + 3
        bx, by = gx + b[0] * cw + 5, gy + b[1] * ch + 3
        ImageDraw.Draw(img).line([(ax, ay), (bx, by)], fill=PALETTE["c"])
    for r in rooms:
        rx, ry = gx + r[0] * cw, gy + r[1] * ch
        rect(img, rx, ry, 11, 7, "c")
        rect(img, rx + 1, ry + 1, 9, 5, "o" if r == cur else "b")
    px(img, gx + 3 * cw + 5, gy + ch + 3, "R")


# ---------------------------------------------------------------- scene
# Draw environment only (walls, floor, doors, lava, props) onto a fresh image.
def build_base():
    img = Image.new("RGB", (W, H), PALETTE["k"])
    draw_floor(img)
    draw_top_wall(img)
    draw_other_walls(img)
    draw_doors(img)
    draw_lava(img, LAVA_BIG)
    draw_lava(img, LAVA_SMALL)
    return img


# Add props, characters, effects and HUD on top of the base.
def build_room(base):
    img = base.copy()
    for sx, sy in STATUE_POS:
        blit(img, STATUE, sx, sy)
    shadow(img, CHEST_POS[0] + 12, CHEST_POS[1] + 18, 12, 3)
    blit(img, CHEST, *CHEST_POS)
    shadow(img, HEART_POS[0] + 5, HEART_POS[1] + 9, 5, 2)
    blit(img, HEART, *HEART_POS)
    for cx, cy in COIN_POS:
        shadow(img, cx + 3, cy + 7, 3, 1)
        blit(img, COIN, cx, cy)

    hx, hy = HERO_POS
    sx, sy = SHADE_POS
    ax, ay = sx + SHADE_EYE[0], sy + SHADE_EYE[1]
    tx, ty = hx + HERO_CHEST[0], hy + HERO_CHEST[1]
    ex, ey = ax + (tx - ax) * TELEGRAPH_REACH, ay + (ty - ay) * TELEGRAPH_REACH
    ImageDraw.Draw(img).line([(ax, ay), (round(ex), round(ey))], fill=PALETTE["R"])

    shadow(img, SKELETON_POS[0] + 9, SKELETON_POS[1] + 29, 9, 2)
    blit(img, SKELETON, *SKELETON_POS)
    bar(img, SKELETON_POS[0], SKELETON_POS[1] - 6, 20, 3, 0.67, "R")
    shadow(img, URCHIN_POS[0] + 14, URCHIN_POS[1] + 24, 10, 2)
    blit(img, URCHIN, *URCHIN_POS)
    blit(img, SHADE, *SHADE_POS)
    shadow(img, hx + 9, hy + 31, 9, 2)
    blit(img, HERO_CAST, hx, hy)
    blit(img, FIREBALL, *FIREBALL_POS, remap=flame_map("orange"))

    draw_status(img)
    draw_selector(img)
    draw_minimap(img)
    return img


# Scale an image by an integer factor with nearest-neighbour.
def upscale(img, k):
    return img.resize((img.width * k, img.height * k), Image.NEAREST)


# Render one ASCII sprite onto its own transparent-background image.
def sprite_image(grid, remap=None):
    w = max(len(r) for r in grid)
    im = Image.new("RGBA", (w, len(grid)), (0, 0, 0, 0))
    for j, row in enumerate(grid):
        for i, ch in enumerate(row):
            if remap and ch in remap:
                ch = remap[ch]
            if ch == "h":
                ch = "b" if (i + j) % 3 == 0 else "."
            if ch in PALETTE:
                im.putpixel((i, j), PALETTE[ch] + (255,))
    return im


# Sprite sheet: every sprite at 4x on a neutral background, packed in rows.
def build_sheet(base):
    items = [
        sprite_image(HERO_IDLE), sprite_image(HERO_CAST), sprite_image(SKELETON),
        sprite_image(SHADE), sprite_image(URCHIN), sprite_image(STATUE),
        sprite_image(CHEST), sprite_image(HEART), sprite_image(COIN),
    ] + [sprite_image(FIREBALL, flame_map(n)) for n in ("orange", "blue", "magenta")] + [
        base.crop((192, 288, 224, 320)).convert("RGBA"),
        base.crop((64, 0, 80, 32)).convert("RGBA"),
        base.crop((TOP_DOOR_X - 8, 0, TOP_DOOR_X + DOOR + 8, WALL)).convert("RGBA"),
        base.crop((W - WALL, SIDE_DOOR_Y - 4, W, SIDE_DOOR_Y + DOOR + 4)).convert("RGBA"),
    ]
    pad, max_w = 12, 1360
    placed, x, y, row_h = [], pad, pad, 0
    for im in items:
        s = upscale(im, SCALE_SHEET)
        if x + s.width + pad > max_w:
            x, y, row_h = pad, y + row_h + pad, 0
        placed.append((s, x, y))
        x += s.width + pad
        row_h = max(row_h, s.height)
    sheet = Image.new("RGB", (max_w, y + row_h + pad), SHEET_BG)
    for s, sx, sy in placed:
        sheet.paste(s, (sx, sy), s)
    return sheet


# Entry point: write room.png (2x) and sheet.png (sprites at 4x).
def main():
    base = build_base()
    room = build_room(base)
    upscale(room, SCALE_ROOM).save(os.path.join(HERE, "room.png"))
    build_sheet(base).save(os.path.join(HERE, "sheet.png"))


if __name__ == "__main__":
    main()
