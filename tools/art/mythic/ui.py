from hhart.atlas import Sheet
from hhart.grid import grid

from .palette import PAL
from .ui_ends import dead, victory
from .ui_title import title

PANEL = 24
BORDER = 8
PANEL_ALPHA = 235
BAR_W, BAR_H = 24, 10
ICON = 16
SELECT = 20

KEYS = {
    "0": "K0", "1": "K1", "2": "K2", "3": "K3", "4": "K4", "5": "K5", "6": "K6", "7": "K7",
    "b": "B0", "B": "B1", "n": "B2", "N": "N1", "y": "F2", "Y": "F3", "F": "F1", "f": "F0",
    "r": "R0", "R": "R1", "e": "R2", "E": "R3",
}

FLAME_SHADES = {
    "phlegethon": {"1": "R2", "2": "F0", "3": "F1", "4": "F2", "5": "F3"},
    "lethe": {"1": "L0", "2": "L1", "3": "L1", "4": "L2", "5": "L3"},
    "acheron": {"1": "M0", "2": "M1", "3": "M1", "4": "M2", "5": "M3"},
}

PHLEGETHON = [
    "................",
    ".......0........",
    "......010.......",
    "......0210..0...",
    ".....02210.010..",
    "..0..023210210..",
    ".010.0233321220.",
    ".021023343322320",
    "..02233443332320",
    "..02344543343320",
    ".023445554443320",
    ".023445555543320",
    "..0234555544320.",
    "..0233444443320.",
    "...00233333200..",
    ".....0000000....",
]

LETHE = [
    ".......0........",
    "......050.......",
    "......0540......",
    ".....05430......",
    "..0..05430...0..",
    ".050.054320..030",
    ".0540554320.0430",
    "..054554432.0320",
    "..0554554433320.",
    ".05545554432320.",
    ".055455544332320",
    "..0545554433320.",
    "..0544554432320.",
    "...05445433320..",
    "....002222200...",
    "......00000.....",
]

ACHERON = [
    "........00......",
    ".......0220.....",
    "......0230......",
    ".....02320......",
    ".....0230...0...",
    "....02330..020..",
    "...023320.0230..",
    "..02334320233 0.",
    "..023444333320..",
    ".0234455544320..",
    ".0234055045320..",
    ".0234055045320..",
    ".0234455544320..",
    "..02344444320...",
    "...002333200....",
    ".....00000......",
]

HEART = [
    "..........",
    "..00..00..",
    ".0EE00Ee0.",
    "0EYEEEEeR0",
    "0EEEEEEeR0",
    "0eEEEEeRR0",
    ".0eEEeRR0.",
    "..0eeRR0..",
    "...0RR0...",
    "....00....",
]

COIN = [
    "...0000...",
    "..0yyyn0..",
    ".0yYyynnB0",
    "0yYynnnnBb",
    "0yynBBnnBb",
    "0ynnBBnBBb",
    "0ynnnnnBBb",
    ".0nnnnBBb0",
    "..0BBBbb0.",
    "...0000...",
]

CURSOR = [
    "....0...",
    "...0y0..",
    "0000yy0.",
    "0BBnnyY0",
    "0bbBnnN0",
    "0000BN0.",
    "...0B0..",
    "....0...",
]


# RGBA image of a grid drawn with KEYS plus optional extra char -> key entries.
def draw(rows, extra=None):
    m = dict(KEYS)
    if extra:
        m.update(extra)
    rows = [r.replace(" ", ".").ljust(len(rows[0]), ".") for r in rows]
    return grid(rows, PAL.chars(m), "ui")


# Nine-slice panel: black edge, bronze line lit top-left, black inner line, translucent dark fill, corner studs.
def panel():
    img = draw(["." * PANEL] * PANEL)
    px = img.load()
    last = PANEL - 1
    for y in range(PANEL):
        for x in range(PANEL):
            d = min(x, y, last - x, last - y)
            if d == 0:
                k, a = "K0", 255
            elif d == 1:
                k = "B2" if y == 1 else ("B1" if x == 1 else "B0")
                a = 255
            elif d == 2:
                k, a = "K0", 255
            else:
                k, a = "K1", PANEL_ALPHA
            px[x, y] = PAL.rgba(k, a)
    stud = [["B2", "B2", "B1"], ["B2", "F3", "B1"], ["B1", "B1", "B0"]]
    for sx, sy in ((1, 1), (last - 3, 1), (1, last - 3), (last - 3, last - 3)):
        for j in range(3):
            for i in range(3):
                px[sx + i, sy + j] = PAL.rgba(stud[j][i])
    return img


# Bar frame: thin black and bronze rim around a transparent interior (fill area x 2..w-2, y 2..8).
def bar():
    img = draw(["." * BAR_W] * BAR_H)
    px = img.load()
    for y in range(BAR_H):
        for x in range(BAR_W):
            corner = (x in (0, BAR_W - 1)) and (y in (0, BAR_H - 1))
            if corner:
                continue
            if x == 0 or y == 0 or x == BAR_W - 1 or y == BAR_H - 1:
                k = "K0"
            elif y == 1:
                k = "B2"
            elif x == 1:
                k = "B1"
            elif x == BAR_W - 2 or y == BAR_H - 2:
                k = "B0"
            else:
                continue
            px[x, y] = PAL.rgba(k)
    return img


# Selection frame: bright bronze-gold double line with brighter corners, transparent inside.
def select():
    img = draw(["." * SELECT] * SELECT)
    px = img.load()
    last = SELECT - 1
    for y in range(SELECT):
        for x in range(SELECT):
            d = min(x, y, last - x, last - y)
            if d == 0:
                k = "F2" if (x < last and y < last and (x == 0 or y == 0)) else "N1"
            elif d == 1:
                k = "N0" if (x == last - 1 or y == last - 1) else "F1"
            else:
                continue
            near = min(x, last - x) < 4 and min(y, last - y) < 4
            if near and d == 0:
                k = "F3" if (x < 4 and y < 4) else "F2"
            px[x, y] = PAL.rgba(k)
    return img


# The three flame icons in FireType order, each with its own shape.
def flames():
    out = []
    for rows, name in ((PHLEGETHON, "phlegethon"), (LETHE, "lethe"), (ACHERON, "acheron")):
        extra = dict(FLAME_SHADES[name])
        extra["0"] = "K0"
        out.append(draw(rows, extra))
    return out


# Build the ui and screens sheets.
def build(out_dir):
    sheet = Sheet()
    items = {
        "ui.panel": [panel()], "ui.bar": [bar()], "ui.flames": flames(), "ui.select": [select()],
        "ui.heart": [draw(HEART)], "ui.coin": [draw(COIN)], "ui.cursor": [draw(CURSOR)],
    }
    for name, frames in items.items():
        for i, f in enumerate(frames):
            PAL.check(f, f"{name}[{i}]")
        sheet.add(name, frames)
    sheet.save(out_dir, "ui")
    screens = Sheet()
    for name, make in (("screen.title", title), ("screen.dead", dead), ("screen.victory", victory)):
        img = make().image()
        PAL.check(img, name)
        screens.add(name, [img])
    screens.save(out_dir, "screens")
