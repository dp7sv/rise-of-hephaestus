from PIL import Image, ImageDraw

from .ui_paint import band

CAP = 40
STEM = 7
THIN = 3
BAR = 5
SERIF = 3
OVER = 3
TRACK = 5
SPACE = 18

# Serifed vertical stem from x with slab serifs at top and bottom (sides "lr", "l" or "r").
def _stem(d, x, top="lr", bottom="lr", y0=0, y1=CAP):
    d.rectangle((x, y0, x + STEM - 1, y1 - 1), fill=255)
    for y, sides in ((y0, top), (y1 - SERIF, bottom)):
        if not sides:
            continue
        a = x - OVER if "l" in sides else x
        b = x + STEM - 1 + OVER if "r" in sides else x + STEM - 1
        d.rectangle((a, y, b, y + SERIF - 1), fill=255)
        by = y + SERIF if y == y0 else y - 1
        d.rectangle((a + 1 if "l" in sides else a, by, b - 1 if "r" in sides else b, by), fill=255)


# Parallelogram stroke from top x (xt) to bottom x (xb), horizontal width w.
def _diag(d, xt, xb, w, y0=0, y1=CAP):
    d.polygon([(xt, y0), (xt + w - 1, y0), (xb + w - 1, y1 - 1), (xb, y1 - 1)], fill=255)


# Horizontal foot or head serif centred under x..x+w.
def _foot(d, x, w, y):
    d.rectangle((x - OVER, y, x + w - 1 + OVER, y + SERIF - 1), fill=255)


# Ring between an outer and inner ellipse box.
def _ring(img, outer, inner):
    d = ImageDraw.Draw(img)
    d.ellipse(outer, fill=255)
    d.ellipse(inner, fill=0)


# Letter H drawn into a glyph mask; returns its advance width.
def _H(img, d):
    _stem(d, OVER)
    _stem(d, OVER + 22)
    d.rectangle((OVER, 17, OVER + 28, 17 + BAR - 1), fill=255)
    return OVER * 2 + 29


# Letter E drawn into a glyph mask; returns its advance width.
def _E(img, d):
    x = OVER
    _stem(d, x, top="l", bottom="l")
    d.rectangle((x, 0, x + 24, BAR - 1), fill=255)
    d.rectangle((x + 22, 0, x + 24, 9), fill=255)
    d.rectangle((x, 17, x + 18, 17 + BAR - 1), fill=255)
    d.rectangle((x + 17, 15, x + 18, 23), fill=255)
    d.rectangle((x, CAP - BAR, x + 26, CAP - 1), fill=255)
    d.rectangle((x + 24, CAP - 11, x + 26, CAP - 1), fill=255)
    return x + 27


# Letter L drawn into a glyph mask; returns its advance width.
def _L(img, d):
    x = OVER
    _stem(d, x, top="lr", bottom="l")
    d.rectangle((x, CAP - BAR, x + 25, CAP - 1), fill=255)
    d.rectangle((x + 23, CAP - 12, x + 25, CAP - 1), fill=255)
    return x + 26


# Letter I drawn into a glyph mask; returns its advance width.
def _I(img, d):
    _stem(d, OVER)
    return OVER * 2 + STEM


# Letter O drawn into a glyph mask; returns its advance width.
def _O(img, d):
    w = 36
    _ring(img, (0, 0, w - 1, CAP - 1), (STEM + 1, 4, w - STEM - 2, CAP - 5))
    return w


# Letter G drawn into a glyph mask; returns its advance width.
def _G(img, d):
    w = 36
    _ring(img, (0, 0, w - 1, CAP - 1), (STEM + 1, 4, w - STEM - 2, CAP - 5))
    d.rectangle((w - 12, 9, w, 21), fill=0)
    d.polygon([(w - 15, 4), (w - 1, 4), (w - 1, 9), (w - 15, 9)], fill=0)
    d.rectangle((w - 6, 2, w - 3, 11), fill=255)
    d.rectangle((w - 16, 21, w - 1, 21 + BAR - 1), fill=255)
    d.rectangle((w - STEM, 21, w - 1, CAP - 6), fill=255)
    return w


