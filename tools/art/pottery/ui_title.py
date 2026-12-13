from .ui_kit import MEANDER, H, W, blank, band, put, rect
from .ui_letters import width, word
from .ui_return import procession

TOP_BAND = 6
LINES = (("THE", "RISE", "OF"), ("HEPHAESTUS",))
LINE_Y = (28, 63)
GAP = 22
GROUND = 252
FIG_K = 1.1
SATYR_X, MULE_X, GOD_X = 74, 172, 322


# Three-dot word divider of an inscription.
def divider(img, x, y, key):
    for i in range(3):
        rect(img, x, y + i * 10 + 3, 3, 3, key)


# One centred line of inscription capitals with dot dividers between the words.
def inscribe(img, words, y):
    total = sum(width(w) for w in words) + GAP * (len(words) - 1)
    x = (W - total) // 2
    for i, w in enumerate(words):
        put(img, word(w, "W0"), x - 1, y - 1)
        x += width(w)
        if i < len(words) - 1:
            divider(img, x + (GAP - 3) // 2, y, "C1")
            x += GAP


# The title screen: meander band, the title lettered in two lines, the Return of Hephaestus as a red-figure frieze
# over a meander border, calm black below for the menu.
def title():
    img = blank(W, H, "K0")
    rect(img, 0, TOP_BAND - 2, W, 1, "C1")
    band(img, MEANDER, TOP_BAND, "K0", "C1")
    y = TOP_BAND + len(MEANDER) + 4
    rect(img, 0, y + 1, W, 1, "C1")
    for words, ly in zip(LINES, LINE_Y):
        inscribe(img, words, ly)
    procession(img, GROUND, SATYR_X, MULE_X, GOD_X, FIG_K)
    rect(img, 0, GROUND, W, 1, "C1")
    y = band(img, MEANDER, GROUND + 1, "K0", "C1")
    rect(img, 0, y + 1, W, 1, "C1")
    return img
