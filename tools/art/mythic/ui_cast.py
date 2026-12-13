from .ui_figures import (CLOTH, FUR, GOLD, HAIR, IRON, MULE, MULE_DARK, PALE_SKIN, RED, SKIN, WINE, WOOD,
                         Figure)

SATYR_SKIN = ["K2", "W1", "W2", "W3"]
FACE_KEYS = {
    "0": "K0", "c": "R2", "C": "R3", "r": "R1", "k": "K1", "K": "K2", "s": "SK", "S": "W3", "w": "W2",
    "e": "K0", "g": "G2", "G": "G3", "j": "G1", "h": "H1", "H": "H0", "o": "K3", "n": "N1", "N": "F2", "b": "B0",
    "a": "A0", "E": "E1",
}

HEPH_HEAD = [
    "...00000....",
    "..0CCCcc0...",
    ".0CCccccr0..",
    ".0Cccccccr0.",
    "0rccccccrr0.",
    "0kkrrrrrr0..",
    "0kkSSsss0...",
    "0kkSsses0...",
    "0kkSsssss0..",
    "0kkkSSkkk0..",
    ".0kkkkkkkk0.",
    ".0kKkkkkk0..",
    "..0kkKkk0...",
    "...0kkk0....",
    "....000.....",
]

DIONYSUS_HEAD = [
    "....000000....",
    "..00gGggjg00..",
    ".0gGjgGjggjg0.",
    ".0jSSsskkkkj0.",
    ".0sSssSSkkkkk0",
    ".0esSSSSSkkkk0",
    "0ssSSSSSSkkkk0",
    ".0SSwSSSSkkkk0",
    ".0kkkSSSkkkkk0",
    "..0kkkkSkkkk0.",
    "..0kKkkkkkk0..",
    "...0kkKkk0....",
    "....0kkk0.....",
    ".....000......",
]

SATYR_HEAD = [
    "0...........",
    "0a0.........",
    ".0a00000....",
    ".0aSSSSS0...",
    "..0SssssS0..",
    "..0wSsseS0..",
    ".0kwSSSSss0.",
    ".0kwwSSSS0..",
    ".0kkkkSSk0..",
    "..0kkkkkk0..",
    "...0kKkk0...",
    "....000.....",
]

CUP = [
    "0..0000..0",
    "n00NNNn00n",
    "0n0nnnnb0n",
    ".00nnnbb00",
    "...0nbb0..",
    "....0b0...",
    "...0nnb0..",
    "...00000..",
]
CUP_KEYS = {"0": "K0", "n": "N1", "N": "F2", "b": "N0"}

THYRSUS_TOP = [
    "...0..",
    "..0j0.",
    ".0gGj0",
    ".0Gjg0",
    "0gjGj0",
    "0jgjg0",
    ".0gj0.",
    "0jg0j0",
    ".00.0.",
]


# Hephaestus riding a grey mule up the road, hammer held upright, facing right; ground at the bottom row.
def rider():
    f = Figure(92, 100)
    f.limb(MULE_DARK, [(28, 77), (28, 88), (26, 97)], 5)
    f.limb(MULE_DARK, [(49, 76), (46, 87), (44, 97)], 5)
    f.limb(HAIR, [(15, 63), (9, 73), (8, 84)], 2)
    f.oval(HAIR, (5, 81, 11, 90), r=2)
    f.poly(MULE, [(16, 62), (24, 57), (42, 57), (54, 58), (61, 62), (62, 70), (58, 77), (46, 80), (26, 80),
                  (16, 77), (13, 70)], r=6)
    f.poly(MULE, [(50, 62), (54, 52), (60, 44), (66, 41), (71, 46), (68, 54), (63, 66)], r=4)
    f.poly(MULE_DARK, [(62, 42), (61, 29), (66, 40)], r=2)
    f.poly(MULE, [(67, 41), (70, 28), (71, 42)], r=2)
    f.poly(MULE, [(63, 42), (69, 39), (76, 46), (83, 56), (83, 62), (77, 63), (70, 56), (64, 49)], r=3)
    f.limb(HAIR, [(57, 51), (63, 43), (66, 41)], 3)
    f.limb(MULE, [(22, 75), (20, 88), (21, 97)], 5)
    f.limb(MULE, [(55, 75), (57, 87), (57, 97)], 5)
    f.poly(RED, [(25, 55), (46, 55), (48, 72), (24, 72)], r=2)
    f.poly(CLOTH, [(28, 52), (45, 52), (51, 61), (49, 65), (29, 64)], r=3)
    f.limb(SKIN, [(48, 62), (47, 75), (51, 77)], 4)
    f.poly(SKIN, [(31, 56), (43, 56), (45, 48), (43, 41), (37, 38), (31, 39), (28, 45)], r=4)
    f.poly(CLOTH, [(30, 56), (44, 56), (45, 51), (33, 38), (29, 40), (28, 46)], r=4)
    f.poly(RED, [(29, 52), (44, 52), (44, 55), (29, 55)], flat=True)
    f.limb(SKIN, [(42, 42), (47, 50), (51, 43)], 5)
    f.limb(WOOD, [(52, 47), (52, 26)], 2)
    f.poly(IRON, [(46, 21), (58, 21), (58, 27), (46, 27)], r=2)
    f.mark(HEPH_HEAD, FACE_KEYS, 31, 24)
    f.mark(["0000", "0ss0", "0Ss0", "000."], FACE_KEYS, 50, 43)
    f.mark(["e"], {"e": "K0"}, 72, 47)
    f.mark(["oo", "oo"], {"o": "K6"}, 80, 58)
    for x, y in ((21, 98), (26, 98), (44, 98), (57, 98)):
        f.mark(["0000"], FACE_KEYS, x - 2, y)
    return f


