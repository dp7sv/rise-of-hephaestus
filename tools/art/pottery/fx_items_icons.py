from hhart.grid import blank, paste

from . import seed, style

ICON = 16
HEART_CELL = 12
COIN_CELL = 10
BASE_W, BASE_H = 24, 10
TONGUES = ["XXX.", "XXX.", ".X.."]

HEART_BIG = [
    ".kkkk..kkkk.",
    "kRRRRkkRRRRk",
    "kRwwRRRRRRRk",
    "kRwRRRRRRRRk",
    "kRRRRRRRRRRk",
    ".kRRRRRRRRk.",
    "..kRRRRRRk..",
    "...kRRRRk...",
    "....kRRk....",
    ".....kk.....",
]

COIN_SIDE = [
    ".kkk.",
    "kOOok",
    "kOkok",
    "kOkok",
    "kOkok",
    "koook",
    ".kkk.",
]

COIN_BACK = [
    ".kkk.",
    "koOOk",
    "koOOk",
    "koOOk",
    "koOOk",
    "koook",
    ".kkk.",
]

COIN_EDGE = [
    ".k.",
    "kok",
    "kOk",
    "kOk",
    "kOk",
    "kok",
    ".k.",
]

ARYBALLOS = [
    "..............",
    "..............",
    "..............",
    "....RRRRRR....",
    ".....kkkk.....",
    "......RR......",
    "....RRRRRR....",
    "...RRRRRRRR...",
    "...kkkkkkkk...",
    "...RwRwRwRR...",
    "...kkkkkkkk...",
    "....RRRRRR....",
    ".....RRRR.....",
    "..............",
]

AMPHORA = [
    "....RRRRRR....",
    ".....kkkk.....",
    ".RRR.RRRR.RRR.",
    ".R..RRRRRR..R.",
    ".R.RRRRRRRR.R.",
    "..RRRRRRRRRR..",
    "..RkkkkkkkkR..",
    "..RRwRRwRRwR..",
    "..RkkkkkkkkR..",
    "...RRRRRRRR...",
    "....RRRRRR....",
    ".....RRRR.....",
    "......kk......",
    ".....RRRR.....",
]

KYLIX = [
    "..............",
    "..............",
    "..............",
    "..............",
    "...MMMMMMMM...",
    "c.cccccccccc.c",
    "cccwwwwwwwwccc",
    "..cckkkkkkcc..",
    "...cccccccc...",
    ".....cccc.....",
    "......kk......",
    "......cc......",
    "....cccccc....",
    "..............",
]

LEKYTHOS = [
    ".....llll.....",
    "......kk......",
    "......ll.l....",
    ".....llll.l...",
    "....lllllll...",
    "....kkkkkk....",
    "....llllll....",
    "....lklklk....",
    "....llllll....",
    "....kkkkkk....",
    "....llllll....",
    ".....llll.....",
    "......kk......",
    ".....llll.....",
]

SANDAL = [
    "..............",
    "......ccc.....",
    "w.....kck.....",
    "ww....ccc.....",
    "www...kck.....",
    "wwkw..ccc.....",
    ".wwkw.kck.....",
    "..wwkwccc.....",
    "...wwwkckc....",
    "......cccck...",
    "......ccccckc.",
    "......cccccccc",
    ".....CCCCCCCCC",
    "..............",
]

EMBER = [
    "..............",
    "..............",
    "......o.......",
    "......oo......",
    ".....ooo......",
    ".....oOoo.....",
    "....ooOOo.....",
    "....oOwOo.....",
    "...rrooorr....",
    "..rrrrorrrr...",
    "..rrorrrrorr..",
    ".rrrrrrorrrrr.",
    "..............",
    "..............",
]

BLAZE = [
    "......o.......",
    "......oo......",
    ".....ooo......",
    ".....oOoo.....",
    "..o.oOOoo.....",
    "..o.oOOOoo.o..",
    "..oooOOwOo.o..",
    "...ooOOwOooo..",
    "..ooOOwwOOoo..",
    ".oooOOwwwOOo..",
    ".ooOOwwwwOOo..",
    "..oOOwwwwOo...",
    "..ooOOwwOOo...",
    "...oooooooo...",
]

