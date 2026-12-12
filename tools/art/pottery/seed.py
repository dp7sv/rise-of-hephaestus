from hhart.grid import CLEAR, grid

from .palette import PAL

CHARS = {
    "k": "K0", "d": "K1",
    "b": "C0", "c": "C1", "C": "C2",
    "w": "W0", "e": "W1",
    "r": "R0", "R": "R1",
    "o": "F0", "O": "F1", "u": "L0", "U": "L1", "m": "M0", "M": "M1",
    "s": "S0", "S": "S1", "a": "S2",
    "g": "V0", "G": "V1", "l": "V2",
}
HATCH = {"h": "C0"}
HATCH_STEP = 3

FLAMES = {
    "phlegethon": {"2": "F0", "1": "F1"},
    "lethe": {"2": "L0", "1": "L1"},
    "acheron": {"2": "M0", "1": "M1"},
}

HERO_CAST = [
    "......bbbbb.............",
    ".....bkkkkkbb...........",
    ".....bkkwwwwk...........",
    ".....bkkkkcccc..........",
    ".....bkkkckkccc.........",
    ".....bkkkcccccc.........",
    "......bkkcccck.......o..",
    "......bkkcccc.....o.oO..",
    "........kccck.....oOOwo.",
    ".....RRRwwwwwk.....OOwOo",
    "....RRRrwwkwwwwccccccwOo",
    "...RRRrRwwkwwwwkcccccOOo",
    "...RRrRRwwkwwwwk...oOOo.",
    "..RRrRRRwwkwwwwk....oo..",
    "..RRrRRwwwkwwwwk........",
    "..RrRRRkkkkkkkkk........",
    "..RrRRwwkwwkwwwwk.......",
    ".RrRRwwwkwwwkwwwwk......",
    ".RrR.wwkwwwwkwwwwk......",
    ".Rr..wkwwwwwkwwwwwk.....",
    "Rr...kkkkkkkkkkkkkk.....",
    "......kcck...kcck.......",
    "......kcck....kcck......",
    ".....kcck......kcck.....",
    ".....kcck.......kcck....",
    "....kCCk.........kCCk...",
    "....kCCk.........kCCk...",
    "...kCCk...........kCCk..",
    "...kCCk...........kCCk..",
    "..kcck............kcck..",
    ".kccck............kcccck",
    ".kkkk.............kkkkkk",
]

HERO_IDLE = [
    "......bbbbb.............",
    ".....bkkkkkbb...........",
    ".....bkkwwwwk...........",
    ".....bkkkkcccc..........",
    ".....bkkkckkccc.........",
    ".....bkkkcccccc.........",
    "......bkkcccck..........",
    "......bkkcccc...........",
    "........kccck...........",
    ".....RRwwwwwwk..........",
    "....RRrwwkwwwwk.........",
    "....RRrwwkwwwkck........",
    "....RrRwwkwwwkcck.......",
    "....RrRwwkwwwkcck.......",
    "....RrRwwkwwwkcck.......",
    "....RrRkkkkkkkcck.......",
    "....RrRwwkwwkwkcck......",
    "...RrRwwkwwwkwwkOk......",
    "...RrRwwkwwwkwwwk.......",
    "...Rr.wkwwwwkwwwwk......",
    "...R..kkkkkkkkkkkk......",
    "........kcck.kcck.......",
    "........kcck.kcck.......",
    "........kcck.kcck.......",
    "........kCCk.kCCk.......",
    "........kCCk.kCCk.......",
    "........kCCk.kCCk.......",
    "........kCCk.kCCk.......",
    "........kcck.kcck.......",
    "........kcck.kcck.......",
    "........kccckkcccck.....",
    "........kkkkkkkkkkk.....",
]

SKELETON = [
    ".w..rrrrrr..........",
    ".w.rRRRRRRr.........",
    "kwkRrrrrrRRr........",
    ".C.r.kkkkkkr........",
    ".C..kCCCCCCk........",
    ".C.kCCCCCCCCk.......",
    ".C.kkkkkkkkkk.......",
    ".C.kCwwwwwwwk.......",
    ".C.kCwwwkkwwk.......",
    ".C..kwwwkkwwk.......",
    ".C..kwwwwwkwk.......",
    ".C...kwkwkwk........",
    ".C....kwwk..........",
    ".C..kwwwwkkkkk......",
    ".C.kwkwwkwwwwwkk....",
    ".Ckwkwwkwcccccwwk...",
    ".Cwkwwkwccckcccwk...",
    ".Cwkwkwwcckkkccwk...",
    ".Ck.kwwkcckwkccwk...",
    ".C..kwkwcckkkccwk...",
    ".C..kwwkwccckccwk...",
    ".C..kwkkwwcccccwk...",
    ".C...kwkkwwwwwwk....",
    ".C...kwwwkkkkkk.....",
    ".C...kwk.kwk........",
    ".C...kwk..kwk.......",
    ".C..kwk....kwk......",
    ".C..kwk....kwk......",
    ".C.kwwk....kwwk.....",
    ".C.kkkk....kkkkk....",
]

