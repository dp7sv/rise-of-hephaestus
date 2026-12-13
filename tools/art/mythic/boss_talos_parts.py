import math

from PIL import Image

from .palette import PAL

METAL = ["K2", "K3", "W1", "B0", "B1", "B2"]
SPEC = "H1"
BOUNCE = "K4"
CUTS = (0.16, 0.30, 0.44, 0.60, 0.80)
LIGHT = (-0.55, -0.65, 0.55)
SPEC_POW = 28
SPEC_CUT = 0.62
SEAM = "K2"
RIM = {"K2": "K3", "K3": "W1", "K4": "W1", "W1": "B0", "B0": "B1", "B1": "B2", "B2": "H1", "H1": "H1"}
WARM = {"K2": "W1", "K3": "W1", "K4": "W1", "W1": "B0", "B0": "B1", "B1": "B2", "B2": "B2"}
DARKER = {"H1": "B2", "B2": "B1", "B1": "B0", "B0": "W1", "W1": "K3", "K4": "K3", "K3": "K2", "K2": "K1", "K1": "K1"}
LIGHTER = {"K1": "K2", "K2": "K3", "K3": "W1", "K4": "W1", "W1": "B0", "B0": "B1", "B1": "B2", "B2": "H1", "H1": "H1"}
VEIN_LEVELS = (
    {"core": "F0", "hot": "F1", "edge": "R1"},
    {"core": "F1", "hot": "F2", "edge": "R1"},
    {"core": "F2", "hot": "F3", "edge": "R2"},
)


# Unit vector of v.
def norm(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


L = norm(LIGHT)
HV = norm((L[0], L[1], L[2] + 1.0))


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

    # Place a part (dict (x, y) -> key); seam draws a dark line around it over existing pixels.
    def put(self, part, seam=SEAM, dirs=((1, 0), (-1, 0), (0, 1), (0, -1))):
        if seam:
            for (x, y) in part:
                for dx, dy in dirs:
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


# Metal key for a surface normal: banded Lambert, hard specular, cool bounce on the shadow edge.
def metal(n, bias=0.0):
    d = n[0] * L[0] + n[1] * L[1] + n[2] * L[2]
    if max(0.0, n[0] * HV[0] + n[1] * HV[1] + n[2] * HV[2]) ** SPEC_POW > SPEC_CUT:
        return SPEC
    t = 0.08 + 0.92 * max(0.0, d) + bias
    i = sum(t > c for c in CUTS)
    if i <= 1 and n[2] < 0.55 and (n[0] > 0.3 or n[1] > 0.45):
        return BOUNCE
    return METAL[i]


# Shaded ellipsoid part centred at (cx, cy); flat squashes the normal toward the viewer.
def ellipsoid(cx, cy, rx, ry, bias=0.0, flat=0.0, clip=None):
    out = {}
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d2 = u * u + v * v
            if d2 > 1 or (clip and not clip(x, y)):
                continue
            nz = math.sqrt(1 - d2) + flat
            out[(x, y)] = metal(norm((u, v, nz)), bias)
    return out


# Shaded tapered capsule from (x0, y0) radius r0 to (x1, y1) radius r1.
def capsule(x0, y0, x1, y1, r0, r1, bias=0.0, flat=0.15):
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
            nz = math.sqrt(max(0.0, 1 - s * s)) + flat
            out[(x, y)] = metal(norm((ox / (d or 1) * s, oy / (d or 1) * s, nz)), bias)
    return out


# Shaded torso plate between rows y0..y1, half widths hw0 at the top to hw1 at the bottom, shoulders rounded.
def torso(cx, y0, y1, hw0, hw1, tilt=0.0, bias=0.0):
    out = {}
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        hw = hw0 + (hw1 - hw0) * t
        top = max(0.0, 1 - (y - y0) / 5.0)
        hw -= 3.5 * top * top
        mid = cx + tilt * (y - y1)
        for x in range(int(mid - hw - 1), int(mid + hw + 2)):
            u = (x + 0.5 - mid) / hw
            if abs(u) > 1:
                continue
            nx = math.copysign(abs(u) ** 2.2, u)
            ny = -0.55 * top - 0.25 * max(0.0, 0.35 - t) + 0.2 * max(0.0, t - 0.7)
            out[(x, y)] = metal(norm((nx, ny, math.sqrt(max(0.05, 1 - nx * nx)))), bias)
    return out


# Part from a shape grid placed with its pivot at (x, y): "s" is shaded as an ellipsoid over the grid,
# vscale flattens the vertical curve, "d"/"D" one/two steps darker, "l"/"L" one/two steps lighter, other chars map through keys.
def shaded_grid(rows, x, y, pivot, keys, bias=0.0, flat=0.2, vscale=1.0):
    h, w = len(rows), len(rows[0])
    out = {}
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c == ".":
                continue
            px, py = x - pivot[0] + i, y - pivot[1] + j
            if c in "sdDlL":
                u, v = (i + 0.5) / w * 2 - 1, ((j + 0.5) / h * 2 - 1) * vscale
                d2 = min(0.95, u * u + v * v)
                k = metal(norm((u, v, math.sqrt(1 - d2) + flat)), bias)
                if k == SPEC and c in "dD":
                    k = "B2"
                for _ in range({"s": 0, "d": 1, "D": 2, "l": 0, "L": 0}[c]):
                    k = DARKER[k]
                for _ in range({"l": 1, "L": 2}.get(c, 0)):
                    k = LIGHTER[k]
                out[(px, py)] = k
            else:
                out[(px, py)] = keys[c]
    return out


# Part from a plain key-char grid placed with its pivot at (x, y).
def grid_part(rows, x, y, pivot, keys):
    out = {}
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != ".":
                out[(x - pivot[0] + i, y - pivot[1] + j)] = keys[c]
    return out


# Mirror a char grid left to right.
def mirror(rows):
    return [r[::-1] for r in rows]


# Integer points of a polyline, 1 px apart.
def polyline(points):
    out = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(round(max(abs(x1 - x0), abs(y1 - y0))), 1)
        for i in range(n):
            p = (round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n))
            if not out or out[-1] != p:
                out.append(p)
    out.append((round(points[-1][0]), round(points[-1][1])))
    return out