TRINKET = [
    "..............",
    "..............",
    "..............",
    "...........o..",
    "..........oo..",
    "..........oOo.",
    "..........oOo.",
    "....ckkc...o..",
    ".cccccccccccc.",
    "c.cwwwwwwwwcc.",
    "c.cccccccccc..",
    ".ccckkkkkcc...",
    "...cccccc.....",
    "..............",
]

EYE = [
    "..............",
    "..............",
    "..............",
    "..............",
    ".....wwww.....",
    "...wwooooww...",
    ".wwwoOOOOowww.",
    "wwwwoOkkOowwww",
    "wwwwoOkkOowwww",
    ".wwwoOOOOowww.",
    "...wwooooww...",
    ".....wwww.....",
    "..............",
    "..............",
]

TWIN = [
    "...o..........",
    "...oo.........",
    "..ooo.....o...",
    "..oOoo....oo..",
    ".ooOOo...ooo..",
    ".oOwOo...oOoo.",
    "ooOwOOo.ooOOo.",
    "oOwwwOo.oOwOoo",
    "oOwwwOo.oOwwOo",
    "ooOwOoo.ooOwOo",
    ".ooooo...oooo.",
    "..............",
    "..............",
    "..............",
]

ARROW = [
    ".........CCCCC",
    "..........CCCC",
    "..........oCCC",
    ".........oOoCC",
    "........oOcoOC",
    ".......oOcOo..",
    "......oOcOo...",
    ".....oocoo....",
    "....c.oo......",
    "...c..........",
    "..c...........",
    "wwc...........",
    "wcww..........",
    ".ww...........",
]

AEGIS = [
    ".....CCCC.....",
    "...CCCCCCCC...",
    "..CCckckckCC..",
    ".CCkcwwwwckCC.",
    ".CckwwwwwwkcC.",
    "CCcwkkwwkkwcCC",
    "CCkwwwwwwwwkCC",
    "CCcwwwkkwwwcCC",
    "CCkwkkkkkkwkCC",
    ".CcwwRRRRwwcC.",
    ".CCkcwRRwckCC.",
    "..CCckckckCC..",
    "...CCCCCCCC...",
    ".....CCCC.....",
]

ICHOR = [
    "..............",
    "......oo......",
    ".....oooo.....",
    ".....oooo.....",
    "....oooooo....",
    "....oOoooo....",
    "...oOoooooo...",
    "...oOoooooo...",
    "...oOoooooo...",
    "...ooOooooo...",
    "....ooOOoo....",
    ".....oooo.....",
    "..............",
    "..............",
]

WINGS = [
    "..............",
    "w............w",
    "ww..........ww",
    "www........www",
    "wkww......wwkw",
    ".wkww....wwkw.",
    ".wwkwwccwwkww.",
    "..wwkwccwkww..",
    "..wkwwccwwkw..",
    "...wwk..kww...",
    "...wk....kw...",
    "....w....w....",
    "..............",
    "..............",
]

HAND = [
    ".....oo.......",
    "..oo.oo.oo....",
    "..ookookoo....",
    "..ookookookoo.",
    "..ookookookoo.",
    "..ookookookoo.",
    "oo.oooooooooo.",
    "ooooooooooooo.",
    ".ooookoooooo..",
    "..oooooooooo..",
    "...ooooooooo..",
    "....ooooooo...",
    ".....ooooo....",
    ".....OOOOO....",
]

SWORD = [
    "...........CCC",
    "..........CCkC",
    ".........CCkC.",
    "........CCkC..",
    ".......CCkC...",
    "......CCkC....",
    "..o..CCkC.....",
    "..ooCCkC......",
    "...ooCC.......",
    "...RRoo.......",
    "..RRR.oo......",
    ".RRR..........",
    "oRR...........",
    "oo............",
]