# Dionysus facing left, offering his wine cup and holding his ivy-tipped thyrsus; ground at the bottom row.
def dionysus():
    f = Figure(56, 100)
    f.limb(WOOD, [(42, 98), (42, 18)], 2)
    f.poly(WINE, [(22, 40), (34, 40), (38, 60), (42, 96), (16, 96), (18, 62)], r=5)
    f.poly(CLOTH, [(20, 40), (32, 40), (34, 52), (40, 74), (34, 80), (22, 70), (18, 56)], r=4)
    f.limb(SKIN, [(25, 44), (17, 52), (9, 50)], 4)
    f.limb(SKIN, [(31, 44), (38, 52), (42, 50)], 4)
    f.mark(DIONYSUS_HEAD, FACE_KEYS, 18, 24)
    f.mark(CUP, CUP_KEYS, 2, 41)
    f.mark(THYRSUS_TOP, FACE_KEYS, 39, 10)
    for x in (20, 30):
        f.mark(["0000", "0wS0"], FACE_KEYS, x, 96)
    return f


# A satyr behind the procession, stooped over his double pipes, horse tail swinging; facing right.
def satyr():
    f = Figure(56, 100)
    f.limb(FUR, [(19, 60), (10, 63), (5, 72), (7, 84)], 3)
    f.limb(SATYR_SKIN, [(22, 64), (16, 79), (19, 96)], 6, bias=-0.2)
    f.poly(SATYR_SKIN, [(16, 65), (29, 67), (37, 50), (36, 43), (27, 40), (18, 48)], r=5)
    f.limb(SATYR_SKIN, [(27, 64), (35, 79), (31, 96)], 6)
    f.limb(SATYR_SKIN, [(29, 46), (35, 55), (41, 49)], 4, bias=-0.15)
    f.limb(GOLD, [(40, 44), (52, 49)], 2)
    f.limb(GOLD, [(40, 45), (51, 53)], 2)
    f.limb(SATYR_SKIN, [(33, 47), (40, 54), (45, 50)], 4)
    f.mark(SATYR_HEAD, FACE_KEYS, 30, 32)
    f.mark(["00000", "0wSS0"], FACE_KEYS, 17, 96)
    f.mark(["00000", "0wSS0"], FACE_KEYS, 29, 96)
    return f


HERA_HEAD = [
    "...00000...",
    "..0nNNNn0..",
    "..0bnnnb0..",
    ".0vkkkkkk0.",
    "0vVkkhhhhk0",
    "0vVkhhhehH0",
    "0vVkhhhhhhh0",
    "0vvkkhhhhH0",
    "0vvkkhhhH0.",
    "0uvvkkhH0..",
    "0uvvvhhH0..",
    ".0uvvHH0...",
]
HERA_KEYS = dict(FACE_KEYS, **{"v": "O2", "V": "O3", "u": "O1", "h": "H1", "H": "H0", "n": "N1", "N": "F2", "b": "N0"})
ROBE = ["R0", "R1", "R2"]
DOTS = ((0, 0), (4, 2), (2, 5), (6, 6), (1, 9), (5, 11))
THRONE = ["B0", "N0", "N1", "F2"]
PEACOCK = ["....", ".TT.", "TlLT", ".TT."]
PEACOCK_KEYS = {"T": "T2", "l": "D0", "L": "L1"}
CHAIN_KEYS = {"0": "K0", "n": "N1", "N": "F2", "b": "N0"}
CHAIN_LINK = ["0000", "0nN0", "0b.0", "0000"]


# Hephaestus falling headlong from Olympus: upside down, limbs flung wide, tunic flapping; his hammer apart.
def falling():
    f = Figure(76, 84)
    f.limb(SKIN, [(40, 34), (54, 26), (60, 10)], 5, bias=-0.15)
    f.limb(SKIN, [(36, 34), (34, 18), (40, 6)], 5)
    f.poly(CLOTH, [(30, 36), (46, 36), (54, 24), (44, 26), (38, 22), (30, 26), (24, 30)], r=3)
    f.poly(SKIN, [(28, 58), (40, 60), (46, 40), (32, 37), (26, 44)], r=4)
    f.poly(CLOTH, [(27, 56), (31, 60), (46, 42), (45, 38), (30, 37), (26, 44)], r=4)
    f.poly(RED, [(29, 38), (46, 39), (46, 42), (29, 41)], flat=True)
    f.limb(SKIN, [(29, 56), (16, 54), (6, 44)], 5)
    f.limb(SKIN, [(39, 58), (52, 64), (60, 60)], 5, bias=-0.1)
    f.mark([r[::-1] for r in reversed(HEPH_HEAD)], FACE_KEYS, 25, 60)
    f.mark(["000", "0s0", "0S0", "000"], FACE_KEYS, 4, 41)
    f.mark(["0000", "0sS0", "000."], FACE_KEYS, 59, 58)
    for x, y in ((58, 6), (38, 2)):
        f.mark(["0000", "0wS0", "0000"], FACE_KEYS, x, y)
    return f


