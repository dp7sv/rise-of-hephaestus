import math

from hhart.color import bayer
from hhart.noise import distance

from .palette import PAL
from .style import image_of

LIGHT = (-0.52, -0.62, 0.59)
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
TOP_LEFT = ((-1, 0), (0, -1))


# Unit vector.
def norm(x, y, z):
    m = math.sqrt(x * x + y * y + z * z) or 1.0
    return x / m, y / m, z / m


# Clamp v into [a, b].
def clamp(v, a=0.0, b=1.0):
    return a if v < a else b if v > b else v


# Diffuse light in [0, 1] for a normal.
def lit(nx, ny, nz):
    return max(0.0, nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2])


# Key from a dark-to-light key list at t in [0, 1]; ordered dither only in a narrow band between steps.
def pick(keys, t, x, y, band=0.4):
    n = len(keys)
    t = clamp(t) * (n - 1)
    i = int(t)
    if i >= n - 1:
        return keys[-1]
    f = t - i
    lo = 0.5 - band / 2
    if f <= lo:
        return keys[i]
    if f >= 1 - lo:
        return keys[i + 1]
    return keys[i + 1] if (f - lo) / band > bayer(x, y) else keys[i]


class Scene:
    # Key canvas of layered parts: later layers are in front; each layer may draw a line where it overlaps an earlier group.
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.k = [[None] * w for _ in range(h)]
        self.z = [[0] * w for _ in range(h)]
        self.fixed = [[False] * w for _ in range(h)]
        self.lines = {0: None}
        self.groups = {0: 0}
        self.depth = {0: -1e9}
        self.n = 0

    # New layer, by default in front of all others (or at depth z); group joins layers that draw no lines between them.
    def layer(self, line="K0", group=None, z=None):
        self.n += 1
        self.lines[self.n] = line
        self.groups[self.n] = self.n if group is None else group
        self.depth[self.n] = float(self.n) if z is None else z
        return self.n

    # Paint one pixel of a layer; fixed pixels skip rim light.
    def put(self, x, y, key, lid, fixed=False):
        if key and 0 <= x < self.w and 0 <= y < self.h:
            if self.k[y][x] is not None and self.depth[self.z[y][x]] > self.depth[lid]:
                return
            self.k[y][x] = key
            self.z[y][x] = lid
            self.fixed[y][x] = fixed

    # Key at (x, y) or None.
    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.k[y][x]
        return None

    # Paint a key grid (None transparent) at (x0, y0) into a layer.
    def blit(self, keys, x0, y0, lid, fixed=False):
        for j, row in enumerate(keys):
            for i, k in enumerate(row):
                if k is not None:
                    self.put(x0 + i, y0 + j, k, lid, fixed)

    # Paint a dict of (x, y) -> key into a layer.
    def paint(self, pixels, lid, fixed=False):
        for (x, y), k in sorted(pixels.items()):
            self.put(x, y, k, lid, fixed)

    # Final key grid: overlap lines, 1 px outer outline, rim light on the lit sides.
    def finish(self, outline="K0", rim_dirs=TOP_LEFT, rim=None):
        w, h = self.w, self.h
        out = [r[:] for r in self.k]
        for y in range(h):
            for x in range(w):
                a = self.z[y][x]
                if self.k[y][x] is None:
                    continue
                for dx, dy in NB4:
                    u, v = x + dx, y + dy
                    if not (0 <= u < w and 0 <= v < h) or self.k[v][u] is None:
                        continue
                    b = self.z[v][u]
                    if self.depth[b] > self.depth[a] and self.lines[b] and self.groups[b] != self.groups[a]:
                        out[y][x] = self.lines[b]
                        break
        edge = [[False] * w for _ in range(h)]
        if outline:
            for y in range(h):
                for x in range(w):
                    if out[y][x] is not None:
                        continue
                    if any(0 <= x + dx < w and 0 <= y + dy < h and self.k[y + dy][x + dx] is not None
                           for dx, dy in NB4):
                        edge[y][x] = True
            for y in range(h):
                for x in range(w):
                    if edge[y][x]:
                        out[y][x] = outline
        if rim_dirs:
            rim = rim or {}
            res = [r[:] for r in out]
            for y in range(h):
                for x in range(w):
                    k = out[y][x]
                    if k is None or edge[y][x] or self.fixed[y][x] or k in ("K0", "K1"):
                        continue
                    for dx, dy in rim_dirs:
                        u, v = x + dx, y + dy
                        if not (0 <= u < w and 0 <= v < h) or edge[v][u] or out[v][u] is None:
                            res[y][x] = rim.get(k, PAL.step(k, 1))
                            break
            out = res
        return out

    # RGBA image of the finished scene.
    def image(self, **kw):
        return image_of(self.finish(**kw))


# Catmull-Rom spline through points, resampled every step px; returns [(x, y, tx, ty, s)].
def spline(points, step=0.5):
    pts = [points[0]] + list(points) + [points[-1]]
    raw = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        seg = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        n = max(2, int(seg / step * 2))
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            raw.append((x, y))
    raw.append(tuple(points[-1]))
    out, s = [], 0.0
    last = raw[0]
    out.append([raw[0][0], raw[0][1], 0.0])
    for p in raw[1:]:
        d = math.hypot(p[0] - last[0], p[1] - last[1])
        if d < step:
            continue
        s += d
        out.append([p[0], p[1], s])
        last = p
    res = []
    for i, (x, y, s) in enumerate(out):
        a = out[max(0, i - 1)]
        b = out[min(len(out) - 1, i + 1)]
        tx, ty, _ = norm(b[0] - a[0], b[1] - a[1], 0)
        res.append((x, y, tx, ty, s))
    return res


