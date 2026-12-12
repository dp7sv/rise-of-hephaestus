import math
import random

from hhart import noise
from hhart.color import bayer

from . import props_kit as kit
from . import style
from .props_kit import Cv

LAVA_FRAMES = 3
LAVA_RIM = 5
LAVA_WOBBLE = 2.5
LAVA_CORNER = 11
DRIFT = 2.2
ISLAND_RIM = 5

LAVA = {
    "prop.lava.tiny": (64, (13, 13, 51, 48), 101),
    "prop.lava.small": (96, (15, 13, 81, 77), 102),
    "prop.lava.medium": (128, (17, 14, 111, 109), 103),
    "prop.lava.large": (160, (16, 13, 144, 134), 104),
}
ISLAND = (51, 45, 109, 102)
WATER_BOX, WATER_RECT = 96, (15, 13, 81, 77)
PIT_W, PIT_H, PIT_RECT = 83, 81, (12, 16, 71, 66)
WALL = 5


# Rect grown by n on every side.
def grow(rect, n):
    return (rect[0] - n, rect[1] - n, rect[2] + n, rect[3] + n)


# Lava key at (x, y) f px inside the pool edge on animation frame i: black rim, crust, hot lip, then
# molten rock whose veins and dark plates drift around small loops so three frames cycle seamlessly.
def lava_key(f, x, y, i, s):
    if f < 1.2:
        return "K0"
    if f < 3.4:
        if noise.hash01(x, y, int(s * 10)) < 0.06:
            return "K2"
        return "R0" if (math.sin(x * 0.9 + s) + math.sin(y * 1.1)) > 1.1 else "K1"
    if f < 4.6:
        return "R1"
    if f < 5.8:
        return "R2"
    ph = 2 * math.pi * i / LAVA_FRAMES
    vx, vy = x - DRIFT * math.cos(ph), y - DRIFT * math.sin(ph)
    px, py = x + DRIFT * math.cos(ph + 1.0), y - DRIFT * 0.7 * math.sin(ph + 1.0)
    wx = vx + 4 * math.sin(vy * 0.21 + s) + 2 * math.sin(vy * 0.53 + vx * 0.2)
    wy = vy + 4 * math.sin(vx * 0.17 - s) + 2 * math.cos(vx * 0.47 - vy * 0.15)
    a = math.sin(wx * 0.19 + s) + math.sin(wy * 0.23 + 0.5 * s) + 0.7 * math.sin((wx + wy) * 0.11)
    qx = px + 4 * math.sin(py * 0.21 + s)
    qy = py + 4 * math.sin(px * 0.17 - s)
    plate = math.sin(qx * 0.27 + s * 2) * math.sin(qy * 0.25 + s) + 0.25 * math.sin(px * 0.6 + py * 0.4)
    k = "F0" if f < 9 else "F1"
    if abs(a) < 0.12:
        k = "F3" if f > 9 else "F2"
    elif abs(a) < 0.32:
        k = "F2" if f > 9 else "F1"
    elif plate > 0.7 and f > 8:
        k = "R2" if plate < 0.8 else "R1"
        if plate > 0.95:
            k = "R0"
    if k in ("F1", "F0") and noise.hash01(x, y, i + 40) < 0.012 and f > 7:
        k = "F2"
    return k


# Floor-like crust island for prop.lava.large: Hades floor slabs clipped to the island core, raised edge.
def island(cv, core, rect):
    x0, y0, x1, y1 = rect
    tmp = style.Canvas(x1 - x0, y1 - y0, "K3")
    rng = random.Random(5)
    style.slab(tmp, 0, 0, 32, 16, rng)
    style.slab(tmp, 32, 0, x1 - x0 - 32, 16, rng)
    style.slab(tmp, 0, 16, 16, 32, rng)
    style.slab(tmp, 16, 16, 32, 32, rng)
    style.slab(tmp, 0, 48, x1 - x0, y1 - y0 - 48, rng)
    style.slab(tmp, 48, 16, x1 - x0 - 48, 32, rng)
    for y in range(y0, y1):
        for x in range(x0, x1):
            if core[y][x] > 0:
                k = tmp.px[y - y0][x - x0]
                if core[y][x] < 1.5:
                    k = "K5" if (core[y - 2][x] == 0 or core[y][x - 2] == 0) else "K2"
                elif core[y][x] < 2.5 and (core[min(y + 3, len(core) - 1)][x] == 0):
                    k = "K2"
                cv.set(x, y, k)


# The three frames of one lava sprite.
def lava(name):
    box, rect, seed = LAVA[name]
    outer = noise.pool(box, box, grow(rect, LAVA_RIM), seed, LAVA_WOBBLE, LAVA_CORNER + LAVA_RIM)
    core = None
    field = outer
    if name == "prop.lava.large":
        core = noise.pool(box, box, grow(ISLAND, -ISLAND_RIM), seed + 1, 2.0, 8)
        field = noise.subtract(outer, core)
    frames = []
    s = seed * 0.37
    for i in range(LAVA_FRAMES):
        cv = Cv(box, box)
        for y in range(box):
            for x in range(box):
                f = field[y][x]
                if f > 0:
                    cv.set(x, y, lava_key(f, x, y, i, s))
        if core:
            island(cv, core, ISLAND)
        frames.append(kit.finish(cv, name))
    return frames


