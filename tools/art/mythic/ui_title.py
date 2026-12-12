import math

from hhart.color import bayer
from hhart.noise import fbm, hash01

from .style import Canvas
from .ui_letters import CAP, letter_line, line_width, rule
from .ui_paint import COLD_UP, H, W, band, cloud_bank, light, lift, pick, polys, stamp

LINE1_Y = 18
LINE2_Y = 74
HORIZON = 194
SHORE = 222
CALM_TOP = 250
BREAK = (404, 150)
FOOT = (88, 236)
SKY_RAMP = ["K1", "K2", "K3", "K4", "V0", "V1", "U0", "O3"]


# Openness of the sky at (x, y): 1 at the heart of the cloud break, 0 far from it.
def openness(x, y, rx=175.0, ry=105.0):
    bx, by = BREAK
    return max(0.0, 1 - math.hypot((x - bx) / rx, (y - by) / ry))


# Sky key for a light level (0 dark .. 7 brightest) at (x, y), dithered between levels.
def sky_key(level, x, y):
    return band(SKY_RAMP, level / (len(SKY_RAMP) - 1), x, y, 0.45)


# Background sky: dark storm grey brightening, unevenly, into the pale light of the cloud break.
def backdrop(cv):
    for y in range(HORIZON + 1):
        for x in range(W):
            o = openness(x, y, 140, 92)
            o = max(0.0, o + (fbm(x, y * 2, 30.0, 17, 3) - 0.5) * 0.5 * (o > 0))
            lvl = 1.0 + y / HORIZON * 1.6 + min(1.0, o * 1.3) ** 1.5 * 6.0
            cv.px[y][x] = sky_key(min(lvl, 7), x, y)


# Cloud bank for the title sky, lit by the cloud break.
def bank(cv, seed, x0, x1, y_base, depth, rmin, rmax, base=1.0, gain=4.5, hang=False, lining=2):
    cloud_bank(cv, seed, x0, x1, y_base, depth, rmin, rmax, SKY_RAMP, base, gain, hang, lining, openness, HORIZON + 1)


# Storm clouds: a dark ceiling hanging from the top, banks stacked toward the horizon, thin far banks.
def clouds(cv):
    bank(cv, 8, -60, 250, 98, 40, 8, 20, base=1.0, gain=2.6, hang=True, lining=1)
    bank(cv, 13, 220, 320, 92, 30, 6, 13, base=1.2, gain=3.0, hang=True, lining=2)
    bank(cv, 14, 440, W + 60, 70, 30, 6, 14, base=1.2, gain=3.0, hang=True, lining=2)
    bank(cv, 9, -60, 330, 52, 46, 10, 22, base=0.6, gain=2.4, hang=True, lining=1)
    bank(cv, 10, 300, W + 40, 40, 30, 8, 18, base=0.8, gain=3.0, hang=True, lining=2)
    bank(cv, 11, -60, W + 60, 18, 24, 8, 18, base=0.2, gain=1.5, hang=True, lining=1)
    bank(cv, 6, -60, 180, 160, 14, 6, 15, base=1.2, gain=3.0)
    bank(cv, 7, 470, W + 60, 140, 22, 6, 14, base=1.8, gain=3.5)
    bank(cv, 4, 60, 290, 180, 10, 4, 10, base=1.6, gain=3.0)
    bank(cv, 5, 300, W + 60, 184, 8, 4, 10, base=2.0, gain=4.0)
    bank(cv, 3, -60, W + 60, HORIZON - 3, 4, 2, 5, base=2.0, gain=3.0, lining=1)


# Olympus: a pale crag rising from the clouds in the break, crowned with a columned temple.
def olympus(cv):
    bx = BREAK[0]
    base_y = 167
    crag = [(bx - 70, HORIZON), (bx - 52, 186), (bx - 40, 178), (bx - 34, 172), (bx - 30, base_y + 2),
            (bx + 32, base_y + 2), (bx + 38, 175), (bx + 50, 181), (bx + 62, 188), (bx + 80, HORIZON)]
    mp = polys([crag]).load()
    for y in range(base_y, HORIZON + 1):
        for x in range(bx - 80, min(W, bx + 82)):
            if not mp[x, y]:
                continue
            ridge = bx - 6 + (y - base_y) * 0.3 + 4 * math.sin(y * 0.5)
            lit = x < ridge
            n = fbm(x, y * 2, 6.0, 31, 2)
            lvl = (3.6 if lit else 1.6) - (y - base_y) / 14 + (n - 0.5) * 1.6
            cv.px[y][x] = band(["K6", "O0", "O1", "O2", "O3"], lvl / 4, x, y, 0.4)
    temple(cv, bx, base_y)
    bank(cv, 12, bx - 120, bx + 110, HORIZON - 8, 10, 4, 9, base=3.0, gain=2.0, lining=2)