# Draw the molten vein along points: warm the plates around it (wider when brighter), then a dark groove
# on the shadow side, a core that widens to 2 px at the brighter levels, and hot beads.
def vein(layer, points, level, beads=5):
    v = VEIN_LEVELS[level]
    path = polyline(points)
    core = set(path)
    if level:
        core |= {(x - 1, y) for x, y in path if layer.get(x - 1, y) is not None}
    glow = 1 + level
    best = {}
    for x, y in path:
        for dy in range(-glow - 1, glow + 2):
            for dx in range(-glow - 1, glow + 2):
                d2 = dx * dx + dy * dy
                q = (x + dx, y + dy)
                if d2 <= (glow + 0.5) ** 2 and q not in core:
                    best[q] = max(best.get(q, 0), 2 if d2 <= 2 and level == 2 else 1)
    for (x, y), n in sorted(best.items()):
        k = layer.get(x, y)
        for _ in range(n):
            k = WARM.get(k, k)
        if k is not None:
            layer.set(x, y, k)
    for x, y in path:
        q = (x + 1, y) if (x + 1, y) not in core else (x, y + 1)
        if q not in core and layer.get(*q) is not None:
            layer.set(q[0], q[1], v["edge"])
    for x, y in sorted(core - set(path)):
        layer.set(x, y, v["core"])
    for i, (x, y) in enumerate(path):
        layer.set(x, y, v["hot"] if (i + level) % beads == 0 else v["core"])


# Outline in key around the layer's silhouette.
def outline(layer, key="K0"):
    add = []
    for y in range(layer.h):
        for x in range(layer.w):
            if layer.px[y][x] is None and any(layer.get(x + dx, y + dy) is not None
                                              for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                add.append((x, y))
    for x, y in add:
        layer.px[y][x] = key


# Rim light: lift pixels whose top or left neighbour is the outer outline.
def rim(layer, table=RIM, dirs=((-1, 0), (0, -1))):
    def outer(x, y):
        k = layer.get(x, y)
        return k is None or (k == "K0" and any(layer.get(x + a, y + b) is None
                                               for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))))
    hits = []
    for y in range(layer.h):
        for x in range(layer.w):
            k = layer.px[y][x]
            if k in table and any(outer(x + dx, y + dy) for dx, dy in dirs):
                hits.append((x, y, table[k]))
    for x, y, k in hits:
        layer.px[y][x] = k


# Rivet at (x, y): a lit head with a shadow below right.
def rivet(layer, x, y):
    if layer.get(x, y) is None:
        return
    layer.set(x, y, "B2" if layer.get(x, y) not in ("B2", "H1") else "H1")
    for q in ((x + 1, y), (x, y + 1)):
        if layer.get(*q) not in (None, "K0"):
            layer.set(q[0], q[1], DARKER.get(layer.get(*q), "K2"))


# Draw a seam line in key between two points over existing pixels, with a lit line below it.
def seam(layer, a, b, key=SEAM, lit=True):
    for x, y in polyline([a, b]):
        if layer.get(x, y) not in (None, "K0"):
            layer.set(x, y, key)
            below = layer.get(x, y + 1)
            if lit and below in LIGHTER and below not in ("K0", key):
                layer.set(x, y + 1, LIGHTER[below])