# The three frames of prop.water: a deep pool in the cave floor with a wet stone rim, inner wall, foam and glints.
def water():
    box, rect = WATER_BOX, WATER_RECT
    outer = noise.pool(box, box, grow(rect, 5), 201, 2.5, 14)
    pool = noise.pool(box, box, grow(rect, 1), 202, 2.0, 11)
    h = box
    top_edge = {}
    for x in range(box):
        for y in range(h):
            if pool[y][x] > 0:
                top_edge[x] = y
                break
    frames = []
    for i in range(3):
        cv = Cv(box, box)
        ph = 2 * math.pi * i / 3
        for y in range(h):
            for x in range(box):
                fo, fp = outer[y][x], pool[y][x]
                if fo <= 0 and fp <= 0:
                    continue
                if fp <= 0:
                    if fo < 1.2:
                        k = "K0"
                    else:
                        lit = outer[y - 1][x] < fo and outer[y][x - 1] < fo and fo < 2.5
                        v = noise.value(x, y, 3, 5)
                        k = "T2" if v > 0.45 else "T1"
                        if lit:
                            k = "T3"
                        if fo > 3.2 and (pool[min(y + 1, h - 1)][x] > 0 or pool[y][min(x + 1, box - 1)] > 0):
                            k = "T0"
                        if noise.hash01(x, y, 9) < 0.05:
                            k = "K6" if lit else "T0"
                    cv.set(x, y, k)
                    continue
                dy = y - top_edge.get(x, y)
                if dy < WALL and fp < 12:
                    k = ("T2", "T1", "T1", "T0", "T0")[dy]
                    if fp < 1.5:
                        k = "T0"
                    cv.set(x, y, k)
                    continue
                d = min(fp, 1 + (dy - WALL))
                foam = 1.3 + 0.7 * math.sin(x * 0.7 + y * 0.5 + ph) + 0.4 * math.sin(x * 0.31 - y * 0.43 - ph)
                if d < foam:
                    k = "L2" if (d < foam - 0.8 or (x + y + i) % 3) else "L3"
                elif d < foam + 1:
                    k = "L1"
                else:
                    t = d - foam
                    k = "D2" if t < 3 else ("D1" if t < 8 else "D0")
                    if 2 <= t < 3 or 7 <= t < 8:
                        k = ("D2", "D1")[int(t >= 7)] if (x + y) % 2 else ("D1", "D0")[int(t >= 7)]
                    if fp > 18 and (x + y) % 2 == 0:
                        k = "K1"
                cv.set(x, y, k)
        rng = random.Random(77)
        for _ in range(16):
            gx, gy = rng.randint(rect[0] + 6, rect[2] - 10), rng.randint(rect[1] + 8, rect[3] - 6)
            gx += round(2.5 * math.cos(ph + rng.random() * 6.28))
            gy += round(1.0 * math.sin(ph))
            if pool[gy][gx] < 6:
                continue
            ln = rng.randint(2, 4)
            for j in range(ln):
                if cv.get(gx + j, gy) in ("D0", "D1", "D2", "K1"):
                    cv.set(gx + j, gy, "L1" if j in (0, ln - 1) else "L2")
        frames.append(kit.finish(cv, "prop.water"))
    return frames


# prop.pit: a hole in the forest floor with a ragged earth-and-root rim falling away in stepped dark bands.
def pit():
    w, h, rect = PIT_W, PIT_H, PIT_RECT
    outer = noise.pool(w, h, grow(rect, 6), 301, 3.5, 16)
    hole = noise.pool(w, h, grow(rect, 1), 302, 2.5, 12)
    cv = Cv(w, h)
    for y in range(h):
        for x in range(w):
            fo, fh = outer[y][x], hole[y][x]
            if fo <= 0 and fh <= 0:
                continue
            if fh <= 0:
                if fo < 1.0:
                    k = "K0"
                else:
                    v = noise.value(x, y, 3, 7)
                    k = "E1" if v > 0.42 else "E0"
                    if outer[y - 1][x] < 1.0 or outer[y][x - 1] < 1.0:
                        k = "E2"
                    if fo > 3.5 and (hole[min(y + 1, h - 1)][x] > 0 or hole[y][min(x + 1, w - 1)] > 0):
                        k = "K1"
                    if noise.hash01(x, y, 3) < 0.05:
                        k = "K2"
                    if noise.value(x, y, 4, 11) > 0.7 and fo < 4:
                        k = "G1" if bayer(x, y) < 0.5 else "G2"
                cv.set(x, y, k)
                continue
            up = 0
            while y - up - 1 >= 0 and hole[y - up - 1][x] > 0:
                up += 1
            left = right = 0
            while x - left - 1 >= 0 and hole[y][x - left - 1] > 0:
                left += 1
            while x + right + 1 < w and hole[y][x + right + 1] > 0:
                right += 1
            down = 0
            while y + down + 1 < h and hole[y + down + 1][x] > 0:
                down += 1
            depth = min(up / 2.2, left * 1.0, right * 0.8, down * 2.5)
            bands = ["E1", "E0", "A0", "K2", "K1"]
            idx = int(depth / 2.2)
            k = bands[idx] if idx < len(bands) else "K0"
            if idx < 2 and noise.value(x * 2, y * 0.5, 3, 4) > 0.7:
                k = "K2"
            cv.set(x, y, k)
    rng = random.Random(9)
    for rx in (20, 27, 38, 49, 58, 65):
        y = PIT_RECT[1] + 1
        while hole[y][rx] <= 0 and y < h - 1:
            y += 1
        ln = rng.randint(5, 11)
        x = rx
        for j in range(ln):
            if hole[y + j][x] <= 0:
                break
            cv.set(x, y + j, "E2" if j == 0 else ("E1" if j % 3 else "A0"))
            if rng.random() < 0.3:
                x += rng.choice((-1, 1))
    for rx, ry in ((14, 22), (69, 30), (40, 14), (30, 67), (55, 68)):
        for j in range(4):
            cv.set(rx + j, ry + (j % 2), "A0" if j % 2 else "E1")
    return [kit.finish(cv, "prop.pit")]
