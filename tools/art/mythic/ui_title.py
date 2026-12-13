import math

from hhart.color import bayer
from hhart.noise import fbm, hash01

from .style import Canvas
from .ui_cast import dionysus, rider, satyr
from .ui_letters import letter_line, line_width
from .ui_paint import COLD_UP, H, W, band, cloud_bank, light, pick, polys

LINE1_Y = 12
LINE2_Y = 64
HORIZON = 214
ROAD_Y = 266
CALM_TOP = 270
PEAK = (448, 112)
GLOW = (70, 214)
NIGHT_RAMP = ["K0", "K1", "K2", "K3", "K4", "V0", "V1", "U0", "O3"]
EMBER_RAMP = ["K1", "R0", "W1", "R1", "W2", "R2", "W3", "F0"]
SNOW = ["K5", "O0", "O1", "O2", "O3"]
WARMABLE = {"K0", "K1", "K2", "K3", "K4", "R0", "W1", "W2", "A0", "E0", "E1"}
STAR_SKY = {"K1", "K2"}
SATYR_X, RIDER_X, DIONYSUS_X = 92, 162, 278


# Moonlight on Olympus at (x, y): 1 at the peak, falling to 0 a long way off.
def moon(x, y):
    return max(0.0, 1 - math.hypot((x - PEAK[0]) / 220, (y - PEAK[1]) / 150))


# Forge glow from Lemnos far below on the left horizon at (x, y): 1 at its heart, broken up by drifting smoke.
def forge(x, y):
    d = math.hypot((x - GLOW[0]) / 170, (y - GLOW[1]) / 52)
    return max(0.0, 1 - d - (fbm(x, y * 2.5, 18.0, 23, 3) - 0.5) * 0.5 * (y < GLOW[1]))


# Night sky: near-black at the top, cold toward Olympus, warmed low on the left by the forge, with sparse stars.
def sky(cv):
    for y in range(HORIZON + 1):
        for x in range(W):
            lvl = 0.6 + y / HORIZON * 1.4 + moon(x, y) ** 1.6 * 2.6
            key = band(NIGHT_RAMP, lvl / (len(NIGHT_RAMP) - 1), x, y, 0.5)
            f = forge(x, y) ** 1.3
            if f > 0.05:
                key = band(EMBER_RAMP, f * 0.8, x, y, 0.6) if f > 0.25 else (key if f < bayer(x, y) * 0.5 else "R0")
            cv.px[y][x] = key
    for i in range(140):
        x, y = int(hash01(i, 1, 3) * W), int(hash01(i, 2, 3) ** 1.4 * (HORIZON - 40))
        if cv.px[y][x] in STAR_SKY and forge(x, y) < 0.1:
            cv.px[y][x] = "V1" if hash01(i, 3, 3) < 0.25 else "V0"
            if hash01(i, 4, 3) < 0.08:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    cv.set(x + dx, y + dy, "V0")
                cv.px[y][x] = "U0"


# Smoke rising from the forge on Lemnos, leaning right on the wind, lit red from below.
def smoke(cv):
    gx, gy = GLOW
    for y in range(60, HORIZON - 12):
        t = (HORIZON - 12 - y) / (HORIZON - 72)
        cx = gx + 2 + t * t * 70 + 6 * math.sin(y * 0.08)
        half = 3 + t * 22
        for x in range(int(cx - half - 2), int(cx + half + 3)):
            u = abs(x - cx) / half
            n = fbm(x, y * 1.5, 9.0, 61, 3)
            if u + (n - 0.5) * 0.9 > 1.0:
                continue
            heat = (1 - t) ** 2.2 * (1.1 - u * 0.5)
            key = band(["K1", "K2", "A0", "R0", "W1", "R1"], heat + (n - 0.5) * 0.25, x, y, 0.5)
            if t > 0.75 and key == "K1":
                continue
            cv.set(x, y, key)


# Crescent moon high on the right, the source of Olympus' pale light.
def crescent(cv, cx=484, cy=36, r=9):
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            d2 = math.hypot(x + 0.5 - cx + 4, y + 0.5 - cy + 3)
            if d <= r and d2 > r - 1:
                cv.set(x, y, "O3" if d < r - 1.5 else "U0")
    light(cv, cx, cy, 40, 40, 1.2, table=COLD_UP, only=STAR_SKY | {"K3"})


# Olympus: a snow-pale peak far above on the right with its temple, caught by the moon, clouds about its foot.
def olympus(cv):
    px, py = PEAK
    crag = [(px - 150, HORIZON), (px - 110, 190), (px - 80, 168), (px - 52, 146), (px - 34, 128), (px - 20, py + 8),
            (px + 18, py + 8), (px + 30, 124), (px + 46, 136), (W + 10, 150), (W + 10, HORIZON)]
    mp = polys([crag]).load()
    for y in range(py, HORIZON + 1):
        for x in range(px - 152, W):
            if not mp[x, y]:
                continue
            ridge = px - 4 + (y - py) * 0.55 + 6 * math.sin(y * 0.21)
            lit = x < ridge
            n = fbm(x, y * 2, 7.0, 31, 2)
            lvl = (3.4 if lit else 1.7) - (y - py) / 34 + (n - 0.5) * 1.4
            cv.px[y][x] = band(SNOW, lvl / 4, x, y, 0.4)
    temple(cv, px, py + 7)
    cloud_bank(cv, 12, px - 190, W + 40, 186, 14, 5, 12, NIGHT_RAMP, 3.0, 2.4, False, 2, moon, HORIZON + 1)
    cloud_bank(cv, 13, px - 120, W + 40, 158, 10, 4, 9, NIGHT_RAMP, 3.6, 2.6, False, 2, moon, HORIZON + 1)


