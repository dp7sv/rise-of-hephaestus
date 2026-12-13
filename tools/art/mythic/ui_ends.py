import math

from hhart.noise import hash01

from .style import Canvas
from .ui_cast import CHAIN_KEYS, CHAIN_LINK, falling, hammer, hera_throne, hera_watching, striking
from .ui_paint import H, W, band, cloud_bank, light, pick, stamp

NIGHT_RAMP = ["K0", "K1", "K2", "K3", "K4", "V0", "V1", "U0", "O3"]
CLOUD_RAMP = ["K3", "K4", "V0", "V1", "U0", "O3"]
SEA_TOP = 352
CLOUD_Y = 96
HERA_X = 200
FALL_AT = (282, 262)
HAMMER_AT = (250, 300)

FLOOR_Y = 380
THRONE_X = 146
SMITH_X = 234
BACK_COLS = (96, 168, 344, 416)
BACK_COL_W = 22
GROUND = 382
BRAZIER_X = 56
COL_W = 40
HALL_RAMP = ["K0", "K1", "K2", "A0", "W1"]
FIRE_RAMP = ["R1", "R2", "F0", "F1", "F2", "F3"]
WARMABLE = {"K1", "K2", "K3", "K4", "K5", "A0", "W1"}
SPARKS = [(0, 0, "F3"), (-3, -2, "F2"), (3, -3, "F2"), (-5, 1, "F1"), (5, 0, "F1"), (-2, -6, "F1"), (2, 4, "F0"),
          (6, -6, "F0"), (-7, -4, "F0"), (1, -9, "R2"), (8, 3, "R2"), (-6, 5, "R2")]


# Moonlit glow toward the sea at (x, y): 1 low over the water on the right.
def sea_glow(x, y):
    return max(0.0, 1 - math.hypot((x - 380) / 300, (y - SEA_TOP) / 120))


# Night sky over the sea, near-black above and cold toward the horizon, with sparse stars.
def night(cv, glow, horizon):
    for y in range(horizon):
        for x in range(W):
            lvl = 0.5 + y / horizon * 1.3 + glow(x, y) ** 1.5 * 2.2
            cv.px[y][x] = band(NIGHT_RAMP, lvl / (len(NIGHT_RAMP) - 1), x, y, 0.5)
    for i in range(110):
        x, y = int(hash01(i, 5, 7) * W), int(hash01(i, 6, 7) * (horizon - 30))
        if cv.px[y][x] in ("K1", "K2"):
            cv.px[y][x] = "V1" if hash01(i, 7, 7) < 0.3 else "V0"