# Small Doric temple centred on cx with its stylobate top at base_y.
def temple(cv, cx, base_y):
    half = 30
    for i, (k_top, k_face) in enumerate((("O3", "O1"), ("O2", "O0"), ("O2", "O0"))):
        y = base_y - i * 2
        inset = i * 2
        for x in range(cx - half - 3 + inset, cx + half + 4 - inset):
            cv.set(x, y - 1, k_top)
            cv.set(x, y, k_face)
    col_top = base_y - 28
    col_bot = base_y - 5
    for i in range(8):
        x = cx - half + 1 + i * 8
        for y in range(col_top, col_bot + 1):
            cv.set(x, y, "O3")
            cv.set(x + 1, y, "O2")
            cv.set(x + 2, y, "O1")
            cv.set(x + 3, y, "O0")
        cv.set(x - 1, col_top, "O2")
        cv.set(x + 4, col_top, "O0")
        for y in range(col_top + 1, col_bot + 1):
            for gx in range(x + 4, x + 8):
                if i < 7 and cv.get(gx, y) not in ("O3", "O2", "O1", "O0"):
                    cv.set(gx, y, "V1" if y < col_top + 6 else "U0")
    ent = col_top - 5
    for x in range(cx - half - 2, cx + half + 3):
        cv.set(x, ent, "O3")
        cv.set(x, ent + 1, "O2")
        cv.set(x, ent + 2, "O1" if (x - cx) % 4 else "O0")
        cv.set(x, ent + 3, "O1" if (x - cx) % 4 else "O0")
        cv.set(x, ent + 4, "O0")
    peak = ent - 11
    for y in range(peak, ent):
        w = (y - peak) * (half + 2) // 11
        for x in range(cx - w, cx + w + 1):
            k = "O1" if x < cx else "O0"
            if x <= cx - w + 1 or y == ent - 1:
                k = "O3"
            elif x >= cx + w - 1:
                k = "O2"
            cv.set(x, y, k)
    cv.set(cx, peak - 1, "O3")


# Glints on the dark sea under the break and a calm gradient from the horizon to the shore.
def sea(cv):
    bx = BREAK[0]
    for y in range(HORIZON, SHORE + 8):
        t = (y - HORIZON) / (SHORE - HORIZON)
        for x in range(W):
            key = pick(["K2", "T0", "D0", "K1"], t, x, y)
            spread = 60 + (y - HORIZON) * 3
            g = 1 - abs(x - bx + (y - HORIZON) * 0.8) / spread
            if g > 0 and (y - HORIZON) % 2 == 1:
                h = hash01(x // (3 + (y - HORIZON) // 6), y, 5)
                if h < g * 0.7:
                    key = "U0" if g > 0.6 and y < HORIZON + 6 else ("V1" if g > 0.4 else "V0")
            cv.px[y][x] = key
    for x in range(W):
        cv.px[HORIZON][x] = band(["K3", "K4", "V0", "V1"], openness(x, HORIZON - 30) * 2.5, x, HORIZON)


# Dark rocky headland running into the sea from the right edge, its top caught by the cold light.
def headland(cv):
    shapes = [[(W, 197), (500, 196), (490, 199), (476, 201), (462, 206), (450, 212), (436, 216), (424, 220),
               (414, SHORE + 2), (W, SHORE + 2)],
              [(398, 214), (401, 209), (405, 208), (408, 212), (410, 216), (396, 216)]]
    mp = polys(shapes).load()
    for y in range(HORIZON, SHORE + 3):
        for x in range(380, W):
            if not mp[x, y]:
                continue
            key = "K1" if bayer(x, y) < 0.5 + (x - 420) / 200 else "K2"
            if not mp[x, y - 1]:
                key = "V0" if x < 470 else "K4"
            elif not mp[x - 1, y]:
                key = "K3"
            cv.px[y][x] = key


RIVER = [(330, SHORE - 3), (332, SHORE + 1), (348, 227), (326, 232), (270, 236), (240, 241), (262, 247),
         (304, 251), (286, 256), (210, 260), (140, 264), (100, 268)]
FORESHORTEN = 2.6


# Points every ~1 px along a Catmull-Rom spline through the RIVER control points.
def river_path():
    pts = [RIVER[0]] + RIVER + [RIVER[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        n = int(math.hypot(p2[0] - p1[0], p2[1] - p1[1])) + 1
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)))
    return out


