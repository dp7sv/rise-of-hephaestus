"""Hell or Highwater: dark-mythic style sample. Writes room.png and sheet.png."""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

random.seed(1337)

W, H = 512, 384
TILE = 16
WALL = 32
SCALE_ROOM = 2
SCALE_SHEET = 4
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(HERE, "..", "..", "..", "..", "resources", "fonts", "start2p.ttf")

# ---------------------------------------------------------------- palette
PAL = {
    "K0": (12, 8, 16), "K1": (24, 18, 32), "K2": (36, 27, 44), "K3": (50, 38, 56),
    "K4": (67, 52, 69), "K5": (88, 70, 86), "K6": (116, 96, 108), "K7": (154, 135, 144),
    "K8": (200, 184, 168),
    "R0": (60, 14, 30), "R1": (104, 22, 40), "R2": (158, 34, 40), "R3": (216, 64, 44),
    "F0": (238, 106, 30), "F1": (255, 158, 48), "F2": (255, 208, 96), "F3": (255, 246, 192),
    "B0": (90, 50, 24), "B1": (148, 96, 42), "B2": (207, 154, 72),
    "SK": (212, 150, 106),
    "W1": (76, 42, 50), "W2": (113, 56, 50), "W3": (158, 80, 52),
    "L0": (42, 60, 138), "L1": (76, 142, 234), "L2": (184, 238, 255),
    "M0": (92, 22, 96), "M1": (196, 60, 184), "M2": (255, 158, 240),
    "V0": (108, 106, 150), "V1": (170, 168, 208),
}
P = PAL

# Sprite character -> palette key.
CH = {
    "0": "K0", "1": "K1", "2": "K2", "3": "K3", "4": "K4", "5": "K5", "6": "K6",
    "7": "K7", "8": "K8", "9": "F3",
    "r": "R0", "R": "R1", "e": "R2", "E": "R3",
    "f": "F0", "F": "F1", "y": "F2", "Y": "F3",
    "b": "B0", "B": "B1", "n": "B2",
    "s": "SK", "S": "W3", "w": "W1", "W": "W2",
    "l": "L0", "L": "L1", "i": "L2",
    "m": "M0", "M": "M1", "p": "M2",
    "v": "V0", "V": "V1",
    "g": "V0", "G": "V1", "h": "K5",
}
GHOST_CHARS = "gGh"

# Light steps: one level warmer/brighter, one level darker.
UP = {
    "K0": "K1", "K1": "K2", "K2": "R0", "R0": "W1", "K3": "W1", "W1": "W2",
    "K4": "W2", "W2": "W3", "K5": "W3", "W3": "W3", "K6": "W3", "K7": "B2",
    "K8": "F2", "R1": "R2", "R2": "R3", "R3": "F0", "B0": "B1", "B1": "B2",
    "B2": "F2", "F0": "F1", "F1": "F2", "F2": "F3", "F3": "F3",
}
DOWN = {
    "K0": "K0", "K1": "K0", "K2": "K1", "K3": "K2", "K4": "K3", "K5": "K4",
    "K6": "K5", "K7": "K6", "K8": "K7", "R0": "K1", "R1": "R0", "R2": "R1",
    "R3": "R2", "W1": "K2", "W2": "W1", "W3": "W2", "B0": "K1", "B1": "B0",
    "B2": "B1", "F0": "R3", "F1": "F0", "F2": "F1", "F3": "F2",
}
RGB2KEY = {v: k for k, v in PAL.items()}

BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


# Ordered-dither threshold in [0,1) for a pixel.
def bayer(x, y):
    return (BAYER4[y & 3][x & 3] + 0.5) / 16.0


# Shift a palette key by n light levels (positive warmer, negative darker).
def shift(key, n):
    table = UP if n > 0 else DOWN
    for _ in range(abs(n)):
        key = table.get(key, key)
    return key


# Nearest palette key to an RGB colour within a candidate set.
def nearest(rgb, keys):
    best, bd = None, 1e9
    for k in keys:
        c = PAL[k]
        d = 2 * (c[0] - rgb[0]) ** 2 + 4 * (c[1] - rgb[1]) ** 2 + 3 * (c[2] - rgb[2]) ** 2
        if d < bd:
            best, bd = k, d
    return best


# ---------------------------------------------------------------- sprites
HERO_CAST = [
    "......000000..........",
    "....0012233200........",
    "...012233333210.......",
    "...0122223333210......",
    "..01122222211ss0......",
    "..0111222Sss0ss0......",
    "..01112SSsssssss0.....",
    "..0111SSssssssS0......",
    "...011SSssSSss0.......",
    "....0011SSSSS0........",
    ".....00SSS00..........",
    "....00eEEEe000........",
    "...0eEEEEEeSss0000....",
    "...0eEEEeeeSssssssss0.",
    "..0SeEEeeeeR0SSSSSSs0.",
    "..0SSeEeeeRR00000000..",
    "..0SS0eeeeRRr0........",
    "..00S0nnnnBBb0........",
    "...000eEeeeRr0........",
    "....0eEEeeeRRr0.......",
    "...0eEEeeeeeRRr0......",
    "...0eEeeeeeRRRRr0.....",
    "...0rRRRRRRRRRrr0.....",
    "...00ss0....0ss00.....",
    "..0sS0......0ssS0.....",
    "..0nB0.......0nB0.....",
    ".0nBb0.......0nBb0....",
    ".0nB0.........0nB0....",
    ".0nB0.........0nBb0...",
    ".0BB0.........0BBb0...",
    "0bbb0.........0bbbbb0.",
    ".000...........00000..",
]