# The smith's hammer tumbling end over end, drawn separately beside the falling god.
def hammer():
    f = Figure(24, 24)
    f.limb(WOOD, [(4, 19), (14, 9)], 2)
    f.poly(IRON, [(12, 3), (21, 12), (17, 16), (8, 7)], r=2)
    return f


# Hera on the cloud's edge at the top of the world, leaning to look down after the son she threw.
def hera_watching():
    f = Figure(44, 72)
    f.poly(ROBE, [(12, 22), (24, 22), (28, 44), (32, 70), (8, 70), (10, 44)], r=4)
    f.poly(CLOTH, [(10, 20), (22, 20), (24, 34), (20, 56), (12, 50), (8, 32)], r=4)
    f.limb(PALE_SKIN, [(21, 25), (28, 32), (34, 30)], 3)
    f.limb(GOLD, [(8, 70), (8, 8)], 2)
    f.mark(HERA_HEAD, HERA_KEYS, 14, 8)
    for dx, dy in DOTS:
        f.mark(["N"], HERA_KEYS, 14 + dx * 2, 46 + dy * 2)
    return f


# Hera seated on her golden throne, facing right, her wrists bound to its arms by golden chains.
def hera_throne():
    f = Figure(80, 112)
    f.poly(THRONE, [(6, 2), (18, 2), (18, 84), (6, 84)], r=3)
    f.poly(["K0", "D0", "D1"], [(9, 8), (16, 8), (16, 78), (9, 78)], flat=True, bias=-0.3)
    f.poly(THRONE, [(6, 80), (58, 80), (58, 86), (6, 86)], r=2)
    f.limb(THRONE, [(10, 86), (10, 110)], 4)
    f.limb(THRONE, [(54, 86), (54, 110)], 4)
    f.limb(THRONE, [(10, 100), (54, 100)], 2)
    f.poly(THRONE, [(52, 104), (74, 104), (74, 110), (52, 110)], r=2)
    f.poly(CLOTH, [(14, 36), (20, 34), (22, 70), (14, 80)], r=2)
    f.poly(ROBE, [(18, 42), (29, 40), (33, 52), (34, 80), (16, 80), (16, 50)], r=4)
    f.poly(ROBE, [(42, 76), (54, 76), (60, 104), (46, 104)], r=3)
    f.poly(CLOTH, [(16, 66), (50, 64), (54, 78), (16, 82)], r=4)
    f.limb(PALE_SKIN, [(28, 46), (34, 58), (46, 62)], 3)
    f.limb(GOLD, [(62, 104), (62, 20)], 2)
    f.oval(GOLD, (59, 16, 65, 22), r=2)
    f.mark(HERA_HEAD, HERA_KEYS, 18, 26)
    for y in (14, 34, 54):
        f.mark(PEACOCK, PEACOCK_KEYS, 10, y)
    for dx, dy in DOTS:
        f.mark(["N"], HERA_KEYS, 20 + dx * 2, 44 + dy * 2)
    return f


# Hephaestus with his hammer swung high over his head, about to strike; facing right, drawn mirrored to face left.
def striking():
    f = Figure(56, 112)
    f.limb(SKIN, [(24, 76), (18, 92), (16, 108)], 5, bias=-0.15)
    f.limb(SKIN, [(28, 76), (34, 92), (36, 108)], 5)
    f.poly(CLOTH, [(16, 68), (36, 68), (40, 84), (14, 84)], r=3)
    f.poly(SKIN, [(17, 50), (33, 50), (36, 70), (16, 70)], r=4)
    f.poly(CLOTH, [(16, 70), (36, 70), (34, 52), (20, 50), (16, 56)], r=4)
    f.poly(RED, [(15, 68), (37, 68), (37, 71), (15, 71)], flat=True)
    f.limb(SKIN, [(31, 52), (36, 40), (34, 26)], 5)
    f.limb(SKIN, [(19, 52), (22, 38), (30, 26)], 5, bias=-0.1)
    f.limb(WOOD, [(32, 28), (40, 8)], 3)
    f.poly(IRON, [(32, 4), (46, 9), (43, 16), (29, 11)], r=2)
    f.mark(HEPH_HEAD, FACE_KEYS, 19, 36)
    f.mark(["0000", "0sS0", "0SS0", "0000"], FACE_KEYS, 30, 24)
    for x in (13, 33):
        f.mark(["000000", "0wSSS0"], FACE_KEYS, x, 108)
    return f
