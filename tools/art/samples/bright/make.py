"""Hell or Highwater style sample: BRIGHT 16-BIT. Writes room.png and sheet.png."""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

SEED = 1987
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(HERE, "..", "..", "..", "..", "resources", "fonts", "start2p.ttf")

W, H = 512, 384
TILE = 16
WALL = 32
SLAB = 32
IN_X0, IN_Y0, IN_X1, IN_Y1 = WALL, WALL, W - WALL, H - WALL
DOOR_W = 64
DOOR_X0 = W // 2 - DOOR_W // 2
DOOR_Y0 = H // 2 - DOOR_W // 2
CAP_ROWS = 7
TRIM_ROWS = 3
FACE_Y0 = CAP_ROWS + TRIM_ROWS
COURSE_H = 10
SCALE_ROOM = 2
SCALE_SHEET = 4

# ---------------------------------------------------------------- palette
PAL = {
    "O": "#2a1630", "o": "#1c1a3a", "K": "#140a1c",
    "s": "#3e2340", "S": "#5e3656", "t": "#7e4c6c", "T": "#a06a84", "p": "#c896a4", "P": "#ecc4c4",
    "L": "#5a1e1e", "l": "#a8281c", "f": "#e8501c", "F": "#ff9a1c", "Y": "#ffd040", "W": "#fff0a0",
    "G": "#5e3410", "g": "#9a5a1a", "y": "#d08a2a",
    "1": "#8a3e2a", "2": "#d07a4a", "3": "#f2b080", "4": "#ffd8b0",
    "R": "#5a0f24", "r": "#a01c2c", "e": "#e03a3a", "E": "#ff7a6a",
    "h": "#3c2a4e", "H": "#5e4470",
    "x": "#7a6a78", "X": "#c8bca8", "Z": "#f4eedc",
    "v": "#3a3460", "V": "#6a6498", "u": "#9c98c8", "U": "#d0d0f0",
    "c": "#1a3a8a", "C": "#2a7ae0", "d": "#6ac8ff", "D": "#d0f4ff",
    "m": "#6a1060", "M": "#c02aa0", "n": "#ff6ad8", "N": "#ffc8f4",
    "q": "#1a6a3a", "Q": "#3ab04a", "k": "#8ae86a",
    "*": "#ffffff",
}
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in PAL.items()}
NAME = {v: k for k, v in RGB.items()}
SHEET_BG = (118, 116, 128)

# Checkerboard-dithered stand-ins: drawn only on every other pixel.
DITHER = {":": "u", ";": "V", ",": "v"}

DARKEN = {"P": "p", "p": "T", "T": "t", "t": "S", "S": "s", "s": "K", "K": "K", "O": "K", "o": "K",
          "W": "Y", "Y": "F", "F": "f", "f": "l", "l": "L", "L": "O", "y": "g", "g": "G", "G": "O",
          "e": "r", "E": "e", "r": "R", "R": "O", "u": "V", "V": "v", "v": "o", "U": "u"}
LIGHTEN = {"K": "s", "O": "s", "s": "S", "S": "t", "t": "T", "T": "p", "p": "P", "P": "P"}
SIDE_SHADE = {"P": "p", "p": "T", "T": "t", "t": "S", "S": "s", "Y": "y", "y": "g", "g": "G", "W": "Y"}

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

FLAME_RAMPS = {
    "orange": {"A": "l", "B": "f", "C": "F", "D": "Y", "E": "W"},
    "blue": {"A": "c", "B": "C", "C": "d", "D": "D", "E": "*"},
    "magenta": {"A": "m", "B": "M", "C": "n", "D": "N", "E": "*"},
}

# ---------------------------------------------------------------- sprites
HERO_IDLE = [
    "......OOOOOOOOOO......",
    "....OOhhhhhhhhhhOO....",
    "...OhHHHHhhhhhhhhhO...",
    "..OhHHhhhHHHHhhhhhhO..",
    "..OhHhhhhhhhhhHHhhhO..",
    ".OhhhhhhhhhhhhhhhhhhO.",
    ".Ohhh3hh333333hh3hhhO.",
    ".Ohh433*O3333*O333hhO.",
    ".Ohh433OO3333OO333hhO.",
    ".Ohh3E3cc3333cc3E3hhO.",
    ".Ohh23333311333332hhO.",
    "..Oh12333333333321hO..",
    "....OOOOO1221OOOOO....",
    "....OEEYeeeeeeeerO....",
    "..OEereeYeeeeeeererO..",
    "..O43reeeYeeeeeer32O..",
    "..OYyreeeeYeeeeerygO..",
    "..OYgreeeeeYeeeerygO..",
    "..O32rreeeeeYeeer21O..",
    "..O21yYYyyWyyyyyg21O..",
    "..OOOEerEerEerEerOOO..",
    "...OEerEerEerEererO...",
    "...OerrerrerrerrRrO...",
    "...OgyygyygyygyyggO...",
    "...OOO332OOOO332OOO...",
    ".....O332O..O332O.....",
    ".....OWYgO..OWYgO.....",
    ".....OYygO..OYygO.....",
    ".....OYygO..OYygO.....",
    ".....OyggO..OyggO.....",
    ".....O2g2O..O2g2O.....",
    ".....OOOOO..OOOOO.....",
]

HERO_CAST = [
    "......OOOOOOO...........",
    "....OOhhhhhhhOO.........",
    "...OhhHHHhhhhhhO........",
    "..OhHHhhhHHHHhhhO.......",
    "..OhHhhhhhhhhHHhhO......",
    ".OhhhhhhhhhhhhhhhO......",
    ".Ohhhhhhhhh34OO33O......",
    ".Ohhhhhhh3233*O33O......",
    ".Ohhhhhhh2133cc333O.....",
    "..OhhhhhhhH33E333O......",
    "..Ohhhhhhh2333313O...l..",
    "...OhhhhO1233321O...lfl.",
    "....OOOOO122OOOO....lFfl",
    "....OEEYeeeeeeOOOOOlfYFl",
    "...OEeeeYeeeer34Yy3lFWYf",
    "...OereeeYeeer22yg2lFWYf",
    "...OereeeeYeerOOOOOlfYFl",
    "...OrreeeeeYerO.....lfl.",
    "..O32reeeeeeYrO......l..",
    "..O1OYYyyWyyygO.........",
    "..OOEerEereererO........",
    "...OEerEerEereerO.......",
    "...OerrerrerrRRrO.......",
    "...OgyygyygyygygO.......",
    "...OO32OOOO332OOO.......",
    "....O32O..O332O.........",
    "....OYgO..OWYgO.........",
    "....OygO..OYygO.........",
    "....OygO..OYygO.........",
    "....OggO..OyggO.........",
    "....O2g2O.O32g22O.......",
    "....OOOOO.OOOOOOO.......",
]