HERO_IDLE = [
    ".......000000.......",
    ".....0012222100.....",
    "....012233332210....",
    "...01223333332210...",
    "...01122222222110...",
    "...0112ssssss2110...",
    "...011sssssssS110...",
    "...01ss0ssss0SS10...",
    "...01ssssSsssSS10...",
    "....01sssSSssS10....",
    ".....00SsssSS00.....",
    "......00SSSS00......",
    "....00eEEeeeeR00....",
    "...0seEEEEeeeeRS0...",
    "..0sseEEEeeeeeRSS0..",
    "..0sSeEEeeeeeRRSS0..",
    "..0sS0eEeeeeRR0SS0..",
    "..0SS0nnnnnBBb0SS0..",
    "..00S0eEEeeeRr0S00..",
    "...000eEeeeeRr000...",
    ".....0eEeeeeRRr0....",
    "....0eEeeeeeRRRr0...",
    "....0rRRRRRRRRrr0...",
    ".....00ss00ss00.....",
    "......0sS00sS0......",
    "......0nB00nB0......",
    "......0nB00nB0......",
    "......0nB00nB0......",
    "......0BB00Bb0......",
    "......0ss00ss0......",
    ".....0bbB00bbB0.....",
    ".....0000..0000.....",
]

HAND_FLAME = [
    "...2...",
    "..232..",
    ".23432.",
    "2345432",
    ".23432.",
    "..222..",
]

SKELETON = [
    ".0....00000.........",
    "0Y0..0EEEEe00.......",
    "0y0.0EEeeeeRR0......",
    "0n0.0RRRRRRRr0......",
    "0B0.00nnyynnB00.....",
    "0B0.0nyyynnnBB0.....",
    "0B0.0nnnnnnBBb0.....",
    "0B0.0Bnb08888880....",
    "0B0.0Bnb0877E080....",
    "0B0.0bBb0877880.....",
    "0B0..0bb0878780.....",
    "0B0...00007770......",
    "0B0....0870..00000..",
    "0B0...08778.0nyyyn0.",
    "0B0..0870770nyynnnB0",
    "088887067700ynnBBnB0",
    "0B0087070700ynB00BB0",
    "0B0.08076600nB0EE0b0",
    "0B0..0060700nB0EE0b0",
    "0B0...087000nBB00Bb0",
    "0B0...076700nnBBBBb0",
    "0B0...00878.0nBBbb0.",
    "0B0...087770..00000.",
    "0B0...0870870.......",
    "0B0..0870.0870......",
    "0B0..070...070......",
    "0B0..070...070......",
    "0B0.0870...0870.....",
    "0B0.0870...0870.....",
    ".0.08870..08870.....",
]

SHADE = [
    "........00000000........",
    "......00VVVVVVvv00......",
    ".....0VVVVVVvvvvv50.....",
    "....0VVVvvvvvvvvv550....",
    "....0VVv111111111v550...",
    "...0VVv11111111111v550..",
    "...0Vv1111111111111v50..",
    "...0Vv11EE1111EE111v50..",
    "...0Vv11Ey1111Ey111v50..",
    "...0Vv1111111111111v50..",
    "...0VVv11111111111vv550.",
    "..0VVVvv111111111vvv550.",
    "..0VGGvvvvvvvvvvvvvv550.",
    ".0VGGGgggggggggggggh550.",
    "0VGGGgggggggggggggghh50.",
    "0GGgg0GGgggggggggghhh0..",
    ".00000GGggggggggghhh0...",
    "......0GGggggggghhhh0...",
    "......0GGgggggggghhh0...",
    "......0GGgggggggghhh0...",
    ".......0GgggggggghhG0...",
    ".......0GgggggggghhG0...",
    ".......0Gggggggghhh0....",
    ".......0Ggggggghhhh0....",
    "........0ggggggghhG0....",
    "........0gg0gggghh0.....",
    "........0g0.0gghhh0.....",
    "........00..0ggh0hh0....",
    ".............0gh0.0h0...",
    ".............0g0...00...",
    "..............0.........",
    "........................",
]

URCHIN = [
    ".............0E0............",
    ".............0E0............",
    ".........0...060..0.........",
    "....0...0E0..060.0E0...0....",
    "...0E0..0E60.06006E0..0E0...",
    "....0E0..0600000060..0E0....",
    ".....060..00555400..060.....",
    "......0600655554440060......",
    "...00..00655554444300..00...",
    "..0EE0.06555554444330.0EE0..",
    "...0660655555544443320660...",
    "....00055555544443332000....",
    ".....055555544444332220.....",
    "0000005555544444333222000000",
    "EE66605544Ey4444yE22220666EE",
    "0000004444444443322222000000",
    "....00044444433332222000....",
    "...0660444433332222220660...",
    "..0EE0.03333332222220.0EE0..",
    "...00..00333222222200..00...",
    "......0600222222220060......",
    ".....060..00222200..060.....",
    "....0E0..0600000060..0E0....",
    "...0E0..0E60.06006E0..0E0...",
    "....0...0E0..060.0E0...0....",
    ".........0...060..0.........",
    ".............0E0............",
    ".............0E0............",
]