SHADE = [
    "...........ww...........",
    "..........whhw..........",
    ".........whhhhw.........",
    "........whhhhhhw........",
    ".......whhhhhhhhw.......",
    "......whhhwwwwhhhw......",
    "......whhwkkkkwhhw......",
    ".....whhwkkkkkkwhhw.....",
    ".....whhwkRkkRkwhhw.....",
    ".....whhwkkkkkkwhhw.....",
    "....whhhwkkkkkkwhhhw....",
    "....whhhhwkkkkwhhhhw....",
    "...whhhhhhwwwwhhhhhhw...",
    "..whhwhhhhhhhhhhhhwhhw..",
    ".whhw.whhhhhhhhhhw.whhw.",
    "whhw..whhhhhhhhhhw..whhw",
    "ww....whhhhhhhhhhw....ww",
    "......whhhhhhhhhhw......",
    "......whhhhhhhhhhw......",
    ".....whhhhhhhhhhhhw.....",
    ".....whhhhhhhhhhhhw.....",
    ".....whhhhhhhhhhhhw.....",
    "....whhhhhhhhhhhhhhw....",
    "....whhhhhhhhhhhhhhw....",
    "....whhhwhhhhwhhhhhw....",
    "...whhhw.whhw.whhhhhw...",
    "...whhw..whhw..whhhw....",
    "...whw...whw....whw.....",
    "..whw....whw.....ww.....",
    "..ww.....ww.......w.....",
    ".w.......w..............",
    "w.......................",
]

URCHIN = [
    "............................",
    "............................",
    ".............ww.............",
    ".............ww.............",
    "........w....ww....w........",
    "........ww...ww...ww........",
    "........wwwkkkkkkwww........",
    ".........kkcccccckk.........",
    "....www.kcccccccccck.www....",
    ".....wwkccckkkkkkccckww.....",
    "......wkcckcccccckcckw......",
    "......kcckcccccccckcck......",
    "......kcckcckkkkcckcck......",
    "..wwwwkcckckwkkwkckcckwwww..",
    "..wwwwkcckckwkkwkckcckwwww..",
    "......kcckcckkkkcckcck......",
    "......kcckcccccccckcck......",
    "......wkcckcccccckcckw......",
    ".....wwkccckkkkkkccckww.....",
    "....www.kcccccccccck.www....",
    ".........kkcccccckk.........",
    "........wwwkkkkkkwww........",
    "........ww...ww...ww........",
    "........w....ww....w........",
    ".............ww.............",
    ".............ww.............",
    "............................",
    "............................",
]

STATUE = [
    "cc............................cc",
    "ckc..........................ckc",
    "ckkc........................ckkc",
    "ckckc..........ccc.........ckckc",
    ".ckckc........ckkkc.......ckckc.",
    ".ckkckc......ckkkkkc.....ckckkc.",
    "..ckkckc.....ckckkkkc...ckckkc..",
    "..ckkkckc....kkkkkkkc..ckckkkc..",
    "..cckkkckc...ckkkkkc..ckckkkcc..",
    "..ckckkkckc...ckkkc..ckckkkckc..",
    "...cckkkkckc..ckkkc.ckckkkkcc...",
    "...ckckkkkckcckkkkkckckkkkckc...",
    "....cckkkkkkckkkkkkkckkkkkcc....",
    "....ckckkkkkckkkkkkkckkkkckc....",
    ".....cc.ckkkckckkkckckkc.cc.....",
    "........cckkckkcccckckcc........",
    "............ckkkkkkkc...........",
    "............ckkkckkkc...........",
    "............ckkkckkkc...........",
    "............ckkkckkkc...........",
    "...........ckkkkckkkkc..........",
    "...........ckkkckkkkkc..........",
    "...........ckkkckkckkc..........",
    "...........ckkkckkckkc..........",
    "..........ckkkkckkckkkc.........",
    "..........ckkkkckkkckkc.........",
    "..........ckkkckkkkckkc.........",
    "..........ckkkckkkkckkc.........",
    "..........ckkkkkkkkkkkc.........",
    "..........ccccccccccccc.........",
    "....kkkkkkkkkkkkkkkkkkkkkkkk....",
    "....kwwwwwwwwwwwwwwwwwwwwwwk....",
    "....kkkkkkkkkkkkkkkkkkkkkkkk....",
    ".....kccccccccccccccccccccck....",
    ".....kckkkkkkckkkkkkckkkkkck....",
    ".....kckcccckckcccckckccccck....",
    ".....kckckkckckckkckckckkcck....",
    ".....kckckcckckckcckckckccck....",
    ".....kckckkkkckckkkkckckkkck....",
    ".....kckcccccckcccccckccccck....",
    ".....kckkkkkkkkkkkkkkkkkkkck....",
    ".....kccccccccccccccccccccck....",
    "....kkkkkkkkkkkkkkkkkkkkkkkkk...",
    "....kwwwwwwwwwwwwwwwwwwwwwwwk...",
    "...kbbbbbbbbbbbbbbbbbbbbbbbbbk..",
    "...kbbbbbbbbbbbbbbbbbbbbbbbbbk..",
    "...kkkkkkkkkkkkkkkkkkkkkkkkkkk..",
    "................................",
]