# River half width (in screen x units) at row y: wider toward the viewer.
def river_half(y):
    return 1.0 + max(0.0, (y - SHORE) / 44) ** 1.3 * 12.0


# Paint the river of fire: per pixel, foreshortened distance to the path against its half width,
# molten core, dark crust banks and a warm glow on the land around it.
def river(cv):
    path = river_path()
    xs = [p[0] for p in path]
    ys = [p[1] for p in path]
    for y in range(int(min(ys)) - 6, int(max(ys)) + 8):
        near = [p for p in path if abs(p[1] - y) < 8]
        if not near:
            continue
        for x in range(max(0, int(min(xs)) - 20), min(W, int(max(xs)) + 20)):
            best = None
            for px, py in near:
                d = math.hypot(x - px, (y - py) * FORESHORTEN)
                if best is None or d < best[0]:
                    best = (d, py)
            d, py = best
            half = river_half(py)
            glow_w = half + 5 + half * 1.2
            if d > glow_w:
                continue
            if d > half:
                f = 1 - (d - half) / (glow_w - half)
                if f > bayer(x, y) and y >= SHORE:
                    cv.px[y][x] = lift(cv.px[y][x], 1 + (f > 0.6))
                continue
            u = d / half
            wv = math.sin(x * 0.35 + y * 0.8) + math.sin(y * 0.31 - x * 0.17)
            heat = (1 - u * u) * 1.05 + 0.1 * wv
            key = band(["R0", "R1", "R2", "F0", "F1", "F2", "F3"], heat, x, y, 0.6)
            if u > 0.84 and half > 2.5:
                key = "R0"
            cv.px[y][x] = key