STATUE = [
    ".0............................0.",
    "070..........................050",
    "0770........................0550",
    "07770.........0000.........05550",
    "077770.......077650.......055550",
    "0776770.....07766550.....0554550",
    "07766670....07665540....05444550",
    "077556670...07606540...054433550",
    "0776656670..07666540..0544344550",
    "07766655670..076540..05433444550",
    ".07666665570.007500.05334444450.",
    ".076666666570766654053444444450.",
    ".075566666607766655404444443350.",
    ".076656666607666655404444434450.",
    ".076665566607777765504443344450.",
    "..0666665560766666540433444440..",
    "..0666666655076655403344444440..",
    "..0556666666076655404444444330..",
    "...06566666607656540444444340...",
    "...06655666607656540444433440...",
    "...06666556607665544043344440...",
    "....066666507665655430444440....",
    ".....0666660766565540444440.....",
    ".....0666660766565540444440.....",
    "......05600076656554000430......",
    ".......00..0766565540..00.......",
    "..........077665655540..........",
    "..........077665655540..........",
    "..........077665655540..........",
    "..........077665655540..........",
    "..........077665655540..........",
    "..........077665655540..........",
    "..........077665655540..........",
    "..........077665655540..........",
    "..........0776656555400.........",
    "...0000000000000000000000000....",
    "..077777777777777777777777770...",
    "..055555555555555555555555550...",
    "...0000000000000000000000000....",
    "....05544444444444444443330.....",
    "....05544444444444444443330.....",
    "....05544444444444444443330.....",
    "....05544444444444444443330.....",
    "....05544444444444444443330.....",
    "...0000000000000000000000000....",
    "..066666666666666666666666660...",
    "..033333333333333333333333330...",
    "...0000000000000000000000000....",
]

CHEST = [
    "..00000000000000000000..",
    ".0nnnnnn7nnnnnn7nnnnnn0.",
    "0BnBBBBB7BBBBBB7BBBBBBb0",
    "0BBBBBBB7BBBBBB7BBBBBbb0",
    "0BBBBBBB6BBBBBB6BBBBBbb0",
    "0bbbbbbb6bb0yy0b6bbbbbb0",
    "00000000000yFFy000000000",
    "0nBBBBBB7Bb0Fy0b7BBBBbb0",
    "0BBBBBBB7BBb00bB7BBBBbb0",
    "0BBBBBBB6BBBBBB6BBBBBbb0",
    "0bbbbbbb6bbbbbb6bbbbbbb0",
    "0BBBBBBB6BBBBBB6BBBBBbb0",
    "0BBBBBBB6BBBBBB6BBBBBbb0",
    "0BBBBBBB6BBBBBB6BBBBBbb0",
    "0bbbbbbb6bbbbbb6bbbbbbb0",
    "0BBBBBBB5BBBBBB5BBBBBbb0",
    "0BBBBBBB5BBBBBB5BBBBbbb0",
    "0bbbbbbb5bbbbbb5bbbbbbb0",
    "0bbbbbbb5bbbbbb5bbbbbbb0",
    ".0000000000000000000000.",
]

HEART = [
    "..00..00..",
    ".0EE00Ee0.",
    "0EYEEEEeR0",
    "0EEEEEEeR0",
    "0eEEEEeRR0",
    ".0eEEeRR0.",
    "..0eeRR0..",
    "...0RR0...",
    "....00....",
]

COIN = [
    "..000..",
    ".0yyn0.",
    "0yYynB0",
    "0yynnB0",
    "0ynnBB0",
    ".0nBB0.",
    "..000..",
]

FIREBALL = [
    "..........0000..",
    "......11.012210.",
    "..11.11223333210",
    "1...112233444320",
    ".111223344555430",
    ".111223344555430",
    "1...112233444320",
    "..11.11223333210",
    "......11.012210.",
    "..........0000..",
]

FLAME_ICON = [
    "....0....",
    "...020...",
    "...0230..",
    "..023320.",
    ".0233320.",
    ".02344320",
    "023445320",
    "023455320",
    "023455320",
    ".0234430.",
    "..02220..",
    "...000...",
]

FLAMES = {
    "orange": {"1": "R2", "2": "F0", "3": "F1", "4": "F2", "5": "F3"},
    "blue": {"1": "L0", "2": "L0", "3": "L1", "4": "L2", "5": "L2"},
    "magenta": {"1": "M0", "2": "M0", "3": "M1", "4": "M2", "5": "M2"},
}


# Convert an ASCII grid to a list of rows of palette keys (None = transparent).
def parse(grid, extra=None):
    w = max(len(r) for r in grid)
    out = []
    for r in grid:
        r = r.ljust(w, ".")
        row = []
        for c in r:
            if c == ".":
                row.append(None)
            elif extra and c in extra:
                row.append(extra[c])
            else:
                row.append(("ghost", CH[c]) if c in GHOST_CHARS else CH[c])
        out.append(row)
    return out