CHEST = [
    "...kkkkkkkkkkkkkkkkkk...",
    "..kccccccccccccccccccck.",
    ".kcckccccccccccccccckcck",
    ".kcckccccccccccccccckcck",
    ".kwwwwwwwwwwwwwwwwwwwwwk",
    ".kkkkkkkkkkkkkkkkkkkkkkk",
    ".kcckccccckwwwkccccckcck",
    ".kcckccccckwkwkccccckcck",
    ".kkkkkkkkkkwwwkkkkkkkkkk",
    ".kcckccccckkwkkccccckcck",
    ".kcckcckcccccccckckckcck",
    ".kcckckckcccccckckckkcck",
    ".kcckkcccccccccccckckcck",
    ".kcckccccccccccccccckcck",
    ".kcckccccccccccccccckcck",
    ".kwwwwwwwwwwwwwwwwwwwwwk",
    ".kkkkkkkkkkkkkkkkkkkkkkk",
    "..kk................kk..",
    "........................",
    "........................",
]

HEART = [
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
    "..kkk..",
    ".kOOok.",
    "kOOkOok",
    "kOOkOok",
    "kOOkOok",
    ".kooob.",
    "..kkk..",
]

FIREBALL = [
    "..........222...",
    "....2...2222222.",
    "..22..2221111122",
    "22..222211www112",
    "..2222221wwww112",
    "..2222221wwww112",
    "22..222211www112",
    "..22..2221111122",
    "....2...2222222.",
    "..........222...",
]

FLAME_ICON = [
    "....2....",
    "....22...",
    "...222...",
    "...2122..",
    "..21122..",
    "..21w12.2",
    ".221w122.",
    ".21www12.",
    "221www112",
    ".21www12.",
    "..22222..",
]

HAND_FLAME = [
    "..2..",
    ".212.",
    "21w12",
    ".212.",
]

LAVA_MOTIF = [
    "....OOOO....",
    "..OO....OO..",
    ".O..kkkk..O.",
    "..kk....kk..",
    "kk........kk",
    "............",
    "............",
    "..kk........",
    ".kOOk.......",
    "..kk........",
    "............",
    "............",
]

MEANDER = [
    "XXXXXXX.",
    "X.....X.",
    "X.XXX.X.",
    "X.X.X.X.",
    "X.X...X.",
    "X.XXXXX.",
    "X.......",
    "XXXXXXXX",
]

MINI_MEANDER = [
    "XXXXX.",
    "X...X.",
    "X.X.X.",
    "X.XXX.",
    "X.....",
    "XXXXXX",
]

WAVE = [
    "............",
    "......XXX...",
    "....XX...X..",
    "...X..XX..X.",
    "..X..X..X.X.",
    ".X...X.XX.X.",
    "X.....X..X..",
    "XXXXXXXXXXXX",
]

RINGS = [
    "....kkkk....",
    "..kk....kk..",
    ".k..kkkk..k.",
    ".k.k....k.k.",
    "k.k..ww..k.k",
    "k.k.wwww.k.k",
    "k.k.wwww.k.k",
    "k.k..ww..k.k",
    ".k.k....k.k.",
    ".k..kkkk..k.",
    "..kk....kk..",
    "....kkkk....",
]

SPIKE = [
    "..kk",
    ".kww",
    "kwww",
    ".kww",
    "..kk",
]

TONGUE = [
    "XX.XX.XX",
    "XX.XX.XX",
    "XX.XX.XX",
    ".X..X..X",
]

IVY = [
    "...XX...........",
    "..XXXX..........",
    "..XXXX.X........",
    "...XX.X.........",
    "XXXXXXXXXXXXXXXX",
    ".........X.XX...",
    "........X.XXXX..",
    "..........XXXX..",
    "...........XX...",
]

RAYS = [
    "...XX...",
    "...XX...",
    "..XXXX..",
    "..XXXX..",
    ".XXXXXX.",
    "XXXXXXXX",
]


# Grid rows padded with "." to a common width.
def even(rows):
    w = max(len(r) for r in rows)
    return [r.ljust(w, ".") for r in rows]


# Char -> RGB palette for a grid: CHARS plus optional extra char -> key entries.
def chars(extra=None):
    m = dict(CHARS)
    if extra:
        m.update(extra)
    return PAL.chars(m)


# RGBA image of a char grid; HATCH chars become a see-through diagonal hatch, e.g. sprite(FIREBALL, FLAMES["lethe"]).
def sprite(rows, extra=None, name="seed"):
    rows = even(rows)
    cols = chars(extra)
    cols.update({c: PAL[k] for c, k in HATCH.items() if c not in cols})
    img = grid(rows, cols, name)
    px = img.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in HATCH and not (extra and ch in extra) and (x + y) % HATCH_STEP:
                px[x, y] = CLEAR
    return img
