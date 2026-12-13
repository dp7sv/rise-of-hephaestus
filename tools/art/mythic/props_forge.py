import random


from . import props_kit as kit
from .props_kit import Layers
from .props_nature import boulder
from .props_stand import STATUE_H, STATUE_W, figure, plinth

GOLD_FIG = ["B0", "N0", "N1", "F2"]
GOLD_DEEP = ["B0", "N0", "N1", "F2"]
BRONZE = ["K1", "B0", "B1", "B2"]
BASALT = ["K2", "K3", "K4", "K5", "K6"]
SOOT_PLINTH = {"hi": "K5", "top": "K4", "face": "K3", "lo": "K2", "line": "K1"}
BASALT_PLINTH = {"hi": "K4", "top": "K3", "face": "K2", "lo": "K1", "line": "K0"}

MAIDEN = [
    "..........................",
    "........hhhh..............",
    ".......hhhhhh.............",
    "......hhHhhhhh............",
    ".....hhHhhhhhhh...........",
    ".....hHhhhhhhhh...........",
    ".....hhhhhhhfff...........",
    "....hhhhhhhffff...........",
    "....hhhhhhfffeff..........",
    ".....hhhhhfffff...........",
    ".....hhhhhffffff..........",
    "......hhhhfffff...........",
    "......hhhhffff............",
    ".......hh.fff.............",
    "..........ff..............",
    "........bbffbb............",
    "......abbbbbbbaa..........",
    ".....aabbbbbbbbaa..ooooooo",
    ".....aabbbbbbbbbaa..ooooo.",
    ".....aabbbbbbbbb.aa..ccc..",
    ".....aabbbbbbbbb.aa.cc....",
    ".....aavbbbbbbbb..aacc....",
    ".....aabbbbbbbbb..vac.....",
    ".....aannnnnnnnn..........",
    ".....aabbvbbbBbb..........",
    ".....aabbvbbbBbb..........",
    ".....aabbvbbbBbbb.........",
    "......cbbvbbbBbbb.........",
    "......cbbvbbbBbbb.........",
    "......bbbvbbbBbbbb........",
    "......bbvbbbbBbbbb........",
    "......bbvbbbbbBbbb........",
    ".....bbbvbbbbbBbbbb.......",
    ".....bbvbbbbbbBbbbb.......",
    ".....bbvbbbbbbbBbbb.......",
    ".....bbvbbbbbbbBbbbb......",
    ".....bvbbbbBbbbBbbbb......",
    "....bbvbbbbBbbbbBbbb......",
    "....bbvbbbbBbbbbBbbbb.....",
    "....bvbbbbbBbbbbBbbbb.....",
    "....bvbbbbbBbbbbbBbbb.....",
    "....bvbbbbbBbbbbbBbbbb....",
    "...bbvbbbbbBbbbbbBbbbb....",
    "...bvbbbbbbBbbbbbBbbbb....",
    "...bvbbbbbbbBbbbbbBbbbb...",
    "...bvbbbbbbbBbbbbbBbbbb...",
    "..bbvbbbbbbbBbbbbbBbbbbb..",
    "..bvbbbbbbbbBbbbbbBbbbbb..",
    "..bbbbbbbbbbbbbbbbbbbbbb..",
    "......ss.......ss.........",
]
MAIDEN_X, MAIDEN_Y = 11, 2
MAIDEN_KEYS = {"e": "K1"}

CYCLOPS = [
    "............hhhh..............",
    "..........hhhhhhhh............",
    ".........hHhhhhhhhh...........",
    "........hHhhhhhhhhhh..........",
    "........hHhhhhhhhhhh..........",
    "........hhhkkkkkkhhh..........",
    "........hhhkkeeekkhh..........",
    "........hhhhkeEekhhh..........",
    "........hhhhhkkkhhhhh.........",
    "........hhhhhhnhhhhhh.........",
    ".........dhhhhnnhhhhd.........",
    "........dddddmmmdddddd........",
    "........ddvddvddvddvdd........",
    ".......dddvddvddvddvddd.......",
    "....aaaaddvddvddvddvdaaa......",
    "...aaaaaabdvddvddvddbaaaa.....",
    "..aaAaaabbbddvddvdbbbaaaa.....",
    "..aAaa.bbbbbddddbbbbbbaAaa....",
    ".aaAa..bbBbbddddbbbbbb.aaAa...",
    ".aAaa..bbBbbbddbbbbbbb..aaAa..",
    ".aAa...bbbBbbbbbbbbbbb...aaAa.",
    "..aaa..bbbbbbbbbbbbbbb....aaa.",
    "...aaa.bbbbbbbvbbbbbbb....aaa.",
    "....aaffllllllllllllll...ffff.",
    ".....fffllLllllllLllll..fffff.",
    ".....fff.lLllllllLllll..ffsff.",
    "........llLllllllLlll....ss...",
    "........llllll.llllll....ss...",
    "........ggggg...ggggg....ss...",
    "........ggggg...ggggg....ss...",
    "........gGggg...gGggg....ss...",
    "........gGggg...gGggg....ss...",
    "........ggggg...ggggg....ss...",
    "........ggggg...ggggg....ss...",
    "........ggggg...ggggg.MMMMMMMM",
    ".......gggggg...gggggMMMMMMMMM",
    ".......gggggg...gggggMMMMMMMMM",
    "......ggggggg...gggggMMMMMMMMM",
    "......ggggggg...gggggMMMMMMMMM",
    "......ggggggg...ggggg.MMMMMMMM",
]
CYCLOPS_X, CYCLOPS_Y = 7, 12
CYCLOPS_FACE = [
    "...........wwwwww.............",
    "..........owrrrrwo............",
    "..........ooeEeoo.............",
    "...........oeeeo..............",
    "............sss...............",
    ".............w................",
    "............swo...............",
    "..........soooooS.............",
]
CYCLOPS_FACE_Y = 4
CYCLOPS_KEYS = {"e": "F0", "E": "F2", "o": "K1", "w": "K6", "r": "K5", "s": "K2", "S": "K3"}

