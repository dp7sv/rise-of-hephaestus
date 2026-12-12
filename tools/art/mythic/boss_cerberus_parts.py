import math

from PIL import Image

from hhart.color import bayer
from hhart.noise import hash01

from .palette import PAL

FUR = ["K1", "K2", "K3", "K4", "K5"]
LIGHT = (-0.5, -0.62, 0.6)
CONTRAST = 1.35
FUR_RIM = {"K1": "K4", "K2": "K5", "K3": "K6", "K4": "K6", "K5": "V0", "K6": "V0", "K7": "K8"}
SCALE_RIM = {"K1": "K3", "K2": "K4", "K3": "K5", "K4": "K6", "K5": "K6", "K6": "K7", "B0": "B1", "B1": "B2"}


# Unit vector of v.
def norm(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


L = norm(LIGHT)


class Layer:
    # Palette-key grid (None = empty) with helpers for placing parts.
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [[None] * w for _ in range(h)]

    # Key at (x, y), None outside.
    def get(self, x, y):
        return self.px[y][x] if 0 <= x < self.w and 0 <= y < self.h else None

    # Set (x, y) if inside.
    def set(self, x, y, k):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = k

    # Place a part (dict (x, y) -> key); seam draws that key around it over existing pixels.
    def put(self, part, seam=None, seam_dirs=((1, 0), (-1, 0), (0, 1), (0, -1))):
        if seam:
            for (x, y) in part:
                for dx, dy in seam_dirs:
                    q = (x + dx, y + dy)
                    if q not in part and self.get(*q) is not None:
                        self.set(q[0], q[1], seam)
        for (x, y), k in part.items():
            if k is not None:
                self.set(x, y, k)

    # Image of the layer.
    def image(self):
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata([PAL.rgba(k) if k else (0, 0, 0, 0) for row in self.px for k in row])
        return img


# Fur key for brightness b in [0, 1] with short vertical strand dither and narrow transition bands.
def fur_key(b, x, y, ramp=FUR, contrast=2.2):
    t = max(0.0, min(0.999, b)) * (len(ramp) - 1)
    i = int(t)
    f = (t - i - 0.5) * contrast + 0.5
    if f > bayer(x + (y // 2) % 2 * 2, y // 2):
        i += 1
    return ramp[min(i, len(ramp) - 1)]


# Brightness from a surface normal: Lambert with ambient, plus a bias.
def shade(n, bias=0.0):
    d = n[0] * L[0] + n[1] * L[1] + n[2] * L[2]
    b = 0.15 + 0.85 * max(0.0, d) + bias
    return 0.5 + (b - 0.5) * CONTRAST


# Triangular tuft profile around an angle: 1 at spike tips, 0 between.
def tufts(a, count, phase=0.0):
    f = ((a / (2 * math.pi)) * count + phase) % 1.0
    return 1 - abs(2 * f - 1)


# Shaded ellipse part; tuft carves fur spikes into the lower edge, fall darkens the lower half.
def ellipse(cx, cy, rx, ry, bias=0.0, tuft=0.0, count=14, ramp=FUR, fall=0.25, phase=0.0):
    out = {}
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d2 = u * u + v * v
            edge = 1.0
            if tuft and v > -0.2:
                edge -= tuft * (1 - tufts(math.atan2(v, u), count, phase))
            if d2 > edge * edge:
                continue
            nz = math.sqrt(max(0.0, 1 - min(d2, 1)))
            n = norm((u, v, nz + 0.15))
            b = shade(n, bias - fall * max(0.0, v))
            out[(x, y)] = fur_key(b, x, y, ramp)
    return out


# Shaded tapered capsule from (x0, y0) radius r0 to (x1, y1) radius r1.
def capsule(x0, y0, x1, y1, r0, r1, bias=0.0, ramp=FUR, fall=0.0):
    out = {}
    dx, dy = x1 - x0, y1 - y0
    ln2 = dx * dx + dy * dy or 1.0
    rm = max(r0, r1)
    for y in range(int(min(y0, y1) - rm - 1), int(max(y0, y1) + rm + 2)):
        for x in range(int(min(x0, x1) - rm - 1), int(max(x0, x1) + rm + 2)):
            px, py = x + 0.5, y + 0.5
            t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / ln2))
            qx, qy = x0 + dx * t, y0 + dy * t
            r = r0 + (r1 - r0) * t
            ox, oy = px - qx, py - qy
            d = math.hypot(ox, oy)
            if d > r:
                continue
            s = d / r
            nz = math.sqrt(max(0.0, 1 - s * s))
            n = norm((ox / (d or 1) * s, oy / (d or 1) * s, nz + 0.1))
            b = shade(n, bias - fall * t)
            out[(x, y)] = fur_key(b, x, y, ramp)
    return out


# Points along a cubic Bezier.
def bezier(p0, p1, p2, p3, n):
    pts = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return pts


# Serpent body along a Bezier: scaled discs with a banded scale pattern and a lighter belly line.
def serpent(p0, p1, p2, p3, r0, r1, bias=0.0):
    pts = bezier(p0, p1, p2, p3, 40)
    out = {}
    for i, (cx, cy) in enumerate(pts):
        t = i / 40
        r = r0 + (r1 - r0) * t
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                u, v = (x + 0.5 - cx) / r, (y + 0.5 - cy) / r
                d2 = u * u + v * v
                if d2 > 1:
                    continue
                n = norm((u, v, math.sqrt(1 - d2) + 0.1))
                b = shade(n, bias)
                k = fur_key(b, x, y, ["K1", "K2", "K3", "K4", "K5"], 3.0)
                if (x + y) % 3 == 0 and (x - y) % 3 == 0 and k in ("K3", "K4"):
                    k = PAL.step(k, -1)
                out[(x, y)] = k
    return out


# Part from a key grid placed with its pivot at (x, y).
def grid_part(rows, x, y, pivot=(0, 0)):
    out = {}
    for j, row in enumerate(rows):
        for i, k in enumerate(row):
            if k is not None:
                out[(x - pivot[0] + i, y - pivot[1] + j)] = k
    return out


# Outline in key around the layer's silhouette.
def outline(layer, key="K0"):
    add = []
    for y in range(layer.h):
        for x in range(layer.w):
            if layer.px[y][x] is not None:
                continue
            if any(layer.get(x + dx, y + dy) is not None for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                add.append((x, y))
    for x, y in add:
        layer.px[y][x] = key


# Rim light: lift pixels touching the outside (or the outer outline) toward the given directions.
def rim(layer, table, dirs=((-1, 0), (0, -1)), skip=()):
    def outside(x, y):
        k = layer.get(x, y)
        if k is None:
            return True
        if k != "K0":
            return False
        return any(layer.get(x + a, y + b) is None for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    hits = []
    for y in range(layer.h):
        for x in range(layer.w):
            k = layer.px[y][x]
            if k is None or k == "K0" or k in skip or (x, y) in skip:
                continue
            if any(outside(x + dx, y + dy) for dx, dy in dirs):
                hits.append((x, y, table.get(k, k)))
    for x, y, k in hits:
        layer.px[y][x] = k


# Fur strands: short downward strokes, darker on lit fur and lighter in shadow, on a jittered lattice.
def strands(layer, region, cx, seed=3, step=5, length=3):
    for gy in range(0, layer.h, step):
        for gx in range(0, layer.w, step - 1):
            ox = int(hash01(gx, gy, seed) * (step - 1))
            oy = int(hash01(gx, gy, seed + 1) * step)
            x, y = gx + ox, gy + oy + (gx // (step - 1)) % 2 * 2
            k = layer.get(x, y)
            if (x, y) not in region or k not in FUR:
                continue
            lean = -1 if x < cx - 6 else 1 if x > cx + 6 else 0
            if k in ("K4", "K5"):
                new = PAL.step(k, -1)
            elif k in ("K1", "K2") and hash01(x, y, seed + 2) < 0.5:
                new = PAL.step(k, 1)
            else:
                continue
            for i in range(length):
                px, py = x + (lean if i == length - 1 else 0), y + i
                if (px, py) in region and layer.get(px, py) == k:
                    layer.set(px, py, new)


# Second rim row: lift pixels two steps in from the outside toward dirs by one ramp step.
def rim2(layer, dirs=((-1, 0), (0, -1)), keys=("K2", "K3", "K4")):
    hits = []
    for y in range(layer.h):
        for x in range(layer.w):
            k = layer.px[y][x]
            if k not in keys:
                continue
            for dx, dy in dirs:
                a, b = layer.get(x + dx, y + dy), layer.get(x + 2 * dx, y + 2 * dy)
                if a not in (None, "K0") and (b is None or b == "K0") and layer.get(x + 3 * dx, y + 3 * dy) is None:
                    hits.append((x, y, PAL.step(k, 1)))
                    break
    for x, y, k in hits:
        layer.px[y][x] = k
