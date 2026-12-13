import math

from PIL import Image, ImageDraw

from .palette import rgba
from .ui_kit import blank, grid, inked, line, poly, put

DOTS = ["X...", "....", "..X.", "...."]

ARM_W = (9, 8, 5.5, 6.5, 4.5)
LEG_W = (13, 11, 7, 9, 5)

FIST = [
    ".cccc.",
    "cccccc",
    "ckkkcc",
    "cccccc",
    ".cccc.",
]

OPEN = [
    "....c...",
    "..ccc...",
    "cccccccc",
    "ccccccc.",
    ".ccccc..",
]

REACH = [
    "...cc....",
    ".cccccc..",
    "ccccccccc",
    "cccccccc.",
    ".cc.ccc..",
]

FOOT = [
    "cccc.......",
    "ccccc......",
    "cccccc.....",
    "cccccccccc.",
    "ccccccccccc",
]
FOOT_ANKLE = (2, 1)


# Tile a two-symbol pattern over the pixels of img that are exactly palette key on, drawing "X" in fg.
def pattern_on(img, rows, on, fg):
    src, col, ink = img.load(), rgba(on), rgba(fg)
    ph, pw = len(rows), len(rows[0])
    for y in range(img.height):
        for x in range(img.width):
            if src[x, y] == col and rows[y % ph][x % pw] == "X":
                src[x, y] = ink


# Paste a head layer inked in K0, then turn the contour pixels that touch its K0 hair and lie on bare ground into the
# reserved line of red-figure: a thin key-coloured line parting hair and beard from the black ground.
def inked_head(out, head, key="C1"):
    before = out.copy().load()
    inked(out, head)
    src, dst, col, ink = head.load(), out.load(), rgba("K0"), rgba(key)
    w, h = head.size
    for y in range(h):
        for x in range(w):
            if src[x, y][3] or before[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = x + dx, y + dy
                if 0 <= u < w and 0 <= v < h and src[u, v] == col:
                    dst[x, y] = ink
                    break


# A grid with its skin character c swapped for another.
def skin(rows, ch):
    return [r.replace("c", ch) for r in rows]


# Filled tapering stroke through pts (pixel coordinates) with a width at each point.
def taper(img, pts, widths, key):
    d = ImageDraw.Draw(img)
    col = rgba(key)
    for (x0, y0), (x1, y1), w0, w1 in zip(pts, pts[1:], widths, widths[1:]):
        L = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        d.polygon([(x0 + nx * w0 / 2, y0 + ny * w0 / 2), (x1 + nx * w1 / 2, y1 + ny * w1 / 2),
                   (x1 - nx * w1 / 2, y1 - ny * w1 / 2), (x0 - nx * w0 / 2, y0 - ny * w0 / 2)], fill=col)
    for (x, y), w in zip(pts, widths):
        r = (w - 1) / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)


# Point a fraction t of the way from a to b.
def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


class Pen:
    # Draws design coordinates scaled by k and shifted by (ox, oy) pixels.
    def __init__(self, k=1.0, ox=0, oy=0):
        self.k, self.ox, self.oy = k, ox, oy

    # Points transformed from the design grid, unrounded.
    def raw(self, pts):
        return [(x * self.k + self.ox, y * self.k + self.oy) for x, y in pts]

    # Points transformed from the design grid.
    def sc(self, pts):
        return [(round(x), round(y)) for x, y in self.raw(pts)]

    # One transformed point.
    def at(self, pt):
        return self.sc([pt])[0]

    # Transformed polygon.
    def poly(self, img, pts, key):
        poly(img, self.sc(pts), key)

    # Transformed polyline with a scaled width.
    def line(self, img, pts, key, width=1):
        line(img, self.sc(pts), key, max(1, round(width * self.k)) if width > 1 else 1)

    # A limb: a thick polyline narrowing on its last segment.
    def limb(self, img, pts, key, width, end_width=None):
        self.line(img, pts[:-1], key, width)
        self.line(img, pts[-2:], key, end_width or width)

    # A tapering stroke through design points with design widths.
    def taper(self, img, pts, widths, key):
        taper(img, self.raw(pts), [w * self.k for w in widths], key)

    # An arm from shoulder through elbow to wrist: full shoulder, slim elbow, swelling forearm, narrow wrist.
    def arm(self, img, sh, el, wr, key="C1", scale=1.0):
        pts = [sh, lerp(sh, el, 0.4), el, lerp(el, wr, 0.3), wr]
        self.taper(img, pts, [w * scale for w in ARM_W], key)

    # A leg from hip through knee to ankle: heavy thigh, small knee, swelling calf, slim ankle; knee and calf lines.
    def leg(self, img, hip, knee, ankle, key="C1", scale=1.0, marks=True):
        calf = lerp(knee, ankle, 0.3)
        self.taper(img, [hip, lerp(hip, knee, 0.45), knee, calf, ankle], [w * scale for w in LEG_W], key)
        if not marks:
            return
        dx, dy = ankle[0] - knee[0], ankle[1] - knee[1]
        L = math.hypot(dx, dy) or 1
        ux, uy = dx / L, dy / L
        front = 1 if uy * (hip[0] - knee[0]) - ux * (hip[1] - knee[1]) <= 0 else -1
        f = (knee[0] - uy * front * 1.5, knee[1] + ux * front * 1.5)
        self.line(img, [(f[0] - ux * 1.5, f[1] - uy * 1.5), (f[0] + ux * 1.5, f[1] + uy * 1.5)], "K0")

    # Smith's hammer: a handle from the hand along pts and a bronze head across its far end, banded in K0.
    def hammer(self, img, pts, head_len=18, head_thick=8):
        (x0, y0), (x1, y1) = pts
        L = math.hypot(x1 - x0, y1 - y0)
        fx, fy = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = -fy, fx
        self.line(img, pts, "C0", 3)
        a, t = head_len / 2, head_thick / 2
        corner = [(x1 + nx * u * a + fx * v * t, y1 + ny * u * a + fy * v * t) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.poly(img, corner, "C2")
        for u in (-0.6, 0.6):
            self.line(img, [(x1 + nx * u * a - fx * t, y1 + ny * u * a - fy * t),
                            (x1 + nx * u * a + fx * t, y1 + ny * u * a + fy * t)], "K0")

    # A grid part with its anchor pixel on a design point, turned clockwise in quarter turns.
    def part(self, img, rows, pt, turns=0, anchor=None):
        spr = grid(rows)
        ax, ay = anchor if anchor else (spr.width // 2, spr.height // 2)
        for _ in range(turns % 4):
            spr = spr.transpose(Image.Transpose.ROTATE_270)
            ax, ay = spr.width - 1 - ay, ax
        x, y = self.at(pt)
        put(img, spr, x - ax, y - ay)


# A fresh transparent layer the size of out.
def layer_of(out):
    return blank(out.width, out.height)
