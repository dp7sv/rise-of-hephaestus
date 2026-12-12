from hhart.atlas import Sheet

from . import seed
from .palette import PAL
from .ui_ends import dead, victory
from .ui_kit import blank, grid, inked
from .ui_title import title

PANEL = 24
BORDER = 8
BAR_W, BAR_H = 24, 10
BAR_CAP = 8
ICON = 16
SELECT = 20
SMALL = 10
CURSOR = 8
SELECT_ARM = 5

PANEL_CORNER = [
    "kkkkkkkk",
    "kwwwwwww",
    "kwkkkkkk",
    "kwkccccc",
    "kwkckkkk",
    "kwkckcck",
    "kwkckkck",
    "kwkcccck",
]

BAR_CAP_ROWS = [
    ".kkkkkkk",
    "kwwwwwww",
    "kww.....",
    "kww.....",
    "kww.....",
    "kww.....",
    "kww.....",
    "kww.....",
    "kwwwwwww",
    ".kkkkkkk",
]

PHLEGETHON = [
    ".......2......",
    ".......22.....",
    "......222.....",
    "..2...2122..2.",
    "..22..21122.22",
    ".222.221w12.22",
    ".2122221w1222.",
    "22112211ww122.",
    "2211w1211ww122",
    "221ww111www122",
    "221wwww1www122",
    "221wwwwwwww122",
    ".221wwwwww122.",
    "..2211ww1122..",
    "....222222....",
]

LETHE = [
    "......2.......",
    "......22......",
    ".....212......",
    ".....212...2..",
    ".2..21w12..22.",
    ".22.21w12.212.",
    ".212.1ww12.12.",
    "..212ww1w1212.",
    "..21wwwww1w12.",
    ".221w1www1w122",
    ".21ww1wwwww12.",
    ".21wwww1www12.",
    "..21wwwww1w12.",
    "..221wwwww122.",
    "....2222222...",
]

ACHERON = [
    "....222.......",
    "...21122......",
    "...2..12......",
    "......212.....",
    ".....2112..2..",
    "....21w12.212.",
    "...21ww12.212.",
    "..21www1221w2.",
    ".21wwwwww11w2.",
    ".21ww11wwww12.",
    ".21w1111www12.",
    ".21w1111www12.",
    "..21w11www12..",
    "...221111122..",
    ".....22222....",
]

HEART = [
    "..........",
    "..kk..kk..",
    ".kRRkkRRk.",
    "kRwRRRRRRk",
    "kRwRRRRRRk",
    "kRRRRRRRRk",
    ".kRRRRRRk.",
    "..kRRRRk..",
    "...kRRk...",
    "....kk....",
]

COIN = [
    "...kkkk...",
    "..kOOOOk..",
    ".kOOkkOok.",
    "kOOkOOkOok",
    "kOOkOOkOok",
    "kOOkOOkOok",
    "kOOOkkOOok",
    ".kOOOOOok.",
    "..kooook..",
    "...kkkk...",
]

CURSOR_ROWS = [
    "kk......",
    "kOkk....",
    "kOOOkk..",
    "kOOOOOk.",
    "kooooook",
    "koookk..",
    "kokk....",
    "kk......",
]


# Nine-slice panel: black edge, slip rule, black gap, clay rule, and a clay stud in each corner; plain black inside.
def panel():
    img = blank(PANEL, PANEL, "K0")
    corner = grid(PANEL_CORNER)
    edge = [row[BORDER - 1] for row in PANEL_CORNER]
    for i in range(PANEL):
        for d, ch in enumerate(edge):
            key = seed.CHARS[ch]
            for x, y in ((i, d), (i, PANEL - 1 - d), (d, i), (PANEL - 1 - d, i)):
                img.putpixel((x, y), PAL.rgba(key))
    for flip_x in (False, True):
        for flip_y in (False, True):
            c = corner
            if flip_x:
                c = c.transpose(0)
            if flip_y:
                c = c.transpose(1)
            img.paste(c, (PANEL - BORDER if flip_x else 0, PANEL - BORDER if flip_y else 0))
    return img


# Bar frame: slip rules top and bottom with heavier slip end caps, rounded corners, see-through interior.
def bar():
    img = blank(BAR_W, BAR_H)
    cap = grid(BAR_CAP_ROWS)
    edge = [row[BAR_CAP - 1] for row in BAR_CAP_ROWS]
    for x in range(BAR_W):
        for y, ch in enumerate(edge):
            if ch != ".":
                img.putpixel((x, y), PAL.rgba(seed.CHARS[ch]))
    img.paste(cap, (0, 0))
    img.paste(cap.transpose(0), (BAR_W - BAR_CAP, 0))
    return img


# Selection frame: a K0 edge around a gold rule, with bright gold L-brackets on the corners; see-through inside.
def select():
    img = blank(SELECT, SELECT)
    last = SELECT - 1
    for y in range(SELECT):
        for x in range(SELECT):
            d = min(x, y, last - x, last - y)
            if d > 1:
                continue
            near = min(x, last - x) < SELECT_ARM and min(y, last - y) < SELECT_ARM
            key = "F1" if near else ("K0" if d == 0 else "F0")
            img.putpixel((x, y), PAL.rgba(key))
    return img


# The three flame icons in FireType order, each its own shape in its flame's colours, inked and centred in 16x16.
def flames():
    out = []
    for rows, name in ((PHLEGETHON, "phlegethon"), (LETHE, "lethe"), (ACHERON, "acheron")):
        img = blank(ICON, ICON)
        inked(img, grid(rows, seed.FLAMES[name]), 1, 0)
        out.append(img)
    return out


# Build the ui and screens sheets.
def build(out_dir):
    sheet = Sheet()
    items = {
        "ui.panel": [panel()], "ui.bar": [bar()], "ui.flames": flames(), "ui.select": [select()],
        "ui.heart": [grid(HEART)], "ui.coin": [grid(COIN)], "ui.cursor": [grid(CURSOR_ROWS)],
    }
    for name, frames in items.items():
        for i, f in enumerate(frames):
            PAL.check(f, f"{name}[{i}]")
        sheet.add(name, frames)
    sheet.save(out_dir, "ui")
    screens = Sheet()
    for name, make in (("screen.title", title), ("screen.dead", dead), ("screen.victory", victory)):
        img = make()
        PAL.check(img, name)
        screens.add(name, [img])
    screens.save(out_dir, "screens")
