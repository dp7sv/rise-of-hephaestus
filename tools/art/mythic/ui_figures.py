import math

from PIL import Image, ImageDraw

from hhart.color import bayer
from hhart.noise import distance

from .palette import RIM

LIGHT = (-0.75, -0.45, 0.5)
OUTLINE = "K0"
WARM_RIM = dict(RIM, **{"O1": "O3", "O2": "O3", "O3": "F3", "W1": "W3", "W2": "SK", "H0": "H1", "H1": "F3",
                        "E0": "E1", "E1": "E2", "E2": "B2", "G0": "G1", "G1": "G2", "G2": "G3", "N0": "N1",
                        "N1": "F2", "F2": "F3", "D0": "D1", "D1": "D2", "A0": "E1", "T2": "T3"})

SKIN = ["W1", "W2", "W3", "SK"]
PALE_SKIN = ["H0", "H1"]
HAIR = ["K0", "K1", "K2"]
CLOTH = ["O0", "O1", "O2", "O3"]
RED = ["R0", "R1", "R2", "R3"]
WINE = ["K1", "R0", "R1", "R2"]
IRON = ["K3", "K5", "K6", "K7"]
WOOD = ["E0", "E1", "E2"]
GOLD = ["B0", "N0", "N1", "F2"]
MULE = ["K2", "K3", "K4", "K5", "K6"]
MULE_DARK = ["K1", "K2", "K3", "K4"]
FUR = ["K1", "A0", "E1", "E2"]


