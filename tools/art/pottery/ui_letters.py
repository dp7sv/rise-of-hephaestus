from .ui_kit import blank, rect

CAP = 28
DESIGN = 24
STROKE = 3
GAP = 5
SPACE = 14

GLYPHS = {
    "H": (15, [[(0, 0), (0, 24)], [(14, 0), (14, 24)], [(0, 12), (14, 12)]]),
    "E": (13, [[(12, 0), (0, 0), (0, 24), (12, 24)], [(0, 12), (10, 12)]]),
    "L": (12, [[(0, 0), (0, 24), (12, 24)]]),
    "O": (17, [[(5, 0), (11, 0), (16, 5), (16, 19), (11, 24), (5, 24), (0, 19), (0, 5), (5, 0)]]),
    "R": (15, [[(0, 24), (0, 0), (10, 0), (14, 4), (14, 8), (10, 12), (0, 12)], [(7, 12), (14, 24)]]),
    "I": (1, [[(0, 0), (0, 24)]]),
    "G": (16, [[(15, 4), (11, 0), (5, 0), (0, 5), (0, 19), (5, 24), (11, 24), (15, 20), (15, 13), (9, 13)]]),
    "W": (21, [[(0, 0), (5, 24), (10, 6), (15, 24), (20, 0)]]),
    "A": (17, [[(0, 24), (8, 0), (16, 24)], [(3, 15), (13, 15)]]),
    "T": (17, [[(0, 0), (16, 0)], [(8, 0), (8, 24)]]),
    "S": (14, [[(14, 3), (11, 0), (3, 0), (0, 3), (0, 9), (3, 12), (11, 12), (14, 15), (14, 21), (11, 24), (3, 24),
                (0, 21)]]),
    "F": (12, [[(12, 0), (0, 0), (0, 24)], [(0, 12), (10, 12)]]),
    "P": (14, [[(0, 24), (0, 0), (10, 0), (14, 4), (14, 8), (10, 12), (0, 12)]]),
    "U": (15, [[(0, 0), (0, 19), (5, 24), (10, 24), (15, 19), (15, 0)]]),
}


# Points of a straight segment, one per pixel step (Bresenham).
def _seg(a, b):
    (x0, y0), (x1, y1) = a, b
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    out = []
    while True:
        out.append((x0, y0))
        if (x0, y0) == (x1, y1):
            return out
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


# Scaled advance of a glyph without its stroke.
def _w(ch):
    return round(GLYPHS[ch][0] * CAP / DESIGN)


# Width in pixels of a word lettered at CAP height.
def width(text):
    w = 0
    for ch in text:
        w += SPACE if ch == " " else _w(ch) + STROKE + GAP
    return w - GAP


# Angular inscription capitals: each stroke a square STROKE-px brush dragged along straight segments.
def letter(img, text, x, y, key):
    for ch in text:
        if ch == " ":
            x += SPACE
            continue
        strokes = GLYPHS[ch][1]
        for path in strokes:
            path = [(round(u * CAP / DESIGN), round(v * CAP / DESIGN)) for u, v in path]
            for a, b in zip(path, path[1:]):
                for u, v in _seg(a, b):
                    rect(img, x + u, y + v, STROKE, STROKE, key)
        x += _w(ch) + STROKE + GAP
    return x


# Transparent image of a line of lettering.
def word(text, key):
    img = blank(width(text) + 2, CAP + STROKE + 2)
    letter(img, text, 1, 1, key)
    return img
