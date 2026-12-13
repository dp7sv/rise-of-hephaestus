import math

from .tiles_fo_kit import EMBLEM, canvas, h01, seg_dist

PITCH = 3
C = EMBLEM / 2
RING_R = (70.5, 75.5)
VINE_R = 62
CUP_TOP = 62
STAFF = ((56, 136), (96, 50))
CONE_LEN = 17
CONE_W = 5.0
GRAPES = (30, 150, 210, 330)
LEAVES = 18
LEAF_LEN = 12
LEAF_W = 4.6

# Tessera colours (dark, mid, light) of each material, painted brightest to the top left of a stone.
STONES = {
    "ring": ("K3", "K4", "K5"),
    "field": ("K1", "K1", "K2"),
    "vine": ("E1", "E2", "E2"),
    "leaf": ("G0", "G1", "G2"),
    "leafhi": ("G1", "G2", "G3"),
    "grape": ("R0", "A0", "K5"),
    "cup": ("K4", "K5", "K6"),
    "cupdk": ("K3", "K4", "K5"),
    "band": ("B0", "B1", "B2"),
    "wine": ("K1", "R0", "R1"),
    "staff": ("E1", "E2", "B1"),
    "cone": ("G1", "G2", "G3"),
    "conedk": ("G0", "G1", "G2"),
    "ribbon": ("R0", "R1", "R2"),
}


# Material of the kantharos at (x, y): deep bowl with a dark wine mouth, banded stem and foot, high handles.
def cup(x, y):
    dx = abs(x - C)
    if CUP_TOP <= y < CUP_TOP + 4 and dx < 21:
        return "wine" if y < CUP_TOP + 2 and dx < 18 else "band"
    if CUP_TOP + 4 <= y < CUP_TOP + 26:
        t = (y - CUP_TOP - 4) / 22
        half = 20 - 13 * t * t
        if dx < half:
            return "band" if 10 <= y - CUP_TOP < 12 else ("cupdk" if x > C + half * 0.35 else "cup")
    if CUP_TOP + 26 <= y < CUP_TOP + 34 and dx < 3:
        return "cupdk"
    if CUP_TOP + 34 <= y < CUP_TOP + 38 and dx < 12 - (CUP_TOP + 38 - y):
        return "band"
    for side in (-1, 1):
        hx, hy = C + side * 24, CUP_TOP - 2
        d = math.hypot((x - hx) / 7.5, (y - hy) / 10)
        if 0.72 < d < 1.0 and y < CUP_TOP + 6 and side * (x - C) > 16:
            return "cup" if side < 0 else "cupdk"
    return None


# Material of the thyrsus at (x, y): fennel staff, ivy pine-cone tip, a red fillet and two ivy leaves.
def thyrsus(x, y):
    (ax, ay), (bx, by) = STAFF
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    u = (x - bx) * ux + (y - by) * uy
    v = -(x - bx) * uy + (y - by) * ux
    if 0 <= u < CONE_LEN:
        w = CONE_W * math.sin(math.pi * (u + 2) / (CONE_LEN + 3)) ** 0.7
        if abs(v) < w:
            return "conedk" if (int(u) + (2 if v > 0 else 0)) % 4 < 1 or v > w * 0.45 else "cone"
    for side in (-1, 1):
        lx, ly = -3, side * 5
        if math.hypot((u - lx) / 4.5, (v - ly) / 2.6) < 1:
            return "leafhi" if side < 0 else "leaf"
    if -12 <= u < -7 and abs(v) < 2.5:
        return "ribbon"
    if -14 < u < -6 and 2 < v < 8 and abs(v - 2 + (u + 7) * 0.7) < 1.4:
        return "ribbon"
    if seg_dist(x, y, (ax, ay), (bx, by)) < 1.9:
        return "staff"
    return None


# Material of the ring of vine and ivy at (x, y): stone border, wavy vine, ivy leaves and grape clusters.
def wreath(x, y):
    dx, dy = x - C, y - C
    r = math.hypot(dx, dy)
    if RING_R[0] <= r < RING_R[1]:
        return "ring"
    a = math.atan2(dy, dx)
    for g in GRAPES:
        ga = math.radians(g)
        gx, gy = C + (VINE_R - 7) * math.cos(ga), C + (VINE_R - 7) * math.sin(ga)
        d = math.hypot(x - gx, (y - gy) * 0.8 + 2)
        if d < 5.5 and y > gy - 4:
            return "grape"
    for i in range(LEAVES):
        la = (i + 0.5) / LEAVES * 2 * math.pi
        side = 1 if i % 2 else -1
        ca, sa = math.cos(la) * side, math.sin(la) * side
        bx, by = C + VINE_R * math.cos(la), C + VINE_R * math.sin(la)
        u = (x - bx) * ca + (y - by) * sa - 1
        v = -(x - bx) * sa + (y - by) * ca
        if 0 <= u < LEAF_LEN and abs(v) < LEAF_W * math.sin(math.pi * (u / LEAF_LEN) ** 0.75):
            return "leafhi" if v * side < 0 else "leaf"
    wave = VINE_R
    if abs(r - wave) < 1.4:
        return "vine"
    return "field" if r < RING_R[0] else None


# Material at (x, y) of the whole emblem; the cup is drawn over the staff.
def material(x, y):
    return cup(x, y) or thyrsus(x, y) or wreath(x, y)


# Thyrsus crossed with a kantharos inside a ring of vine and ivy, inlaid as a floor mosaic of small stones:
# every pixel takes its material, shaded by its place in a brick-laid grid of 3 px stones with darker grout.
def thyrsus_emblem():
    cv = canvas(EMBLEM, EMBLEM)
    for y in range(EMBLEM):
        row = y // PITCH
        for x in range(EMBLEM):
            m = material(x + 0.5, y + 0.5)
            if not m:
                continue
            lo, mid, hi = STONES[m]
            i, j = (x + (row % 2) * 2) % PITCH, y % PITCH
            if i == PITCH - 1 or j == PITCH - 1:
                k = lo
            elif (i, j) == (0, 0) and h01(x // PITCH, row, 77) > 0.15:
                k = hi
            else:
                k = mid
            cv.set(x, y, k)
    return cv
