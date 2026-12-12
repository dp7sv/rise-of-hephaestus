import math

from PIL import Image, ImageDraw

from hhart.grid import paste

from . import seed, style
from .palette import PAL, rgba


# Transparent w x h canvas.
def new(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


# Image of a char grid in the seed alphabet (plus extra char -> key entries).
def g(rows, extra=None, name="enemies_b"):
    return seed.sprite(rows, extra, name)


# New image with part pasted over base at (x, y).
def put(base, part, x=0, y=0):
    return paste(base, part, x, y)


# Filled ellipse centred on (cx, cy) with radii rx, ry (integer pixel box, no antialiasing).
def ellipse(img, cx, cy, rx, ry, key):
    ImageDraw.Draw(img).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=rgba(key))


# Filled disc of radius r centred on pixel (cx, cy), drawn by distance so it is round and symmetric.
def disc(img, cx, cy, r, key, ry=None):
    ry = r if ry is None else ry
    col = rgba(key)
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            if ((x - cx) / (r + 0.5)) ** 2 + ((y - cy) / (ry + 0.5)) ** 2 <= 1.0:
                if 0 <= x < img.width and 0 <= y < img.height:
                    img.putpixel((x, y), col)


# Ring of the given width around (cx, cy): the pixels between radius r - width and r.
def ring(img, cx, cy, r, key, width=1, ry=None):
    ry = r if ry is None else ry
    col = rgba(key)
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            outer = ((x - cx) / (r + 0.5)) ** 2 + ((y - cy) / (ry + 0.5)) ** 2
            inner = ((x - cx) / (r - width + 0.5)) ** 2 + ((y - cy) / (ry - width + 0.5)) ** 2
            if outer <= 1.0 < inner and 0 <= x < img.width and 0 <= y < img.height:
                img.putpixel((x, y), col)


# Filled polygon through points.
def poly(img, pts, key):
    ImageDraw.Draw(img).polygon([(round(x), round(y)) for x, y in pts], fill=rgba(key))


# 1 px polyline through points.
def line(img, pts, key, width=1):
    ImageDraw.Draw(img).line([(round(x), round(y)) for x, y in pts], fill=rgba(key), width=width)


# Set one pixel if inside the image.
def dot(img, x, y, key):
    style.px(img, int(x), int(y), key)


# Copy with a 1 px outer contour in key.
def contour(img, key="K0", corners=False):
    return style.contour(img, key, corners)


# Point at angle a (radians, 0 = right, clockwise on screen) and distance r from (cx, cy).
def polar(cx, cy, a, r):
    return cx + math.cos(a) * r, cy + math.sin(a) * r


# Key of the pixel at (x, y), or None when transparent or off-palette.
def key_at(img, x, y):
    if not (0 <= x < img.width and 0 <= y < img.height):
        return None
    r, g_, b, a = img.getpixel((x, y))
    return PAL.key_of((r, g_, b)) if a else None


# Replace every pixel of one key with another.
def swap(img, old, new_key):
    out = img.copy()
    src = rgba(old)
    dst = rgba(new_key)
    pix = out.load()
    for y in range(out.height):
        for x in range(out.width):
            if pix[x, y] == src:
                pix[x, y] = dst
    return out


# Palette-checked copy of an image.
def checked(img, name):
    PAL.check(img, name)
    return img
