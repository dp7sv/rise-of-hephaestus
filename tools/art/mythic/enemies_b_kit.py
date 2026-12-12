import math

from hhart.color import bayer

from .palette import PAL
from .style import Canvas, image_of, rim

CHARS = {
    "0": "K0", "1": "K1", "2": "K2", "3": "K3", "4": "K4", "5": "K5", "6": "K6", "7": "K7", "8": "K8",
    "a": "A0", "u": "E1", "U": "E2", "b": "B0", "B": "B1", "n": "B2", "y": "F2", "Y": "F3",
    "f": "F0", "F": "F1", "r": "R0", "R": "R1", "d": "R2", "E": "R3",
    "v": "V0", "V": "V1", "w": "U0", "W": "O3", "o": "O1", "O": "O2", "q": "O0",
    "s": "S0", "S": "S1", "l": "L0", "L": "L1", "i": "L2", "I": "L3",
    "m": "M0", "M": "M1", "p": "M2", "P": "M3", "D": "D0", "x": "D1", "X": "D2",
    "c": "C0", "C": "C1", "h": "H0", "H": "H1", "k": "P0", "K": "P1", "N": "N1", "g": "N0",
}
LIGHT = (-0.5, -0.62, 0.6)


# Key grid (rows of keys, None transparent) from ASCII rows using CHARS plus optional overrides.
def kgrid(rows, extra=None):
    m = dict(CHARS)
    if extra:
        m.update(extra)
    if isinstance(rows, str):
        rows = rows.strip("\n").splitlines()
    w = max(len(r) for r in rows)
    return [[None if c == "." else m[c] for c in r.ljust(w, ".")] for r in rows]


# Empty transparent key canvas.
def new(w, h):
    return Canvas(w, h, None)


# Key grid of a whole canvas.
def grid_of(cv):
    return [r[:] for r in cv.px]


# Blit a canvas (or key grid) onto another at (x, y), skipping transparent pixels.
def put(dst, src, x=0, y=0):
    dst.blit(src.px if isinstance(src, Canvas) else src, x, y)


# Lambert term in [-1, 1] for a unit-sphere point (nx, ny) under the top-left light.
def lam(nx, ny, flat=1.0):
    z = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny)) * flat
    lx, ly, lz = LIGHT
    n = math.sqrt(lx * lx + ly * ly + lz * lz)
    return (nx * lx + ny * ly + z * lz) / n


# Pick a key from bands: list of (threshold, key) high to low; the last key is the fallback.
def band(v, bands):
    for t, k in bands:
        if v >= t:
            return k
    return bands[-1][1]


# Fill an ellipse; fn(nx, ny, x, y) returns a key or None for each covered pixel.
def ellipse(cv, cx, cy, rx, ry, fn):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                k = fn(nx, ny, x, y) if callable(fn) else fn
                if k:
                    cv.set(x, y, k)


# True if (x, y) lies inside the ellipse.
def inside(x, y, cx, cy, rx, ry):
    nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
    return nx * nx + ny * ny <= 1.0


# 1 px line between two points; k is a key or f(t in 0..1) -> key.
def line(cv, x0, y0, x1, y1, k):
    n = int(max(abs(x1 - x0), abs(y1 - y0)) + 0.5)
    for i in range(n + 1):
        t = i / max(n, 1)
        kk = k(t) if callable(k) else k
        if kk:
            cv.set(int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t)), kk)


# Add a 1 px outline of key k around the canvas content (diagonals too when corners).
def outline(cv, k="K0", corners=False):
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    if corners:
        nb += [(1, 1), (-1, 1), (1, -1), (-1, -1)]
    src = [r[:] for r in cv.px]
    for y in range(cv.h):
        for x in range(cv.w):
            if src[y][x] is not None:
                continue
            for dx, dy in nb:
                u, v = x + dx, y + dy
                if 0 <= u < cv.w and 0 <= v < cv.h and src[v][u] is not None:
                    cv.px[y][x] = k
                    break


# Remove isolated single opaque pixels that have no opaque 4-neighbour.
def despeckle(cv):
    src = [r[:] for r in cv.px]
    for y in range(cv.h):
        for x in range(cv.w):
            if src[y][x] is None:
                continue
            if not any(0 <= x + a < cv.w and 0 <= y + b < cv.h and src[y + b][x + a] is not None
                       for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                cv.px[y][x] = None


# Rim-lit copy of a canvas (light from the top left) as a new canvas.
def lit(cv, dirs=((-1, 0), (0, -1))):
    out = new(cv.w, cv.h)
    out.px = rim(cv.px, list(dirs))
    return out


# Ordered-dither choice between keys a and b with share t of b.
def dith(a, b, t, x, y):
    return b if t > bayer(x, y) else a


# RGBA image of a canvas after a palette check.
def image(cv, name):
    img = image_of(cv.px)
    PAL.check(img, name)
    return img


# Copy of a canvas moved by (dx, dy).
def moved(cv, dx, dy):
    out = new(cv.w, cv.h)
    out.blit(cv.px, dx, dy)
    return out
