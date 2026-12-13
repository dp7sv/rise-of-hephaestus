import math

from PIL import Image, ImageDraw

from . import seed
from .palette import PAL, rgba

BLACK = PAL["K0"] + (255,)
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


# Transparent w x h canvas.
def new(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


# Image of a char grid in the seed alphabet plus extra char -> key entries.
def g(rows, extra=None, name="boss_ocean"):
    return seed.sprite(rows, extra, name)


# Alpha-composite part onto img in place at (x, y).
def put(img, part, x, y):
    img.alpha_composite(part, (int(x), int(y)))


# Filled disc of radius r about the real point (cx, cy), sampled at pixel centres.
def disc(img, cx, cy, r, key):
    col = rgba(key)
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r and 0 <= x < img.width and 0 <= y < img.height:
                img.putpixel((x, y), col)


# Filled polygon without antialiasing.
def poly(img, pts, key):
    ImageDraw.Draw(img).polygon([(round(x), round(y)) for x, y in pts], fill=rgba(key))


# 1 px polyline.
def line(img, pts, key):
    ImageDraw.Draw(img).line([(round(x), round(y)) for x, y in pts], fill=rgba(key), width=1)


# Point on a cubic Bezier at t.
def bez(p, t):
    u = 1 - t
    return tuple(u * u * u * p[0][i] + 3 * u * u * t * p[1][i] + 3 * u * t * t * p[2][i] + t * t * t * p[3][i]
                 for i in range(2))


# Unit tangent of a cubic Bezier at t.
def bez_tan(p, t):
    u = 1 - t
    d = [3 * u * u * (p[1][i] - p[0][i]) + 6 * u * t * (p[2][i] - p[1][i]) + 3 * t * t * (p[3][i] - p[2][i])
         for i in range(2)]
    n = math.hypot(*d) or 1.0
    return d[0] / n, d[1] / n


# Flat tube along a cubic Bezier, radius easing from r0 to r1: the union of discs along the curve.
def tube(img, ctrl, r0, r1, key):
    n = max(12, int(sum(math.dist(ctrl[i], ctrl[i + 1]) for i in range(3)) * 2))
    for i in range(n + 1):
        t = i / n
        x, y = bez(ctrl, t)
        disc(img, x, y, r0 + (r1 - r0) * t, key)


# 1 px line along a cubic Bezier between t0 and t1.
def bez_line(img, ctrl, key, t0=0.0, t1=1.0):
    n = 60
    pts = [bez(ctrl, t0 + (t1 - t0) * i / n) for i in range(n + 1)]
    line(img, pts, key)


# Tile a two-symbol pattern ("X" in fg) over the pixels of img that currently have colour key `on`.
def pattern_on(img, rows, on, fg, ox=0, oy=0, box=None):
    want = PAL[on]
    ph, pw = len(rows), len(rows[0])
    x0, y0, x1, y1 = box or (0, 0, img.width, img.height)
    px = img.load()
    for y in range(y0, y1):
        for x in range(x0, x1):
            p = px[x, y]
            if p[3] and p[:3] == want and rows[(y + oy) % ph][(x + ox) % pw] == "X":
                px[x, y] = rgba(fg)


# Copy with a 1 px contour: C1 where every touching pixel is K0, otherwise K0.
def ink(img):
    out = img.copy()
    src, px = img.load(), out.load()
    w, h = img.size
    clay = rgba("C1")
    for y in range(h):
        for x in range(w):
            if src[x, y][3]:
                continue
            seen = [src[x + dx, y + dy] for dx, dy in NB4
                    if 0 <= x + dx < w and 0 <= y + dy < h and src[x + dx, y + dy][3]]
            if seen:
                px[x, y] = clay if all(s == BLACK for s in seen) else BLACK
    return out


# Remove lone pixels of key whose 4-neighbours hold at most one pixel of the same key, replacing them with fill.
def despeckle(img, key, fill):
    want, col = rgba(key), rgba(fill)
    px = img.load()
    w, h = img.size
    lone = []
    for y in range(h):
        for x in range(w):
            if px[x, y] != want:
                continue
            same = sum(1 for dx, dy in NB4 if 0 <= x + dx < w and 0 <= y + dy < h and px[x + dx, y + dy] == want)
            if same <= 1:
                lone.append((x, y))
    for p in lone:
        px[p] = col


# Turn pixels of key that touch a pixel of other (4-neighbours) into fg: a 1 px line on key's side of the seam.
def seam(img, key, other, fg="K0"):
    want, near, col = rgba(key), rgba(other), rgba(fg)
    px = img.load()
    w, h = img.size
    marks = [(x, y) for y in range(h) for x in range(w) if px[x, y] == want and
             any(0 <= x + dx < w and 0 <= y + dy < h and px[x + dx, y + dy] == near for dx, dy in NB4)]
    for p in marks:
        px[p] = col


# Copy of img keeping only the pixels where mask is opaque.
def clip(img, mask):
    out = new(*img.size)
    out.paste(img, (0, 0), mask.getchannel("A"))
    return out


# Raise if img holds colours outside the palette or partial alpha.
def check(img, name):
    PAL.check(img, name)
    if any(a not in (0, 255) for a in img.getchannel("A").getdata()):
        raise ValueError(f"{name}: partial alpha")