SKELETON = [
    ".O....OOOOOO........",
    "OYO.OOeEEEEeOO......",
    "OWOOeEeeeeeeerO.....",
    "OyOOrrOOOOOOrrO.....",
    "OOO..OYYYyyyygO.....",
    "OgO.OYWYyyyyyygO....",
    "OgO.OgggggggggggO...",
    "OgO.OyyOZZZZZZZZO...",
    "OgO.OyyOXZZZOFZZO...",
    "OgO.OyyOXXZZOOZOO...",
    "OgO.OgyOxXXZOZOZO...",
    "OgO..OOOOOOOOOOO....",
    "OgO....OXO..OOOOO...",
    "OgO.OZZXXOOOYYYYyOO.",
    "OgOOZOZZXOOYWYYyyygO",
    "OgOZXOOXOOYYYyyyyygO",
    "OZZXOOZZXOYyyyeyyygO",
    "OXXO.OOXOOYyyeEeyygO",
    "OgO..OZZXOyyyyeyyggO",
    "OgO..OOXOOyyyyyyyggO",
    "OgO..OXZXOOyyyyyggO.",
    "OgO..OOOO.OOgggggOO.",
    "OgO..OZOOZO.OOOOO...",
    "OgO..OXOOXO.........",
    "OgO.OZO..OZO........",
    "OgO.OXO..OXO........",
    "OgOOXO....OXO.......",
    "OgOOXO....OXO.......",
    "OgOOZZO...OZZZO.....",
    "OOOOOOO...OOOOO.....",
]

SHADE = [
    "..........oooo..........",
    "........oouUUuoo........",
    ".......ouUUuuuuVo.......",
    "......ouUuuuuuuuVo......",
    ".....ouUuvvvvvvuuVo.....",
    "....ouUuvKKKKKKvuuVo....",
    "....ouuvKKKKKKKKvuVo....",
    "...ouUvKKDDKKDDKKvuVo...",
    "...ouUvKKddKKddKKvuVo...",
    "..ouUuvKKKKKKKKKKvuuVo..",
    "..ouuuvvKKKKKKKKvvuuVo..",
    ".ouUuuuvKKKKKKKKvuuuVVo.",
    "ouUuuuuvKKKKKKKKvuuuuVVo",
    "ouUuuuuuvKKKKKKvuuuuVVvo",
    "ouuuuuuuvKKKKKKvuuuuVvvo",
    "ouuuuuuVvKKKKKKvVuuuVvvo",
    "oVuuuuVVvvKKKKvvVVuuVvvo",
    ".oVVuVoovvKKKKvvooVuVVo.",
    "..UoUo..ovvvvo..oUoU....",
    "..U.U...ov::vo...U.U....",
    "........o::::o..........",
    ".......;::::::;.........",
    ".......;:::::;;.........",
    "........;::::;..........",
    "........;:::;;..........",
    ".........;::;...........",
    ".........;:;;...........",
    "..........;:;...........",
    "..........;;............",
    "...........;............",
    "........................",
    "........................",
]

URCHIN = [
    ".............oo.............",
    ".............oo.............",
    ".........o..ouVo..o.........",
    "...oo...oo..ouVo..oo...oo...",
    "...ouo..ouoouuVVooVo..oVo...",
    "....ouo..ouuuuuuVVo..oVo....",
    ".....ouo.ouuuuuuuVo.oVo.....",
    "......ouuuuuuuuuVVVVVo......",
    "...oo..ouUUuuuVVVVVVo..oo...",
    "..oouuuUuuuuuVVVVVVVVVVVoo..",
    "....oouuouuuVVVVVVVoVVoo....",
    "....oouuuooVVVVVVooVVvoo....",
    "..oouuuuWYYVVVVVVWYYvvVVoo..",
    "oouuuuuuYOYVVVVVVYOYvvVVVVoo",
    "ooVVVVVVVVVVVVVVVvvvvvvvvvoo",
    "..ooVVVVVVVVVVVVvvvvvvvvoo..",
    "....ooVVVVoooooooovvvvoo....",
    "....ooVVVVVZVvvvZvvvvvoo....",
    "..ooVVVVVVVVvvvvvvvvvvvvoo..",
    "...oo..oVVVvvvvvvvvvo..oo...",
    "......oVVvvvvvvvvvvvvo......",
    ".....oVo.ovvvvvvvvo.ovo.....",
    "....oVo..oVvvvvvvvo..ovo....",
    "...oVo..oVooVvvvoovo..ovo...",
    "...oo...oo..oVvo..oo...oo...",
    ".........o..oVvo..o.........",
    ".............oo.............",
    ".............oo.............",
]

STATUE_LEFT = [
    ".OO.............",
    ".OPO..........OO",
    ".OPpO.......OpTT",
    ".OpPpO.....OpTTT",
    ".OTpPpO....OTPpp",
    ".OTppPpO...OTptp",
    ".OtTppPpO..OTppp",
    ".OtTTppPpO.OTppp",
    ".OtTtTppPpO..Opp",
    "..OtTtTpppPO..OT",
    "..OtTtTtTpppOpPO",
    "..OtTtTtTTpppPOY",
    "...OtOtTtTTpTPPy",
    "...OOtOtTtTTOYYY",
    "....OOtOtTtTtTOP",
    ".....OOtOtTtTtOP",
    "......OOtOtTTtOP",
    "........OOtOTtOP",
    "..........OOTtOP",
    "..........OTtTOP",
    "..........OTtTOP",
    "..........OTtTOP",
    ".........OTTtTOP",
    ".........OTTtTOP",
    ".........OTtTtOP",
    "........OTTtTtOp",
    "........OTTtTtOp",
    "........OtTtTtTO",
    "........OtTtTtTt",
    "........OOOOOOOO",
    "....OOOOOOOOOOOO",
    "...OPPPPPPPPPPPP",
    "...OpppppppppppP",
    "...OTTTTTTTTTTTT",
    "...OOOOOOOOOOOOO",
    ".....OpTTTTTTTTT",
    ".....OpTOOOOOOOO",
    ".....OpTOYYYYYYY",
    ".....OpTOyyyyyyy",
    ".....OpTOggggggg",
    ".....OpTOOOOOOOO",
    ".....OptTTTTTTTT",
    ".....OpttTTTTTTT",
    ".....OtttttttTTT",
    "....OOOOOOOOOOOO",
    "...OpPPPPPPPPPPP",
    "...OTTTTTTTTTTTT",
    "...OOOOOOOOOOOOO",
]

