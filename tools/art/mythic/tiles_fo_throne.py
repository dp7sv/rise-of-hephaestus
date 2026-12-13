import math

from .tiles_fo_kit import EMBLEM, canvas, h01, tnoise

C = EMBLEM // 2
RIM_R = 78
BAND = 15
EYES = 20
EYE_LAYERS = ((0.3, "D1"), (0.52, "D2"), (0.7, "N1"), (0.9, "T3"), (1.04, "T2"))
BASE = (C, 126)
# Fan of feathers as (angle from vertical in degrees, length, eye distance from the base).
FEATHERS = ((-34, 78, 58), (34, 78, 58), (0, 94, 68))
FEATHER_W = 19
# Eye of a feather: (radius, key) rings, inner first; radii are scaled into a teardrop.
FEATHER_EYE = ((3.0, "D2"), (5.2, "S1"), (6.4, "B2"), (8.8, "U0"), (10.0, "B2"))
BARB_STEP = 4


# Marble disc with its gold rim and a band of peacock-feather eyes pointing outward.
def disc(cv):
    inner = RIM_R - BAND
    for y in range(EMBLEM):
        for x in range(EMBLEM):
            dx, dy = x + 0.5 - C, y + 0.5 - C
            r = math.hypot(dx, dy)
            if r > RIM_R:
                continue
            if r > RIM_R - 1.2 or inner - 1.2 < r <= inner:
                cv.set(x, y, "N0")
            elif r > inner:
                cv.set(x, y, eye_key(dx, dy, r))
            else:
                vein = h01(x, y, 408) < 0.5 and abs(tnoise(x, y, 409, cell=16, period=160) - 0.5) < 0.012
                cv.set(x, y, "K8" if vein else "O2")


# Key of the eye band at offset (dx, dy), radius r: a teardrop eye tapering inward, barbs between eyes.
def eye_key(dx, dy, r):
    a = math.atan2(dy, dx) / (2 * math.pi) * EYES
    f = (a + 0.5) % 1.0 - 0.5
    t = r - (RIM_R - BAND)
    arc = 2 * math.pi * (RIM_R - BAND / 2) / EYES
    u = (t - BAND * 0.55) / 5.4
    v = f * arc / (4.4 * min(1.0, 0.35 + max(0.0, t) / BAND * 1.1))
    d = math.hypot(u, v)
    for lim, k in EYE_LAYERS:
        if d < lim:
            return k
    if abs(f) < 0.07 and t < BAND * 0.45:
        return "T2"
    return "O1" if (int(r) + int(a * 6)) % 3 else "O0"


# Half-width of a vane of length L at distance u from the base: swelling round the eye, tapering to the base.
def vane_w(u, L):
    s = 1 - u / L
    if s < 0 or s > 1:
        return 0.0
    if s < 0.3:
        return FEATHER_W * math.sin(math.pi / 2 * s / 0.3) ** 0.6
    return FEATHER_W * (1 - (s - 0.3) / 0.7) ** 1.3 + 1.0


# Teardrop distance from a feather eye in feather coordinates (v across, w along toward the base).
def eye_dist(v, w):
    return math.hypot(v, w / (1.55 if w > 0 else 1.05)) + max(0.0, w) * 0.18


# One peacock feather inlaid flat in the marble: thin vane outline, faint barbs, gold quill and eye.
def feather(cv, angle, L, eye_u):
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    bx, by = BASE
    for y in range(EMBLEM):
        for x in range(EMBLEM):
            dx, dy = x + 0.5 - bx, y + 0.5 - by
            u, v = dx * sa - dy * ca, dx * ca + dy * sa
            if u < -6 or u > L + 1:
                continue
            w, d = vane_w(u, L), abs(v)
            e = eye_dist(v, eye_u - u)
            k = None
            for r, key in FEATHER_EYE:
                if e < r:
                    k = key
                    break
            if k is None and d < 0.6 and 0 <= u < eye_u:
                k = "B2"
            elif k is None and d < w:
                if d >= w - 1.0 or vane_w(u - 1, L) <= d or vane_w(u + 1, L) <= d:
                    k = "O1"
                elif d > 1.5 and int(L - u + d * 0.9) % BARB_STEP == 0:
                    k = "P0"
            if k:
                cv.set(x, y, k)


# Hera's emblem: a fan of peacock feathers inlaid in marble inside a band of peacock-feather eyes.
def throne_emblem():
    cv = canvas(EMBLEM, EMBLEM)
    disc(cv)
    for angle, L, eye_u in FEATHERS:
        feather(cv, angle, L, eye_u)
    return cv
