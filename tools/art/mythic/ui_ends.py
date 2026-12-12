import math

from hhart.color import bayer
from hhart.noise import fbm, hash01

from .style import Canvas, shift
from .ui_paint import H, W, band, cloud_bank, light, pick, polys, stamp

DEAD_HORIZON = 288
WATERLINE = 334
MIST_RAMP = ["K0", "K1", "K2", "K3", "K4", "V0", "V1"]

CHARON_SHAPE = [(13, 0), (18, 1), (22, 4), (24, 8), (25, 14), (23, 18), (25, 21), (31, 24), (34, 27), (33, 30),
                (28, 31), (23, 30), (22, 34), (23, 44), (25, 60), (1, 60), (3, 44), (4, 30), (4, 20), (6, 9),
                (9, 3)]
HOOD_VOID = [(18, 5), (22, 8), (23.5, 14), (21, 17), (17, 15), (16, 10)]
SLEEVE_SEAM = [(21, 22), (24, 25), (29, 27)]
CHARON_GLINTS = [(20, 9), (22, 9)]
CHARON_CHIN = [(21, 14, "K6"), (22, 14, "K7"), (22, 13, "K6"), (21, 15, "K5")]


HAND = [
    ".000.",
    "07660",
    "06770",
    ".000.",
]

HAND_KEYS = {"0": "K0", "6": "K6", "7": "K7"}

LANTERN = [
    "...0...",
    "..030..",
    ".0BnB0.",
    "0nnnnB0",
    "0nYYFb0",
    "0yYYFb0",
    "0yFFFb0",
    "0BbbbB0",
    ".00000.",
]

LANTERN_KEYS = {"0": "K0", "3": "K3", "b": "B0", "B": "B1", "n": "B2", "Y": "F3", "y": "F2", "F": "F1"}

SHADE = [
    ".....0000.....",
    "....0VVVv0....",
    "...0VVVVvv0...",
    "...0VVVvvv0...",
    "....0Vvvv00...",
    "...00vvv0vv0..",
    "..0VVVVvvvvv0.",
    ".0VVVVVvvvvvv0",
    ".0VVVVvvvvvvv0",
    ".0VVVvvvvVVvv0",
    ".0VVvvvvVVVVv0",
    "0VVVvvvvvRRrv0",
    "0VVvvvvvRRRrr0",
    "0VvvvvvRRRrrr0",
]

SHADE_KEYS = {"0": "K2", "V": "V1", "v": "V0", "R": "W2", "r": "W1"}

EYE = [
    ".0000.",
    "07770.",
    "0700770",
    ".07770.",
]

LANTERN_UP = {"K0": "K1", "K1": "A0", "K2": "A0", "K3": "W1", "K4": "W2", "K5": "W2", "A0": "W1", "W1": "W2",
              "V0": "K7", "K6": "K7"}


# Starless sky: heavy mist banks at the top fading into a calm dark band, a cold glow on the horizon.
def dead_sky(cv):
    gx = 300
    for y in range(DEAD_HORIZON):
        for x in range(W):
            if y < 236:
                key = pick(["K2", "K1", "K1"], y / 160, x, y) if y < 160 else "K1"
            else:
                g = max(0.0, 1 - abs(x - gx) / 300)
                t = (y - 236) / (DEAD_HORIZON - 236)
                key = pick(["K1", "K2", "K3", "K4", "V0"], t * (0.5 + 0.55 * g), x, y)
            cv.px[y][x] = key

    def glow(x, y):
        return max(0.0, 1 - y / 120) * (0.5 + 0.5 * math.sin(x * 0.011 + 1))
    cloud_bank(cv, 24, 260, W + 60, 96, 26, 5, 12, MIST_RAMP, 1.5, 1.2, True, 1, glow, 130)
    cloud_bank(cv, 23, -60, 300, 74, 34, 7, 18, MIST_RAMP, 2.0, 1.4, True, 1, glow, 130)
    cloud_bank(cv, 21, -60, W + 60, 32, 32, 8, 20, MIST_RAMP, 2.8, 1.6, True, 1, glow, 130)