CHEST = [
    "...OOOOOOOOOOOOOOOOOO...",
    "..OEEyYEEEEEEEEEEyYeeO..",
    ".OEeeyYeeeeeeeeeeyYerrO.",
    ".OEeeyYeeeeeeeeeeyYerrO.",
    ".OEeeyYeeeeeeeeeeyYerrO.",
    ".OeeeyYeeeeeeeeeeyYrrrO.",
    ".OrrryYrrrrrrrrrryYrrRO.",
    ".OyYYYYYYYOOOOYYYYYYygO.",
    ".OgyyyyyyyOWYOyyyyyyggO.",
    ".OEeeyYeeeOOyOeeeyYerrO.",
    ".OeeeyYeeeOYgOeeeyYrrrO.",
    ".OeeeyYeeeOOOOeeeyYrrrO.",
    ".OreeyYeeeeeeeeeeyYrrrO.",
    ".OreeyYeeeeeeeeeeyYrrrO.",
    ".OrrryYrrrrrrrrrryYrrRO.",
    ".ORRRgyRRRRRRRRRRgyRRRO.",
    ".OOOOOOOOOOOOOOOOOOOOOO.",
]

HEART = [
    ".OOO.OOO.",
    "OE*eOeeeO",
    "OEeeeeerO",
    "OeeeeeerO",
    ".OeeeerO.",
    "..OeerO..",
    "...OrO...",
    "....O....",
]

COIN = [
    "..OOO..",
    ".OWYYO.",
    "OWYgYyO",
    "OYYgyyO",
    "OYYgygO",
    ".OyygO.",
    "..OOO..",
]

FIREBALL = [
    "..........AAAA..",
    "......AAAABBCCA.",
    "...AAABBBCCDDCA.",
    ".AABBBCCCDDEEDCA",
    "AABCCCDDDEEEEDCA",
    ".AABBCCCDDEEEDCA",
    "...AABBBCCDDDCA.",
    "......AAABBCCA..",
    "..........AAA...",
]

FLAME_ICON = [
    "....A.....",
    "...ABA....",
    "...ABA.A..",
    "..ABCBAB..",
    "..ABCCBBA.",
    ".ABCDCCBA.",
    ".ABCDDCBA.",
    "ABCDEEDCBA",
    "ABCDEEDCBA",
    ".ABCDDCBA.",
    "..AABBAA..",
    "...AAAA...",
]

TORCH = [
    "...l....",
    "..lf.l..",
    "..fFlf..",
    ".lFYFf..",
    ".fYWYFl.",
    ".fFWYf..",
    "..fYFl..",
    ".OgyyYO.",
    ".OGgyyO.",
    "..OGgO..",
    "...OO...",
]

BANNER = [
    "OgyYYYYYYYYYYygO",
    "OOOOOOOOOOOOOOOO",
    ".OyyyyyyyyyyyyO.",
    ".OyEEeeeeeeeryO.",
    ".OyEeeeeeeeeryO.",
    ".OyEeeeyeeeeryO.",
    ".OyEeeeYyeeeryO.",
    ".OyEeeyYYyeeryO.",
    ".OyEeyYWYYyeryO.",
    ".OyEeyYWWYyeryO.",
    ".OyEeyYWWYyeryO.",
    ".OyEeeyYYyeeryO.",
    ".OyEeeeyyeeeryO.",
    ".OyEeeeeeeeeryO.",
    ".OyEeeeeeeeeryO.",
    ".OyEeeeeeeeeryO.",
    ".OyEeeeeeeeeryO.",
    ".OyEeeeeeeeeryO.",
    ".OyEeeeeeeeeryO.",
    ".OyEeeeeeeeeryO.",
    ".OyEeeeOOeeeryO.",
    ".OyEeeO..OeeryO.",
    ".OyEeO....OeryO.",
    ".OyEO......OryO.",
    ".OyO........OyO.",
    ".OO..........OO.",
]

SPARK = [
    ".Y.",
    "YWY",
    ".Y.",
]

EMBER = [
    "Y.",
    "fF",
]


# Mirror a left-half grid into a full grid, shading the right half one step darker.
def mirror_shaded(left):
    out = []
    for row in left:
        right = "".join(SIDE_SHADE.get(c, c) for c in reversed(row))
        out.append(row + right)
    return out


STATUE = mirror_shaded(STATUE_LEFT)


# Check that every row of a sprite grid has the same width.
def check_grid(name, grid):
    widths = {len(r) for r in grid}
    if len(widths) != 1:
        bad = [(i, len(r)) for i, r in enumerate(grid) if len(r) != len(grid[0])]
        raise ValueError(f"{name}: ragged rows {bad} (expected {len(grid[0])})")


# Build an RGBA image from an ASCII grid with an optional character remap.
def sprite(grid, remap=None):
    h, w = len(grid), max(len(r) for r in grid)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if remap and ch in remap:
                ch = remap[ch]
            if ch in DITHER:
                if (x + y) % 2:
                    continue
                ch = DITHER[ch]
            if ch == ".":
                continue
            px[x, y] = RGB[ch] + (255,)
    return img


# ---------------------------------------------------------------- canvas helpers
# Wrap an RGB image with palette-name pixel access.
class Canvas:
    def __init__(self, w, h, fill="K"):
        self.img = Image.new("RGB", (w, h), RGB[fill])
        self.px = self.img.load()
        self.w, self.h = w, h

    def put(self, x, y, ch):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = RGB[ch]

    def get(self, x, y):
        return NAME[self.px[x, y]]

    def remap(self, x, y, table, times=1):
        if 0 <= x < self.w and 0 <= y < self.h:
            ch = self.get(x, y)
            for _ in range(times):
                ch = table.get(ch, ch)
            self.px[x, y] = RGB[ch]

    def rect(self, x0, y0, x1, y1, ch):
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.put(x, y, ch)

    def paste(self, spr, x, y):
        self.img.paste(spr, (x, y), spr)


