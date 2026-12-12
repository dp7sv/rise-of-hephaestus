from .ui_god import dolphin, poseidon, sea
from .ui_hero import stride
from .ui_kit import MEANDER, WAVE, H, W, blank, band, put, rect
from .ui_letters import width, word

TOP_BAND = 6
TITLE_Y = 36
GROUND = 246
HERO_AT = (70, GROUND - 142)
GOD_AT = (322, GROUND - 175 + 14)
SEA_X = 176
DOLPHIN_AT = (226, 196)


# Three-dot word divider of an inscription.
def divider(img, x, y, key):
    for i in range(3):
        rect(img, x, y + i * 10 + 3, 3, 3, key)


# The title screen: meander band, lettered title, the hero facing Poseidon across a wave-scroll sea, wave band, calm black below.
def title():
    img = blank(W, H, "K0")
    rect(img, 0, TOP_BAND - 2, W, 1, "C1")
    band(img, MEANDER, TOP_BAND, "K0", "C1")
    y = TOP_BAND + len(MEANDER) + 4
    rect(img, 0, y + 1, W, 1, "C1")

    words = ["HELL", "OR", "HIGHWATER"]
    gap = 22
    total = sum(width(w) for w in words) + gap * (len(words) - 1)
    x = (W - total) // 2
    for i, w in enumerate(words):
        put(img, word(w, "W0"), x - 1, TITLE_Y - 1)
        x += width(w)
        if i < len(words) - 1:
            divider(img, x + (gap - 3) // 2, TITLE_Y, "C1")
            x += gap

    put(img, stride(), *HERO_AT)
    put(img, poseidon(), *GOD_AT)
    put(img, dolphin(), *DOLPHIN_AT)
    sea(img, SEA_X, W + 2, GROUND - 16, GROUND)
    rect(img, 0, GROUND, W, 1, "K0")
    band(img, WAVE, GROUND + 1, "K0", "C1")
    rect(img, 0, GROUND + len(WAVE) + 6, W, 1, "C1")
    return img
