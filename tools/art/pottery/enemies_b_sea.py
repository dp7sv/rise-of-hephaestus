import math

from . import enemies_b_kit as kit

BIG, SMALL = 56, 40
BIG_C, SMALL_C = 28, 20
SPINES_BIG, SPINES_SMALL = 16, 12
PLANT_LEN = ((22, 16), (24, 18))
ROLL_LEN = (15, 11)
ROLL_STEP = math.radians(15)
STAR_STEP = math.radians(18)

URCHIN_FACE = [
    ".kkkkk.",
    "kkwkwkk",
    "kkwkwkk",
    ".kkkkk.",
]

JELLY_W, JELLY_H = 32, 44
JELLY_CX = 16
JELLY_POSES = [(10, 14, 22), (12, 11, 22), (10, 14, 22), (8, 17, 22)]
JELLY_TENT = [(-8, 0.0), (-4, 1.6), (4, 3.1), (8, 4.7)]
JELLY_TENT_LEN = 16
JELLY_ARM_LEN = 11


# One spine: a slip wedge from radius r0 out to length, tapering from half-width hw to a 1 px tip.
def _spine(img, c, a, r0, length, hw):
    dx, dy = math.cos(a), math.sin(a)
    span = length - r0
    for y in range(img.height):
        for x in range(img.width):
            u = (x - c) * dx + (y - c) * dy
            if not r0 <= u <= length:
                continue
            v = abs(-(x - c) * dy + (y - c) * dx)
            t = (u - r0) / span
            if v <= hw * (1 - t) + 0.5 * t:
                kit.dot(img, x, y, "W0")


# Clay test of the planted urchin: black rim, clay band with sea dots, black ring, black face with slip eyes.
def _disc_big(img, c, soft):
    kit.disc(img, c, c, 10, "K0")
    kit.disc(img, c, c, 9, "C1")
    for i in range(8):
        x, y = kit.polar(c, c, i * math.pi / 4 + math.pi / 8, 7.4)
        kit.dot(img, round(x), round(y), "S2")
    kit.ring(img, c, c, 6, "K0")
    kit.disc(img, c, c, 5, "R1" if soft else "C1")
    if soft:
        for i in range(5):
            a = -math.pi / 2 + i * 2 * math.pi / 5
            x, y = kit.polar(c, c, a, 4)
            kit.line(img, [(c, c), (x, y)], "K0")
        kit.disc(img, c, c, 1, "K0")
        kit.dot(img, c, c, "W0")
    else:
        img.alpha_composite(kit.g(URCHIN_FACE), (c - 3, c - 2))


# Planted urchin: sixteen slip spines, long and short, extended further on frame 1.
def _plant(phase):
    img = kit.new(BIG, BIG)
    long_, short = PLANT_LEN[phase]
    for i in range(SPINES_BIG):
        a = i * 2 * math.pi / SPINES_BIG
        _spine(img, BIG_C, a, 8, long_ if i % 2 == 0 else short, 2.2 if i % 2 == 0 else 1.7)
    _disc_big(img, BIG_C, False)
    return kit.contour(img)


# Exposed urchin: spines drawn in to stubs, the soft red body showing in the open centre.
def _exposed():
    img = kit.new(BIG, BIG)
    for i in range(SPINES_BIG):
        a = i * 2 * math.pi / SPINES_BIG
        _spine(img, BIG_C, a, 10, 16 if i % 2 == 0 else 14, 1.6)
    kit.disc(img, BIG_C, BIG_C, 12, "K0")
    kit.disc(img, BIG_C, BIG_C, 11, "R1")
    _disc_big(img, BIG_C, True)
    return kit.contour(img)


