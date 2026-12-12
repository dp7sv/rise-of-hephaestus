import math
import random

from PIL import Image, ImageDraw

from hhart.color import bayer

from .style import shift

W, H = 512, 384

COLD_UP = {
    "K0": "K1", "K1": "K2", "K2": "K3", "K3": "K4", "K4": "V0", "K5": "V0", "K6": "V1", "K7": "V1",
    "V0": "V1", "V1": "U0", "U0": "O3", "O3": "O3", "D0": "D1", "D1": "D2", "D2": "S0", "T0": "T1",
    "T1": "D2", "S0": "S1", "S1": "U0", "L0": "S0", "O0": "O1", "O1": "O2", "O2": "O3",
}


# Ramp key at fraction t of keys, ordered-dithered at (x, y).
def pick(keys, t, x, y):
    t = max(0.0, min(1.0, t)) * (len(keys) - 1)
    i = int(t)
    if i + 1 < len(keys) and t - i > bayer(x, y):
        i += 1
    return keys[i]


# Ramp key at fraction t with dithering only inside a narrow band around each step, for flat posterised shading.
def band(keys, t, x, y, soft=0.35):
    t = max(0.0, min(1.0, t)) * (len(keys) - 1)
    i = int(t)
    f = t - i
    lo = 0.5 - soft / 2
    g = 0.0 if f < lo else (1.0 if f > lo + soft else (f - lo) / soft)
    if i + 1 < len(keys) and g > bayer(x, y):
        i += 1
    return keys[i]




# "L" mask image of a polygon list (each a list of points) on a w x h canvas.
def polys(shapes, w=W, h=H):
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    for pts in shapes:
        d.polygon([tuple(p) for p in pts], fill=255)
    return m






# Light n steps through a table (default the warm style tables; COLD_UP for cool light).
def lift(k, n, table=None):
    if k is None or n <= 0:
        return k
    if table is None:
        return shift(k, n)
    for _ in range(n):
        k = table.get(k, k)
    return k


# Brighten an ellipse around (cx, cy) by up to power light steps with dithered falloff, warm or cold;
# only limits it to a set of keys.
def light(cv, cx, cy, rx, ry, power=2.0, table=None, y_min=0, y_max=H, exp=1.4, only=None):
    for y in range(max(0, int(cy - ry)), min(cv.h, int(cy + ry) + 1, y_max)):
        if y < y_min:
            continue
        for x in range(max(0, int(cx - rx)), min(cv.w, int(cx + rx) + 1)):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d >= 1:
                continue
            n = power * (1 - d) ** exp
            lvl = int(n)
            if n - lvl > bayer(x, y):
                lvl += 1
            if lvl and cv.px[y][x] and (only is None or cv.px[y][x] in only):
                cv.px[y][x] = lift(cv.px[y][x], lvl, table)






# One cloud bank: overlapping discs of varied size along y_base over x0..x1, tapering at the ends,
# rising above y_base (or hanging below it when hang) with a body depth px deep behind them.
# Shaded with keys of ramp: base level plus gain * glow(x, y), with a bright lining on the free edge.
def cloud_bank(cv, seed, x0, x1, y_base, depth, rmin, rmax, ramp, base=1.0, gain=4.5, hang=False, lining=2,
               glow=None, y_max=H):
    rng = random.Random(seed)
    discs = []
    x = x0
    while x < x1:
        taper = max(0.3, min(1.0, (x - x0) / (rmax * 2.5), (x1 - x) / (rmax * 2.5)))
        r = rng.uniform(rmin, rmax) * taper
        reach = (r * 1.2 + (depth - r * 1.2) * taper ** 2) * rng.uniform(0.75, 1.0) if hang else depth * rng.uniform(0.4, 1.0) * taper + 1
        discs.append((x, y_base + rng.uniform(-0.25, 0.25) * r, r, reach))
        x += max(2.0, r * rng.uniform(0.7, 1.3))
    sgn = 1 if hang else -1
    lo = min(c[0] - c[2] for c in discs)
    hi = max(c[0] + c[2] for c in discs)
    cols = range(max(0, int(lo) - 1), min(W, int(hi) + 2))
    rows = range(max(0, int(y_base - (rmax + 3 if not hang else depth))),
                 min(y_max, int(y_base + (depth if not hang else rmax + 3)) + 1))

    def inside(px, py):
        under = (py - y_base) * sgn
        for cx, cy, r, reach in discs:
            dx = px - cx
            if dx * dx > r * r:
                continue
            if dx * dx + (py - cy) ** 2 <= r * r:
                return True
            if abs(dx) <= r * 0.85:
                cap = (r - math.sqrt(max(0.0, r * r - dx * dx))) if hang else 0.0
                if -reach + cap <= under <= 0:
                    return True
        return False
    grid = {}
    for py in range(rows.start - 3, rows.stop + 3):
        for px in range(cols.start - 1, cols.stop + 1):
            grid[(px, py)] = inside(px, py)
    for py in rows:
        for px in cols:
            if not grid[(px, py)]:
                continue
            o = glow(px, py) if glow else 0.0
            lvl = base + o * gain
            if not grid[(px, py + sgn)] or not grid[(px, py + 2 * sgn)]:
                lvl += lining + o * 1.5
            elif (not grid[(px - 1, py + sgn)] or not grid[(px - 1, py)]) and (py - y_base) * sgn > -rmax:
                lvl += 1
            elif not hang and not grid[(px, py - sgn)]:
                lvl -= 1
            cv.px[py][px] = band(ramp, max(0.0, min(1.0, lvl / (len(ramp) - 1))), px, py, 0.45)


# Draw grid rows of chars at (x0, y0) on the canvas with a char -> key mapping ("." transparent).
def stamp(cv, rows, mapping, x0, y0):
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != ".":
                cv.set(x0 + i, y0 + j, mapping[c])