# The edge of Olympus at the top left: a cloud floor with a marble colonnade standing on it.
def heaven(cv):
    for i in range(7):
        x = 14 + i * 26
        for y in range(34, CLOUD_Y - 6):
            for dx, k in enumerate(("O3", "O2", "O1", "O0", "K5")):
                cv.set(x + dx, y, k)
    for y in range(24, 34):
        for x in range(4, 190):
            k = "O3" if y == 24 else ("O1" if y in (25, 30) else ("O2" if y < 30 else "O0"))
            if y in (27, 28) and (x // 4) % 2:
                k = "N1" if y == 27 else "N0"
            cv.set(x, y, k)

    def glow(x, y):
        return max(0.0, 1 - math.hypot((x - 120) / 220, (y - CLOUD_Y) / 40))
    cloud_bank(cv, 31, -60, 290, CLOUD_Y + 4, 22, 6, 14, CLOUD_RAMP, 2.4, 2.2, False, 2, glow, 110)
    cloud_bank(cv, 32, -60, 250, CLOUD_Y + 12, 10, 4, 9, CLOUD_RAMP, 1.6, 1.8, True, 1, glow, 110)


# Dark sea at the bottom, glints under the moonlit horizon and a pale line where the sky meets it.
def sea(cv):
    for y in range(SEA_TOP, H):
        t = (y - SEA_TOP) / (H - SEA_TOP)
        for x in range(W):
            key = pick(["D0", "T0", "K1"], t, x, y)
            if (y - SEA_TOP) % 2 == 1 and hash01(x // (3 + (y - SEA_TOP) // 5), y, 13) < sea_glow(x, SEA_TOP) * 0.45:
                key = "V1" if t < 0.2 else "V0"
            cv.px[y][x] = key
    for x in range(W):
        cv.px[SEA_TOP][x] = band(["K3", "V0", "V1"], sea_glow(x, SEA_TOP) * 1.6, x, SEA_TOP)


# Streaks of the god's fall trailing up behind him.
def streaks(cv, x0, y0):
    for i, (dx, n) in enumerate(((8, 26), (20, 40), (30, 18), (44, 34), (54, 22))):
        for j in range(n):
            if j % 5 != 4:
                cv.set(x0 + dx + j // 6, y0 - j, "V0" if j < n // 2 else "K3")


# The death screen: Hephaestus falling headlong toward the sea, Hera watching from the clouds of Olympus.
def dead():
    cv = Canvas(W, H, "K1")
    night(cv, sea_glow, SEA_TOP)
    heaven(cv)
    hera_watching().stand(cv, HERA_X, CLOUD_Y + 4)
    sea(cv)
    streaks(cv, FALL_AT[0] + 30, FALL_AT[1] + 30)
    falling().draw(cv, *FALL_AT)
    hammer().draw(cv, *HAMMER_AT)
    return cv


# Warm brazier light in the hall at (x, y), strongest low near the two braziers.
def hall_glow(x, y):
    return max(0.0, 1 - min(math.hypot((x - 64) / 150, (y - 330) / 110), math.hypot((x - 448) / 150, (y - 330) / 110)))


# Throne-room wall behind the scene: dark, warmed toward the floor by the braziers.
def hall(cv):
    for y in range(FLOOR_Y - 92):
        for x in range(W):
            lvl = 0.4 + y / H * 1.2 + hall_glow(x, y) * 2.4
            cv.px[y][x] = band(HALL_RAMP, lvl / (len(HALL_RAMP) - 1), x, y, 0.5)


# Marble floor in perspective rows from the wall foot to the bottom edge, lit warm near the braziers.
def floor(cv):
    top = FLOOR_Y - 92
    for y in range(top, H):
        t = (y - top) / (H - top)
        row = int(math.sqrt(t) * 8)
        for x in range(W):
            g = hall_glow(x, y)
            key = band(["K2", "K3", "K4", "W1", "W2"], 0.25 + g * 0.6 + (row % 2) * 0.1, x, y, 0.5)
            if y == top or int(math.sqrt((y + 1 - top) / (H - top)) * 8) != row:
                key = "K1"
            cv.px[y][x] = key


# Marble column at x0 rising from the floor into the frieze, lit warm on the side toward the brazier.
def column(cv, x0, w, lit_right):
    top = 22
    for y in range(top, FLOOR_Y - 92):
        for x in range(x0, x0 + w):
            i = x - x0 if lit_right else x0 + w - 1 - x
            key = "K5" if (i // 4) % 2 else "K6"
            if i >= w - 3:
                key = "W2" if hall_glow(x, y) > 0.3 else ("W1" if hall_glow(x, y) > 0.1 else "K6")
            elif i <= 1:
                key = "K3"
            cv.set(x, y, key)
    for x in range(x0 - 5, x0 + w + 5):
        for y in range(top - 6, top):
            cv.set(x, y, "O1" if y == top - 6 else ("K6" if y < top - 2 else "K5"))
        for y in range(FLOOR_Y - 98, FLOOR_Y - 92):
            cv.set(x, y, "K6" if y == FLOOR_Y - 98 else "K4")


# Frieze across the top of the hall: dark marble with a gold meander band and a row of peacock eyes.
def frieze(cv):
    for y in range(0, 18):
        for x in range(W):
            k = "K4" if y < 2 else ("K3" if y < 16 else "K1")
            if 5 <= y < 12:
                u, v = x % 12, y - 5
                k = "N1" if (v in (0, 6) or u == 0 or (v == 3 and u < 8) or (u == 8 and v >= 3)) else "K2"
            cv.px[y][x] = k


# Deep red curtain swags hanging in arcs under the frieze between the columns, fringed with gold.
def swags(cv, x0=48, x1=W - 48, n=3, top=18, depth=40):
    span = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * span
        for x in range(int(a), int(a + span) + 1):
            u = (x - a) / span
            edge = top + 6 + depth * max(0.0, math.sin(math.pi * u)) ** 0.8
            for y in range(top, int(edge) + 1):
                fold = math.sin((x - a) * 0.45 + (y - top) * 0.05 * (u - 0.5) * 8)
                lvl = 0.45 + 0.35 * fold - (y - top) / (depth * 4) + hall_glow(x, y + 200) * 0.3
                key = band(["K1", "R0", "R1", "R2"], lvl, x, y, 0.5)
                if y >= int(edge) - 1:
                    key = "N1" if (x % 3) and y == int(edge) - 1 else ("N0" if x % 3 else "K0")
                cv.set(x, y, key)
            cv.set(x, int(edge) + 1, "K0" if x % 3 == 1 else cv.get(x, int(edge) + 1))


# A bronze brazier on a tripod with its fire, standing on the floor at (cx, foot).
def brazier(cv, cx, foot):
    for i, dx in enumerate((-9, 0, 9)):
        for j in range(26):
            x = cx + round(dx * (1 - j / 34))
            cv.set(x, foot - j, "B0" if dx > 0 else "B1")
    for y in range(foot - 32, foot - 25):
        half = 12 - (y - (foot - 32)) // 2
        for x in range(cx - half, cx + half + 1):
            cv.set(x, y, "B2" if y == foot - 32 else ("B1" if x < cx + half - 2 else "B0"))
    fire(cv, cx, foot - 32, 9, 18)


# A tongue of fire rising from (cx, base), half width hw and height h, hottest low in the middle.
def fire(cv, cx, base, hw, h):
    light(cv, cx, base - h // 2, 70, 50, 1.8, only=WARMABLE)
    for y in range(base - h, base):
        t = (base - y) / h
        for x in range(cx - hw, cx + hw + 1):
            wob = 1.6 * math.sin(y * 0.7 + x * 0.3)
            half = hw * (1 - t) ** 0.8 + 0.5
            u = abs(x - cx + wob * t) / half
            if u > 1:
                continue
            heat = (1 - u) * (1 - t * 0.7) * 1.3 + 0.1
            cv.set(x, y, band(FIRE_RAMP, heat, x, y, 0.5))


# Dim colonnade along the back wall: flat columns barely lighter than the wall, so the text over it stays calm.
def back_columns(cv):
    for x0 in BACK_COLS:
        for y in range(22, FLOOR_Y - 92):
            for x in range(x0, x0 + BACK_COL_W):
                i = x - x0
                k = cv.get(x, y)
                if i in (0, BACK_COL_W - 1):
                    k = "K1"
                elif (i // 4) % 2 == 0 and k in ("K1", "K2"):
                    k = "K2" if k == "K1" else "K3"
                cv.set(x, y, k)


# A golden chain of small links from (x0, y0) to (x1, y1).
def chain(cv, x0, y0, x1, y1):
    n = int(math.hypot(x1 - x0, y1 - y0) // 3)
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / max(n, 1))
        y = round(y0 + (y1 - y0) * i / max(n, 1))
        stamp(cv, CHAIN_LINK if i % 2 == 0 else ["000", "0N0", "000"], CHAIN_KEYS, x - 1, y - 1)


# The victory screen: in Hera's throne hall, Hephaestus swings his hammer down on the golden chains that bind her.
def victory():
    cv = Canvas(W, H, "K1")
    hall(cv)
    back_columns(cv)
    floor(cv)
    column(cv, 8, COL_W, True)
    column(cv, W - 8 - COL_W, COL_W, False)
    swags(cv)
    frieze(cv)
    light(cv, 256, 200, 230, 140, 0.8, only={"K1", "K2"})
    brazier(cv, BRAZIER_X, FLOOR_Y - 2)
    brazier(cv, W - BRAZIER_X, FLOOR_Y - 2)
    throne = hera_throne()
    ty = GROUND - (throne.h - 5)
    throne.stand(cv, THRONE_X, GROUND)
    wx, wy = THRONE_X + 60, ty + 78
    chain(cv, wx, wy, THRONE_X + 75, ty + 104)
    chain(cv, wx, wy, THRONE_X + 66, ty + 84)
    striking().stand(cv, SMITH_X, GROUND, flip=True)
    sx, sy = THRONE_X + 70, ty + 92
    for dx, dy, k in SPARKS:
        cv.set(sx + dx, sy + dy, k)
    stamp(cv, CHAIN_LINK, CHAIN_KEYS, sx + 6, sy - 12)
    return cv
