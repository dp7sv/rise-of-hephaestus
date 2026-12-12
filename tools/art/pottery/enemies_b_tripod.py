import math

from . import enemies_b_kit as kit

PLANT = {
    "size": 56, "cx": 28, "rim": 15, "rx": 13, "ry": 14, "ring_r": 5, "ring_dx": 8, "ring_y": 8,
    "core": (28, 24), "core_r": 4, "band": 2,
    "legs": [((20, 26), (10, 45)), ((36, 26), (46, 45)), ((28, 29), (28, 47))],
}
ROLL = {
    "size": 40, "cx": 20, "rim": 12, "rx": 10, "ry": 11, "ring_r": 3, "ring_dx": 6, "ring_y": 7,
    "core": (20, 19), "core_r": 3, "band": 1,
    "legs": [((14, 20), (11, 32)), ((25, 20), (28, 32)), ((20, 23), (20, 34))],
}
WHEEL_R = 3
BOLT_ANGLES = (-152, -28, 180, 0, 152, 28)
BOLT_REACH = (21, 24)
BOLT_FROM = (28, 20)
VENT_XS = (-7, 0, 7)
SMOKE_AT = [(28, -1), (16, 0), (23, 5)]
SAG = 5

SMOKE = [
    "...kkkk...",
    "..keeeek..",
    ".keekkeek.",
    "keekeekeek",
    "kekekkekek",
    "kekeeekek.",
    ".kekkkek..",
    "..keeek...",
    "...kkk....",
]


# Pixels of the cauldron: lip band across the rim and a half-ellipse bowl under it.
def _bowl(img, p, oy):
    cx, rim, rx, ry = p["cx"], p["rim"] + oy, p["rx"], p["ry"]
    for y in range(rim, rim + ry + 1):
        t = (y - rim + 0.5) / (ry + 0.5)
        w = rx * math.sqrt(max(0.0, 1 - t * t))
        kit.line(img, [(round(cx - w), y), (round(cx + w), y)], "C2")
    kit.line(img, [(cx - rx - 1, rim - 2), (cx + rx + 1, rim - 2)], "C2")
    kit.line(img, [(cx - rx - 1, rim - 1), (cx + rx + 1, rim - 1)], "K0")
    kit.line(img, [(cx - rx, rim + 1), (cx + rx, rim + 1)], "K0")
    band = p["band"]
    for x in range(cx - rx + 1, cx + rx, 2):
        for y in range(rim + 2, rim + 2 + band):
            if kit.key_at(img, x, y) == "C2":
                kit.dot(img, x, y, "K0")
    kit.line(img, [(cx - rx + 1, rim + 2 + band), (cx + rx - 1, rim + 2 + band)], "K0")


# Two ring handles standing on the rim.
def _handles(img, p, oy):
    r, y = p["ring_r"], p["ring_y"] + oy
    for side in (-1, 1):
        x = p["cx"] + side * p["ring_dx"]
        kit.ring(img, x, y, r + 1, "K0", width=4 if r > 4 else 3)
        kit.ring(img, x, y, r, "C2", width=2 if r > 4 else 1)
        kit.line(img, [(x, y + r), (x, p["rim"] + oy - 2)], "C2")


# Fire core in a black port on the bowl: bright, flickering or dim with one ember.
def _core(img, p, oy, heat, phase):
    cx, cy = p["core"]
    cy += oy
    r = p["core_r"]
    kit.disc(img, cx, cy, r, "K0")
    if heat == 0:
        kit.disc(img, cx, cy, r - 1, "R0")
        kit.disc(img, cx, cy, r - 2, "K1")
        kit.dot(img, cx, cy, "F0")
        return
    kit.disc(img, cx, cy, r - 1, "F0")
    inner = r - 2 + (1 if heat == 2 and phase else 0) - (1 if heat == 1 and phase else 0)
    kit.disc(img, cx, cy, max(inner, 0), "F1")
    if heat == 2:
        kit.dot(img, cx, cy, "W0")


# A leg as a two-pixel bronze strut.
def _leg(img, a, b):
    kit.line(img, [a, b], "C2")
    kit.line(img, [(a[0] + 1, a[1]), (b[0] + 1, b[1])], "C2")


# Wheel with a black tyre and hub; spokes in a cross or a saltire.
def _wheel(img, x, y, turn):
    kit.disc(img, x, y, WHEEL_R, "K0")
    kit.disc(img, x, y, WHEEL_R - 1, "C2")
    d = WHEEL_R - 1
    if turn:
        kit.line(img, [(x - d + 1, y - d + 1), (x + d - 1, y + d - 1)], "K0")
        kit.line(img, [(x - d + 1, y + d - 1), (x + d - 1, y - d + 1)], "K0")
    else:
        kit.line(img, [(x - d, y), (x + d, y)], "K0")
        kit.line(img, [(x, y - d), (x, y + d)], "K0")


# Bronze bolts fanning out of the cauldron, each with a fiery head.
def _bolts(img, reach):
    cx, cy = BOLT_FROM
    for deg in BOLT_ANGLES:
        a = math.radians(deg)
        x0, y0 = kit.polar(cx, cy, a, 12)
        x1, y1 = kit.polar(cx, cy, a, reach)
        kit.line(img, [(x0, y0), (x1, y1)], "C2")
        hx, hy = kit.polar(cx, cy, a, reach + 1)
        kit.disc(img, round(hx), round(hy), 1, "F0")
        kit.dot(img, round(hx), round(hy), "F1")


# Open vents on the bowl band, glowing dimly.
def _vents(img, p, oy):
    y = p["rim"] + 2 + oy
    for dx in VENT_XS:
        x = p["cx"] + dx
        kit.line(img, [(x - 1, y - 1), (x + 1, y - 1)], "K0")
        kit.line(img, [(x - 1, y), (x + 1, y)], "R0")
        kit.line(img, [(x - 1, y + 1), (x + 1, y + 1)], "R0")
        kit.line(img, [(x - 1, y + 2), (x + 1, y + 2)], "K0")


# Body of a tripod (handles, legs, bowl, core) for a preset, lifted by oy.
def _body(p, oy, heat, phase, turn):
    img = kit.new(p["size"], p["size"])
    for a, b in p["legs"]:
        _leg(img, (a[0], a[1] + oy), b)
    _handles(img, p, oy)
    _bowl(img, p, oy)
    _core(img, p, oy, heat, phase)
    for _, (x, y) in p["legs"]:
        _wheel(img, x, y + WHEEL_R - 2, turn)
    return img


# Tripod frame for a mode: "roll" (4), "plant" (2) or "exposed" (1).
def tripod(mode, phase=0):
    if mode == "roll":
        img = _body(ROLL, -(phase % 2), 1, phase // 2, phase % 2)
        return kit.contour(img)
    if mode == "plant":
        img = kit.new(PLANT["size"], PLANT["size"])
        _bolts(img, BOLT_REACH[phase])
        img = kit.put(img, _body(PLANT, 0, 2, phase, 0))
        return kit.contour(img)
    img = _body(PLANT, SAG, 0, 0, 0)
    _vents(img, PLANT, SAG)
    img = kit.contour(img)
    puff = kit.g(SMOKE)
    for x, y in SMOKE_AT:
        img.alpha_composite(puff, (x, y + 1))
    return img