# Black crags rising from the water at both edges, framing the crossing; faint cold rim on top-left edges.
def crags(cv):
    left = [(0, 132), (10, 128), (18, 138), (26, 150), (30, 170), (38, 178), (44, 200), (52, 214), (56, 236),
            (66, 252), (70, 270), (82, 286), (96, 300), (104, 318), (100, 340), (0, 340)]
    right = [(W, 176), (500, 172), (490, 184), (484, 204), (474, 216), (470, 238), (462, 252), (456, 270),
             (446, 286), (440, 304), (446, 326), (W, 326)]
    for pts in (left, right):
        mp = polys([pts]).load()
        for y in range(120, 342):
            for x in range(W):
                if not mp[x, y]:
                    continue
                n = fbm(x * 3.0, y * 0.22, 9.0, 91, 3)
                key = "K1" if n > 0.56 else "K0"
                if not mp[x, y - 1] or not mp[x - 1, y]:
                    key = "K3" if y < 250 else "K2"
                elif not mp[x, y - 2] or not mp[x - 2, y]:
                    key = "K2" if y < 250 else "K1"
                cv.px[y][x] = key


# Lost souls: a few faint pale wisps drifting low over the far water.
def wisps(cv):
    for x, y in ((206, 296), (232, 300), (418, 298), (96, 352), (430, 360)):
        cv.set(x, y, "V1")
        cv.set(x + 1, y, "V0")
        cv.set(x - 1, y, "V0")
        cv.set(x, y - 1, "V0")
        for i in range(2, 7):
            if i % 2 == 0:
                cv.set(x - i, y + (i > 4), "K3")


# The far shore of the dead: a low jagged ridge with black poplars against the horizon glow.
def far_shore(cv):
    pts = [(0, DEAD_HORIZON + 1)]
    for x in range(0, W + 8, 8):
        h = 6 + 8 * fbm(x, 0, 40.0, 61, 3) + 6 * max(0.0, math.sin(x * 0.011 + 2.2)) ** 3
        if 220 < x < 300:
            h *= 0.5
        pts.append((x, DEAD_HORIZON - h))
    pts.append((W, DEAD_HORIZON + 1))
    trees = [(46, 22), (58, 16), (130, 18), (378, 24), (392, 18), (402, 14), (470, 20)]
    shapes = [pts]
    for tx, th in trees:
        base = DEAD_HORIZON - 8
        shapes.append([(tx - 3, base), (tx - 2, base - th * 0.5), (tx, base - th), (tx + 2, base - th * 0.5),
                       (tx + 3, base)])
    mp = polys(shapes).load()
    for y in range(DEAD_HORIZON - 40, DEAD_HORIZON + 2):
        for x in range(W):
            if mp[x, y]:
                key = "K1"
                if not mp[x, y - 1]:
                    key = "K3"
                elif y > DEAD_HORIZON - 3:
                    key = "K0"
                cv.px[y][x] = key


