import math
import random

from PIL import Image


# Deterministic hash of integer coordinates and a seed to [0, 1).
def hash01(x, y, seed=0):
    h = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h ^= h >> 16
    return h / 4294967296.0


# Smooth value noise in [0, 1] at (x, y) with lattice spacing cell; period (in cells) makes it tile.
def value(x, y, cell=8.0, seed=0, period=None):
    fx, fy = x / cell, y / cell
    ix, iy = math.floor(fx), math.floor(fy)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)

    def h(i, j):
        if period:
            i, j = i % period, j % period
        return hash01(i, j, seed)
    a = h(ix, iy) + (h(ix + 1, iy) - h(ix, iy)) * tx
    b = h(ix, iy + 1) + (h(ix + 1, iy + 1) - h(ix, iy + 1)) * tx
    return a + (b - a) * ty


# Fractal sum of value-noise octaves in [0, 1]; period (in base cells) makes it tile.
def fbm(x, y, cell=16.0, seed=0, octaves=3, period=None):
    total = norm = 0.0
    amp = 1.0
    for o in range(octaves):
        p = period * (2 ** o) if period else None
        total += amp * value(x, y, cell / (2 ** o), seed + o * 101, p)
        norm += amp
        amp *= 0.5
    return total / norm


# Inner distance (px) to the nearest outside pixel for a 2D bool mask; 0 outside (chamfer 3-4).
def distance(mask):
    h, w = len(mask), len(mask[0])
    big = 10 ** 6
    d = [[(big if mask[y][x] else 0) for x in range(w)] for y in range(h)]

    def g(x, y):
        return d[y][x] if 0 <= x < w and 0 <= y < h else 0
    for y in range(h):
        for x in range(w):
            if d[y][x]:
                d[y][x] = min(d[y][x], g(x - 1, y) + 3, g(x, y - 1) + 3, g(x - 1, y - 1) + 4, g(x + 1, y - 1) + 4)
    for y in range(h - 1, -1, -1):
        for x in range(w - 1, -1, -1):
            if d[y][x]:
                d[y][x] = min(d[y][x], g(x + 1, y) + 3, g(x, y + 1) + 3, g(x + 1, y + 1) + 4, g(x - 1, y + 1) + 4)
    return [[v / 3.0 for v in row] for row in d]


# Irregular pool filling rect (x0, y0, x1, y1, exclusive ends) in a w x h box: rounded corners and a
# wobbly edge that stays inside the rect. Returns the inner-distance field (0 outside).
def pool(w, h, rect, seed=0, wobble=3.0, corner=None):
    x0, y0, x1, y1 = rect
    rw, rh = x1 - x0, y1 - y0
    corner = min(rw, rh) / 3 if corner is None else corner
    mask = []
    for y in range(h):
        row = []
        for x in range(w):
            if not (x0 <= x < x1 and y0 <= y < y1):
                row.append(False)
                continue
            px, py = x + 0.5 - x0, y + 0.5 - y0
            qx = max(corner - px, px - (rw - corner), 0)
            qy = max(corner - py, py - (rh - corner), 0)
            edge = corner - math.hypot(qx, qy)
            edge = min(edge, px, py, rw - px, rh - py)
            row.append(edge > wobble * value(x, y, 5.0, seed))
        mask.append(row)
    return distance(mask)


# Union of random overlapping discs inside rect with a noisy edge; returns the inner-distance field.
def blob(w, h, rect, seed=0, discs=5, wobble=1.5):
    x0, y0, x1, y1 = rect
    rng = random.Random(seed)
    rmax = min(x1 - x0, y1 - y0) / 2
    cs = []
    for _ in range(discs):
        r = rng.uniform(rmax * 0.45, rmax * 0.8)
        cs.append((rng.uniform(x0 + r, x1 - r), rng.uniform(y0 + r, y1 - r), r))
    mask = []
    for y in range(h):
        row = []
        for x in range(w):
            f = max(r - math.hypot(x + 0.5 - cx, y + 0.5 - cy) for cx, cy, r in cs)
            f -= wobble * value(x, y, 4.0, seed)
            row.append(f > 0 and x0 <= x < x1 and y0 <= y < y1)
        mask.append(row)
    return distance(mask)


# Field minus another (e.g. a pool with an island cut out): inside where a > 0 and b == 0; recomputes distances.
def subtract(a, b):
    return distance([[a[y][x] > 0 and b[y][x] == 0 for x in range(len(a[0]))] for y in range(len(a))])


# "L" image of a field: 255 where the field is above threshold.
def field_mask(field, threshold=0.0):
    img = Image.new("L", (len(field[0]), len(field)))
    img.putdata([255 if v > threshold else 0 for row in field for v in row])
    return img


# Mean per-channel difference between a's right edge and b's left edge (axis "x"), or bottom/top (axis "y").
def edge_diff(a, b, axis="x"):
    a, b = a.convert("RGBA"), b.convert("RGBA")
    pa, pb = a.load(), b.load()
    if axis == "x":
        pairs = [(pa[a.width - 1, y], pb[0, y]) for y in range(min(a.height, b.height))]
    else:
        pairs = [(pa[x, a.height - 1], pb[x, 0]) for x in range(min(a.width, b.width))]
    return sum(sum(abs(p - q) for p, q in zip(u, v)) / 4 for u, v in pairs) / max(len(pairs), 1)


# Pairs of tiles whose seams differ by more than limit: list of (i, j, axis, diff), wraps included.
def seams(tiles, limit=24.0):
    bad = []
    for i, a in enumerate(tiles):
        for j, b in enumerate(tiles):
            for axis in ("x", "y"):
                d = edge_diff(a, b, axis)
                if d > limit:
                    bad.append((i, j, axis, round(d, 1)))
    return bad


# Random cols x rows arrangement of tiles for eyeballing repetition; weights favour some frames.
def tile_preview(tiles, cols=8, rows=6, seed=0, weights=None):
    rng = random.Random(seed)
    tw, th = tiles[0].size
    out = Image.new("RGBA", (tw * cols, th * rows))
    for r in range(rows):
        for c in range(cols):
            out.paste(rng.choices(tiles, weights)[0], (c * tw, r * th))
    return out
