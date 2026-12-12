from PIL import Image, ImageDraw

from hhart.grid import outline

from . import style
from .palette import PAL, rgba

AREAS = ("hades", "ocean", "forest", "olympus")


# Transparent w x h canvas.
def canvas(w, h):
    return style.canvas(w, h)


# Filled polygon in a palette key, no antialiasing.
def poly(img, pts, key):
    ImageDraw.Draw(img).polygon([tuple(p) for p in pts], fill=rgba(key))


# Polyline 1 px wide in a palette key.
def line(img, pts, key):
    ImageDraw.Draw(img).line([tuple(p) for p in pts], fill=rgba(key), width=1)


# Filled ellipse inside the box (x0, y0, x1, y1), ends inclusive.
def ellipse(img, box, key, edge=None):
    ImageDraw.Draw(img).ellipse(list(box), fill=rgba(key) if key else None, outline=rgba(edge) if edge else None)


# Outline-only ellipse in a palette key.
def ring(img, box, key):
    ImageDraw.Draw(img).ellipse(list(box), outline=rgba(key))


# Filled rectangle w x h at (x, y).
def rect(img, x, y, w, h, key):
    style.rect(img, x, y, w, h, key)


# One pixel.
def px(img, x, y, key):
    style.px(img, x, y, key)


# Key of the pixel at (x, y), or None if transparent or outside.
def key_at(img, x, y):
    if not (0 <= x < img.width and 0 <= y < img.height):
        return None
    c = img.getpixel((x, y))
    return PAL.key_of(c) if c[3] else None


# Char grid stamped at (x, y) with seed chars plus extra, optionally mirrored.
def stamp(img, rows, x, y, extra=None, flip=False):
    style.stamp(img, rows, x, y, extra, flip)


# Copy with a 1 px outer contour; corners adds diagonal neighbours.
def contour(img, key="K0", corners=False):
    return outline(img, PAL[key], outer_only=True, corners=corners)


# Black-figure finish: a C1 clay contour around the shape, then the K0 ring outside it.
def black_figure(img):
    return contour(contour(img, "C1"), "K0")


# Pixels of img that are opaque, as a set of (x, y).
def solid(img):
    a = img.getchannel("A").load()
    return {(x, y) for y in range(img.height) for x in range(img.width) if a[x, y]}


# Paint key over every opaque pixel of img whose key is in keys (all opaque when keys is None) and that the mask allows.
def repaint(img, key, keys=None, where=None):
    p = img.load()
    col = rgba(key)
    for y in range(img.height):
        for x in range(img.width):
            if not p[x, y][3] or (where and not where(x, y)):
                continue
            if keys is None or PAL.key_of(p[x, y]) in keys:
                p[x, y] = col


# Tile a two-symbol pattern over the pixels of img that already have one of the given keys.
def pattern_on(img, rows, keys, fg, ox=0, oy=0):
    ph, pw = len(rows), len(rows[0])
    p = img.load()
    col = rgba(fg)
    for y in range(img.height):
        for x in range(img.width):
            if p[x, y][3] and PAL.key_of(p[x, y]) in keys and rows[(y + oy) % ph][(x + ox) % pw] == "X":
                p[x, y] = col


# Check every frame against the palette and return them.
def checked(frames, name):
    for i, f in enumerate(frames):
        PAL.check(f, f"{name}[{i}]")
        for _, (r, g, b, a) in f.getcolors(1 << 16) or []:
            if a not in (0, 255):
                raise ValueError(f"{name}[{i}]: alpha {a}")
    return frames


# Test strip: each frame composited at its anchor on all four area floors, scaled up.
def test_strip(frames, anchor, scale=3, pad=12, areas=AREAS):
    w, h = frames[0].size
    cw, ch = w + 2 * pad, h + 2 * pad
    out = Image.new("RGBA", (cw * len(frames), ch * len(areas)))
    for r, area in enumerate(areas):
        for c, f in enumerate(frames):
            g = style.ground(area, cw, ch)
            g.paste(f, (pad, pad), f)
            out.paste(g, (c * cw, r * ch))
    return out.resize((out.width * scale, out.height * scale), Image.Resampling.NEAREST)



# Manhattan distance of every pixel from the True region of a 2D bool grid, capped at limit + 1.
def steps(start, limit):
    h, w = len(start), len(start[0])
    dist = [[0 if start[y][x] else limit + 1 for x in range(w)] for y in range(h)]
    frontier = [(x, y) for y in range(h) for x in range(w) if start[y][x]]
    d = 0
    while frontier and d < limit:
        d += 1
        nxt = []
        for x, y in frontier:
            for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= u < w and 0 <= v < h and dist[v][u] > d:
                    dist[v][u] = d
                    nxt.append((u, v))
        frontier = nxt
    return dist
