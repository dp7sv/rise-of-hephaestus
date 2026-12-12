import math
import random
from functools import lru_cache

from hhart.color import bayer
from hhart.noise import hash01

from .style import Canvas

T = 16
DOOR_LONG = 80
JAMB = 6
DECAL = 32
EMBLEM = 160


# Transparent (or filled) key canvas.
def canvas(w, h, fill=None):
    return Canvas(w, h, fill)


# Key from a dark-to-light list at fraction t, ordered-dithered at (x, y).
def pick(keys, t, x, y):
    t = max(0.0, min(1.0, t)) * (len(keys) - 1)
    i = int(t)
    if i + 1 < len(keys) and t - i > bayer(x, y):
        i += 1
    return keys[i]


# Seeded lattice of n x n random values, cached per (seed, n).
@lru_cache(maxsize=None)
def _lattice(seed, n):
    rng = random.Random(seed * 7919 + n)
    return tuple(tuple(rng.random() for _ in range(n)) for _ in range(n))


# Smooth value noise in [0, 1] repeating every period px; cell is the lattice spacing.
def _vnoise(x, y, seed, cell, period):
    n = max(1, period // cell)
    lat = _lattice(seed, n)
    fx, fy = x / cell, y / cell
    ix, iy = math.floor(fx), math.floor(fy)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)

    def g(i, j):
        return lat[j % n][i % n]
    a = g(ix, iy) + (g(ix + 1, iy) - g(ix, iy)) * tx
    b = g(ix, iy + 1) + (g(ix + 1, iy + 1) - g(ix, iy + 1)) * tx
    return a + (b - a) * ty


# Fractal noise in [0, 1] that repeats every period px (16 by default) on both axes.
def tnoise(x, y, seed, cell=8, octaves=2, period=T):
    total = norm = 0.0
    amp = 1.0
    for o in range(octaves):
        c = max(1, cell >> o)
        total += amp * _vnoise(x, y, seed * 13 + o, c, period)
        norm += amp
        amp *= 0.5
    return total / norm


# Per-pixel hash in [0, 1).
def h01(x, y, seed):
    return hash01(x * 7 + 3, y * 13 + 5, seed * 101 + 17)


# Images of a list of canvases.
def images(cvs):
    return [c.image() for c in cvs]


# Draw a key grid (rows of chars, "." clear) at (x0, y0) through a char -> key mapping.
def stamp(cv, rows, mapping, x0, y0):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != ".":
                cv.set(x0 + i, y0 + j, mapping[ch])


# Filled ellipse of key k (or f(x, y) -> key) centred at (cx, cy).
def ellipse(cv, cx, cy, rx, ry, k):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                cv.set(x, y, k(x, y) if callable(k) else k)


# Points of a 1 px polyline through the given vertices.
def polyline(pts):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
        for i in range(n + 1):
            p = (round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n))
            if not out or out[-1] != p:
                out.append(p)
    return out


# Add a 1 px outline of key k around the opaque pixels of a canvas (4-neighbours), inside its bounds.
def outline(cv, k, corners=False):
    src = [r[:] for r in cv.px]
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    if corners:
        nb += [(1, 1), (-1, 1), (1, -1), (-1, -1)]
    for y in range(cv.h):
        for x in range(cv.w):
            if src[y][x] is not None:
                continue
            for dx, dy in nb:
                u, v = x + dx, y + dy
                if 0 <= u < cv.w and 0 <= v < cv.h and src[v][u] is not None:
                    cv.px[y][x] = k
                    break


# Copy of a canvas.
def copy(cv):
    out = Canvas(cv.w, cv.h, None)
    out.px = [r[:] for r in cv.px]
    return out


# Canvas rotated a quarter turn clockwise (top edge becomes the right edge).
def rotate_cw(cv):
    out = Canvas(cv.h, cv.w, None)
    for y in range(cv.h):
        for x in range(cv.w):
            out.px[x][cv.h - 1 - y] = cv.px[y][x]
    return out


# Canvas mirrored left to right.
def mirror(cv):
    out = Canvas(cv.w, cv.h, None)
    out.px = [list(reversed(r)) for r in cv.px]
    return out


# Smooth falloff: 1 inside radius r0, 0 beyond r1.
def falloff(d, r0, r1):
    if d <= r0:
        return 1.0
    if d >= r1:
        return 0.0
    return 1.0 - (d - r0) / (r1 - r0)


# Distance from (x, y) to the segment a-b.
def seg_dist(x, y, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L))
    return math.hypot(x - ax - t * dx, y - ay - t * dy)
