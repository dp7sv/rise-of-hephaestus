import math

from PIL import Image

from .palette import PAL

DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
INK = "K0"
CUT = "C1"


# A key canvas: pixels hold palette keys or None; black parts laid over black get clay incision seams.
class Layer:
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

    # Lay a part (dict (x, y) -> key) over the canvas; where its edge in dirs meets black underneath, incise a seam.
    def put(self, part, seam=CUT, dirs=DIRS4):
        if seam:
            for (x, y) in part:
                for dx, dy in dirs:
                    q = (x + dx, y + dy)
                    if q not in part and self.get(*q) == INK:
                        self.set(q[0], q[1], seam)
        for (x, y), k in part.items():
            if k is not None:
                self.set(x, y, k)

    # Set every listed pixel that currently holds one of the keys in only (default black) to key.
    def mark(self, points, key, only=(INK,)):
        for x, y in points:
            if self.get(x, y) in only:
                self.set(x, y, key)

    # Outer contour: clay around black and incised edge pixels, black around every other edge pixel.
    def contour(self):
        add = {}
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x] is not None:
                    continue
                nb = [self.get(x + dx, y + dy) for dx, dy in DIRS4]
                if INK in nb or CUT in nb:
                    add[(x, y)] = CUT
                elif any(k is not None for k in nb):
                    add[(x, y)] = INK
        for (x, y), k in add.items():
            self.px[y][x] = k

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


# Filled ellipse as a part.
def ellipse(cx, cy, rx, ry, key=INK):
    out = {}
    for y in range(math.floor(cy - ry) - 1, math.ceil(cy + ry) + 2):
        for x in range(math.floor(cx - rx) - 1, math.ceil(cx + rx) + 2):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                out[(x, y)] = key
    return out


# Pixels on the rim of an ellipse within an angle range (degrees, 0 = right, 90 = down).
def arc(cx, cy, rx, ry, a0, a1):
    pts = []
    steps = max(8, int((rx + ry) * abs(a1 - a0) / 40))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (round(cx + rx * math.cos(a)), round(cy + ry * math.sin(a)))
        if not pts or pts[-1] != p:
            pts.append(p)
    return pts


# Cubic Bezier samples from four control points.
def bezier(p0, p1, p2, p3, n=64):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out


# Tube along a sampled path with radius r0 at the start and r1 at the end.
# Returns {(x, y): (s, d)}: arc length s along the path and signed distance d from its axis.
def tube(path, r0, r1):
    lens = [0.0]
    for a, b in zip(path, path[1:]):
        lens.append(lens[-1] + math.dist(a, b))
    total = lens[-1] or 1.0
    xs = [p[0] for p in path]
    ys = [p[1] for p in path]
    rmax = max(r0, r1)
    out = {}
    for y in range(math.floor(min(ys) - rmax) - 1, math.ceil(max(ys) + rmax) + 2):
        for x in range(math.floor(min(xs) - rmax) - 1, math.ceil(max(xs) + rmax) + 2):
            best = None
            for i, (a, b) in enumerate(zip(path, path[1:])):
                vx, vy = b[0] - a[0], b[1] - a[1]
                ll = vx * vx + vy * vy or 1e-9
                t = max(0.0, min(1.0, ((x - a[0]) * vx + (y - a[1]) * vy) / ll))
                qx, qy = a[0] + vx * t, a[1] + vy * t
                dd = math.hypot(x - qx, y - qy)
                if best is None or dd < best[0]:
                    side = 1 if (vx * (y - a[1]) - vy * (x - a[0])) >= 0 else -1
                    best = (dd, lens[i] + t * math.sqrt(ll), side)
            dd, s, side = best
            r = r0 + (r1 - r0) * s / total
            if dd <= r:
                out[(x, y)] = (s, side * dd, r)
    return out


# Tapered straight tube from (x0, y0) to (x1, y1).
def capsule(x0, y0, x1, y1, r0, r1):
    return tube([(x0, y0), (x1, y1)], r0, r1)


# Plain black part from a tube.
def solid(t, key=INK):
    return {p: key for p in t}


# Part from char rows placed so that grid point pivot lands on (x, y); flip mirrors it about the pivot.
def grid_part(rows, x, y, pivot, chars, flip=False):
    out = {}
    w = len(rows[0])
    for j, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"grid row {j} is {len(row)} wide, expected {w}: {row!r}")
        for i, ch in enumerate(row):
            if ch == ".":
                continue
            dx = i - pivot[0]
            out[(x + (-dx if flip else dx), y + j - pivot[1])] = chars[ch]
    return out
