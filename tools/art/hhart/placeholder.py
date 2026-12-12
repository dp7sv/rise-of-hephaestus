import colorsys

from PIL import Image, ImageDraw

from . import spritelist

DIGITS = {
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "011", "001", "111"],
    "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"],
}


# Draw a number in a 3x5 pixel font with a dark shadow at (x, y).
def tiny_number(img, x, y, n, color=(255, 255, 255, 255), shadow=(0, 0, 0, 255)):
    px = img.load()
    for i, ch in enumerate(str(n)):
        for col, off in ((shadow, 1), (color, 0)):
            for j, row in enumerate(DIGITS[ch]):
                for k, bit in enumerate(row):
                    u, v = x + i * 4 + k + off, y + j + off
                    if bit == "1" and 0 <= u < img.width and 0 <= v < img.height:
                        px[u, v] = col


# Hue in [0, 1) for a sprite category, spread by the golden ratio in sprites.def order.
def hue(name):
    cats = []
    for s in spritelist.sprites():
        c = spritelist.category(s.name)
        if c not in cats:
            cats.append(c)
    c = spritelist.category(name)
    i = cats.index(c) if c in cats else len(cats)
    return (i * 0.6180339887) % 1.0


# RGBA colour from hue, saturation, value.
def hsv(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return (round(r * 255), round(g * 255), round(b * 255), 255)


# Placeholder frames for a sprite: tinted box with border, anchor cross and frame number.
def frames(name):
    d = spritelist.get(name)
    h = hue(name)
    fill, edge = hsv(h, 0.5, 0.32), hsv(h, 0.75, 0.95)
    out = []
    for i in range(d.frames):
        img = Image.new("RGBA", (d.w, d.h), fill)
        dr = ImageDraw.Draw(img)
        dr.rectangle((0, 0, d.w - 1, d.h - 1), outline=edge)
        ax, ay = min(max(d.ax, 0), d.w - 1), min(max(d.ay, 0), d.h - 1)
        arm = 1 if min(d.w, d.h) < 16 else min(5, d.w // 4, d.h // 4)
        dr.line((ax - arm, ay, ax + arm, ay), fill=(255, 255, 255, 255))
        dr.line((ax, ay - arm, ax, ay + arm), fill=(255, 255, 255, 255))
        img.putpixel((ax, ay), (255, 40, 200, 255))
        nw = 4 * len(str(i))
        if ax < nw + 4 and ay < 9:
            tiny_number(img, d.w - nw - 2, d.h - 7, i)
        else:
            tiny_number(img, 2, 2, i)
        out.append(img)
    return out