# Lift pixels that sit just inside the outer outline on the lit sides by one warm step.
def rim(spr, dirs):
    h, w = len(spr), len(spr[0])

    def empty(x, y):
        return not (0 <= x < w and 0 <= y < h) or spr[y][x] is None

    def outer(x, y):
        if empty(x, y):
            return True
        if spr[y][x] != "K0":
            return False
        return any(empty(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    out = [r[:] for r in spr]
    for y in range(h):
        for x in range(w):
            k = spr[y][x]
            if k is None or k == "K0" or isinstance(k, tuple):
                continue
            if any(outer(x + dx, y + dy) for dx, dy in dirs):
                out[y][x] = RIM.get(k, k)
    return out


RIM = {
    "K1": "K3", "K2": "W1", "K3": "W2", "K4": "W2", "K5": "K6", "K6": "K7", "K7": "K8", "K8": "F3",
    "R0": "R1", "R1": "R2", "R2": "R3", "R3": "F0", "W3": "SK", "SK": "F2",
    "B0": "B1", "B1": "B2", "B2": "F2",
}


# Mirror a parsed sprite horizontally.
def flip(spr):
    return [list(reversed(r)) for r in spr]


# Final, lit versions of each character sprite.
def hero_cast():
    return rim(parse(HERO_CAST), [(1, 0), (0, -1)])


def hero_idle():
    return rim(parse(HERO_IDLE), [(0, -1), (-1, 0)])


def skeleton():
    return rim(parse(SKELETON), [(-1, 0), (0, -1)])


def urchin():
    return rim(parse(URCHIN), [(-1, 0), (0, -1)])


# ---------------------------------------------------------------- canvas
class Canvas:
    """Palette-keyed pixel canvas with a per-pixel 'unlit' mask."""

    def __init__(self, w, h, fill="K0"):
        self.w, self.h = w, h
        self.px = [[fill] * w for _ in range(h)]
        self.nolight = [[False] * w for _ in range(h)]

    # Set a pixel if inside bounds.
    def set(self, x, y, k, nolight=False):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = k
            if nolight:
                self.nolight[y][x] = True

    # Read a pixel key (clamped).
    def get(self, x, y):
        return self.px[min(max(y, 0), self.h - 1)][min(max(x, 0), self.w - 1)]

    # Fill a rectangle.
    def rect(self, x0, y0, x1, y1, k, nolight=False):
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.set(x, y, k, nolight)

    # Blit a parsed sprite with ghost (translucent) pixels blended into the palette.
    def blit(self, spr, x0, y0):
        for j, row in enumerate(spr):
            for i, k in enumerate(row):
                if k is None:
                    continue
                x, y = x0 + i, y0 + j
                if not (0 <= x < self.w and 0 <= y < self.h):
                    continue
                if isinstance(k, tuple):
                    under = PAL[self.px[y][x]]
                    top = PAL[k[1]]
                    mix = tuple(int(under[c] * 0.45 + top[c] * 0.55) for c in range(3))
                    k = nearest(mix, GHOST_SET)
                self.px[y][x] = k

    # Convert to a PIL RGB image.
    def image(self):
        img = Image.new("RGB", (self.w, self.h))
        img.putdata([PAL[k] for row in self.px for k in row])
        return img


GHOST_SET = ["K1", "K2", "K3", "K4", "K5", "K6", "K7", "V0", "V1", "W1", "W2", "R0"]


# ---------------------------------------------------------------- terrain
ROOM_X0, ROOM_Y0, ROOM_X1, ROOM_Y1 = WALL, WALL, W - WALL, H - WALL
DOOR_W = 64
DOOR_TOP = (W // 2 - DOOR_W // 2, W // 2 + DOOR_W // 2)
DOOR_SIDE = (H // 2 - DOOR_W // 2, H // 2 + DOOR_W // 2)


# Draw one floor slab with bevel, mortar, and optional crack/pebble details.
def slab(cv, x0, y0, w, h, rng):
    base = rng.choice(["K3", "K3", "K3", "K4"])
    hi = "K4" if base == "K3" else "K5"
    lo = "K2" if base == "K3" else "K3"
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            lx, ly = x - x0, y - y0
            if lx == w - 1 or ly == h - 1:
                k = "K1"
            elif ly == 0 or lx == 0:
                k = hi
            elif lx == w - 2 or ly == h - 2:
                k = lo
            else:
                k = base
            cv.set(x, y, k)
    if w >= 32 and rng.random() < 0.3:
        wx, wy = x0 + rng.randint(4, w - 12), y0 + rng.randint(4, h - 8)
        for j, r in enumerate([".xxxx.", "xxxxxxx", ".xxxxx."]):
            for i, c in enumerate(r):
                if c == "x":
                    cv.set(wx + i, wy + j, lo)
    if rng.random() < 0.22:
        x, y = x0 + rng.randint(3, w - 4), y0 + rng.randint(2, h - 4)
        dx = rng.choice([-1, 1])
        for _ in range(rng.randint(6, 12)):
            if not (x0 + 1 < x < x0 + w - 2 and y0 + 1 < y < y0 + h - 2):
                break
            cv.set(x, y, "K1")
            cv.set(x + 1, y, hi if cv.get(x + 1, y) == base else cv.get(x + 1, y))
            if rng.random() < 0.55:
                y += 1
            else:
                x += dx
    if rng.random() < 0.2:
        px, py = x0 + rng.randint(3, w - 5), y0 + rng.randint(3, h - 4)
        cv.set(px, py, "K5")
        cv.set(px + 1, py, "K4")
        cv.set(px, py + 1, "K1")
        cv.set(px + 1, py + 1, "K1")


# Fill the room interior with slabs in 32px cells, sometimes split.
def floor(cv, rng):
    for cy in range(ROOM_Y0, ROOM_Y1, 32):
        for cx in range(ROOM_X0, ROOM_X1, 32):
            mode = rng.random()
            if mode < 0.45:
                slab(cv, cx, cy, 32, 32, rng)
            elif mode < 0.75:
                slab(cv, cx, cy, 32, 16, rng)
                slab(cv, cx, cy + 16, 32, 16, rng)
            elif mode < 0.92:
                slab(cv, cx, cy, 16, 32, rng)
                slab(cv, cx + 16, cy, 16, 32, rng)
            else:
                for oy in (0, 16):
                    for ox in (0, 16):
                        slab(cv, cx + ox, cy + oy, 16, 16, rng)


GREEK_KEY = [
    "11111111",
    "1rrrrrr1",
    "1r1111r1",
    "1r1rr1r1",
    "1r1r11r1",
    "1rrr1rr1",
]


# Draw the wall ring: top wall with carved front face, other walls as wall tops.
def walls(cv, rng):
    # wall tops (all sides) as large dark blocks
    for y in range(H):
        for x in range(W):
            inside = ROOM_X0 <= x < ROOM_X1 and ROOM_Y0 <= y < ROOM_Y1
            if inside:
                continue
            bx, by = x // 16, y // 16
            lx, ly = x % 16, y % 16
            if (by % 2) == 1:
                lx = (x + 8) % 16
            k = "K2" if (bx * 7 + by * 3) % 4 else "K1"
            if lx == 15 or ly == 15:
                k = "K0"
            elif ly == 0:
                k = shift(k, 1) if k == "K1" else "K3"
            cv.set(x, y, k)
    # top wall front face: cap, frieze, bricks
    for x in range(ROOM_X0 - 4, ROOM_X1 + 4):
        for y in range(8, WALL):
            if y < 10:
                k = "K4" if y == 8 else "K1"
            elif y < 16:
                gx = (x - 4) % 8
                k = GREEK_KEY[y - 10][gx]
                k = {"1": "R1", "r": "K1"}[k]
            elif y == 16:
                k = "K1"
            else:
                row = (y - 17) // 5
                ly = (y - 17) % 5
                off = 0 if row % 2 == 0 else 8
                lx = (x + off) % 16
                if ly == 4 or lx == 15:
                    k = "K1"
                elif ly == 0 or lx == 0:
                    k = "K5"
                elif ly == 3:
                    k = "K3"
                else:
                    k = "K4"
                if y >= WALL - 3:
                    k = shift(k, -1)
            cv.set(x, y, k)
    # inner lips of side and bottom walls
    for y in range(WALL, ROOM_Y1 + 2):
        cv.set(ROOM_X0 - 1, y, "K4")
        cv.set(ROOM_X0 - 2, y, "K3")
        cv.set(ROOM_X1, y, "K3")
        cv.set(ROOM_X1 + 1, y, "K2")
    for x in range(ROOM_X0 - 2, ROOM_X1 + 2):
        cv.set(x, ROOM_Y1, "K5")
        cv.set(x, ROOM_Y1 + 1, "K4")


# Carve the four doorways: glowing top, dark left/bottom, barred right.
def doors(cv):
    x0, x1 = DOOR_TOP
    y0, y1 = DOOR_SIDE
    steps = ["R0", "R0", "R1", "R1", "R2", "R3", "F0", "F1"]
    for y in range(0, WALL):
        for x in range(x0, x1):
            t = y / (WALL - 1) * (len(steps) - 1)
            i = int(t)
            if t - i > bayer(x, y) and i + 1 < len(steps):
                i += 1
            k = steps[i]
            if y % 6 == 5 and y > 6:
                k = shift(k, -1)
            cv.set(x, y, k, nolight=True)
    for (ex, ey) in [(x0 + 12, 20), (x0 + 40, 14), (x0 + 27, 24), (x0 + 50, 26), (x0 + 20, 9)]:
        cv.set(ex, ey, "F2", True)
        cv.set(ex, ey - 1, "F1", True)
    # pillars
    for side in (x0 - 6, x1):
        for y in range(0, WALL + 2):
            for i in range(6):
                k = "K6" if i == 1 else ("K5" if i < 4 else "K3")
                if i in (0, 5):
                    k = "K0"
                if y == WALL + 1:
                    k = "K0"
                cv.set(side + i, y, k)
    # dark doors (left, bottom)
    for x in range(0, WALL):
        for y in range(y0, y1):
            t = x / WALL
            k = "K0" if t < 0.55 else ("K1" if t < 0.8 else "K2")
            if x % 6 == 5:
                k = "K0"
            cv.set(x, y, k)
    for y in range(ROOM_Y1, H):
        for x in range(x0, x1):
            t = (H - 1 - y) / WALL
            k = "K0" if t < 0.55 else ("K1" if t < 0.8 else "K2")
            if (H - y) % 6 == 0:
                k = "K0"
            cv.set(x, y, k)
    # right door: dark with iron bars
    for x in range(ROOM_X1, W):
        for y in range(y0, y1):
            cv.set(x, y, "K0", True)
    for y in (y0 + 6, y1 - 9):
        for x in range(ROOM_X1, W):
            cv.set(x, y - 1, "K0", True)
            cv.set(x, y, "K6", True)
            cv.set(x, y + 1, "K5", True)
            cv.set(x, y + 2, "K4", True)
            cv.set(x, y + 3, "K0", True)
    for x in range(ROOM_X1 + 2, W - 2, 6):
        for y in range(y0, y1):
            cv.set(x - 1, y, "K0", True)
            cv.set(x, y, "K7", True)
            cv.set(x + 1, y, "K5", True)
            cv.set(x + 2, y, "K0", True)
        for (yy, k) in ((y0 + 4, "K8"), (y1 - 11, "K8")):
            cv.set(x, yy, k, True)
    lx, ly = ROOM_X1 + 2, (y0 + y1) // 2 - 5
    cv.rect(lx, ly, lx + 9, ly + 10, "K0", True)
    cv.rect(lx + 1, ly + 1, lx + 8, ly + 9, "B1", True)
    cv.rect(lx + 1, ly + 1, lx + 7, ly + 2, "B2", True)
    cv.set(lx + 4, ly + 4, "K0", True)
    cv.set(lx + 4, ly + 5, "K0", True)
    for side in (y0 - 6, y1):
        for x in range(0, WALL + 2):
            for i in range(6):
                k = "K6" if i == 1 else ("K5" if i < 4 else "K3")
                if i in (0, 5) or x == WALL + 1:
                    k = "K0"
                cv.set(x, side + i, k)
                cv.set(W - 1 - x, side + i, k)
    for side in (x0 - 6, x1):
        for y in range(ROOM_Y1, H):
            for i in range(6):
                k = "K6" if i == 1 else ("K5" if i < 4 else "K3")
                if i in (0, 5):
                    k = "K0"
                cv.set(side + i, y, k)


LAVA_BIG = [(118, 108, 30), (98, 92, 20), (138, 124, 22), (102, 128, 18), (136, 90, 16)]
LAVA_SMALL = [(372, 300, 18), (356, 296, 12), (388, 306, 13), (366, 312, 10)]


# Signed lava field: positive inside the pool, roughly px from edge.
def lava_field(circles, x, y):
    f = max(r - math.hypot(x - cx, y - cy) for cx, cy, r in circles)
    f += 1.6 * math.sin(x * 0.37 + 1.3) * math.cos(y * 0.29) + 1.0 * math.sin(x * 0.71 + y * 0.53)
    return f


# Paint a lava pool: dark rim, crust, hot lip, molten core with veins and crust plates.
def lava(cv, circles, seed):
    xs = [c[0] for c in circles]
    ys = [c[1] for c in circles]
    rmax = max(c[2] for c in circles)
    for y in range(min(ys) - rmax - 6, max(ys) + rmax + 6):
        for x in range(min(xs) - rmax - 6, max(xs) + rmax + 6):
            f = lava_field(circles, x, y)
            if f < 0:
                continue
            if f < 1.2:
                k = "K0"
            elif f < 3.6:
                k = "R0" if (math.sin(x * 0.9 + seed) + math.sin(y * 1.1)) > 1.1 else "K1"
            elif f < 4.8:
                k = "R1"
            elif f < 6.0:
                k = "R2"
            else:
                wx = x + 4 * math.sin(y * 0.21 + seed) + 2 * math.sin(y * 0.53 + x * 0.2)
                wy = y + 4 * math.sin(x * 0.17 - seed) + 2 * math.cos(x * 0.47 - y * 0.15)
                a = math.sin(wx * 0.19 + seed) + math.sin(wy * 0.23 + 0.5 * seed) + 0.7 * math.sin((wx + wy) * 0.11)
                plate = math.sin(wx * 0.27 + seed * 2) * math.sin(wy * 0.25 + seed) + 0.25 * math.sin(x * 0.6 + y * 0.4)
                k = "F0" if f < 11 else "F1"
                if abs(a) < 0.12:
                    k = "F3" if f > 10 else "F2"
                elif abs(a) < 0.32:
                    k = "F2" if f > 10 else "F1"
                elif plate > 0.7 and f > 8:
                    k = "R2" if plate < 0.8 else "R1"
                    if plate > 0.95:
                        k = "R0"
            cv.set(x, y, k, nolight=True)


# ---------------------------------------------------------------- lighting
LIGHTS = []


# Light intensity at a point from all registered sources.
def light_at(x, y):
    s = 0.0
    for L in LIGHTS:
        if L[0] == "pool":
            _, circles, rad, power = L
            d = max(0.0, -lava_field(circles, x, y))
            s += power * max(0.0, 1 - d / rad) ** 1.6
        else:
            _, lx, ly, rx, ry, power = L
            d = math.hypot((x - lx) / rx, (y - ly) / ry)
            s += power * max(0.0, 1 - d) ** 1.6
    return s


VIGNETTE_START = 0.4
VIGNETTE_POWER = 2.0


# Apply warm light and vignette to every lightable pixel using ordered dithering.
def apply_lighting(cv):
    cx, cy = W / 2, H / 2 + 10
    for y in range(H):
        for x in range(W):
            if cv.nolight[y][x]:
                continue
            l = min(light_at(x, y), 1.0) * 3.0
            vx = min(max(x, ROOM_X0 + 8), ROOM_X1 - 8)
            vy = min(max(y, ROOM_Y0 + 8), ROOM_Y1 - 8)
            v = max(abs(vx - cx) / (W / 2), abs(vy - cy) / (H / 2))
            v = max(0.0, (v - VIGNETTE_START) / (1 - VIGNETTE_START)) * VIGNETTE_POWER
            n = l - v
            lvl = math.floor(n)
            frac = n - lvl
            if frac > 0.66 or (frac > 0.33 and (x + y) % 2 == 0):
                lvl += 1
            if lvl:
                cv.px[y][x] = shift(cv.px[y][x], lvl)


# Darken an elliptical soft shadow under an object.
def drop_shadow(cv, cx, cy, rx, ry):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            d = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
            if d < 0.7:
                n = 2
            elif d < 1.0:
                n = 2 if bayer(x, y) < (1.0 - d) / 0.3 * 0.5 else 1
            elif d < 1.25:
                n = 1 if bayer(x, y) < 0.5 else 0
            else:
                n = 0
            if n and 0 <= x < W and 0 <= y < H:
                cv.px[y][x] = shift(cv.px[y][x], -n)


# Darken a band under the top wall and beside side walls (contact shadow).
def wall_shadows(cv):
    for x in range(ROOM_X0, ROOM_X1):
        for d in range(6):
            y = ROOM_Y0 + d
            if d < 3 or bayer(x, y) < (6 - d) / 6:
                cv.px[y][x] = shift(cv.px[y][x], -1)
    for y in range(ROOM_Y0, ROOM_Y1):
        for d in range(3):
            x = ROOM_X0 + d
            if d < 1 or bayer(x, y) < 0.5:
                cv.px[y][x] = shift(cv.px[y][x], -1)


# Draw a 1px line with a palette key.
def line(cv, x0, y0, x1, y1, k, dash=None):
    n = int(max(abs(x1 - x0), abs(y1 - y0)))
    for i in range(n + 1):
        t = i / max(n, 1)
        x, y = round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)
        kk = k(i) if callable(k) else k
        if kk:
            cv.set(x, y, kk)


# ---------------------------------------------------------------- scene layout
HERO_POS = (244, 168)
FIREBALL_POS = (284, 177)
SKELETON_POS = (134, 174)
SHADE_POS = (300, 54)
URCHIN_POS = (232, 270)
STATUE_POS = [(420, 82), (420, 212)]
CHEST_POS = (62, 292)
HEART_POS = (186, 252)
COIN_POS = [(330, 232), (343, 240), (104, 230)]


TELEGRAPH_GAP = 8


# Draw the telegraph from the shade's eyes to the hero: dark-backed red dashed beam.
def telegraph(cv, a, b):
    ax, ay = a
    bx, by = b
    n = int(max(abs(bx - ax), abs(by - ay)))
    for i in range(n - TELEGRAPH_GAP):
        t = i / n
        x, y = round(ax + (bx - ax) * t), round(ay + (by - ay) * t)
        if cv.get(x + 1, y) not in ("R3", "F1"):
            cv.set(x + 1, y, "R0")
        cv.set(x, y, "F1" if (i // 3) % 3 == 0 else "R3")


# Small skeleton health bar above a point.
def health_bar(cv, x, y, w, frac):
    cv.rect(x - 1, y - 1, x + w + 1, y + 4, "K0")
    cv.rect(x, y, x + w, y + 3, "R0")
    fw = round(w * frac)
    cv.rect(x, y, x + fw, y + 3, "R3")
    cv.rect(x, y, x + fw, y + 1, "F1")


# ---------------------------------------------------------------- HUD
FONT = ImageFont.truetype(FONT_PATH, 8)


# Render text with the pixel font, no antialiasing, with a 1px drop shadow.
def text(cv, x, y, s, k, shadow="K0"):
    img = Image.new("1", (len(s) * 8 + 2, 10), 0)
    ImageDraw.Draw(img).text((0, 0), s, font=FONT, fill=1)
    pix = img.load()
    for col, off in ((shadow, 1), (k, 0)):
        if col is None:
            continue
        for j in range(img.height):
            for i in range(img.width):
                if pix[i, j]:
                    cv.set(x + i + off, y + j + off, col)


# Bronze-framed dark panel.
def panel(cv, x, y, w, h):
    cv.rect(x, y, x + w, y + h, "K0")
    cv.rect(x + 1, y + 1, x + w - 1, y + h - 1, "B0")
    cv.rect(x + 1, y + 1, x + w - 1, y + 2, "B2")
    cv.rect(x + 1, y + 1, x + 2, y + h - 1, "B1")
    cv.rect(x + 2, y + 2, x + w - 2, y + h - 2, "K0")
    cv.rect(x + 3, y + 3, x + w - 3, y + h - 3, "K1")
    for (cx, cy) in ((x + 1, y + 1), (x + w - 4, y + 1), (x + 1, y + h - 4), (x + w - 4, y + h - 4)):
        cv.rect(cx, cy, cx + 3, cy + 3, "B2")
        cv.set(cx + 1, cy + 1, "F3")


# Horizontal stat bar with highlight row.
def bar(cv, x, y, w, h, frac, fill, hi, empty="K2"):
    cv.rect(x - 1, y - 1, x + w + 1, y + h + 1, "K0")
    cv.rect(x, y, x + w, y + h, empty)
    fw = round(w * frac)
    cv.rect(x, y, x + fw, y + h, fill)
    cv.rect(x, y, x + fw, y + 1, hi)


# Draw all HUD elements over the scene.
def hud(cv):
    panel(cv, 4, 4, 132, 46)
    cv.blit(parse(HEART), 10, 10)
    bar(cv, 24, 11, 56, 7, 1.0, "R2", "R3")
    text(cv, 86, 11, "13/13", "F3")
    text(cv, 10, 24, "LV 4", "F2")
    bar(cv, 46, 25, 82, 5, 0.6, "M1", "M2")
    cv.blit(parse(COIN), 11, 36)
    text(cv, 22, 36, "7", "F2")

    mx, my, mw, mh = 430, 4, 78, 60
    panel(cv, mx, my, mw, mh)
    rooms = {(0, 1): "K5", (1, 1): "K5", (2, 1): "cur", (2, 0): "K5", (1, 2): "K5", (3, 1): "boss", (2, 2): "K4"}
    links = [((0, 1), (1, 1)), ((1, 1), (2, 1)), ((2, 1), (2, 0)), ((1, 1), (1, 2)), ((2, 1), (3, 1)), ((1, 2), (2, 2))]
    cw, ch, gap = 13, 10, 4
    ox, oy = mx + 6, my + 8

    def rc(c):
        return ox + c[0] * (cw + gap), oy + c[1] * (ch + gap)
    for a, b in links:
        ax, ay = rc(a)
        bx, by = rc(b)
        cv.rect(min(ax, bx) + cw // 2 - 1, min(ay, by) + ch // 2 - 1, max(ax, bx) + cw // 2 + 1, max(ay, by) + ch // 2 + 1, "K4")
    for c, kind in rooms.items():
        x, y = rc(c)
        cv.rect(x, y, x + cw, y + ch, "K0")
        if kind == "cur":
            cv.rect(x + 1, y + 1, x + cw - 1, y + ch - 1, "F1")
            cv.rect(x + 1, y + 1, x + cw - 1, y + 2, "F3")
        elif kind == "boss":
            cv.rect(x + 1, y + 1, x + cw - 1, y + ch - 1, "R1")
            cv.rect(x + 5, y + 3, x + 8, y + 7, "R3")
        else:
            cv.rect(x + 1, y + 1, x + cw - 1, y + ch - 1, kind)
            cv.rect(x + 1, y + 1, x + cw - 1, y + 2, shift(kind, 1) if kind == "K4" else "K6")

    fx, fy = 4, 330
    panel(cv, fx, fy, 98, 50)
    for i, name in enumerate(["orange", "blue", "magenta"]):
        sx, sy = fx + 10 + i * 26, fy + 7
        sel = i == 0
        cv.rect(sx - 2, sy - 2, sx + 20, sy + 20, "F2" if sel else "K0")
        cv.rect(sx - 1, sy - 1, sx + 19, sy + 19, "F0" if sel else "K3")
        cv.rect(sx, sy, sx + 18, sy + 18, "R0" if sel else "K1")
        cv.blit(parse(FLAME_ICON, FLAMES[name]), sx + 5, sy + 3)
    text(cv, fx + 8, fy + 34, "Phlegethon", "F1")


# ---------------------------------------------------------------- build
# Build the full lit room canvas, returning (unlit background, final scene).
def build_room():
    rng = random.Random(7)
    cv = Canvas(W, H, "K1")
    walls(cv, rng)
    floor(cv, rng)
    doors(cv)
    lava(cv, LAVA_BIG, 0.0)
    lava(cv, LAVA_SMALL, 2.0)
    raw = Canvas(W, H)
    raw.px = [r[:] for r in cv.px]

    hx, hy = HERO_POS
    fx, fy = FIREBALL_POS
    LIGHTS.extend([
        ("pool", LAVA_BIG, 58, 1.0),
        ("pool", LAVA_SMALL, 42, 0.9),
        ("pt", W / 2, 26, 90, 120, 1.3),
        ("pt", fx + 10, fy + 5, 40, 30, 0.9),
        ("pt", hx + 19, hy + 13, 22, 18, 0.5),
    ])
    apply_lighting(cv)
    wall_shadows(cv)

    sx, sy = SHADE_POS
    drop_shadow(cv, hx + 10, hy + 31, 9, 3)
    drop_shadow(cv, SKELETON_POS[0] + 11, SKELETON_POS[1] + 29, 8, 3)
    drop_shadow(cv, sx + 12, sy + 36, 8, 2.5)
    drop_shadow(cv, URCHIN_POS[0] + 14, URCHIN_POS[1] + 26, 11, 3.5)
    drop_shadow(cv, CHEST_POS[0] + 12, CHEST_POS[1] + 19, 12, 3)
    drop_shadow(cv, HEART_POS[0] + 5, HEART_POS[1] + 9, 4, 1.5)
    for (cx, cy) in COIN_POS:
        drop_shadow(cv, cx + 3.5, cy + 7, 3, 1.2)
    for (stx, sty) in STATUE_POS:
        drop_shadow(cv, stx + 17, sty + 47, 15, 3)

    for (stx, sty) in STATUE_POS:
        cv.blit(parse(STATUE), stx, sty)
    cv.blit(parse(CHEST), *CHEST_POS)
    cv.blit(parse(HEART), *HEART_POS)
    for p in COIN_POS:
        cv.blit(parse(COIN), *p)

    cv.blit(skeleton(), *SKELETON_POS)
    health_bar(cv, SKELETON_POS[0] + 2, SKELETON_POS[1] - 6, 20, 2 / 3)
    cv.blit(urchin(), *URCHIN_POS)
    cv.blit(hero_cast(), hx, hy)
    cv.blit(parse(HAND_FLAME, FLAMES["orange"]), hx + 17, hy + 10)
    cv.blit(parse(SHADE), sx, sy)
    cv.blit(parse(FIREBALL, FLAMES["orange"]), fx, fy)
    telegraph(cv, (sx + 10, sy + 12), (hx + 12, hy + 6))
    hud(cv)
    return raw, cv


SHEET_BG = "K4"


# Crop a region of a canvas into a parsed sprite.
def crop(cv, x0, y0, x1, y1):
    return [cv.px[y][x0:x1] for y in range(y0, y1)]


# Lay out sprites on a 4x sheet with padding, wrapping rows.
def build_sheet(raw):
    x0, x1 = DOOR_TOP
    y0, y1 = DOOR_SIDE
    items = [
        hero_idle(), hero_cast(), skeleton(), parse(SHADE), urchin(),
        parse(STATUE), parse(CHEST), parse(HEART), parse(COIN),
        parse(FIREBALL, FLAMES["orange"]), parse(FIREBALL, FLAMES["blue"]), parse(FIREBALL, FLAMES["magenta"]),
        crop(raw, 304, 112, 336, 144), crop(raw, 64, 0, 96, 32),
        crop(raw, x0 - 8, 0, x1 + 8, 36), crop(raw, ROOM_X1 - 4, y0 - 8, W, y1 + 8),
    ]
    pad, maxw = 4, 1380 // SCALE_SHEET
    rows, cur, cw = [], [], pad
    for s in items:
        w = len(s[0])
        if cw + w + pad > maxw:
            rows.append(cur)
            cur, cw = [], pad
        cur.append(s)
        cw += w + pad
    rows.append(cur)
    sw = max(sum(len(s[0]) + pad for s in r) + pad for r in rows)
    sh = sum(max(len(s) for s in r) + pad for r in rows) + pad
    cv = Canvas(sw, sh, SHEET_BG)
    y = pad
    for r in rows:
        x = pad
        for s in r:
            cv.blit(s, x, y)
            x += len(s[0]) + pad
        y += max(len(s) for s in r) + pad
    return cv


# Render both images.
def main():
    raw, room = build_room()
    img = room.image()
    img.resize((W * SCALE_ROOM, H * SCALE_ROOM), Image.NEAREST).save(os.path.join(HERE, "room.png"))
    sheet = build_sheet(raw).image()
    sheet.resize((sheet.width * SCALE_SHEET, sheet.height * SCALE_SHEET), Image.NEAREST).save(os.path.join(HERE, "sheet.png"))
    used = {c for _, c in img.getcolors(1 << 16)}
    print("palette size", len(PAL), "colours used in room", len(used))


if __name__ == "__main__":
    main()
