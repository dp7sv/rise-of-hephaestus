import math

from PIL import Image, ImageDraw

from .palette import PAL

INK = "K0"
DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


# A key canvas: pixels hold palette keys or None. Parts are filled shapes ringed inside by a 1 px line.
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [[None] * w for _ in range(h)]

    # Key at (x, y), or None outside the canvas.
    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return None

    # Set one pixel if it is inside the canvas.
    def set(self, x, y, key):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = key

    # Fill a mask with fill (shade pixels with shade_key), then ring its edge with line.
    def part(self, mask, fill, line=INK, shade=(), shade_key="C0"):
        mask = set(mask)
        for x, y in mask:
            self.set(x, y, shade_key if (x, y) in shade else fill)
        for x, y in mask:
            if any((x + dx, y + dy) not in mask for dx, dy in DIRS4):
                self.set(x, y, line)

    # Draw a polyline of key over pixels that currently hold one of the keys in only.
    def line(self, pts, key=INK, only=("C2", "C0")):
        for p in polyline(pts):
            if self.get(*p) in only:
                self.set(p[0], p[1], key)

    # Set listed pixels to key where they currently hold one of the keys in only.
    def dots(self, pts, key=INK, only=("C2", "C0")):
        for x, y in pts:
            if self.get(x, y) in only:
                self.set(x, y, key)

    # Stamp char rows so that grid point pivot lands on (x, y); flip mirrors about the pivot.
    def stamp(self, rows, x, y, pivot, chars, flip=False):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == ".":
                    continue
                dx = i - pivot[0]
                self.set(x + (-dx if flip else dx), y + j - pivot[1], chars[ch])

    # RGBA image of the canvas.
    def image(self):
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        p = img.load()
        for y in range(self.h):
            for x in range(self.w):
                k = self.px[y][x]
                if k:
                    p[x, y] = PAL.rgba(k)
        return img


# Integer pixels along a polyline, without repeats.
def polyline(pts):
    out = []
    pts = [(round(x), round(y)) for x, y in pts]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] or pts):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            p = (round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n))
            if not out or out[-1] != p:
                out.append(p)
    return out


# Pixels inside a polygon, no anti-aliasing.
def polygon(pts, size=256):
    img = Image.new("1", (size, size), 0)
    off = size // 4
    ImageDraw.Draw(img).polygon([(x + off, y + off) for x, y in pts], fill=1, outline=1)
    w, h = img.size
    p = img.load()
    return {(x - off, y - off) for y in range(h) for x in range(w) if p[x, y]}


# Pixels inside an ellipse.
def ellipse(cx, cy, rx, ry):
    out = set()
    for y in range(math.floor(cy - ry) - 1, math.ceil(cy + ry) + 2):
        for x in range(math.floor(cx - rx) - 1, math.ceil(cx + rx) + 2):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                out.add((x, y))
    return out


# Radius at fraction t of a piecewise-linear profile [(t, r), ...].
def radius(profile, t):
    for (t0, r0), (t1, r1) in zip(profile, profile[1:]):
        if t <= t1:
            return r0 + (r1 - r0) * (t - t0) / ((t1 - t0) or 1)
    return profile[-1][1]


# Limb from p0 to p1 with a radius profile; returns {(x, y): (t, d)}, d the signed distance off the axis
# (positive on the screen-right side of a downward limb).
def limb(p0, p1, profile):
    (x0, y0), (x1, y1) = p0, p1
    vx, vy = x1 - x0, y1 - y0
    ll = vx * vx + vy * vy or 1e-9
    rmax = max(r for _, r in profile)
    out = {}
    for y in range(math.floor(min(y0, y1) - rmax) - 1, math.ceil(max(y0, y1) + rmax) + 2):
        for x in range(math.floor(min(x0, x1) - rmax) - 1, math.ceil(max(x0, x1) + rmax) + 2):
            t = ((x - x0) * vx + (y - y0) * vy) / ll
            tc = max(0.0, min(1.0, t))
            qx, qy = x0 + vx * tc, y0 + vy * tc
            dd = math.hypot(x - qx, y - qy)
            if dd <= radius(profile, tc) + 0.15:
                side = -1 if (vx * (y - y0) - vy * (x - x0)) >= 0 else 1
                out[(x, y)] = (t, side * dd)
    return out


# Point at fraction t along p0->p1, pushed off by off pixels to the screen-right of the direction.
def along(p0, p1, t, off=0.0):
    (x0, y0), (x1, y1) = p0, p1
    vx, vy = x1 - x0, y1 - y0
    ll = math.hypot(vx, vy) or 1.0
    return (x0 + vx * t + vy / ll * off, y0 + vy * t - vx / ll * off)


# Pixels of an ellipse rim within an angle range (degrees, 0 = right, 90 = down).
def arc(cx, cy, rx, ry, a0, a1):
    pts = []
    steps = max(8, int((rx + ry) * abs(a1 - a0) / 40))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts
