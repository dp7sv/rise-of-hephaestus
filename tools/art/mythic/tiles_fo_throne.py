import math

from .tiles_fo_kit import EMBLEM, canvas, h01, tnoise

C = EMBLEM // 2
RIM_R = 78
BAND = 15
EYES = 20
CROWN_Y = 30
EYE_LAYERS = ((0.3, "D0"), (0.52, "D2"), (0.7, "N1"), (0.9, "T2"), (1.04, "T1"))

# Throne parts as (x0, y0, x1, y1, material), exclusive ends, drawn in order.
THRONE = (
    (63, 54, 97, 100, "back"),
    (67, 60, 93, 92, "panel"),
    (55, 84, 64, 102, "arm"),
    (96, 84, 105, 102, "arm"),
    (53, 99, 107, 106, "seat"),
    (56, 106, 63, 124, "leg"),
    (97, 106, 104, 124, "leg"),
    (63, 113, 97, 116, "rail"),
    (54, 123, 64, 127, "foot"),
    (96, 123, 106, 127, "foot"),
    (64, 130, 96, 135, "stool"),
)
FINIALS = ((63, 52), (96, 52), (59, 84), (100, 84))
# Base, lit-edge and shaded-edge keys of each throne material.
SHADE = {
    "back": ("O1", "O2", "O0"),
    "panel": ("O0", "O1", "V0"),
    "arm": ("O1", "O2", "O0"),
    "seat": ("O1", "O2", "O0"),
    "leg": ("O1", "O2", "O0"),
    "rail": ("N0", "N1", "B1"),
    "foot": ("N0", "N1", "B1"),
    "stool": ("O1", "O2", "O0"),
}
LOZENGE = [
    "....0....",
    "...010...",
    "..01210..",
    ".0123210.",
    "012343210",
    ".0123210.",
    "..01210..",
    "...010...",
    "....0....",
]
LOZENGE_KEYS = {"0": "B1", "1": "N0", "2": "N1", "3": "D2", "4": "D0"}


# Gold crown 41 px wide with five points, band at the bottom; top-left at (cx - 20, y0).
def crown(cv, cx, y0):
    W, H, BAND_H = 41, 15, 5
    peaks = [(2, 9), (11, 6), (20, 10), (29, 6), (38, 9)]
    for y in range(H):
        for x in range(W):
            inside = y >= H - BAND_H
            if not inside:
                for px, ph in peaks:
                    top = H - BAND_H - ph
                    if y >= top and abs(x - px) <= (y - top) * 0.55 + 0.5:
                        inside = True
            if inside:
                cv.set(cx - W // 2 + x, y0 + y, "N0")
    out = []
    for y in range(H):
        for x in range(W):
            X, Y = cx - W // 2 + x, y0 + y
            if cv.px[Y][X] != "N0":
                continue
            if cv.get(X - 1, Y) != "N0" or cv.get(X, Y - 1) != "N0":
                out.append((X, Y, "N1"))
            elif cv.get(X + 1, Y) != "N0" or cv.get(X, Y + 1) != "N0":
                out.append((X, Y, "B1"))
    for X, Y, k in out:
        cv.set(X, Y, k)
    for x in range(W):
        cv.set(cx - W // 2 + x, y0 + H - BAND_H, "B1")
        cv.set(cx - W // 2 + x, y0 + H - 1, "B1")
    for px, ph in peaks:
        cv.set(cx - W // 2 + px, y0 + H - BAND_H - ph, "F2")
    for gx in range(4, W - 2, 6):
        cv.set(cx - W // 2 + gx, y0 + H - 3, "D2")
        cv.set(cx - W // 2 + gx + 1, y0 + H - 3, "N1")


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


# Throne parts filled with their materials, a 1 px darker outline, finial knobs and the gold lozenge.
def throne(cv):
    mat = {}
    for x0, y0, x1, y1, m in THRONE:
        for y in range(y0, y1):
            for x in range(x0, x1):
                mat[(x, y)] = m
    for x in range(63, 97):
        for y in range(48, 54):
            if (y - 54) ** 2 / 36 + ((x - 79.5) / 17) ** 2 <= 1.0:
                mat[(x, y)] = "back"
    for (x, y), m in mat.items():
        base, hi, lo = SHADE[m]
        edge_l = mat.get((x - 1, y)) != m or mat.get((x, y - 1)) != m
        edge_r = mat.get((x + 1, y)) != m or mat.get((x, y + 1)) != m
        cv.set(x, y, hi if edge_l else (lo if edge_r else base))
    for x, y in [p for p in sorted(mat)]:
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) not in mat and cv.px[ny][nx] in ("O2", "K8"):
                cv.set(nx, ny, "V0")
    for fx, fy in FINIALS:
        for j, row in enumerate((".0.", "012", ".1.")):
            for i, ch in enumerate(row):
                if ch != ".":
                    cv.set(fx - 1 + i, fy - 1 + j, {"0": "N1", "1": "N0", "2": "B1"}[ch])
    for j, row in enumerate(LOZENGE):
        for i, ch in enumerate(row):
            if ch != ".":
                cv.set(C - 4 + i, 72 + j, LOZENGE_KEYS[ch])


# Hera's emblem: a high-backed throne under a crown in a band of peacock-feather eyes, inlaid in marble.
def throne_emblem():
    cv = canvas(EMBLEM, EMBLEM)
    disc(cv)
    throne(cv)
    crown(cv, C, CROWN_Y)
    return cv