# Rolling urchin: twelve spines and a five-armed star on the test, turned a step each frame.
def _roll(phase):
    img = kit.new(SMALL, SMALL)
    c = SMALL_C
    rot = phase * ROLL_STEP
    for i in range(SPINES_SMALL):
        a = rot + i * 2 * math.pi / SPINES_SMALL
        _spine(img, c, a, 6, ROLL_LEN[i % 2], 1.8 if i % 2 == 0 else 1.4)
    kit.disc(img, c, c, 7, "K0")
    kit.disc(img, c, c, 6, "C1")
    spin = -math.pi / 2 + phase * STAR_STEP
    for i in range(5):
        a = spin + i * 2 * math.pi / 5
        x, y = kit.polar(c, c, a, 4.6)
        kit.line(img, [(c, c), (x, y)], "K0")
        sx, sy = kit.polar(c, c, a + math.pi / 5, 4.2)
        kit.dot(img, round(sx), round(sy), "S2")
    kit.disc(img, c, c, 1, "K0")
    kit.dot(img, c, c, "W0")
    return kit.contour(img)


# Urchin frame for a mode: "roll" (4), "plant" (2) or "exposed" (1).
def urchin(mode, phase=0):
    if mode == "roll":
        return _roll(phase)
    if mode == "plant":
        return _plant(phase)
    return _exposed()


# Bell of the jellyfish: sea-blue dome with slip canals and a slip rim band, scalloped edge.
def _bell(img, rx, h, rim):
    top = rim - h
    for y in range(top, rim + 1):
        t = (rim - y + 0.5) / (h + 0.5)
        w = rx * math.sqrt(max(0.0, 1 - t * t))
        x0, x1 = round(JELLY_CX - w), round(JELLY_CX + w) - 1
        kit.line(img, [(x0, y), (x1, y)], "S2")
    for x in range(JELLY_CX - rx, JELLY_CX + rx):
        if (x - JELLY_CX) % 3 != 1:
            kit.dot(img, x, rim + 1, "S2")
    band = rim - 2
    for y in (band, band + 1):
        for x in range(JELLY_CX - rx, JELLY_CX + rx):
            if kit.key_at(img, x, y):
                kit.dot(img, x, y, "W0")
    for x in range(JELLY_CX - rx, JELLY_CX + rx):
        if kit.key_at(img, x, band - 1):
            kit.dot(img, x, band - 1, "K0")
        if (x - JELLY_CX) % 3 == 1 and kit.key_at(img, x, band):
            kit.dot(img, x, band, "K0")
    for dx in (-rx // 2, 0, rx // 2):
        x = JELLY_CX + dx - (0 if dx <= 0 else 1)
        y0 = top + 3 + (1 if dx else 0)
        y1 = band - 3
        if y1 - y0 >= 1:
            kit.line(img, [(x, y0), (x, y1)], "W0")


# Trailing tentacles: slip lines that sway from the rim, flared out when the bell is wide.
def _tentacles(img, rx, rim, phase):
    for off, ph in JELLY_TENT:
        side = 1 if off > 0 else -1
        sx = JELLY_CX + side * (rx - 2 if abs(off) > 5 else rx // 2) - (1 if side > 0 else 0)
        flare = (rx - 10) * side * 0.4
        pts = []
        for j in range(JELLY_TENT_LEN + 10 - rx):
            sway = math.sin(j * 2 * math.pi / 12 - phase * math.pi / 2 + ph) * (1.2 if abs(off) > 5 else 0.7)
            pts.append((sx + round(sway + flare * j / JELLY_TENT_LEN), rim + 2 + j))
        kit.line(img, pts, "W0")


# Oral arms under the bell: two sea-blue ribbons that ripple.
def _arms(img, rim, phase):
    for sx in (JELLY_CX - 2, JELLY_CX + 1):
        for j in range(JELLY_ARM_LEN):
            wave = round(math.sin(j * 2 * math.pi / 8 - phase * math.pi / 2 + sx) * 0.8)
            kit.line(img, [(sx + wave, rim + 2 + j), (sx + wave + 1, rim + 2 + j)], "S2")


# Jellyfish pulse frame: neutral, squashed wide, neutral, stretched tall.
def jelly(phase):
    rx, h, rim = JELLY_POSES[phase]
    img = kit.new(JELLY_W, JELLY_H)
    _tentacles(img, rx, rim, phase)
    _arms(img, rim, phase)
    _bell(img, rx, h, rim)
    return kit.contour(img)