# The black Styx: faint horizontal ripples, brighter toward the horizon glow.
def styx(cv):
    for y in range(DEAD_HORIZON, H):
        t = (y - DEAD_HORIZON) / (H - DEAD_HORIZON)
        for x in range(W):
            key = pick(["K2", "K1", "K0", "K0"], t ** 0.6, x, y)
            period = 2 + int(t * 6)
            if (y - DEAD_HORIZON) % period == 0:
                h = hash01(x // (4 + int(t * 10)), y, 3)
                if h < 0.35 - t * 0.2:
                    key = "K3" if t < 0.2 else "K2"
            cv.px[y][x] = key


# Thick line from a to b in key k with a K0 edge on both sides (for posts, poles and the prow neck).
def stroke(cv, a, b, k, width=1, edge="K0"):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for i in range(n + 1):
        x = round(a[0] + (b[0] - a[0]) * i / n)
        y = round(a[1] + (b[1] - a[1]) * i / n)
        for dx in range(-1, width + 1):
            if edge and dx in (-1, width) and cv.get(x + dx, y) not in (k, "K3", "K4"):
                cv.set(x + dx, y, edge)
        for dx in range(width):
            cv.set(x + dx, y, k)


# Charon at (ox, oy) facing right: robed silhouette shaded cold from the upper left with a warm
# lantern rim at the front, folds, a black hood opening with two glints and a bony chin.
def charon(cv, ox, oy):
    m = polys([CHARON_SHAPE], 40, 64)
    mp = m.load()
    inside = {(x, y) for y in range(64) for x in range(40) if mp[x, y]}
    for x, y in inside:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in inside:
                cv.set(ox + x + dx, oy + y + dy, "K0")
    for x, y in inside:
        row = [px for px in range(40) if (px, y) in inside]
        left, right = row[0], row[-1]
        f = (x - left) / max(1, right - left)
        fold = y > 30 and (abs(x - (left + 7 + (y - 30) * 0.06)) < 0.6 or abs(x - (left + 14 + (y - 30) * 0.12)) < 0.6)
        key = band(["K3", "K2", "K2", "K1"], f, ox + x, oy + y, 0.4)
        if fold:
            key = "K1" if key != "K1" else "K2"
        if (x - 1, y) not in inside or (x, y - 1) not in inside:
            key = "V0" if y < 40 else "K4"
            if y < 6:
                key = "V1"
        elif (x + 1, y) not in inside and y < 34:
            key = "A0"
        cv.set(ox + x, oy + y, key)
    void = polys([HOOD_VOID], 40, 64).load()
    for y in range(64):
        for x in range(40):
            if void[x, y]:
                cv.set(ox + x, oy + y, "K0")
    for (ax, ay), (bx, by) in zip(SLEEVE_SEAM, SLEEVE_SEAM[1:]):
        stroke(cv, (ox + ax, oy + ay), (ox + bx, oy + by), "K1", 1, None)
    for x, y in CHARON_GLINTS:
        cv.set(ox + x, oy + y, "V1")
    for x, y, k in CHARON_CHIN:
        cv.set(ox + x, oy + y, k)


# Charon's ferry: long low hull with raked ends and an upswept prow, the ferryman poling at the stern,
# a seated shade amidships, a lantern on a post at the bow; returns the lantern centre.
def ferry(cv, x0=136, x1=372):
    gy = WATERLINE - 12
    span = x1 - x0

    def top(x):
        u = (x - x0) / span
        return gy - 10 * (1 - u) ** 5 - 18 * u ** 7
    hull = [(x0 + 16, WATERLINE + 2), (x0 + 7, WATERLINE - 3), (x0 + 2, gy - 3)]
    hull += [(x, top(x)) for x in range(x0, x1 + 1)]
    hull += [(x1 + 3, top(x1) + 2), (x1 + 1, gy - 6), (x1 - 6, WATERLINE - 3), (x1 - 16, WATERLINE + 2)]
    mp = polys([hull]).load()
    cx, cy = x0 + 6, gy - 48
    hand = (cx + 32, cy + 27)
    pole_bot = (x0 - 26, WATERLINE + 8)
    k = 1.32
    pole_top = (round(pole_bot[0] + (hand[0] - pole_bot[0]) * k), round(pole_bot[1] + (hand[1] - pole_bot[1]) * k))
    stroke(cv, pole_bot, pole_top, "K4", 1, None)
    charon(cv, cx, cy)
    for t in (1.0, 0.86):
        hx = round(pole_bot[0] + (hand[0] - pole_bot[0]) * t)
        hy = round(pole_bot[1] + (hand[1] - pole_bot[1]) * t)
        stamp(cv, HAND, HAND_KEYS, hx - 2, hy - 2)
    stamp(cv, SHADE, SHADE_KEYS, x0 + 104, gy - 13)
    post = x1 - 18
    stroke(cv, (post, gy - 4), (post, gy - 46), "K4", 2)
    stroke(cv, (post, gy - 46), (post + 14, gy - 46), "K4", 1)
    for y in range(gy - 34, WATERLINE + 4):
        for x in range(x0 - 4, x1 + 8):
            if not mp[x, y]:
                continue
            r = y - top(min(max(x, x0), x1))
            if r < 1 or not mp[x, y - 1]:
                key = "K5"
            elif r < 2:
                key = "K4"
            elif r < 3:
                key = "K1"
            elif y >= WATERLINE:
                key = "K0"
            else:
                key = "K3" if (y - gy) % 4 == 1 else ("K1" if (y - gy) % 4 == 3 else "K2")
                if y > WATERLINE - 3:
                    key = "K1"
            if not mp[x - 1, y] or not mp[x + 1, y]:
                key = "K0"
            cv.px[y][x] = key
    neck = [(x1 + 1, top(x1) + 1), (x1 + 5, gy - 24), (x1 + 8, gy - 31), (x1 + 8, gy - 37), (x1 + 5, gy - 40),
            (x1 + 2, gy - 39), (x1 + 1, gy - 36)]
    for (ax, ay), (bx, by) in zip(neck, neck[1:]):
        stroke(cv, (ax, ay), (bx, by), "K4", 2)
    stamp(cv, EYE, {"0": "K0", "7": "K7"}, x1 - 18, gy - 4)
    lx, ly = post + 11, gy - 45
    stamp(cv, LANTERN, LANTERN_KEYS, lx, ly)
    return lx + 3, ly + 5


# Mirror the boat region below the waterline into the water, broken into ripple rows and darkened.
def reflect(cv, x0, x1, y_top, lantern):
    for d in range(1, WATERLINE - y_top):
        y_src = WATERLINE - d
        y_dst = WATERLINE + 3 + d
        if y_dst >= H:
            break
        if d % 3 == 2:
            continue
        wob = round(1.5 * math.sin(d * 0.9))
        for x in range(x0, x1):
            k = cv.px[y_src][x]
            if k in ("F1", "F2", "F3", "B2", "B1"):
                cv.set(x + wob, y_dst, "F0" if k in ("F2", "F3") else "R2")
            elif k in ("K3", "K4", "K5", "V0") and bayer(x, y_dst) < 0.5:
                cv.set(x + wob, y_dst, "K2")
    lx, ly = lantern
    for y in range(WATERLINE + 4, min(H, WATERLINE + 46)):
        if (y - WATERLINE) % 3 == 2:
            continue
        span = 1 + (y - WATERLINE) // 10
        wob = round(2 * math.sin(y * 0.7))
        for x in range(lx - span + wob, lx + span + 1 + wob):
            fade = (y - WATERLINE) / 46
            if fade < bayer(x, y) + 0.4:
                cv.set(x, y, "F1" if fade < 0.2 and abs(x - lx - wob) < 1 else ("F0" if fade < 0.5 else "R1"))


# Low drifting mist over the water: sparse dithered pale streaks.
def water_mist(cv):
    for y in range(DEAD_HORIZON + 4, DEAD_HORIZON + 40):
        for x in range(W):
            m = fbm(x, y * 4, 40.0, 81, 3)
            if m > 0.58 and bayer(x, y) < (m - 0.58) * 3 and cv.px[y][x] in ("K0", "K1", "K2"):
                cv.px[y][x] = shift(cv.px[y][x], 1) if cv.px[y][x] != "K2" else "K3"


# The death screen: Charon's ferry crossing the black Styx toward the far shore under a starless sky.
def dead():
    cv = Canvas(W, H, "K1")
    dead_sky(cv)
    far_shore(cv)
    styx(cv)
    water_mist(cv)
    crags(cv)
    wisps(cv)
    lantern = ferry(cv)
    light(cv, lantern[0], lantern[1], 56, 34, 1.8, LANTERN_UP)
    light(cv, lantern[0], lantern[1], 12, 10, 1.6, LANTERN_UP)
    reflect(cv, 160, 380, 270, lantern)
    return cv


VIC_HORIZON = 284
STEPS_TOP = 326
SUN_X = 256
DAWN_CLOUD = ["K1", "K2", "A0", "W1", "W2", "W3", "F0", "F1"]
COL_W = 44

TIP = [
    "00.....",
    "0y00...",
    "0NNy00.",
    "0nNNNy0",
    "0nnn000",
    "000....",
]
TIP_KEYS = {"0": "K0", "y": "F3", "N": "N1", "n": "N0"}


# Dawn sky: dark violet overhead, staying dark through the text band, warming to gold at the horizon.
def dawn_sky(cv):
    for y in range(VIC_HORIZON):
        for x in range(W):
            if y < 246:
                key = pick(["K4", "K3", "K3", "K2", "K3", "K4"], y / 246, x, y)
            else:
                g = max(0.0, 1 - abs(x - SUN_X) / 340)
                t = (y - 246) / (VIC_HORIZON - 246)
                key = pick(["K4", "W1", "W2", "W3", "F0", "F1", "F2"], t * (0.55 + 0.45 * g), x, y)
            cv.px[y][x] = key

    def glow(x, y):
        return max(0.0, 1 - abs(x - SUN_X) / 320) * max(0.0, 1 - y / 130)
    cloud_bank(cv, 44, 150, 400, 104, 10, 3, 7, DAWN_CLOUD, 1.0, 1.5, True, 3, glow, 130)
    cloud_bank(cv, 43, 250, W + 60, 82, 18, 6, 13, DAWN_CLOUD, 1.0, 1.5, True, 3, glow, 130)
    cloud_bank(cv, 42, -60, 280, 64, 22, 7, 15, DAWN_CLOUD, 1.0, 1.5, True, 3, glow, 130)
    cloud_bank(cv, 41, -60, W + 60, 30, 30, 8, 18, DAWN_CLOUD, 0.8, 1.2, True, 3, glow, 130)
    for i, (y, x0, x1) in enumerate(((262, 60, 200), (268, 320, 470), (274, 150, 250))):
        for x in range(x0, x1):
            e = min(x - x0, x1 - x)
            cv.set(x, y, "F1" if e > 8 else "W3")
            if e > 4:
                cv.set(x, y + 1, "W2")


# The rising sun's cap on the horizon with a bright rim.
def sun(cv):
    r = 18
    for y in range(VIC_HORIZON - r, VIC_HORIZON):
        for x in range(SUN_X - r, SUN_X + r + 1):
            d = ((x - SUN_X) ** 2 + (y - VIC_HORIZON) ** 2) ** 0.5
            if d < r:
                cv.px[y][x] = "F3" if d < r - 2 else "F2"


# Calm sea with a glittering path of sunlight widening toward the viewer.
def dawn_sea(cv):
    for y in range(VIC_HORIZON, STEPS_TOP + 4):
        t = (y - VIC_HORIZON) / (STEPS_TOP - VIC_HORIZON)
        for x in range(W):
            key = pick(["W1", "K3", "D0", "K1"], t ** 0.7, x, y)
            spread = 10 + t * 70
            g = 1 - abs(x - SUN_X) / spread
            if (y - VIC_HORIZON) % 2 == 0 and g > 0 and hash01(x // (2 + int(t * 6)), y, 7) < 0.3 + g * 0.6:
                key = "F3" if g > 0.7 else ("F2" if g > 0.4 else "F0")
            elif (y - VIC_HORIZON) % 3 == 1 and hash01(x // 6, y, 8) < 0.15:
                key = "W2" if t < 0.5 else "K3"
            cv.px[y][x] = key
    for x in range(W):
        cv.px[VIC_HORIZON][x] = "F1" if abs(x - SUN_X) < 160 else "W3"


# Marble steps in the foreground: lit treads, shadowed risers, widening toward the viewer.
def steps(cv):
    y = STEPS_TOP
    k = 0
    while y < H:
        tread = 5 + k * 2
        riser = 4 + k
        for yy in range(y, min(H, y + tread + riser)):
            for x in range(W):
                if yy == y:
                    key = "O2" if abs(x - SUN_X) < 200 else "O1"
                elif yy < y + tread:
                    key = band(["K5", "O0", "O1"], 1 - (yy - y) / tread * 0.7 - abs(x - SUN_X) / 600, x, yy, 0.5)
                elif yy == y + tread:
                    key = "K5"
                else:
                    key = pick(["K5", "K4", "K3"], (yy - y - tread) / riser, x, yy)
                if (x * 7 + k * 31) % 97 == 0 and yy < y + tread:
                    key = "K5"
                cv.px[yy][x] = key
        y += tread + riser
        k += 1


# Fluted marble column backlit by the dawn, gold rim on the sun side, with capital and base.
def column(cv, x0, w, sun_side):
    for y in range(26, H):
        for x in range(x0, x0 + w):
            i = x - x0
            key = "K5" if (i // 4) % 2 else "K6"
            if (sun_side > 0 and i >= w - 2) or (sun_side < 0 and i <= 1):
                key = "N1" if y < STEPS_TOP else "O2"
            elif (sun_side > 0 and i >= w - 5) or (sun_side < 0 and i <= 4):
                key = "O0"
            if (sun_side > 0 and i == 0) or (sun_side < 0 and i == w - 1):
                key = "K4"
            cv.px[y][x] = key
    for y in range(14, 26):
        for x in range(x0 - 6, x0 + w + 6):
            if 0 <= x < W:
                edge = (sun_side > 0 and x >= x0 + w + 3) or (sun_side < 0 and x <= x0 - 4)
                cv.px[y][x] = "N1" if edge and y > 15 else ("O1" if y in (14, 15, 24) else ("O0" if y < 20 else "K6"))
    for y in range(0, 14):
        for x in range(W):
            cv.px[y][x] = "K4" if y < 3 else ("K5" if y < 11 else ("N0" if y == 11 else "K3"))
            if y == 6:
                cv.px[y][x] = "K4"


# Gold bar from x0 to x1 (exclusive) with its top at y: highlight row, body, shade row, black outline.
def gold_bar(cv, x0, x1, y, thick=3, jag_left=False, jag_right=False):
    rows = ["F3"] + ["N1"] * (thick - 2) + ["N0"]
    for x in range(x0 - 1, x1 + 1):
        cv.set(x, y - 1, "K0")
        cv.set(x, y + thick, "K0")
    for i, k in enumerate(rows):
        for x in range(x0, x1):
            cv.set(x, y + i, k)
        cv.set(x0 - 1 - (jag_left and i % 2), y + i, "K0")
        cv.set(x1 + (jag_right and i % 2), y + i, "K0")
    for x in range(x0, x1):
        if cv.get(x, y + thick + 1) in ("O0", "O1", "O2", "O3"):
            cv.set(x, y + thick + 1, "K5")


# Poseidon's broken trident lying on the steps: barbed three-pronged head on a snapped shaft,
# and the other half of the shaft a step higher.
def trident(cv, hx=296, hy=364):
    gold_bar(cv, hx - 96, hx, hy, 5, jag_left=True)
    for x in (hx - 6, hx - 10):
        for i in range(5):
            cv.set(x, hy + i, "B0")
    for dy in (-8, 1, 10):
        length = 50 if dy == 1 else 38
        gold_bar(cv, hx, hx + length, hy + dy, 3)
        stamp(cv, TIP, TIP_KEYS, hx + length, hy + dy - 1)
    for y in range(hy - 9, hy + 14):
        cv.set(hx - 2, y, "K0")
        cv.set(hx - 1, y, "F2" if y < hy + 2 else "N0")
        cv.set(hx, y, "N1" if y < hy + 4 else "N0")
        cv.set(hx + 1, y, "N0")
        cv.set(hx + 2, y, "K0")
    gold_bar(cv, 96, 178, 349, 4, jag_left=False, jag_right=True)


# The victory screen: dawn over a calm sea from the steps of Olympus, Poseidon's broken trident.
def victory():
    cv = Canvas(W, H, "K1")
    dawn_sky(cv)
    sun(cv)
    dawn_sea(cv)
    steps(cv)
    column(cv, 6, COL_W, 1)
    column(cv, W - 6 - COL_W, COL_W, -1)
    trident(cv)
    return cv