# Letter R drawn into a glyph mask; returns its advance width.
def _R(img, d):
    x = OVER
    _stem(d, x, top="l", bottom="lr")
    d.rectangle((x, 0, x + 16, BAR - 1), fill=255)
    d.rectangle((x, 19, x + 16, 19 + BAR - 1), fill=255)
    bowl = Image.new("L", img.size, 0)
    _ring(bowl, (x + 2, 0, x + 27, 23), (x + 9, BAR, x + 19, 18))
    bowl.paste(0, (0, 0, x + 14, img.height))
    img.paste(255, mask=bowl)
    d.polygon([(x + 12, 22), (x + 20, 22), (x + 30, CAP - 1), (x + 22, CAP - 1)], fill=255)
    d.rectangle((x + 20, CAP - SERIF, x + 33, CAP - 1), fill=255)
    return x + 34


# Letter W drawn into a glyph mask; returns its advance width.
def _W(img, d):
    _diag(d, 3, 13, STEM)
    _diag(d, 25, 15, THIN)
    _diag(d, 24, 34, STEM)
    _diag(d, 46, 36, THIN)
    _foot(d, 3, STEM, 0)
    _foot(d, 24, STEM, 0)
    d.rectangle((43, 0, 52, SERIF - 1), fill=255)
    return 53


# Letter A drawn into a glyph mask; returns its advance width.
def _A(img, d):
    _diag(d, 16, 4, THIN)
    _diag(d, 15, 27, STEM)
    d.rectangle((14, 0, 21, 2), fill=255)
    d.rectangle((9, 25, 30, 25 + BAR - 2), fill=255)
    _foot(d, 4, THIN, CAP - SERIF)
    _foot(d, 27, STEM, CAP - SERIF)
    return 38


