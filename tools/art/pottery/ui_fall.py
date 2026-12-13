from PIL import ImageDraw

from .palette import rgba
from .ui_heph import FALL, Pen, hephaestus
from .ui_kit import WAVE, H, W, band, blank, grid, inked, line, oval, pattern, poly, put, rect

CLOUD_LOBES = [(-10, 74, 26), (22, 70, 22), (52, 76, 20), (84, 70, 24), (118, 74, 22), (150, 76, 18), (176, 86, 14),
               (200, 84, 14), (222, 88, 10), (240, 90, 6)]
CLOUD_BOTTOM = 96
STYLOBATE_Y = 66
COLUMNS = (24, 52, 80, 108, 136)
COLUMN_W = 10
COLUMN_TOP = 40
ARCHITRAVE = (16, 154, 30, 40)
TRIGLYPH = ["X.X.......", "X.X.......", "X.X.......", "X.X......."]
HERA_AT = (176, 28)
CROWN = [
    "oooooo",
    "okokok",
    "oooooo",
]
SEA_Y = 352
FALL_AT = (256, 272)
FALL_ANGLE = 155
HAMMER_AT = ((222, 306), (236, 324))


# Cloud bank of Olympus: overlapping slip lobes cut flat below, scalloped K0 lines and a buff underside band.
def clouds(img):
    layer = blank(W, H)
    for x, y, r in CLOUD_LOBES:
        oval(layer, [x - r, y - r, x + r, y + r], "W0")
    cut = blank(W, H)
    cut.paste(layer.crop((0, 0, W, CLOUD_BOTTOM)), (0, 0))
    for x, y, r in CLOUD_LOBES:
        if y + r > CLOUD_BOTTOM - 8:
            ImageDraw.Draw(cut).arc([x - r + 4, y - r + 4, x + r - 4, y + r - 4], 205, 335, fill=rgba("K0"))
    rect(cut, 0, CLOUD_BOTTOM - 6, 244, 6, "W1")
    rect(cut, 0, CLOUD_BOTTOM - 7, 240, 1, "K0")
    alpha = layer.crop((0, 0, W, CLOUD_BOTTOM)).getchannel("A")
    keep = blank(W, H)
    keep.paste(cut.crop((0, 0, W, CLOUD_BOTTOM)), (0, 0), alpha)
    inked(img, keep)


# A Doric colonnade standing on the clouds: stylobate, fluted columns with capitals, and a triglyph frieze.
def temple(img):
    layer = blank(W, H)
    x0, x1, y0, y1 = ARCHITRAVE
    rect(layer, x0 - 4, STYLOBATE_Y, x1 - x0 + 8, 4, "W0")
    rect(layer, x0 - 4, STYLOBATE_Y + 4, x1 - x0 + 8, 1, "K0")
    for x in COLUMNS:
        poly(layer, [(x, COLUMN_TOP + 4), (x + COLUMN_W - 1, COLUMN_TOP + 4), (x + COLUMN_W, STYLOBATE_Y - 1),
                     (x - 1, STYLOBATE_Y - 1)], "W0")
        for fx in (x + 3, x + 6):
            line(layer, [(fx, COLUMN_TOP + 6), (fx, STYLOBATE_Y - 2)], "K0")
        rect(layer, x - 3, COLUMN_TOP, COLUMN_W + 6, 3, "W0")
        rect(layer, x - 3, COLUMN_TOP + 3, COLUMN_W + 6, 1, "K0")
    rect(layer, x0, y0, x1 - x0, y1 - y0, "W0")
    rect(layer, x0, y0 + 3, x1 - x0, 1, "K0")
    pattern(layer, TRIGLYPH, x0 + 2, y0 + 5, x1 - x0 - 4, 4, "K0")
    rect(layer, x0 - 2, y0 - 3, x1 - x0 + 4, 3, "C1")
    inked(img, layer)


# Hera at the edge of the clouds, crowned, reaching down after the son she has thrown.
def hera(img, mourner):
    fig = mourner(((11, 20), (19, 26), (27, 32)), ((20, 19), (28, 26), (33, 33)))
    inked(fig, grid(CROWN), 13, 0)
    fig = fig.crop((0, 0, fig.width, CLOUD_BOTTOM - 8 - HERA_AT[1]))
    put(img, fig, *HERA_AT)


# The sea at the foot of the screen: a wave-scroll band on clay closing the picture.
def sea(img):
    rect(img, 0, SEA_Y - 2, W, 1, "C1")
    y = band(img, WAVE, SEA_Y, "K0", "C1")
    rect(img, 0, y, W, H - y, "C1")


# Hephaestus falling headlong toward the sea, his hammer tumbling beside him.
def falling(img):
    fig = hephaestus(FALL, 1.0, FALL_ANGLE, w=150, h=150, ox=30, oy=46)
    box = fig.getbbox()
    fig = fig.crop(box)
    put(img, fig, *FALL_AT)
    layer = blank(W, H)
    Pen(1.0, pivot=(0, 0)).hammer(layer, list(HAMMER_AT))
    inked(img, layer)