ETNA_CRACKS = ((9, 59, 6, 1), (33, 69, 4, -1), (37, 57, 5, -1))


# prop.statue Lemnos: a golden handmaiden of Hephaestus offering a shallow bowl, on a soot-dark plinth trimmed with bronze.
def statue_lemnos():
    lay = Layers(STATUE_W, STATUE_H)
    plin = plinth(SOOT_PLINTH)
    for (x, y) in list(plin[2]):
        if y == 55:
            plin[2][(x, y)] = "B1" if x > 6 else "B0"
    for (x, y) in list(plin[0]):
        if y == 70:
            plin[0][(x, y)] = "B1" if x > 5 else "B0"
    for s in plin:
        lay.add(s, sep="K1")
    figure(lay, MAIDEN, MAIDEN_X, MAIDEN_Y, [("s", GOLD_DEEP, 1, 0.0), ("aAv", GOLD_FIG, 2, -0.1),
                                            ("bvB", GOLD_FIG, 4, -0.05), ("n", BRONZE, 1, 0.1),
                                            ("hH", GOLD_DEEP, 3, 0.1), ("f", GOLD_FIG, 3, 0.0),
                                            ("c", GOLD_FIG, 1, 0.1), ("o", BRONZE, 1, 0.25)], fold=1)
    cv = lay.render()
    kit.touch(cv, MAIDEN, MAIDEN_X, MAIDEN_Y, MAIDEN_KEYS)
    kit.outline(cv)
    kit.rim(cv, table={"F3": "F3", "F2": "F3", "N1": "F2", "B2": "F2"})
    return cv


# Flat-faced iron-grey block for the sledge head: lit top, shaded right end, a dark band around the eye.
def sledge_head(cv):
    cells = [(i, j) for j, row in enumerate(CYCLOPS) for i, c in enumerate(row) if c == "M"]
    x0 = min(i for i, _ in cells)
    x1 = max(i for i, _ in cells)
    y0 = min(j for _, j in cells)
    for i, j in cells:
        k = "K4"
        if j == y0:
            k = "K6"
        elif i == x0 or j == y0 + 1:
            k = "K5"
        elif i >= x1 - 1:
            k = "K3"
        if i == x0 + 5 and j > y0:
            k = "K2"
        cv.set(CYCLOPS_X + i, CYCLOPS_Y + j, k)


# prop.statue Etna: a rough-hewn basalt Cyclops forge hand leaning on a sledge, his one eye still glowing.
def statue_etna():
    lay = Layers(STATUE_W, STATUE_H)
    for s in plinth(BASALT_PLINTH):
        lay.add(s, sep="K0")
    figure(lay, CYCLOPS, CYCLOPS_X, CYCLOPS_Y, [("aA", BASALT, 3, 0.05), ("s", BASALT, 1, 0.1),
                                                ("gG", BASALT, 3, 0.0), ("bB", BASALT, 4, 0.1),
                                                ("lL", BASALT[:-1], 2, 0.0), ("dmv", BASALT[:-1], 2, -0.1),
                                                ("hkH", BASALT, 4, -0.15), ("f", BASALT, 2, 0.1),
                                                ("M", BASALT, 2, 0.1)], jitter=0.2, fold=1)
    cv = lay.render()
    sledge_head(cv)
    kit.touch(cv, CYCLOPS_FACE, CYCLOPS_X, CYCLOPS_Y + CYCLOPS_FACE_Y, CYCLOPS_KEYS, glow_keys=("F0", "F2"))
    rng = random.Random(17)
    for x, y, n, dx in ETNA_CRACKS:
        kit.ember_crack(cv, kit.crack_path(x, y, n, rng, dx), rng)
    kit.outline(cv)
    kit.rim(cv)
    return cv


ROCK_CRACK = [(14, 9), (15, 10), (15, 11), (16, 12), (17, 13), (17, 14), (18, 15), (19, 16), (19, 17), (20, 18),
              (21, 19), (21, 20), (22, 21), (23, 22), (23, 23)]
ROCK_FACETS = ((11, 12, 26), (27, 10, 27), (31, 14, 26))


# prop.rock Etna: an angular black basalt boulder with column facets, split by one thin glowing crack.
def rock_etna():
    cv = boulder(74, ["K1", "K2", "K3", "K4"], bias=-0.05)
    for x, y0, y1 in ROCK_FACETS:
        for y in range(y0, y1):
            if cv.get(x, y) and cv.get(x, y - 2):
                cv.set(x, y, "K1")
                if cv.get(x - 1, y) and cv.get(x - 1, y) != "K1":
                    cv.set(x - 1, y, kit.step(cv.get(x - 1, y), 1, ["K1", "K2", "K3", "K4", "K5"]))
    for i, (x, y) in enumerate(ROCK_CRACK):
        hot = 3 < i < len(ROCK_CRACK) - 4
        cv.set(x, y, "F1" if hot and i % 3 else ("F0" if hot else "R2"), True)
        cv.set(x - 1, y, "K0")
    for x, y in ((19, 16), (20, 17)):
        cv.set(x + 1, y, "R1", True)
    kit.outline(cv)
    kit.rim(cv)
    return cv