# Dark plain from the shore down with faint strata, and the river of fire winding through it to the sea.
def land(cv):
    for y in range(SHORE, H):
        for x in range(W):
            wob = 2 * math.sin(x * 0.045) + 1.5 * math.sin(x * 0.13 + 1)
            if y < SHORE + wob:
                continue
            t = (y - SHORE) / (H - SHORE)
            n = fbm(x * 0.5, y * 3, 20.0, 41, 3)
            key = "K2" if t < 0.12 else "K1"
            if n > 0.6 - t * 0.2 and y < CALM_TOP:
                key = "K2" if t > 0.12 else "K3"
            if y >= CALM_TOP:
                key = "K1" if (n > 0.58 and y < CALM_TOP + 40) else ("K1" if bayer(x, y) < 0.5 - t else "K0")
            cv.px[y][x] = key
    river(cv)
    mx = RIVER[0][0]
    light(cv, mx, SHORE - 2, 34, 8, 1.6, y_max=SHORE + 2)
    for y in range(SHORE - 6, SHORE):
        for x in range(int(mx) - 14, int(mx) + 15):
            if (y % 2 == 0) and hash01(x // 2, y, 9) < 0.5 - abs(x - mx) / 30:
                cv.set(x, y, "F0" if abs(x - mx) < 6 else "R2")


# Foreground cliff silhouette in the lower left with a flame-lit top edge; returns its mask.
def cliff(cv):
    fx, fy = FOOT
    pts = [(0, 212), (18, 210), (34, 216), (52, 222), (fx - 14, fy - 1), (fx + 12, fy), (fx + 22, fy + 3),
           (fx + 28, fy + 12), (fx + 34, fy + 26), (fx + 36, 284), (fx + 44, 304), (fx + 46, 330),
           (fx + 52, H), (0, H)]
    mp = polys([pts]).load()
    for y in range(200, H):
        for x in range(0, fx + 60):
            if not mp[x, y]:
                continue
            n = fbm(x * 2.0, y * 0.35, 8.0, 77, 3)
            key = "K1" if n > 0.56 and y < 300 and bayer(x, y) < 1.2 - (y - 230) / 70 else "K0"
            if not mp[x, y - 1]:
                key = "K3"
            elif not mp[x, y - 2] or not mp[x + 1, y]:
                key = "K2" if y < 300 else "K1"
            cv.px[y][x] = key


HERO = [
    "..........0YY0..",
    ".........0sss0..",
    ".........0sSS0..",
    ".........0nBb0..",
    "....0000.0sSS0..",
    "...011110.0sS0..",
    "..01121110.0sS0.",
    "..01211110.0SS0.",
    "..01111110.0sS0.",
    "..00111100.0sS0.",
    "...0S11S0..0sS0.",
    "....0SS0..0sS0..",
    "..00eEEe000sS0..",
    ".0SeEEEeeeeeS0..",
    ".0sSeEEeeeeRR0..",
    ".0sSeEEeeeeR0...",
    ".0sS0eEeeeR0....",
    ".0SS0eeeeRR0....",
    ".0bB0nnnnBBb0...",
    ".0sS0eEeeeRr0...",
    "..00eEEeeeRRr0..",
    "..0eEEeeeeRRRr0.",
    "..0rRRRRRRRRrr0.",
    "...00sS00sS00...",
    "....0sS00sS0....",
    "....0nB00nB0....",
    "....0nB00nB0....",
    "....0nB00Bb0....",
    "....0BB00Bb0....",
    "....0bb00bb0....",
    "....0000.0000...",
]

HERO_KEYS = {
    "0": "K0", "1": "K1", "2": "K3", "s": "SK", "S": "W3", "e": "R2", "E": "R3", "R": "R1", "r": "R0",
    "n": "B2", "B": "B1", "b": "B0", "Y": "F2",
}

FLAME = [
    "....0....",
    "...030...",
    "...0430..",
    "..03430..",
    ".034430.0",
    ".0345430.",
    "03455430.",
    "03455543.",
    "03455540.",
    ".034430..",
    "..0000...",
]

FLAME_KEYS = {"0": "R2", "3": "F0", "4": "F1", "5": "F2", "6": "F3"}
WARMABLE = {"K0", "K1", "K2", "K3", "K4", "R0", "W1", "W2"}
RIM_KEYS = {"s": "F2", "S": "SK", "e": "R3", "E": "F0", "n": "F2", "B": "B2", "1": "K3"}


# The hero seen from behind on the cliff edge, flame raised in his right hand, with its glow.
def hero(cv):
    fx, fy = FOOT
    x0, y0 = fx - 8, fy - len(HERO)
    light(cv, x0 + 12, y0 - 4, 44, 30, 2.4, only=WARMABLE)
    stamp(cv, HERO, HERO_KEYS, x0, y0)
    stamp(cv, FLAME, FLAME_KEYS, x0 + 8, y0 - 10)
    for j, row in enumerate(HERO):
        for i, c in enumerate(row):
            if c in RIM_KEYS and j < 22 and row[i + 1:i + 2] in ("0", ".", ""):
                cv.set(x0 + i, y0 + j, RIM_KEYS[c])


# The title screen: hero on the cliff, river of fire to a dark sea, Olympus in the storm break, lettering.
def title():
    cv = Canvas(W, H, "K1")
    backdrop(cv)
    clouds(cv)
    olympus(cv)
    sea(cv)
    headland(cv)
    land(cv)
    cliff(cv)
    hero(cv)
    w1, w2 = line_width("HELL OR"), line_width("HIGHWATER")
    x1, x2 = (W - w1) // 2, (W - w2) // 2
    letter_line(cv, "HELL OR", x1, LINE1_Y)
    letter_line(cv, "HIGHWATER", x2, LINE2_Y)
    ry = LINE1_Y + CAP // 2
    rule(cv, x2, x1 - 14, ry, 1)
    rule(cv, x1 + w1 + 16, x2 + w2 + 2, ry, -1)
    return cv
