import math
import random

from PIL import Image

from hhart import noise
from hhart.color import bayer

from .palette import PAL

LIGHT = (-0.5, -0.62, 0.6)
OUTLINE = "K0"


# Unit vector of v.
def unit(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


L_DIR = unit(LIGHT)


class Cv:
    # Key-grid canvas: px holds palette keys or None, glow marks emissive pixels the rim pass skips.
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [[None] * w for _ in range(h)]
        self.glow = [[False] * w for _ in range(h)]

    # True if (x, y) lies on the canvas.
    def inside(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h

    # Set a pixel (ignored off the canvas).
    def set(self, x, y, k, glow=False):
        if self.inside(x, y):
            self.px[y][x] = k
            self.glow[y][x] = glow

    # Key at (x, y) or None off the canvas.
    def get(self, x, y):
        return self.px[y][x] if self.inside(x, y) else None

    # Fill x0..x1, y0..y1 (exclusive ends).
    def rect(self, x0, y0, x1, y1, k, glow=False):
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.set(x, y, k, glow)

    # Draw another canvas over this one at (ox, oy).
    def over(self, other, ox=0, oy=0):
        for y in range(other.h):
            for x in range(other.w):
                k = other.px[y][x]
                if k is not None:
                    self.set(ox + x, oy + y, k, other.glow[y][x])

    # Copy of the canvas.
    def copy(self):
        c = Cv(self.w, self.h)
        c.px = [r[:] for r in self.px]
        c.glow = [r[:] for r in self.glow]
        return c

    # Boolean mask of opaque pixels.
    def mask(self):
        return [[k is not None for k in row] for row in self.px]

    # RGBA image.
    def image(self):
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata([PAL.rgba(k) if k else (0, 0, 0, 0) for row in self.px for k in row])
        return img


# Empty w x h boolean mask.
def empty(w, h):
    return [[False] * w for _ in range(h)]


# Masks per character from grid rows placed at (ox, oy) in a w x h frame; returns {char: mask}.
def grid_masks(rows, w, h, ox=0, oy=0):
    out = {}
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c == ".":
                continue
            x, y = ox + i, oy + j
            if 0 <= x < w and 0 <= y < h:
                out.setdefault(c, empty(w, h))[y][x] = True
    return out


# Grid rows from a left half: each row is mirrored onto the right (swap maps chars when mirrored).
def mirrored(half, swap=None):
    out = []
    for r in half:
        right = "".join((swap or {}).get(c, c) for c in reversed(r))
        out.append(r + right)
    return out


# Union of masks.
def union(*masks):
    h, w = len(masks[0]), len(masks[0][0])
    return [[any(m[y][x] for m in masks) for x in range(w)] for y in range(h)]


# Mask of an ellipse centred at (cx, cy) with radii rx, ry.
def ellipse(w, h, cx, cy, rx, ry):
    return [[((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0 for x in range(w)] for y in range(h)]


# Mask from a predicate f(x, y).
def mask_of(w, h, f):
    return [[bool(f(x, y)) for x in range(w)] for y in range(h)]


# Index into a ramp of n keys for light intensity t in [0, 1] (bias shifts, jitter dithers the band edges).
def band(t, n, x, y, jitter=0.0, seed=0):
    if jitter:
        t += jitter * (noise.value(x, y, 2.5, seed) - 0.5)
    return max(0, min(n - 1, int(t * n)))


# Lambert intensity mapped to 0..1 with ambient amb for a normal (nx, ny, nz).
def lambert(n, amb=0.25):
    d = max(0.0, n[0] * L_DIR[0] + n[1] * L_DIR[1] + n[2] * L_DIR[2])
    return amb + (1 - amb) * d


# Shade a mask as a rounded dome of edge radius r: {(x, y): key}; gain and bias tune contrast.
def dome(mask, ramp, r=5.0, amb=0.2, bias=0.0, gain=1.0, jitter=0.0, seed=0, flat=0.0):
    d = noise.distance(mask)
    h, w = len(mask), len(mask[0])

    def height(x, y):
        if not (0 <= x < w and 0 <= y < h):
            return 0.0
        v = min(d[y][x], r)
        return math.sqrt(max(0.0, r * r - (r - v) ** 2)) * (1 - flat)
    out = {}
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            gx = (height(x + 1, y) - height(x - 1, y)) / 2
            gy = (height(x, y + 1) - height(x, y - 1)) / 2
            t = lambert(unit((-gx, -gy, 1.0)), amb) * gain + bias
            out[(x, y)] = ramp[band(t, len(ramp), x, y, jitter, seed)]
    return out


# Shade a mask as an upright cylinder: across each row's span, lit from the left.
def cylinder(mask, ramp, amb=0.2, bias=0.0, gain=1.0, jitter=0.0, seed=0, top_lift=0):
    out = {}
    for y, row in enumerate(mask):
        xs = [x for x, v in enumerate(row) if v]
        if not xs:
            continue
        a, b = min(xs), max(xs)
        for x in xs:
            u = (x + 0.5 - a) / (b - a + 1) * 2 - 1
            t = lambert(unit((u, -0.15, math.sqrt(max(0.0, 1 - u * u)) + 0.05)), amb) * gain + bias
            out[(x, y)] = ramp[band(t, len(ramp), x, y, jitter, seed)]
    return out


# Shade a mask by a fixed ramp index (flat face).
def flat(mask, key):
    return {(x, y): key for y, row in enumerate(mask) for x, v in enumerate(row) if v}


class Layers:
    # Back-to-front stack of shaded parts; parts in front get a dark line drawn on the part behind them.
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.items = []

    # Add a shaded part {(x, y): key}; sep is the key for the line where something in front overlaps it.
    def add(self, shade, sep=None, glow=False, line=True):
        self.items.append((shade, sep, glow, line))

    # Flatten to a Cv.
    def render(self):
        cv = Cv(self.w, self.h)
        owner = [[-1] * self.w for _ in range(self.h)]
        for i, (shade, sep, glow, _) in enumerate(self.items):
            for (x, y), k in shade.items():
                if cv.inside(x, y):
                    cv.set(x, y, k, glow)
                    owner[y][x] = i
        for y in range(self.h):
            for x in range(self.w):
                i = owner[y][x]
                if i < 0:
                    continue
                shade, sep, glow, _ = self.items[i]
                if sep is None:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    u, v = x + dx, y + dy
                    if cv.inside(u, v) and owner[v][u] > i and self.items[owner[v][u]][3]:
                        cv.set(x, y, sep, glow)
                        break
        return cv


# Step a key n along its home ramp, or along an explicit ramp list.
def step(k, n, ramp=None):
    if ramp and k in ramp:
        return ramp[max(0, min(len(ramp) - 1, ramp.index(k) + n))]
    return PAL.step(k, n)


# Apply a modifier grid at (ox, oy): "-" darkens, "=" darkens twice, "+" lightens, other chars map to keys via keys.
def touch(cv, rows, ox=0, oy=0, keys=None, glow_keys=(), ramp=None):
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            x, y = ox + i, oy + j
            if c == "." or not cv.inside(x, y):
                continue
            k = cv.px[y][x]
            if c in "-=+":
                if k is None:
                    continue
                cv.set(x, y, step(k, {"-": -1, "=": -2, "+": 1}[c], ramp), cv.glow[y][x])
            elif keys and c in keys:
                cv.set(x, y, keys[c], keys[c] in glow_keys)


# Outer outline in key around all opaque pixels (4-neighbour), within the canvas.
def outline(cv, key=OUTLINE):
    m = cv.mask()
    for y in range(cv.h):
        for x in range(cv.w):
            if m[y][x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = x + dx, y + dy
                if 0 <= u < cv.w and 0 <= v < cv.h and m[v][u]:
                    cv.set(x, y, key)
                    break


# Rim light: lift non-emissive pixels that touch the outer outline on the lit sides by one ramp step.
def rim(cv, dirs=((-1, 0), (0, -1)), table=None, skip=(OUTLINE,)):
    src = [r[:] for r in cv.px]

    def outer(x, y):
        if not cv.inside(x, y) or src[y][x] is None:
            return True
        if src[y][x] != OUTLINE:
            return False
        return any(not cv.inside(x + a, y + b) or src[y + b][x + a] is None for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    for y in range(cv.h):
        for x in range(cv.w):
            k = src[y][x]
            if k is None or k in skip or cv.glow[y][x]:
                continue
            if any(outer(x + dx, y + dy) for dx, dy in dirs):
                cv.px[y][x] = (table or {}).get(k) or step(k, 1)


# Draw a 1 px line with key k (or f(i) -> key) from (x0, y0) to (x1, y1).
def line(cv, x0, y0, x1, y1, k, glow=False):
    n = int(max(abs(x1 - x0), abs(y1 - y0)))
    for i in range(n + 1):
        t = i / max(n, 1)
        x, y = round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)
        kk = k(i) if callable(k) else k
        if kk:
            cv.set(x, y, kk, glow)


# Points of a random crack walk from (x, y): mostly down/sideways, n steps.
def crack_path(x, y, n, rng, dx=None):
    dx = dx if dx is not None else rng.choice((-1, 1))
    pts = [(x, y)]
    for _ in range(n):
        y += 1
        if rng.random() < 0.6:
            x += dx
        if rng.random() < 0.25:
            dx = -dx
        pts.append((x, y))
    return pts


# Glowing ember crack along a path, drawn only over opaque pixels: dark lip, hot core, white-hot spots.
def ember_crack(cv, pts, rng, hot=0.25):
    for i, (x, y) in enumerate(pts):
        if cv.get(x, y) is None or cv.get(x, y) == OUTLINE:
            continue
        k = "F0" if rng.random() < hot else "R2"
        if i in (0, len(pts) - 1):
            k = "R1"
        cv.set(x, y, k, True)


# Image of a key canvas checked against the palette.
def finish(cv, name):
    img = cv.image()
    PAL.check(img, name)
    return img


# --- preview floors -------------------------------------------------------------------------

AREA_FLOOR = {
    "hades": ("K1", "K2", "K3", "K4", "K5"),
    "ocean": ("T0", "T0", "T1", "T1", "T2"),
    "forest": ("K1", "E0", "E1", "E0", "E2"),
    "olympus": ("O0", "O1", "O2", "O1", "O3"),
}


# A plain slab floor w x h in an area's stone ramp, for previews.
def area_floor(area, w, h, seed=3):
    seam, lo, base, base2, hi = AREA_FLOOR[area]
    rng = random.Random(seed)
    cv = Cv(w, h)
    for cy in range(0, h, 16):
        for cx in range(0, w, 32):
            sw = 32 if rng.random() < 0.6 else 16
            for sx in range(cx, cx + 32, sw):
                b = base if rng.random() < 0.7 else base2
                for y in range(cy, min(cy + 16, h)):
                    for x in range(sx, min(sx + sw, w)):
                        lx, ly = x - sx, y - cy
                        k = b
                        if lx == sw - 1 or ly == 15:
                            k = seam
                        elif lx == 0 or ly == 0:
                            k = hi
                        elif lx == sw - 2 or ly == 14:
                            k = lo
                        if area == "forest" and noise.value(x, y, 5, 9) > 0.7 and k == b:
                            k = "G1" if bayer(x, y) < 0.5 else "G0"
                        cv.set(x, y, k)
    return cv.image()