def bayer(x, y):
    return BAYER[y % 4][x % 4]


# ---------------------------------------------------------------- terrain
# Return the floor slab colour at absolute (x, y), including bevels and slab features.
def floor_px(x, y, feats):
    row = (y - IN_Y0) // SLAB
    off = (SLAB // 2) if row % 2 else 0
    col = (x - IN_X0 + off) // SLAB
    lx = (x - IN_X0 + off) % SLAB
    ly = (y - IN_Y0) % SLAB
    if lx == 0 or ly == 0:
        return "s"
    f = feats.get((row, col))
    if f and (lx, ly) in f:
        return f[(lx, ly)]
    if ly == 1 or lx == 1:
        return "T"
    if ly == SLAB - 1 or lx == SLAB - 1:
        return "S"
    return "t"


# Generate deterministic per-slab detail pixels: cracks, worn patches, pebbles, chips.
def make_floor_features(rng):
    feats = {}
    for row in range(-1, 12):
        for col in range(-1, 17):
            r = rng.random()
            d = {}
            if r < 0.16:
                x, y = rng.randint(6, 25), rng.randint(6, 25)
                dx, dy = rng.choice([(1, 0), (0, 1), (1, 1)])
                for _ in range(rng.randint(6, 11)):
                    d[(x, y)] = "s"
                    if (x + 1, y + 1) not in d:
                        d[(x + 1, y + 1)] = "T"
                    if rng.random() < 0.35:
                        dx, dy = rng.choice([(1, 0), (0, 1), (1, 1)])
                    x, y = x + dx, y + dy
                    if not (3 <= x <= 28 and 3 <= y <= 28):
                        break
            elif r < 0.25:
                half = SLAB // 2
                for i in range(2, SLAB - 1):
                    d[(half - 1, i)] = "S"
                    d[(i, half - 1)] = "S"
                for i in range(2, SLAB - 1):
                    d[(half + 1, i)] = "T"
                    d[(i, half + 1)] = "T"
                for i in range(1, SLAB):
                    d[(half, i)] = "s"
                    d[(i, half)] = "s"
            elif r < 0.33:
                for _ in range(rng.randint(1, 2)):
                    x, y = rng.randint(4, 26), rng.randint(4, 26)
                    d[(x, y)] = "T"
                    d[(x + 1, y)] = "T"
                    d[(x, y + 1)] = "S"
                    d[(x + 1, y + 1)] = "s"
            elif r < 0.52:
                for i in range(3):
                    for j in range(3 - i):
                        d[(2 + j, 2 + i)] = "S"
            feats[(row, col)] = d
    return feats


# Return the wall-top (cap) colour at absolute (x, y); blocks run horizontally or vertically.
def cap_px(x, y, horizontal):
    if horizontal:
        bw, bh = 16, 8
        row = y // bh
        lx, ly = (x + (8 if row % 2 else 0)) % bw, y % bh
        key = ((x + (8 if row % 2 else 0)) // bw, row)
    else:
        bw, bh = 8, 16
        col = x // bw
        lx, ly = x % bw, (y + (8 if col % 2 else 0)) % bh
        key = (col, (y + (8 if col % 2 else 0)) // bh)
    if lx == 0 or ly == 0:
        return "s"
    if ly == 1 or lx == 1:
        return "p"
    if ly == bh - 1 or lx == bw - 1:
        return "t"
    if (key[0] * 7 + key[1] * 13) % 5 == 0 and lx == 3 and ly == 3:
        return "P"
    return "T"


# Return the brick colour of the top wall's front face at absolute (x, y).
def face_px(x, y):
    fy = y - FACE_Y0
    course = fy // COURSE_H
    ly = fy % COURSE_H
    lx = (x + (8 if course % 2 else 0)) % 16
    bx = (x + (8 if course % 2 else 0)) // 16
    if ly == 0 or lx == 0:
        return "s"
    if ly == 1:
        return "t"
    if lx == 15 or ly == COURSE_H - 1:
        return "s" if ly == COURSE_H - 1 else "S"
    if (bx * 5 + course * 3) % 7 == 0 and ly == 4 and 4 <= lx <= 6:
        return "s"
    if (bx * 5 + course * 3) % 7 == 0 and ly == 5 and 5 <= lx <= 7:
        return "t"
    return "S"


# Draw floor, wall caps, top-wall face, bronze trim and wall shadows.
def draw_room_shell(cv, feats):
    for y in range(H):
        for x in range(W):
            if IN_X0 <= x < IN_X1 and IN_Y0 <= y < IN_Y1:
                cv.put(x, y, floor_px(x, y, feats))
            elif y < WALL and IN_X0 <= x < IN_X1:
                if y < CAP_ROWS:
                    cv.put(x, y, cap_px(x, y, True))
                elif y < FACE_Y0:
                    cv.put(x, y, "Yyg"[y - CAP_ROWS])
                elif y >= WALL - 2:
                    cv.put(x, y, "s" if y == WALL - 2 else "O")
                else:
                    cv.put(x, y, face_px(x, y))
            elif y >= IN_Y1 and IN_X0 - 3 < x < IN_X1 + 3:
                cv.put(x, y, cap_px(x, y, True))
            else:
                cv.put(x, y, cap_px(x, y, False))
    for x in range(IN_X0 - 3, IN_X1 + 3):
        cv.put(x, IN_Y1, "O")
        cv.put(x, IN_Y1 + 1, "Y")
        cv.put(x, IN_Y1 + 2, "y")
        cv.put(x, IN_Y1 + 3, "g")
    for y in range(CAP_ROWS, IN_Y1 + 1):
        for i, ch in enumerate("Yyg"):
            cv.put(IN_X0 - 3 + i, y, ch)
        cv.put(IN_X0 - 4, y, "O")
        for i, ch in enumerate("gyY"):
            cv.put(IN_X1 + i, y, ch)
        cv.put(IN_X1 + 3, y, "O")
    for x in range(IN_X0 - 4, IN_X1 + 4):
        cv.put(x, CAP_ROWS - 1, "O")
    for y in range(IN_Y0, IN_Y0 + 6):
        for x in range(IN_X0, IN_X1):
            if y < IN_Y0 + 3 or bayer(x, y) < 8 - (y - IN_Y0 - 3) * 3:
                cv.remap(x, y, DARKEN)
    for x in range(IN_X0, IN_X0 + 5):
        for y in range(IN_Y0 + 6, IN_Y1):
            if x < IN_X0 + 2 or bayer(x, y) < 8 - (x - IN_X0 - 2) * 3:
                cv.remap(x, y, DARKEN)


# Draw an open doorway in a side/bottom wall that fades into darkness away from the room.
def draw_dark_passage(cv, feats, side):
    if side == "left":
        xs, ys = range(0, IN_X0), range(DOOR_Y0, DOOR_Y0 + DOOR_W)
        depth = lambda x, y: (IN_X0 - 1 - x) / (IN_X0 - 1)
    elif side == "right":
        xs, ys = range(IN_X1, W), range(DOOR_Y0, DOOR_Y0 + DOOR_W)
        depth = lambda x, y: (x - IN_X1) / (W - 1 - IN_X1)
    else:
        xs, ys = range(DOOR_X0, DOOR_X0 + DOOR_W), range(IN_Y1, H)
        depth = lambda x, y: (y - IN_Y1) / (H - 1 - IN_Y1)
    for y in ys:
        for x in xs:
            cv.put(x, y, floor_px(x, y, feats))
            k = depth(x, y) * 4.2 + (bayer(x, y) - 7.5) / 16.0
            cv.remap(x, y, DARKEN, max(0, int(k)))
    if side in ("left", "right"):
        x0 = 0 if side == "left" else IN_X1
        for y in (DOOR_Y0 - 1, DOOR_Y0 + DOOR_W):
            for x in range(x0, x0 + WALL):
                cv.put(x, y, "O")
        for jy, sgn in ((DOOR_Y0 - 10, 1), (DOOR_Y0 + DOOR_W + 1, -1)):
            jx = IN_X0 - 9 if side == "left" else IN_X1 - 3
            draw_jamb(cv, jx, jy, 12, 9)
    else:
        for x in (DOOR_X0 - 1, DOOR_X0 + DOOR_W):
            for y in range(IN_Y1, H):
                cv.put(x, y, "O")
        for jx in (DOOR_X0 - 10, DOOR_X0 + DOOR_W + 1):
            draw_jamb(cv, jx, IN_Y1 - 3, 9, 12)


# Draw one bevelled stone jamb block with a gold cap stripe.
def draw_jamb(cv, x0, y0, w, h):
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            lx, ly = x - x0, y - y0
            if lx in (0, w - 1) or ly in (0, h - 1):
                ch = "O"
            elif ly == 1:
                ch = "Y"
            elif ly == 2:
                ch = "y"
            elif lx == 1:
                ch = "P"
            elif lx == w - 2 or ly == h - 2:
                ch = "t"
            else:
                ch = "p" if ly < 4 else "T"
            cv.put(x, y, ch)


# Draw the open top doorway with an ember glow, stone arch, pillars and floor light spill.
def draw_top_door(cv):
    cx = DOOR_X0 + DOOR_W / 2 - 0.5
    cy = WALL + 2
    r_in, r_out = 22, 27
    for y in range(0, WALL):
        for x in range(DOOR_X0 - 6, DOOR_X0 + DOOR_W + 6):
            d = math.hypot(x - cx, (y - cy) * 1.0)
            if d < r_in and y >= 4:
                t = (y - 6) / (WALL - 6)
                k = t * 3.2 + (bayer(x, y) - 7.5) / 16.0
                cv.put(x, y, "lfFY"[max(0, min(3, int(k)))])
            elif d < r_in + 1 and y >= 3:
                cv.put(x, y, "O")
            elif d < r_out and y >= 1:
                ang = math.degrees(math.atan2(cy - y, x - cx))
                if abs(ang - 90) < 6:
                    ch = "Y" if d < r_out - 2 else "y"
                elif int(ang) % 30 < 3:
                    ch = "s"
                elif d < r_in + 2.5:
                    ch = "p"
                else:
                    ch = "T" if x < cx else "t"
                cv.put(x, y, ch)
            elif d < r_out + 1 and y >= 0:
                cv.put(x, y, "O")
    for y in range(IN_Y0, IN_Y0 + 26):
        spread = (y - IN_Y0) * 0.5
        for x in range(int(DOOR_X0 + 10 - spread), int(DOOR_X0 + DOOR_W - 10 + spread)):
            strength = 1.0 - (y - IN_Y0) / 26.0
            edge = min(x - (DOOR_X0 + 10 - spread), (DOOR_X0 + DOOR_W - 10 + spread) - x) / 6.0
            strength *= min(1.0, edge)
            if strength > 0.55 or (strength > 0.2 and (x + y) % 2 == 0):
                cv.remap(x, y, LIGHTEN)


# Draw the shut right door: dark passage behind heavy iron bars and a gold lock plate.
def draw_gate(cv):
    x0, x1 = IN_X1 + 1, W - 2
    for by in range(DOOR_Y0 + 4, DOOR_Y0 + DOOR_W - 2, 8):
        for x in range(x0, x1):
            cv.put(x, by - 1, "o")
            cv.put(x, by, "u")
            cv.put(x, by + 1, "V")
            cv.put(x, by + 2, "o")
    for bx in (IN_X1 + 6, IN_X1 + 22):
        for y in range(DOOR_Y0, DOOR_Y0 + DOOR_W):
            cv.put(bx - 1, y, "o")
            cv.put(bx, y, "U" if y % 8 == 4 else "u")
            cv.put(bx + 1, y, "V")
            cv.put(bx + 2, y, "v")
            cv.put(bx + 3, y, "o")
    lx, ly = IN_X1 + 10, DOOR_Y0 + 24
    plate = ["OOOOOOOOOO", "OWYYYYYYgO", "OYyyyyyygO", "OYyyOOyygO", "OYyyOOyygO",
             "OYyyyOyygO", "OYyyyyyygO", "OygggggggO", "OOOOOOOOOO"]
    cv.paste(sprite(plate), lx, ly)


# Build an irregular lava-pool mask from a seeded union of ellipses.
def lava_mask(cx, cy, w, h, rng, blobs):
    pts = set()
    shapes = [(cx, cy, w * 0.38, h * 0.38)]
    for _ in range(blobs):
        ox = rng.uniform(-w * 0.3, w * 0.3)
        oy = rng.uniform(-h * 0.3, h * 0.3)
        shapes.append((cx + ox, cy + oy, rng.uniform(0.14, 0.22) * w, rng.uniform(0.14, 0.22) * h))
    for y in range(int(cy - h / 2) - 2, int(cy + h / 2) + 3):
        for x in range(int(cx - w / 2) - 2, int(cx + w / 2) + 3):
            for (ex, ey, rx, ry) in shapes:
                if ((x - ex) / rx) ** 2 + ((y - ey) / ry) ** 2 <= 1.0:
                    pts.add((x, y))
                    break
    for _ in range(2):
        nxt = set()
        ys = [p[1] for p in pts]
        xs = [p[0] for p in pts]
        for y in range(min(ys) - 1, max(ys) + 2):
            for x in range(min(xs) - 1, max(xs) + 2):
                n = sum((x + dx, y + dy) in pts for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                if n >= 5:
                    nxt.add((x, y))
        pts = nxt
    return pts


# Draw a lava pool: outline, sunken crust rim, orange body with flow patches and bright veins, floor glow.
def draw_lava(cv, pts, seed):
    dist = {}
    frontier = [p for p in pts if any((p[0] + dx, p[1] + dy) not in pts
                                      for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for p in frontier:
        dist[p] = 1
    d = 1
    while frontier:
        nxt = []
        for (x, y) in frontier:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if q in pts and q not in dist:
                    dist[q] = d + 1
                    nxt.append(q)
        frontier = nxt
        d += 1
    ring = {}
    for (x, y) in pts:
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                q = (x + dx, y + dy)
                if q not in pts:
                    r = max(abs(dx), abs(dy))
                    ring[q] = min(ring.get(q, 9), r)
    for q, r in ring.items():
        if r == 1:
            cv.put(q[0], q[1], "O")
        elif r == 2 or (r == 3 and (q[0] + q[1]) % 2 == 0):
            cv.remap(q[0], q[1], LIGHTEN)
    for (x, y), dd in dist.items():
        up = 0
        while (x, y - up - 1) in pts:
            up += 1
            if up > 4:
                break
        if dd <= 2:
            ch = "L"
        elif up < 4:
            ch = "L" if up < 3 else "l"
        elif dd == 3:
            ch = "l"
        elif dd <= 5:
            ch = "f"
        else:
            w = math.sin(x * 0.11 + y * 0.07 + seed) + math.sin(y * 0.13 - x * 0.05 + seed * 3)
            ch = "f" if w > 1.35 or (w > 1.2 and (x + y) % 2) else "F"
        if dd >= 3 and up >= 3:
            v = (math.sin(x * 0.23 + 1.6 * math.sin(y * 0.19 + seed))
                 + math.sin(y * 0.27 + 1.2 * math.sin(x * 0.15 + seed * 2)))
            if abs(v) < 0.16:
                ch = "W" if dd >= 6 and abs(v) < 0.07 else "Y"
        cv.put(x, y, ch)
    for (x, y) in pts:
        if cv.get(x, y) in "YW":
            n = sum(cv.get(x + dx, y + dy) in "YW" for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1),
                                                                  (1, 1), (-1, -1), (1, -1), (-1, 1)))
            if n == 0:
                cv.put(x, y, "F")
    for (x, y), dd in dist.items():
        if dd == 1 and (x, y + 1) not in pts and (x, y - 1) in pts:
            cv.put(x, y, "l")
    return dist


# Draw a soft elliptical drop shadow by darkening whatever lies beneath.
def drop_shadow(cv, cx, cy, rx, ry):
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            e = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2
            if e <= 0.9:
                cv.remap(x, y, DARKEN)
            elif e <= 1.35 and (x + y) % 2 == 0:
                cv.remap(x, y, DARKEN)


# Draw a 1 px telegraph line with brighter pulses every few pixels.
def telegraph(cv, x0, y0, x1, y1):
    n = int(max(abs(x1 - x0), abs(y1 - y0)))
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / n)
        y = round(y0 + (y1 - y0) * i / n)
        cv.put(x, y, "E" if i % 6 < 2 else "e")


# Draw an enemy health bar with a fill fraction.
def health_bar(cv, x, y, w, frac):
    cv.rect(x - 1, y - 1, x + w + 1, y + 4, "O")
    filled = round(w * frac)
    for i in range(w):
        if i < filled:
            cv.put(x + i, y, "E")
            cv.put(x + i, y + 1, "e")
            cv.put(x + i, y + 2, "r")
        else:
            cv.put(x + i, y, "s")
            cv.put(x + i, y + 1, "K")
            cv.put(x + i, y + 2, "K")


# ---------------------------------------------------------------- HUD
FONT = ImageFont.truetype(FONT_PATH, 8)


# Draw pixel-font text with a 1 px drop shadow.
def text(cv, x, y, s, ch, shadow="O"):
    bbox = FONT.getbbox(s)
    mask = Image.new("1", (bbox[2] + 2, bbox[3] + 2), 0)
    md = ImageDraw.Draw(mask)
    md.fontmode = "1"
    md.text((0, 0), s, font=FONT, fill=1)
    mp = mask.load()
    pts = [(i, j) for j in range(mask.size[1]) for i in range(mask.size[0]) if mp[i, j]]
    if shadow:
        for i, j in pts:
            cv.put(x + i + 1, y + j + 1, shadow)
    for i, j in pts:
        cv.put(x + i, y + j, ch)
    return bbox[2]


# Draw a HUD panel: dark navy fill, gold bevel frame, outer outline and corner studs.
def panel(cv, x, y, w, h):
    cv.rect(x, y, x + w, y + h, "O")
    cv.rect(x + 1, y + 1, x + w - 1, y + h - 1, "y")
    cv.rect(x + 1, y + 1, x + w - 1, y + 2, "Y")
    cv.rect(x + 1, y + 1, x + 2, y + h - 1, "Y")
    cv.rect(x + 1, y + h - 2, x + w - 1, y + h - 1, "g")
    cv.rect(x + w - 2, y + 2, x + w - 1, y + h - 1, "g")
    cv.rect(x + 3, y + 3, x + w - 3, y + h - 3, "O")
    cv.rect(x + 4, y + 4, x + w - 4, y + h - 4, "o")
    cv.rect(x + 4, y + 4, x + w - 4, y + 5, "v")
    for sx, sy in ((x + 1, y + 1), (x + w - 4, y + 1), (x + 1, y + h - 4), (x + w - 4, y + h - 4)):
        cv.paste(sprite(["OYO", "YWy", "Oyg"]), sx, sy)


# Draw a HUD bar: outline, dark trough, three-tone fill.
def hud_bar(cv, x, y, w, h, frac, ramp):
    cv.rect(x, y, x + w, y + h, "O")
    cv.rect(x + 1, y + 1, x + w - 1, y + h - 1, "K")
    fw = round((w - 2) * frac)
    cv.rect(x + 1, y + 1, x + 1 + fw, y + h - 1, ramp[1])
    cv.rect(x + 1, y + 1, x + 1 + fw, y + 2, ramp[2])
    cv.rect(x + 1, y + h - 2, x + 1 + fw, y + h - 1, ramp[0])


HUD_STATS = (4, 4, 104, 46)
HUD_FLAMES = (4, 342, 154, 38)
HUD_MAP = (432, 4, 76, 60)


# Draw the HUD: stats panel, flame selector and minimap.
def draw_hud(cv):
    x, y, w, h = HUD_STATS
    panel(cv, x, y, w, h)
    cv.paste(sprite(HEART), x + 7, y + 8)
    hud_bar(cv, x + 19, y + 7, 78, 11, 1.0, "reE")
    text(cv, x + 38, y + 9, "13/13", "*")
    text(cv, x + 7, y + 22, "LV", "Y")
    text(cv, x + 25, y + 22, "4", "*")
    hud_bar(cv, x + 37, y + 23, 60, 7, 0.6, "qQk")
    cv.paste(sprite(COIN), x + 8, y + 33)
    text(cv, x + 19, y + 33, "7", "*")

    x, y, w, h = HUD_FLAMES
    panel(cv, x, y, w, h)
    for i, name in enumerate(("orange", "blue", "magenta")):
        sx, sy = x + 7 + i * 19, y + 9
        sel = i == 0
        cv.rect(sx, sy, sx + 18, sy + 20, "Y" if sel else "O")
        cv.rect(sx + 1, sy + 1, sx + 17, sy + 19, "O" if sel else "v")
        cv.rect(sx + 2, sy + 2, sx + 16, sy + 18, "S" if sel else "K")
        cv.paste(sprite(FLAME_ICON, FLAME_RAMPS[name]), sx + 4, sy + 4)
    text(cv, x + 66, y + 15, "Phlegethon", "F")

    x, y, w, h = HUD_MAP
    panel(cv, x, y, w, h)
    cell_w, cell_h, pitch_x, pitch_y = 9, 7, 13, 10
    ox, oy = x + 7, y + 8
    rooms = {(0, 1): "v", (1, 1): "v", (2, 1): "cur", (3, 1): "v", (2, 0): "v",
             (2, 2): "v", (1, 3): "boss", (1, 2): "v", (3, 2): "gold", (4, 1): "v"}
    links = [((0, 1), (1, 1)), ((1, 1), (2, 1)), ((2, 1), (3, 1)), ((2, 0), (2, 1)), ((2, 1), (2, 2)),
             ((1, 1), (1, 2)), ((1, 2), (1, 3)), ((3, 1), (3, 2)), ((3, 1), (4, 1))]
    for (a, b) in links:
        ax, ay = ox + a[0] * pitch_x + cell_w // 2, oy + a[1] * pitch_y + cell_h // 2
        bx, by = ox + b[0] * pitch_x + cell_w // 2, oy + b[1] * pitch_y + cell_h // 2
        cv.rect(min(ax, bx), min(ay, by), max(ax, bx) + 1, max(ay, by) + 1, "V")
    for (cx, cy), kind in rooms.items():
        rx, ry = ox + cx * pitch_x, oy + cy * pitch_y
        fill, hi = {"v": ("V", "u"), "cur": ("Y", "W"), "boss": ("r", "e"), "gold": ("V", "u")}[kind]
        cv.rect(rx, ry, rx + cell_w, ry + cell_h, "O")
        cv.rect(rx + 1, ry + 1, rx + cell_w - 1, ry + cell_h - 1, fill)
        cv.rect(rx + 1, ry + 1, rx + cell_w - 1, ry + 2, hi)
        if kind == "boss":
            cv.paste(sprite(["ZZZ", "OZO"]), rx + 3, ry + 3)
        if kind == "gold":
            cv.paste(sprite(["Y", "y"]), rx + 4, ry + 3)
    rx, ry = ox + 2 * pitch_x, oy + 1 * pitch_y
    cv.paste(sprite(["**", "**"]), rx + 3, ry + 3)


# ---------------------------------------------------------------- scene layout
HERO_POS = (236, 168)
FIREBALL_POS = (282, 176)
SHADE_POS = (300, 52)
SKELETON_POS = (84, 192)
URCHIN_POS = (232, 286)
CHEST_POS = (60, 300)
STATUE_POS = [(420, 70), (420, 238)]
LAVA_BIG = (120, 108, 106, 104)
LAVA_BIG_SEED = 11
LAVA_SMALL = (362, 300, 76, 56)
LAVA_SMALL_SEED = 106
HEART_POS = (178, 296)
COIN_POS = [(156, 252), (318, 234), (330, 244)]
TORCH_POS = [(DOOR_X0 - 26, 12), (DOOR_X0 + DOOR_W + 18, 12)]
BANNER_POS = [(110, CAP_ROWS), (386, CAP_ROWS)]
SPARK_POS = [(92, 50), (146, 54), (170, 128), (386, 270), (336, 272), (252, 38), (262, 44)]


# Render the full room scene and return the canvas.
def render_room():
    rng = random.Random(SEED)
    cv = Canvas(W, H)
    feats = make_floor_features(rng)
    draw_room_shell(cv, feats)
    draw_dark_passage(cv, feats, "left")
    draw_dark_passage(cv, feats, "bottom")
    draw_dark_passage(cv, feats, "right")
    draw_gate(cv)
    draw_top_door(cv)
    for bx, by in BANNER_POS:
        cv.paste(sprite(BANNER), bx, by)
    for tx, ty in TORCH_POS:
        cv.paste(sprite(TORCH), tx, ty)

    big = lava_mask(*LAVA_BIG, random.Random(LAVA_BIG_SEED), 7)
    draw_lava(cv, big, 1.3)
    small = lava_mask(*LAVA_SMALL, random.Random(LAVA_SMALL_SEED), 4)
    draw_lava(cv, small, 4.1)
    for (bx, by) in ((108, 98), (138, 122), (356, 302)):
        cv.paste(sprite([".YY.", "Y..Y", ".YY."]), bx, by)

    telegraph(cv, SHADE_POS[0] + 12, SHADE_POS[1] + 18, HERO_POS[0] + 12, HERO_POS[1] + 14)

    hero = sprite(HERO_CAST)
    skel = sprite(SKELETON)
    shade = sprite(SHADE)
    urch = sprite(URCHIN)
    statue = sprite(STATUE)
    chest = sprite(CHEST)

    drop_shadow(cv, HERO_POS[0] + 10, HERO_POS[1] + 31, 8, 3)
    drop_shadow(cv, SKELETON_POS[0] + 9, SKELETON_POS[1] + 29, 8, 3)
    drop_shadow(cv, SHADE_POS[0] + 12, SHADE_POS[1] + 36, 7, 2.5)
    drop_shadow(cv, URCHIN_POS[0] + 14, URCHIN_POS[1] + 25, 10, 3.5)
    drop_shadow(cv, CHEST_POS[0] + 12, CHEST_POS[1] + 16, 12, 3)
    drop_shadow(cv, HEART_POS[0] + 4.5, HEART_POS[1] + 9, 4, 1.5)
    for cx, cy in COIN_POS:
        drop_shadow(cv, cx + 3.5, cy + 7, 3, 1.2)
    for sx, sy in STATUE_POS:
        drop_shadow(cv, sx + 17, sy + 47, 15, 3)

    cv.paste(sprite(HEART), *HEART_POS)
    for c in COIN_POS:
        cv.paste(sprite(COIN), *c)
    cv.paste(chest, *CHEST_POS)
    for s in STATUE_POS:
        cv.paste(statue, *s)

    actors = [(SKELETON_POS, skel), (HERO_POS, hero), (URCHIN_POS, urch), (SHADE_POS, shade)]
    for pos, img in sorted(actors, key=lambda a: a[0][1] + a[1].size[1]):
        cv.paste(img, *pos)

    fb = sprite(FIREBALL, FLAME_RAMPS["orange"])
    cv.paste(fb, *FIREBALL_POS)
    for i, (ex, ey) in enumerate(((FIREBALL_POS[0] - 5, FIREBALL_POS[1] + 3),
                                  (FIREBALL_POS[0] - 9, FIREBALL_POS[1] + 6))):
        cv.paste(sprite(EMBER), ex, ey)
    for (sx, sy) in SPARK_POS:
        cv.paste(sprite(SPARK if (sx + sy) % 3 else EMBER), sx, sy)

    health_bar(cv, SKELETON_POS[0] + 1, SKELETON_POS[1] - 6, 20, 2 / 3)
    draw_hud(cv)
    return cv


# ---------------------------------------------------------------- sheet
# Lay out every sprite at 4x on a neutral sheet with small labels.
def render_sheet(room):
    crops = {
        "floor tile": room.img.crop((IN_X0 + SLAB * 8, IN_Y0 + SLAB * 8, IN_X0 + SLAB * 9, IN_Y0 + SLAB * 9)),
        "wall face": room.img.crop((160, 0, 192, 32)),
        "open door": room.img.crop((DOOR_X0 - 8, 0, DOOR_X0 + DOOR_W + 8, 40)),
        "gated door": room.img.crop((IN_X1 - 4, DOOR_Y0 - 10, W, DOOR_Y0 + DOOR_W + 10)),
    }
    items = [
        ("hero idle", sprite(HERO_IDLE)), ("hero cast", sprite(HERO_CAST)),
        ("skeleton", sprite(SKELETON)), ("shade", sprite(SHADE)), ("urchin", sprite(URCHIN)),
        ("statue", sprite(STATUE)), ("chest", sprite(CHEST)), ("heart", sprite(HEART)),
        ("coin", sprite(COIN)),
        ("phlegethon", sprite(FIREBALL, FLAME_RAMPS["orange"])),
        ("lethe", sprite(FIREBALL, FLAME_RAMPS["blue"])),
        ("acheron", sprite(FIREBALL, FLAME_RAMPS["magenta"])),
    ] + [(k, v.convert("RGBA")) for k, v in crops.items()]
    pad, label_h, max_w = 12, 14, 1360
    rows, row, rw = [], [], pad
    for name, img in items:
        w = img.size[0] * SCALE_SHEET
        if rw + w + pad > max_w and row:
            rows.append(row)
            row, rw = [], pad
        row.append((name, img))
        rw += max(w, len(name) * 8) + pad
    rows.append(row)
    sheet_w = max(sum(max(i.size[0] * SCALE_SHEET, len(n) * 8) + pad for n, i in r) + pad for r in rows)
    heights = [max(i.size[1] * SCALE_SHEET for _, i in r) + label_h + pad for r in rows]
    sheet = Image.new("RGB", (sheet_w, sum(heights) + pad), SHEET_BG)
    lab = ImageDraw.Draw(sheet)
    lab.fontmode = "1"
    y = pad
    for r, rh in zip(rows, heights):
        x = pad
        for name, img in r:
            big = img.resize((img.size[0] * SCALE_SHEET, img.size[1] * SCALE_SHEET), Image.NEAREST)
            sheet.paste(big, (x, y), big)
            lab.text((x, y + rh - label_h - pad + 4), name, font=FONT, fill=(255, 255, 255))
            x += max(big.size[0], len(name) * 8) + pad
        y += rh
    return sheet


# Validate grids, render both images and report the palette usage.
def main():
    for name, g in [("HERO_IDLE", HERO_IDLE), ("HERO_CAST", HERO_CAST), ("SKELETON", SKELETON),
                    ("SHADE", SHADE), ("URCHIN", URCHIN), ("STATUE", STATUE), ("CHEST", CHEST),
                    ("HEART", HEART), ("COIN", COIN), ("FIREBALL", FIREBALL), ("FLAME_ICON", FLAME_ICON),
                    ("TORCH", TORCH), ("BANNER", BANNER)]:
        check_grid(name, g)
    room = render_room()
    used = len(set(room.img.getdata()))
    room.img.resize((W * SCALE_ROOM, H * SCALE_ROOM), Image.NEAREST).save(os.path.join(HERE, "room.png"))
    render_sheet(room).save(os.path.join(HERE, "sheet.png"))
    print(f"palette defined: {len(PAL)} colours, used in room: {used}")


if __name__ == "__main__":
    main()