# Letter T drawn into a glyph mask; returns its advance width.
def _T(img, d):
    w = 36
    d.rectangle((0, 0, w - 1, BAR - 1), fill=255)
    d.rectangle((0, 0, 2, 10), fill=255)
    d.rectangle((w - 3, 0, w - 1, 10), fill=255)
    _stem(d, (w - STEM) // 2, top="", bottom="lr")
    return w


# Letter P drawn into a glyph mask; returns its advance width.
def _P(img, d):
    x = OVER
    _stem(d, x, top="l", bottom="lr")
    d.rectangle((x, 0, x + 16, BAR - 1), fill=255)
    d.rectangle((x, 20, x + 16, 20 + BAR - 1), fill=255)
    bowl = Image.new("L", img.size, 0)
    _ring(bowl, (x + 2, 0, x + 27, 24), (x + 9, BAR, x + 19, 19))
    bowl.paste(0, (0, 0, x + 14, img.height))
    img.paste(255, mask=bowl)
    return x + 28


# Letter F drawn into a glyph mask; returns its advance width.
def _F(img, d):
    x = OVER
    _stem(d, x, top="l", bottom="lr")
    d.rectangle((x, 0, x + 24, BAR - 1), fill=255)
    d.rectangle((x + 22, 0, x + 24, 9), fill=255)
    d.rectangle((x, 18, x + 17, 18 + BAR - 1), fill=255)
    d.rectangle((x + 16, 15, x + 17, 25), fill=255)
    return x + 25


# Letter U drawn into a glyph mask; returns its advance width.
def _U(img, d):
    x, w = OVER, 30
    _stem(d, x, top="lr", bottom="", y1=CAP - 14)
    d.rectangle((x + w - THIN - 1 - OVER, 0, x + w - 1, SERIF - 1), fill=255)
    d.rectangle((x + w - THIN - 1, 0, x + w - 2, CAP - 14), fill=255)
    bowl = Image.new("L", img.size, 0)
    _ring(bowl, (x, CAP - 30, x + w - 2, CAP - 1), (x + STEM, CAP - 30 - BAR, x + w - THIN - 2, CAP - 1 - BAR))
    bowl.paste(0, (0, 0, img.width, CAP - 15))
    img.paste(255, mask=bowl)
    return x + w + 2


# Letter S drawn into a glyph mask from two offset rings: the upper opens down-right, the lower up-left.
def _S(img, d):
    w = 28
    mid = CAP // 2
    top = Image.new("L", img.size, 0)
    _ring(top, (1, 0, w - 2, mid + 2), (1 + STEM, BAR, w - 3 - THIN, mid + 2 - BAR))
    top.paste(0, (w // 2, mid - 8, img.width, img.height))
    img.paste(255, mask=top)
    low = Image.new("L", img.size, 0)
    _ring(low, (0, mid - 3, w - 1, CAP - 1), (THIN + 1, mid - 3 + BAR, w - 1 - STEM, CAP - 1 - BAR))
    low.paste(0, (0, 0, w // 2, mid + 8))
    img.paste(255, mask=low)
    d.rectangle((w - 5, 1, w - 2, 11), fill=255)
    d.rectangle((0, CAP - 12, 3, CAP - 2), fill=255)
    return w


LETTERS = {"H": _H, "E": _E, "L": _L, "I": _I, "O": _O, "G": _G, "R": _R, "W": _W, "A": _A, "T": _T, "P": _P, "F": _F, "U": _U, "S": _S}


# "L" mask of a word set in the title letters, with its width.
def word_mask(text):
    img = Image.new("L", (len(text) * 60 + 20, CAP), 0)
    x = 0
    for ch in text:
        if ch == " ":
            x += SPACE
            continue
        g = Image.new("L", (64, CAP), 0)
        w = LETTERS[ch](g, ImageDraw.Draw(g))
        img.paste(255, (x, 0), mask=g)
        x += w + TRACK
    return img.crop((0, 0, x - TRACK, CAP))


# Letter one line of the title onto the canvas at (x0, y0): bronze-gold faces with lit edges,
# a dark bronze extrusion down-right and a black outline around everything.
def letter_line(cv, text, x0, y0):
    m = word_mask(text)
    mp = m.load()
    w, h = m.size
    face = {(x, y) for y in range(h) for x in range(w) if mp[x, y]}
    depth = 3
    ext = {}
    for x, y in face:
        for k in range(1, depth + 1):
            p = (x + k, y + k)
            if p not in face and (p not in ext or ext[p] > k):
                ext[p] = k
    solid = face | set(ext)
    rim = set()
    for x, y in solid:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                p = (x + dx, y + dy)
                if p not in solid:
                    rim.add(p)
    for x, y in rim:
        cv.set(x0 + x, y0 + y, "K0")
    for (x, y), k in ext.items():
        cv.set(x0 + x, y0 + y, "B0" if k == 1 else ("R0" if k == 2 else "K1"))
    for x, y in face:
        t = 1 - y / (h - 1)
        if y < h * 0.48:
            key = band(["N1", "F2", "F3"], 0.35 + t * 0.9, x0 + x, y0 + y, 0.5)
        else:
            key = band(["B1", "N0", "N1"], 0.15 + (t * 2) * 0.9, x0 + x, y0 + y, 0.5)
        up = (x, y - 1) not in face
        left = (x - 1, y) not in face
        down = (x, y + 1) not in face
        right = (x + 1, y) not in face
        if up or left:
            key = "F3" if y < h * 0.6 else "F2"
        elif down or right:
            key = "B1" if y > h * 0.4 else "N0"
        cv.set(x0 + x, y0 + y, key)
    return w


# Width in pixels of a title line.
def line_width(text):
    return word_mask(text).size[0]