def _unit(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


L_DIR = _unit(LIGHT)


class Figure:
    # A figure built from shaded parts drawn back to front on a w x h key grid, then outlined.
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.parts = []
        self.marks = []

    # New "L" mask image for drawing one part.
    def _mask(self):
        return Image.new("L", (self.w, self.h), 0)

    # Add a part from a mask image, shaded as a soft dome of edge radius r in ramp (bias shifts it lighter).
    def add(self, m, ramp, r=3.0, bias=0.0, flat=False, sep=True):
        self.parts.append((m, ramp, r, bias, flat, sep))
        return self

    # Part from one or more polygons.
    def poly(self, ramp, *shapes, **kw):
        m = self._mask()
        d = ImageDraw.Draw(m)
        for pts in shapes:
            d.polygon([tuple(p) for p in pts], fill=255)
        return self.add(m, ramp, **kw)

    # Part from an ellipse box (x0, y0, x1, y1).
    def oval(self, ramp, box, **kw):
        m = self._mask()
        ImageDraw.Draw(m).ellipse(box, fill=255)
        return self.add(m, ramp, **kw)

    # Part along a polyline of width w with round joints (limbs, staffs, tails).
    def limb(self, ramp, pts, w, **kw):
        m = self._mask()
        d = ImageDraw.Draw(m)
        d.line([tuple(p) for p in pts], fill=255, width=w)
        for x, y in pts:
            r = (w - 1) / 2
            d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        kw.setdefault("r", max(1.5, w / 2))
        return self.add(m, ramp, **kw)

    # Part along a polyline whose width eases from joint to joint (muscled limbs, tapering drapery).
    def taper(self, ramp, pts, widths, **kw):
        m = self._mask()
        d = ImageDraw.Draw(m)
        for (x0, y0), (x1, y1), w0, w1 in zip(pts, pts[1:], widths, widths[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) * 2))
            for i in range(n + 1):
                t = i / n
                r = (w0 + (w1 - w0) * t - 1) / 2
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        kw.setdefault("r", max(1.5, max(widths) / 2))
        return self.add(m, ramp, **kw)

    # A 1 px line of one key drawn over the shaded parts before the outline (folds, muscle and inner lines).
    def line(self, key, pts):
        rows, x0, y0 = _line_grid(pts)
        self.marks.append((rows, {"#": key}, x0, y0))
        return self

    # Hand-drawn grid laid over the shaded figure after rendering (faces, hands, ornaments).
    def mark(self, rows, keys, x0, y0):
        self.marks.append((rows, keys, x0, y0))
        return self

    # Key grid of the figure: parts shaded and separated by dark lines, marks applied, outline and warm rim on the lit side.
    def render(self, rim_dirs=((-1, 0), (0, -1)), rim=True):
        px = [[None] * self.w for _ in range(self.h)]
        owner = [[-1] * self.w for _ in range(self.h)]
        for i, (m, ramp, r, bias, flat, sep) in enumerate(self.parts):
            mp = m.load()
            mask = [[mp[x, y] > 0 for x in range(self.w)] for y in range(self.h)]
            shade = _dome(mask, ramp, r, bias, flat)
            for (x, y), k in shade.items():
                px[y][x] = k
                owner[y][x] = i
        for y in range(self.h):
            for x in range(self.w):
                i = owner[y][x]
                if i < 0:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    u, v = x + dx, y + dy
                    if 0 <= u < self.w and 0 <= v < self.h and owner[v][u] > i and self.parts[owner[v][u]][5]:
                        px[y][x] = self.parts[i][1][0]
                        break
        for rows, keys, x0, y0 in self.marks:
            for j, row in enumerate(rows):
                for i, c in enumerate(row):
                    x, y = x0 + i, y0 + j
                    if c != "." and 0 <= x < self.w and 0 <= y < self.h:
                        px[y][x] = keys[c]
        solid = [[k is not None for k in row] for row in px]
        out = [r[:] for r in px]
        for y in range(self.h):
            for x in range(self.w):
                if solid[y][x]:
                    if rim and px[y][x] != OUTLINE and any(not _at(solid, x + dx, y + dy) for dx, dy in rim_dirs):
                        out[y][x] = WARM_RIM.get(px[y][x], px[y][x])
                    continue
                if any(_at(solid, x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    out[y][x] = OUTLINE
        return out

    # The same figure turned a quarter turn anticlockwise before shading, so the light still falls from the top left.
    def turned(self):
        out = Figure(self.h, self.w)
        for m, *rest in self.parts:
            out.parts.append((m.transpose(Image.Transpose.ROTATE_90), *rest))
        for rows, keys, x0, y0 in self.marks:
            w = max(len(r) for r in rows)
            rows = [r.ljust(w, ".") for r in rows]
            rot = ["".join(rows[c][w - 1 - r] for c in range(len(rows))) for r in range(w)]
            out.marks.append((rot, keys, y0, self.w - x0 - w))
        return out

    # Draw the figure with its lowest solid row on ground and its left edge at x0.
    def stand(self, cv, x0, ground, flip=False):
        g = self.render(rim_dirs=((1, 0), (0, -1))) if flip else self.render()
        bottom = max(y for y, row in enumerate(g) if any(k is not None for k in row))
        self.draw(cv, x0, ground - bottom, flip)

    # Draw the rendered figure onto a canvas with its top-left at (x0, y0), mirrored if flip; the warm rim
    # stays on the screen's left and top either way.
    def draw(self, cv, x0, y0, flip=False, **kw):
        if flip:
            kw.setdefault("rim_dirs", ((1, 0), (0, -1)))
        g = self.render(**kw)
        for y, row in enumerate(g):
            for x, k in enumerate(row):
                if k is not None:
                    cv.set(x0 + (self.w - 1 - x if flip else x), y0 + y, k)


# Grid rows ("#" set, "." clear) of a 1 px polyline through pts, with its top-left corner.
def _line_grid(pts):
    cells = set()
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
        for i in range(n + 1):
            cells.add((round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)))
    xs, ys = [c[0] for c in cells], [c[1] for c in cells]
    gx, gy = min(xs), min(ys)
    rows = [["."] * (max(xs) - gx + 1) for _ in range(max(ys) - gy + 1)]
    for x, y in cells:
        rows[y - gy][x - gx] = "#"
    return ["".join(r) for r in rows], gx, gy


def _at(solid, x, y):
    return 0 <= y < len(solid) and 0 <= x < len(solid[0]) and solid[y][x]


# Shade a mask as a rounded dome of edge radius r lit by LIGHT: {(x, y): key}, bands lightly dithered.
def _dome(mask, ramp, r, bias, flat):
    d = distance(mask)
    h, w = len(mask), len(mask[0])

    def height(x, y):
        if not (0 <= x < w and 0 <= y < h):
            return 0.0
        v = min(d[y][x], r)
        return math.sqrt(max(0.0, r * r - (r - v) ** 2))
    out = {}
    n = len(ramp)
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if flat:
                t = 0.55 + bias
            else:
                gx = (height(x + 1, y) - height(x - 1, y)) / 2
                gy = (height(x, y + 1) - height(x, y - 1)) / 2
                nv = _unit((-gx, -gy, 1.0))
                t = 0.18 + 0.82 * max(0.0, sum(a * b for a, b in zip(nv, L_DIR))) + bias
            t = max(0.0, min(0.999, t)) * n
            i = int(t)
            if i + 1 < n and t - i > 0.82 + 0.16 * bayer(x, y):
                i += 1
            out[(x, y)] = ramp[min(i, n - 1)]
    return out
