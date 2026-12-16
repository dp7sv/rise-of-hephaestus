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

PIERCE = [
    "..........oOO.",
    ".........oOwOo",
    "...CCC..oOwOo.",
    "..CkkkCoOwOo..",
    ".Ck...oOwOo...",
    ".Ck..oOwOoC...",
    ".Ck.oOwOo.kC..",
    "..CoOwOo..kC..",
    "..oOwOo..kC...",
    ".oOOoCkkkC....",
    ".oOo..CCC.....",
    "oOo...........",
    "oo............",
    "..............",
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

MAUL = [
    "........C.....",
    ".......CCC....",
    "......CCkCC...",
    ".....CCkCCCC..",
    "....CCkCCCCCC.",
    ".....kCCCCCCCC",
    "......CCCCCkC.",
    ".....bcCCCkC..",
    "....bcb.CkC...",
    "...bcb...C....",
    "..bcb.........",
    ".bcb..........",
    "bcb...........",
    "bb............",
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

BELLOWS = [
    "..............",
    "cc............",
    ".cbcc.........",
    "..bcccccc.....",
    "..bbbbbbbcc...",
    "...RkRkRkbbcC.",
    "...RkRkRkRkCCC",
    "...RkRkRkRkCCO",
    "...RkRkRkbbcC.",
    "..bbbbbbbcc...",
    "..bcccccc.....",
    ".cbcc.........",
    "cc............",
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

TONGS = [
    "..cc......cc..",
    "..crRooooRrc..",
    "..cRoOOOOoRc..",
    "..crRooooRrc..",
    "..cc......cc..",
    "...cc....cc...",
    "....cc..cc....",
    ".....ckkc.....",
    "....cc..cc....",
    "...cc....cc...",
    "..cc......cc..",
    ".cc........cc.",
    ".cc........cc.",
    ".bb........bb.",
]

TROUGH = [
    ".....w..w.....",
    "....w..w......",
    ".....w..w.....",
    "......w..w....",
    "..............",
    "..............",
    "eeeeeeeeeeeeee",
    "eSSSSSSSSSSSSe",
    "eSaaSSSSSaaSSe",
    "eSSSSaaSSSSSSe",
    "wwwwwwwwwwwwww",
    "eEEEEEEEEEEEEe",
    "EEEEEEEEEEEEEE",
    "..............",
]

NET = [
    "......OO......",
    ".....o..o.....",
    "....o.oo.o....",
    "...o.o..o.o...",
    "..o.o....o.o..",
    ".o.o......o.o.",
    "O.O........O.O",
    ".o.o......o.o.",
    "o...o....o...o",
    ".o...o..o...o.",
    "..o...OO...o..",
    ".o.o.o..o.o.o.",
    "o...O....O...o",
    ".o.o......o.o.",
]

MIRROR = [
    "....bbbbbb....",
    "...bCCCCCCb...",
    "..bCOwwCCCCb..",
    "..bCwwCCCCCb..",
    "..bCwCCCCCCb..",
    "..bCCCCCCCcb..",
    "..bCCCCCCccb..",
    "...bCCCcccb...",
    "....bbbbbb....",
    "......cc......",
    ".....cCCc.....",
    "......cc......",
    "......cc......",
    ".....bbbb.....",
]

ANVIL = [
    "..............",
    "..............",
    "..............",
    "wwwwwwwwwwwww.",
    ".ddddddddddddd",
    "..ddddddddddd.",
    "....dddddddd..",
    ".....dddddd...",
    "......dddd....",
    "......dddd....",
    ".....dddddd...",
    "....dwddddddd.",
    "...dddddddddd.",
    "..............",
]

LODESTONE = [
    "..............",
    "..............",
    ".....e........",
    "....bbbbb..e..",
    "...bCCbddbbe..",
    "..bCbdeddddb..",
    ".bbdddddddedd.",
    "ebddeddddddde.",
    ".bddddddeddd..",
    ".ddddeddddddd.",
    "..ddddddddeddd",
    "...dddedddd...",
    ".....dddd.e...",
    "..............",
]

THREAD = [
    "..............",
    "......RRRR....",
    "....RRrRRrRR..",
    "...RrRRrRRrRR.",
    "...RRrRRrRRrR.",
    "..RrRRrRRrRRR.",
    "..RRrRRrRRrRR.",
    "..RRRrRRrRRrR.",
    "...RRRrRRrRR..",
    "...RRRRrRRR...",
    "....RRRRRR....",
    ".R...RRRR.....",
    "..R...R.......",
    "...RRR........",
]

FENNEL = [
    "..........o...",
    ".........oOo..",
    "........oOwOo.",
    "........oOOOo.",
    ".......lGooo..",
    "......lGG.....",
    ".....lGG......",
    "....ggGg......",
    "....lGG.......",
    "...lGG........",
    "..lGG.........",
    ".ggGg.........",
    ".lGG..........",
    "lGG...........",
]

HARMONIA = [
    "..o........o..",
    ".o..........o.",
    ".o..........o.",
    ".oO........Oo.",
    "..o........o..",
    "..oO......Oo..",
    "...o......o...",
    "...oO....Oo...",
    "....oo..oo....",
    "...oOkRRkOo...",
    "....oRwRRo....",
    ".....RRRR.....",
    "......RR......",
    "..............",
]

WHETSTONE = [
    "..........w...",
    "..........O...",
    "........wOOOw.",
    "..........O...",
    "......eee.w...",
    "....eewwwe....",
    "..eewwwwwee...",
    "eewwwwwweeE...",
    "ewwwwwweeEE...",
    "eeeeweeeEE....",
    ".EEeeeeEE.....",
    "..EEEEEE......",
    "..............",
    "..............",
]

AMBROSIA = [
    "......O.......",
    "..O........O..",
    ".......w......",
    ".....wwww.....",
    "....wOwwOw....",
    "...wOwOwwOw...",
    "..wwOwwOwwOw..",
    "oooooooooooooo",
    "oOOOOOOOOOOOOo",
    ".oOkOkOkOkOOo.",
    "..oOOOOOOOOo..",
    "...oooooooo...",
    ".....oooo.....",
    "..............",
]

OBOL = [
    "..............",
    "....wwww......",
    "...wwwwwwe....",
    "..wweeeeee.e..",
    ".wweekeekeE...",
    ".wwekkkkkeEE..",
    ".wwekwkkwkeE..",
    ".wweekkkkeeE..",
    ".wweekkkkeeE..",
    ".wweeekkeeeE..",
    "..wweeeeeeE...",
    "...wEEEEEE....",
    "....EEEEE.....",
    "..............",
]

GREEN = {"R": "V2", "r": "V1"}
STONE = {"E": "W2"}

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
    (PIERCE, None),
    (AEGIS, None),
    (ICHOR, None),
    (WINGS, None),
    (HAND, None),
    (MAUL, None),
    (BOREAS, None),
    (BELLOWS, None),
    (STYX, None),
    (TONGS, STONE),
    (TROUGH, STONE),
    (NET, STONE),
    (MIRROR, STONE),
    (ANVIL, STONE),
    (LODESTONE, STONE),
    (THREAD, STONE),
    (FENNEL, STONE),
    (HARMONIA, STONE),
    (WHETSTONE, STONE),
    (AMBROSIA, STONE),
    (OBOL, STONE),
]


# A grid centred in a w x h cell at an explicit top-left (x, y).
def place(rows, w, h, x, y, extra=None):
    return paste(blank(w, h), seed.sprite(rows, extra), x, y)


# One item icon: a 14 px drawing centred in 16 px with a K0 ring.
def item(rows, extra):
    img = place(rows, ICON, ICON, 1, 1, extra)
    return style.contour(img)


# The item icons in ItemId order.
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