# Tube along a spline with radius r(f) for f in [0, 1] along its length; returns {(x, y): (s, v, f, nx, ny, nz)}
# where v in [-1, 1] runs across the tube (negative on the left of travel) and n is the surface normal.
def tube(points, radius, step=0.5):
    samples = spline(points, step)
    total = samples[-1][4] or 1.0
    best = {}
    for cx, cy, tx, ty, s in samples:
        f = s / total
        r = radius(f) if callable(radius) else radius
        if r <= 0.3:
            continue
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                d = math.hypot(dx, dy)
                q = d / r
                if q > 1.0:
                    continue
                if (x, y) in best and best[(x, y)][0] <= q:
                    continue
                px, py = -ty, tx
                v = clamp((dx * px + dy * py) / r, -1.0, 1.0)
                nz = math.sqrt(max(0.0, 1 - v * v))
                best[(x, y)] = (q, s, v, f, px * v, py * v, nz)
    return {p: b[1:] for p, b in best.items()}


# Capsule from a to b with radii ra, rb, as a tube.
def limb(a, b, ra, rb):
    return tube([a, b], lambda f: ra + (rb - ra) * f)


# Normals of a rounded mask: {(x, y): (nx, ny, nz, d)} with a circular edge profile of radius rad.
def dome(mask, rad):
    xs = [p[0] for p in mask]
    ys = [p[1] for p in mask]
    x0, y0 = min(xs) - 1, min(ys) - 1
    w, h = max(xs) - x0 + 2, max(ys) - y0 + 2
    grid = [[False] * w for _ in range(h)]
    for x, y in mask:
        grid[y - y0][x - x0] = True
    d = distance(grid)

    def ht(x, y):
        if not (0 <= x < w and 0 <= y < h):
            return 0.0
        q = 1 - min(d[y][x] / rad, 1.0)
        return rad * math.sqrt(max(0.0, 1 - q * q))
    out = {}
    for x, y in mask:
        i, j = x - x0, y - y0
        gx = (ht(i + 1, j) - ht(i - 1, j)) / 2
        gy = (ht(i, j + 1) - ht(i, j - 1)) / 2
        nx, ny, nz = norm(-gx, -gy, 1.0)
        out[(x, y)] = (nx, ny, nz, d[j][i])
    return out


# Pixels inside a superellipse centred at (cx, cy): half-width rx, top and bottom half-heights, exponent p.
def superellipse(cx, cy, rx, ry_top, ry_bot, p=2.0):
    out = set()
    for y in range(int(cy - ry_top) - 1, int(cy + ry_bot) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            dx = abs(x + 0.5 - cx) / rx
            ry = ry_top if y + 0.5 < cy else ry_bot
            dy = abs(y + 0.5 - cy) / ry
            if dx ** p + dy ** p <= 1.0:
                out.add((x, y))
    return out


# Pixels inside a polygon (even-odd rule, pixel centres).
def polygon(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    out = set()
    n = len(pts)
    for y in range(int(min(ys)), int(max(ys)) + 1):
        cy = y + 0.5
        for x in range(int(min(xs)), int(max(xs)) + 1):
            cx = x + 0.5
            inside = False
            for i in range(n):
                ax, ay = pts[i]
                bx, by = pts[(i + 1) % n]
                if (ay > cy) != (by > cy) and cx < ax + (cy - ay) * (bx - ax) / (by - ay):
                    inside = not inside
            if inside:
                out.add((x, y))
    return out


# Key grid from rows of characters and a char -> key map ("." transparent).
def keygrid(rows, chars):
    if isinstance(rows, str):
        rows = rows.strip("\n").splitlines()
    w = max(len(r) for r in rows)
    out = []
    for j, r in enumerate(rows):
        row = []
        for i, c in enumerate(r.ljust(w, ".")):
            if c == ".":
                row.append(None)
            elif c in chars:
                row.append(chars[c])
            else:
                raise ValueError(f"row {j} col {i}: unknown char {c!r} in {r!r}")
        out.append(row)
    return out


# Rows of a symmetric grid from left halves: the right half mirrors the left with chars remapped (darker side).
def mirror_rows(halves, dark=None, centre=""):
    dark = dark or {}
    out = []
    for r in halves:
        right = "".join(dark.get(c, c) for c in reversed(r))
        out.append(r + centre + right)
    return out


# Key grid flipped left-right.
def flip(keys):
    return [list(reversed(r)) for r in keys]


# Key grid rotated by deg degrees (clockwise on screen) about pivot (px, py), nearest neighbour, same size.
def rotate(keys, deg, pivot):
    h, w = len(keys), len(keys[0])
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    out = [[None] * w for _ in range(h)]
    px, py = pivot
    for y in range(h):
        for x in range(w):
            dx, dy = x + 0.5 - px, y + 0.5 - py
            sx = ca * dx + sa * dy + px
            sy = -sa * dx + ca * dy + py
            i, j = int(math.floor(sx)), int(math.floor(sy))
            if 0 <= i < w and 0 <= j < h:
                out[y][x] = keys[j][i]
    return out