BOREAS = [
    "..ccccccc.....",
    ".ckkkkkkkc....",
    "ckkkkkkkkkc...",
    "ckkkkkccccc...",
    "ckkkcccccccc..",
    "ckkcccckkccc..",
    "ckkccccccccc..",
    "ckkcccccccccc.",
    "ckkccCCCcccc..",
    ".ckcCCCCccck.U",
    ".ckccCCcccckUU",
    "..ckkcccccc..U",
    "...ckkkkkc....",
    "....ccccc.....",
]

FORGE = [
    "..CCCCCC......",
    "..CkCCkC......",
    "..CCCCCC...oo.",
    "....bb....oOOo",
    "....bb...e.oo.",
    ".....bb.e.e...",
    "......bbe.e...",
    ".......ebb....",
    "......e.ebb...",
    ".....e.e..bb..",
    "....e.e....bb.",
    "...e.e......bb",
    "..e.e.........",
    "..............",
]

STYX = [
    "....cccccc....",
    "....caaaac....",
    ".....ckkc.....",
    "...cckkkkcc...",
    "c.ckkkkkkkkc.c",
    "cckkkkkkkkkkcc",
    ".ckaakaakaakc.",
    ".ckkkkkkkkkkc.",
    ".ckkkkkkkkkkc.",
    "..ckkkkkkkkc..",
    "...ckkkkkkc...",
    "....cckkcc....",
    "....ckkkkc....",
    "....cccccc....",
]

GREEN = {"R": "V2", "r": "V1"}

ITEMS = [
    (ARYBALLOS, None),
    (AMPHORA, None),
    (KYLIX, None),
    (ARYBALLOS, GREEN),
    (LEKYTHOS, None),
    (AMPHORA, GREEN),
    (SANDAL, None),
    (EMBER, None),
    (BLAZE, None),
    (TRINKET, None),
    (EYE, None),
    (TWIN, None),
    (ARROW, None),
    (AEGIS, None),
    (ICHOR, None),
    (WINGS, None),
    (HAND, None),
    (SWORD, None),
    (BOREAS, None),
    (FORGE, None),
    (STYX, None),
]


# A grid centred in a w x h cell at an explicit top-left (x, y).
def place(rows, w, h, x, y, extra=None):
    return paste(blank(w, h), seed.sprite(rows, extra), x, y)


# One item icon: a 14 px drawing centred in 16 px with a K0 ring.
def item(rows, extra):
    img = place(rows, ICON, ICON, 1, 1, extra)
    return style.contour(img)


# The 21 item icons in ItemId order.
def items():
    return [item(rows, extra) for rows, extra in ITEMS]


# Heart pickup frames: the approved heart and its pulse.
def hearts():
    return [place(seed.HEART, HEART_CELL, HEART_CELL, 1, 2), place(HEART_BIG, HEART_CELL, HEART_CELL, 0, 1)]


# Spinning obol frames: face, turning, edge, back.
def coins():
    return [place(seed.COIN, COIN_CELL, COIN_CELL, 2, 2), place(COIN_SIDE, COIN_CELL, COIN_CELL, 3, 2),
            place(COIN_EDGE, COIN_CELL, COIN_CELL, 4, 2), place(COIN_BACK, COIN_CELL, COIN_CELL, 3, 2)]


# Clay plinth: light top face, slip rule, and a front with a band of tongues, ringed in K0.
def base():
    img = style.canvas(BASE_W, BASE_H)
    style.rect(img, 1, 0, BASE_W - 2, 1, "K0")
    style.rect(img, 0, 1, BASE_W, BASE_H - 1, "K0")
    style.rect(img, 2, 1, BASE_W - 4, 2, "C2")
    style.rect(img, 1, 3, BASE_W - 2, 1, "W0")
    style.rect(img, 1, 5, BASE_W - 2, 3, "C1")
    style.pattern(img, TONGUES, 1, 5, BASE_W - 2, 3, "K0", ox=1)
    style.rect(img, 1, 8, BASE_W - 2, 1, "C0")
    return img