# Small temple of pale columns centred on cx with its step at base_y.
def temple(cv, cx, base_y):
    half = 12
    for x in range(cx - half - 2, cx + half + 3):
        cv.set(x, base_y, "O1")
        cv.set(x, base_y - 1, "O3")
    for i in range(6):
        x = cx - half + i * 5
        for y in range(base_y - 11, base_y - 1):
            cv.set(x, y, "O3")
            cv.set(x + 1, y, "O1")
    for x in range(cx - half - 2, cx + half + 3):
        cv.set(x, base_y - 13, "O3")
        cv.set(x, base_y - 12, "O1")
    for y in range(base_y - 18, base_y - 13):
        w = (y - (base_y - 18)) * 3
        for x in range(cx - w, cx + w + 1):
            cv.set(x, y, "O3" if x <= cx - w + 1 else ("O1" if x > cx else "O2"))


# Lemnos far below on the left: a dark island on the sea line with the forge's mouth burning in it.
def lemnos(cv):
    gx, gy = GLOW
    for y in range(HORIZON - 2, HORIZON + 14):
        for x in range(0, 230):
            if y >= HORIZON:
                cv.px[y][x] = pick(["R0", "K1", "K0"], (y - HORIZON) / 14 + abs(x - gx) / 260, x, y)
                if (y - HORIZON) % 2 == 0 and hash01(x // 4, y, 2) < forge(x, gy) * 0.5:
                    cv.px[y][x] = "R1" if abs(x - gx) > 14 else "F0"
    island = [(gx - 44, HORIZON + 1), (gx - 30, HORIZON - 6), (gx - 12, HORIZON - 12), (gx - 2, HORIZON - 15),
              (gx + 10, HORIZON - 10), (gx + 26, HORIZON - 6), (gx + 46, HORIZON + 1)]
    mp = polys([island]).load()
    for y in range(HORIZON - 16, HORIZON + 2):
        for x in range(gx - 46, gx + 48):
            if mp[x, y]:
                cv.px[y][x] = "K0" if mp[x, y - 1] else "R0"
    for dx, dy, k in ((0, -12, "F1"), (1, -12, "F2"), (0, -11, "F0"), (1, -11, "F1"), (-1, -11, "R2"),
                      (0, -13, "F0"), (2, -11, "R2")):
        cv.set(gx + dx, HORIZON + dy, k)


# Mountain shoulder the road climbs: dark rock from the left foot to the right, its crest warm-rimmed on the left.
def mountain(cv):
    top = [(0, 236), (60, 230), (120, 222), (170, 214), (210, 206), (250, 200), (300, 196), (340, 188),
           (380, 182), (420, 176), (470, 172), (W + 10, 168)]
    mp = polys([top + [(W + 10, H), (0, H)]]).load()
    for y in range(160, H):
        for x in range(W):
            if not mp[x, y]:
                continue
            n = fbm(x * 0.8, y * 1.6, 14.0, 57, 3)
            key = "K2" if n > 0.58 else "K1"
            if y > ROAD_Y:
                key = "K1" if (n > 0.6 and bayer(x, y) < 0.6 - (y - ROAD_Y) / 160) else "K0"
            if not mp[x, y - 1]:
                key = "W1" if forge(x, y) > 0.2 else "K3"
            elif not mp[x, y - 2]:
                key = "K3" if forge(x, y) > 0.15 else "K2"
            cv.px[y][x] = key
    switchbacks(cv)
    road(cv)


# The road zigzagging up the mountain toward Olympus as a faint pale track.
def switchbacks(cv):
    legs = [(330, 252), (470, 226), (372, 212), (486, 190)]
    pts = [(250, ROAD_Y - 6)] + legs
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)))
        for i in range(n + 1):
            x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
            if cv.get(x, y) in ("K1", "K2") and (x + y) % 3:
                cv.set(x, y, "K3")


# The ledge of road the procession walks on, lit from the left by the forge glow.
def road(cv):
    for x in range(W):
        y0 = ROAD_Y - 6 + int(2 * math.sin(x * 0.03))
        for y in range(y0, ROAD_Y + 4):
            t = (y - y0) / (ROAD_Y + 4 - y0)
            key = "K3" if y == y0 else pick(["K2", "K2", "K1"], t, x, y)
            if y == y0 and forge(x, y) > 0.1:
                key = "W1"
            if hash01(x // 3, y, 41) < 0.06 and y > y0:
                key = "K3"
            cv.px[y][x] = key
        cv.px[ROAD_Y + 4][x] = "K0"


# Warm light from the forge thrown on the road around the figures.
def firelight(cv):
    light(cv, 150, ROAD_Y - 4, 190, 16, 1.6, only=WARMABLE, y_min=ROAD_Y - 8, y_max=ROAD_Y + 4)


# The title screen: the Return of Hephaestus, riding up the mountain road at night toward far Olympus.
def title():
    cv = Canvas(W, H, "K0")
    sky(cv)
    crescent(cv)
    smoke(cv)
    olympus(cv)
    lemnos(cv)
    mountain(cv)
    firelight(cv)
    satyr().draw(cv, SATYR_X, ROAD_Y - 99)
    rider().draw(cv, RIDER_X, ROAD_Y - 99)
    dionysus().draw(cv, DIONYSUS_X, ROAD_Y - 99)
    for text, y in (("THE RISE OF", LINE1_Y), ("HEPHAESTUS", LINE2_Y)):
        letter_line(cv, text, (W - line_width(text)) // 2, y)
    return cv
