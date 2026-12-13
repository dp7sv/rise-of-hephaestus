from PIL import ImageDraw

from PIL import Image

from .palette import rgba
from .ui_body import REACH, Pen, inked_head, layer_of, pattern_on, skin
from .ui_heph import FALL, body, hephaestus
from .ui_throne import HERA_HEAD, ROSETTE
from .ui_kit import WAVE, H, W, band, blank, inked, line, oval, pattern, poly, put, rect

CLOUD_LOBES = [(-10, 74, 26), (22, 70, 22), (52, 76, 20), (84, 70, 24), (118, 74, 22), (150, 76, 18), (176, 86, 14),
               (200, 84, 14), (222, 88, 10), (240, 90, 6)]
CLOUD_BOTTOM = 96
STYLOBATE_Y = 66
COLUMNS = (24, 52, 80, 108, 136)
COLUMN_W = 10
COLUMN_TOP = 40
ARCHITRAVE = (16, 154, 30, 40)
TRIGLYPH = ["X.X.......", "X.X.......", "X.X.......", "X.X......."]
HERA_AT = (198, 26)
HERA = {"neck": (30, 24), "pelvis": (19, 56)}
HERA_HEAD_AT = (32, 13)
HERA_ROBE = [(-9, 2), (-4, -1), (5, -1), (9, 3), (10, 12), (8, 22), (10, 40), (-10, 40), (-8, 22), (-10, 10)]
HERA_FOLDS = [[(-6, 4), (6, 4)], [(-4, 24), (-5, 38)], [(2, 24), (3, 38)]]
HERA_VEIL = [(22, 6), (26, 4), (22, 18), (14, 34), (6, 54), (0, 60), (2, 44), (10, 22)]
HERA_VEIL_FOLDS = [[(18, 14), (6, 46)], [(14, 14), (4, 40)]]
HERA_VEIL_EDGE = [(26, 5), (22, 18), (14, 34), (6, 54), (0, 60)]
HERA_ARMS = (((27, 29), (37, 40), (47, 53)), ((36, 30), (47, 41), (57, 54)))
SEA_Y = 352
FALL_X = 376
FALL_BOTTOM = 344
HAMMER_AT = ((350, 292), (362, 310))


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


# Hera leaning out from the clouds, crowned and veiled in her red robe with white rosettes; the arms are drawn
# separately, in front of the clouds.
def hera(img):
    pen = Pen(ox=HERA_AT[0], oy=HERA_AT[1])
    fig = layer_of(img)
    layer = layer_of(img)
    pen.poly(layer, HERA_VEIL, "W0")
    for pts in HERA_VEIL_FOLDS:
        pen.line(layer, pts, "K0")
    pen.line(layer, HERA_VEIL_EDGE, "R1", 2)
    inked(fig, layer)
    layer = layer_of(img)
    pen.poly(layer, body(HERA, HERA_ROBE), "R1")
    pattern_on(layer, ROSETTE, "R1", "W0")
    for pts in HERA_FOLDS:
        pen.line(layer, body(HERA, pts), "K0")
    inked(fig, layer)
    head = layer_of(img)
    pen.part(head, HERA_HEAD, HERA_HEAD_AT)
    inked_head(fig, head)
    put(img, fig)


# Hera's arms reaching down past the edge of the clouds after her son.
def hera_arms(img):
    pen = Pen(ox=HERA_AT[0], oy=HERA_AT[1])
    for arm in HERA_ARMS:
        layer = layer_of(img)
        pen.arm(layer, *arm, key="W0", scale=0.65)
        pen.part(layer, skin(REACH, "w"), arm[2], 1, anchor=(0, 2))
        inked(img, layer)


# The sea at the foot of the screen: a wave-scroll band on clay closing the picture.
def sea(img):
    rect(img, 0, SEA_Y - 2, W, 1, "C1")
    y = band(img, WAVE, SEA_Y, "K0", "C1")
    rect(img, 0, y, W, H - y, "C1")


# Hephaestus falling headlong toward the sea, arms flung down and legs kicking, his hammer tumbling beside him.
def falling(img):
    fig = hephaestus(FALL, 1.0, w=130, h=150, oy=30).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    fig = fig.crop(fig.getbbox())
    put(img, fig, FALL_X, FALL_BOTTOM - fig.height)
    layer = blank(W, H)
    Pen().hammer(layer, list(HAMMER_AT), 16, 7)
    inked(img, layer)
