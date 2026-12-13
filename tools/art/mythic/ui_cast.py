import math

from .ui_figures import CLOTH, FUR, GOLD, HAIR, IRON, MULE, MULE_DARK, PALE_SKIN, RED, SKIN, WINE, WOOD, Figure

SATYR_SKIN = ["K2", "W1", "W2", "W3"]
MANTLE = ["K5", "O0", "O1", "O2"]
FACE_KEYS = {
    "0": "K0", "c": "R2", "C": "R3", "r": "R1", "k": "K1", "K": "K2", "s": "SK", "S": "W3", "w": "W2", "x": "W1",
    "e": "K0", "g": "G2", "G": "G3", "j": "G1", "h": "H1", "H": "H0", "o": "K3", "n": "N1", "N": "F2", "b": "B0",
    "a": "A0", "E": "E1", "l": "R2", "W": "O3", "O": "O1",
}

HEPH_HEAD = [
    ".....0000000......",
    "...00CCCCCcc0.....",
    "..0CCCCCCcccc0....",
    ".0CCCCCcccccrr0...",
    ".0CCCCccccccrr0...",
    "0cCCccccccccrrr0..",
    "0rrrrrrrrrrrrr0...",
    "0kkkkwSSSSSsss0...",
    "0kkkwSSSSSSssss0..",
    "0kkkwSwwSSS00ss0..",
    "0kkwSwxwSSSSessS0.",
    "0kkwSwwSSSSSSsss0.",
    "0kkkwSSSSSSSSSsss0",
    "0kkkkkkSSSSSSss0..",
    "0kkkkkkkkSkkkkkkk0",
    "0kkkkkkkkkkkcckk0.",
    ".0kkkKkkkkkkkkkk0.",
    ".0kkkkKkkkkkkkk0..",
    "..0kkkkKkkkkkk0...",
    "...0kkkkKkkkk0....",
    "....0kkkkkk00.....",
    ".....000000.......",
]

DIONYSUS_HEAD = [
    "....00000000......",
    "..00gGGgjgGg00....",
    ".0gGjgGGjggjgj0...",
    "0jgGgjggGjgjgjg0..",
    "0gjkkkkkkkgjggj0..",
    "0jkkkkkkSSSSkgj0..",
    "0kkkkkwSSSSSSS0...",
    "0kkkkwSSSSSss0....",
    "0kkkwSwSSSS00s0...",
    "0kkkwxwSSSSSessS0.",
    "0kkkwwSSSSSSSsss0.",
    "0kkkkwSSSSSSSSsss0",
    "0kkkkkSSSSSSSss0..",
    "0kkkkkkSSSSSllS0..",
    ".0kkkkkwSSSSSSS0..",
    ".0kkkkkkwSSSSS0...",
    "..0kkkk0wwSSS0....",
    "...0kk0..0000.....",
    "....00............",
]

SATYR_HEAD = [
    "........000.........",
    ".......0bnb0.00000..",
    "....00.0bb0aEaEaE00.",
    "...0aaEaEaaEaaEaEa0.",
    "..0aEaaEaaEaEaSSSS0.",
    "..0aaEaaEaaSSSSSSSS0",
    ".0aEa0SS0aSSSSSSSss0",
    ".0aaa0wSS0SSS000Ss0.",
    "0aEaa0wwSwSSSSSeSsS0",
    "0aaEa0xwSwSSSSSSSsss0",
    "0aEaaa0wSSSSSSSSSsss0",
    ".0aaaawSSSSSSSSSSss0.",
    ".0aaEawwSSSSSSkkkk0..",
    "..0aakkkkkkkkkkllk0..",
    "..0akkkkKkkkkkkkk0...",
    "...0kkkkKkkkkkkk0....",
    "....0kkkkKkkkkk0.....",
    ".....00kkkKkkk0......",
    ".......0kkkkk0.......",
    ".......000000........",
]

CUP = [
    "0...00000...0",
    "n000NNNNn000n",
    "0n0nnnnnnb0n0",
    ".000nnnnbb000",
    "....0nnbb0...",
    ".....0nb0....",
    ".....0nb0....",
    "....0nnnb0...",
    "....000000...",
]
CUP_KEYS = {"0": "K0", "n": "N1", "N": "F2", "b": "N0"}

THYRSUS_TOP = [
    "....0....",
    "...0j0...",
    "..0gGj0..",
    ".0gGjgj0.",
    ".0Gjgjg0.",
    "0gjGjgjg0",
    "0jgjGjgj0",
    ".0gjgjg0.",
    ".0jgjgj0.",
    "..0gjg0..",
    "...0j0...",
    "0j00g00j0",
    ".00...00.",
]

FIST_R = [".SSs", "SSSS", "wSSw", ".ww."]
FIST_L = ["sSS.", "SSSS", "wSSw", ".ww."]
FOOT = ["...SSs...", "..wSSSSs.", ".wSSSSSSs", "bbbbbbbbbb"]
HOOF = [".kkk.", "kkkkk", "00000"]
REIN = "K1"


# Hephaestus' torso, bare on the near side, in his white exomis with the red hem; shoulders at y, centre cx.
def heph_body(f, cx, y, lean=0, hem=40):
    f.poly(SKIN, [(cx - 15, y + 4), (cx - 8, y - 1), (cx + 8, y - 1), (cx + 16, y + 4), (cx + 15, y + 16),
                  (cx + 11 + lean, y + 30), (cx - 11 + lean, y + 30), (cx - 14, y + 16)], r=7)
    f.line("W2", [(cx + 2, y + 9), (cx + 8, y + 13), (cx + 14, y + 11)])
    f.line("W2", [(cx + 7, y + 18), (cx + 8, y + 24)])
    f.line("W2", [(cx + 4, y + 21), (cx + 11, y + 21)])
    f.poly(CLOTH, [(cx - 16, y + 3), (cx - 9, y - 1), (cx - 4, y + 2), (cx + 4, y + 16), (cx + 13 + lean, y + 27),
                   (cx + 16 + lean, y + hem), (cx - 15 + lean, y + hem), (cx - 13 + lean, y + 26)], r=5)
    f.poly(RED, [(cx - 15 + lean, y + hem - 3), (cx + 16 + lean, y + hem - 3), (cx + 16 + lean, y + hem),
                 (cx - 15 + lean, y + hem)], flat=True)
    f.limb(["B0", "B1", "B2"], [(cx - 13 + lean, y + 27), (cx + 13 + lean, y + 27)], 2)
    for dx in (-9, -3, 4, 10):
        f.line("O1", [(cx + dx + lean, y + 30), (cx + dx + lean + (1 if dx > 0 else -1), y + hem - 4)])
    f.line("O1", [(cx - 8, y + 4), (cx - 2, y + 12), (cx + 6, y + 21)])


# Smith's hammer: a wooden handle from the hand to the end, an iron head across it with a broad striking face.
def sledge(f, hand, end, length=14, depth=7):
    hx, hy = hand
    ex, ey = end
    n = math.hypot(ex - hx, ey - hy)
    ux, uy = (ex - hx) / n, (ey - hy) / n
    vx, vy = -uy, ux
    f.limb(WOOD, [hand, (ex - ux * 2, ey - uy * 2)], 3)
    a, b, d = length * 0.42, length * 0.58, depth / 2
    pts = [(ex + vx * a - ux * d, ey + vy * a - uy * d), (ex + vx * a + ux * d, ey + vy * a + uy * d),
           (ex - vx * b + ux * (d + 1), ey - vy * b + uy * (d + 1)), (ex - vx * b - ux * (d + 1), ey - vy * b - uy * (d + 1))]
    f.poly(IRON, pts, r=3)


# A heavy smith's arm from shoulder through elbow to wrist.
def arm(f, pts, ramp=SKIN, **kw):
    f.taper(ramp, pts, [13, 10, 9, 7][:len(pts)] if len(pts) > 3 else [12, 10, 7], **kw)


# Hephaestus with his hammer swung back over his head, about to strike; facing right, drawn mirrored to face left.
def striking():
    f = Figure(92, 148)
    f.taper(SKIN, [(33, 100), (26, 114), (22, 126), (22, 140)], [18, 13, 13, 9], bias=-0.15)
    f.taper(SKIN, [(50, 100), (58, 114), (62, 126), (64, 140)], [18, 13, 13, 9])
    f.line("W2", [(58, 120), (61, 130)])
    f.mark(FOOT, FACE_KEYS, 16, 140)
    f.mark(FOOT, FACE_KEYS, 60, 140)
    arm(f, [(28, 70), (20, 54), (28, 40), (40, 32)], bias=-0.15)
    heph_body(f, 41, 66, hem=40)
    sledge(f, (44, 34), (16, 24), 16, 8)
    arm(f, [(55, 70), (66, 56), (62, 42), (48, 32)])
    f.line("W2", [(59, 64), (65, 56)])
    f.mark(HEPH_HEAD, FACE_KEYS, 33, 45)
    f.mark(FIST_R, FACE_KEYS, 44, 29)
    f.mark(FIST_L, FACE_KEYS, 38, 31)
    return f


# Hephaestus riding a grey mule up the road, reins in one hand and hammer on his shoulder; facing right.
def rider():
    f = Figure(128, 138)
    f.taper(MULE_DARK, [(32, 94), (34, 108), (26, 118), (29, 133)], [14, 9, 6, 5])
    f.taper(MULE_DARK, [(72, 96), (70, 114), (68, 133)], [11, 7, 5])
    f.limb(HAIR, [(16, 78), (10, 92), (10, 108)], 3)
    f.oval(HAIR, (6, 104, 14, 116), r=2)
    f.poly(MULE, [(14, 84), (20, 72), (34, 68), (54, 72), (70, 68), (84, 74), (90, 86), (84, 100), (66, 106),
                  (40, 104), (22, 100)], r=9)
    f.taper(MULE, [(74, 78), (84, 64), (94, 52)], [20, 16, 13])
    f.taper(MULE, [(94, 52), (104, 64), (114, 76)], [14, 12, 10])
    f.taper(MULE, [(89, 50), (84, 36), (82, 30)], [5, 4, 2])
    f.taper(MULE_DARK, [(93, 50), (92, 34), (91, 28)], [5, 4, 2])
    f.limb(HAIR, [(72, 70), (82, 58), (91, 50)], 3)
    f.mark(["e"], {"e": "K0"}, 101, 59)
    f.mark(["ok", "oo"], {"o": "K5", "k": "K1"}, 112, 76)
    f.taper(MULE, [(28, 96), (36, 108), (28, 120), (32, 133)], [14, 9, 6, 5])
    f.taper(MULE, [(80, 96), (82, 114), (81, 133)], [11, 7, 5])
    for x, y in ((29, 133), (68, 133), (32, 133), (81, 133)):
        f.mark(HOOF, FACE_KEYS, x - 2, y)
    f.poly(RED, [(34, 68), (64, 68), (66, 92), (32, 92)], r=2)
    f.line("R3", [(33, 89), (65, 89)])
    arm(f, [(42, 46), (38, 60), (46, 64)], bias=-0.15)
    heph_body(f, 50, 42, lean=3, hem=36)
    f.taper(SKIN, [(54, 78), (66, 85), (68, 98), (65, 110)], [13, 11, 10, 7])
    f.line("W2", [(66, 92), (67, 104)])
    f.mark(FOOT, FACE_KEYS, 60, 110)
    sledge(f, (48, 62), (32, 14), 15, 8)
    f.mark(FIST_L, FACE_KEYS, 44, 59)
    arm(f, [(58, 46), (66, 58), (78, 64)])
    f.mark(FIST_R, FACE_KEYS, 76, 61)
    f.line(REIN, [(80, 63), (96, 70), (110, 74)])
    f.line("B1", [(81, 62), (96, 69)])
    f.mark(HEPH_HEAD, FACE_KEYS, 42, 21)
    return f


# Dionysus offering his wine cup, his ivy-tipped thyrsus in the other hand; facing right, drawn mirrored.
def dionysus():
    f = Figure(80, 138)
    f.limb(WOOD, [(14, 136), (14, 16)], 3)
    f.taper(WINE, [(28, 52), (20, 64), (16, 70)], [9, 8, 7], bias=-0.1)
    f.mark(FIST_L, FACE_KEYS, 13, 68)
    f.poly(WINE, [(26, 48), (46, 48), (50, 72), (58, 132), (20, 134), (24, 74)], r=6)
    for x0, x1 in ((30, 28), (38, 38), (46, 50)):
        f.line("R0", [(x0, 103), (x1, 132)])
    f.taper(MANTLE, [(24, 50), (20, 72), (19, 100), (22, 118)], [9, 10, 9, 7], bias=-0.2)
    f.taper(MANTLE, [(27, 48), (38, 62), (48, 80)], [9, 11, 13], bias=-0.1)
    f.poly(MANTLE, [(20, 84), (46, 78), (54, 84), (53, 94), (44, 98), (30, 97), (20, 94)], r=5, bias=-0.12)
    f.line("O0", [(22, 90), (34, 91), (50, 87)])
    f.line("O0", [(30, 54), (40, 66), (46, 76)])
    f.line("O0", [(21, 104), (22, 116)])
    f.taper(WINE, [(44, 52), (50, 64)], [11, 9])
    f.taper(SKIN, [(50, 62), (54, 70), (64, 64)], [9, 8, 6])
    f.mark(CUP, CUP_KEYS, 58, 51)
    f.mark(FIST_R, FACE_KEYS, 62, 61)
    f.mark(DIONYSUS_HEAD, FACE_KEYS, 28, 30)
    f.mark(THYRSUS_TOP, FACE_KEYS, 10, 4)
    for x in (24, 38):
        f.mark(FOOT, FACE_KEYS, x, 133)
    return f


# A satyr leading the procession from behind, stooped over his double pipes, horse tail swinging; facing right.
def satyr():
    f = Figure(88, 138)
    f.taper(FUR, [(24, 82), (14, 88), (8, 100), (10, 112), (6, 118)], [7, 9, 8, 6, 3])
    f.taper(FUR, [(28, 86), (36, 102), (26, 118), (30, 132)], [16, 11, 7, 5], bias=-0.25)
    f.mark(HOOF, FACE_KEYS, 28, 132)
    f.taper(SATYR_SKIN, [(42, 56), (44, 70), (58, 60)], [11, 9, 7], bias=-0.2)
    f.poly(SATYR_SKIN, [(24, 86), (44, 88), (54, 68), (58, 54), (46, 46), (32, 52), (24, 68)], r=8)
    f.line("W1", [(46, 60), (54, 64)])
    f.line("W1", [(44, 70), (48, 76)])
    f.line("W1", [(42, 78), (46, 82)])
    f.oval(FUR, (24, 80, 44, 93), r=5)
    f.line("W1", [(34, 54), (30, 64), (28, 76)])
    f.taper(FUR, [(40, 86), (50, 102), (40, 118), (46, 132)], [17, 12, 7, 5])
    f.mark(HOOF, FACE_KEYS, 44, 132)
    f.limb(GOLD, [(64, 48), (82, 60)], 2)
    f.limb(GOLD, [(64, 49), (79, 66)], 2)
    f.taper(SATYR_SKIN, [(52, 56), (58, 72), (68, 60)], [12, 10, 7])
    f.mark(FIST_L, FACE_KEYS, 56, 56)
    f.mark(FIST_R, FACE_KEYS, 66, 57)
    f.mark(SATYR_HEAD, FACE_KEYS, 44, 28)
    return f


HERA_HEAD = [
    "......0000000000......",
    "......0FNNNNNNn0......",
    "......0NNnNNnNn0......",
    "......0NFNNFNNn0......",
    "......0NNNNNNNn0......",
    ".....0bnnnnnnnnb0.....",
    "....0VVkkkkkkkkkk0....",
    "...0VVvkkkkkkkkkkk0...",
    "..0VVvkkkkkkkhhhhhh0..",
    "..0VvvkkkkkhhhhhhhhH0.",
    ".0VVvkkkkkhhhhhkkhhH0.",
    ".0VvvkkkkHhhhhhehhhh0.",
    ".0VvvkkkkHhhhhhhhhhhh0",
    "0VVvvkkkkHhhhhhhhhhhh0",
    "0VvvvkkkkkHhhhhhhhhH0.",
    "0VvvvukkkkHhhhhhhhll0.",
    "0VvvvuukkkkHhhhhhhh0..",
    "0VvvvuukkkkkHhhhhhH0..",
    "0VvvvuuOkkkk0Hhhhh0...",
    "0VvvvuuO0000.0hhhH0...",
    "0VvvvuuO0....0hhhH0...",
    "0vvvvuuO0....0hhhH0...",
    "0vvvuuuO0...0hhhhH0...",
    ".00000000...0000000...",
]
HERA_KEYS = dict(FACE_KEYS, **{"v": "O2", "V": "O3", "u": "O1", "h": "H1", "H": "H0", "n": "N1", "N": "F2",
                              "F": "F3", "b": "N0"})
ROBE = ["R0", "R1", "R2"]
DOTS = ((0, 0), (5, 2), (2, 6), (7, 7), (1, 11), (6, 13), (3, 16), (8, 18))
THRONE = ["B0", "N0", "N1", "F2"]
PEACOCK = [".TTT.", "TTlTT", "TlLlT", "TTlTT", ".TTT."]
PEACOCK_KEYS = {"T": "T2", "l": "D0", "L": "L1"}
CHAIN_KEYS = {"0": "K0", "n": "N1", "N": "F2", "b": "N0"}
CHAIN_LINK = ["0000", "0nN0", "0b.0", "0000"]
HAND_PALE = ["0000", "0hh0", "0hH0", "0000"]


# Gold dots scattered over a part of Hera's red gown from (x0, y0).
def dots(f, x0, y0):
    for dx, dy in DOTS:
        f.mark(["N"], HERA_KEYS, x0 + dx * 2, y0 + dy * 2)


# Hephaestus falling headlong from Olympus: drawn upright with limbs flung wide, then turned so he plunges
# head first, face down toward the sea.
def falling():
    f = Figure(76, 112)
    f.taper(SKIN, [(28, 64), (18, 82), (16, 100)], [16, 12, 9], bias=-0.15)
    f.mark(FOOT, FACE_KEYS, 12, 100)
    f.taper(SKIN, [(18, 34), (8, 46), (4, 60)], [12, 10, 7], bias=-0.15)
    f.mark(FIST_L, FACE_KEYS, 1, 58)
    heph_body(f, 34, 30, hem=38)
    f.taper(SKIN, [(42, 64), (56, 78), (62, 94)], [16, 12, 9])
    f.line("W2", [(54, 82), (58, 90)])
    f.mark(FOOT, FACE_KEYS, 58, 94)
    f.taper(SKIN, [(48, 34), (60, 24), (68, 12)], [12, 10, 7])
    f.mark(FIST_R, FACE_KEYS, 66, 8)
    f.mark(HEPH_HEAD, FACE_KEYS, 25, 8)
    return f.turned()


# The smith's hammer tumbling end over end, drawn separately beside the falling god.
def hammer():
    f = Figure(30, 30)
    sledge(f, (5, 25), (19, 11), 13, 7)
    return f


# Hera on the cloud's edge at the top of the world, leaning to look down after the son she threw.
def hera_watching():
    f = Figure(62, 104)
    f.limb(GOLD, [(8, 102), (8, 6)], 2)
    f.oval(GOLD, (5, 2, 11, 8), r=2)
    f.taper(ROBE, [(20, 36), (14, 48)], [9, 7], bias=-0.15)
    f.taper(PALE_SKIN, [(14, 48), (10, 54)], [6, 5])
    f.mark(HAND_PALE, HERA_KEYS, 7, 52)
    f.poly(ROBE, [(18, 32), (38, 32), (42, 60), (50, 102), (12, 102), (14, 60)], r=6)
    f.line("R0", [(24, 76), (22, 100)])
    f.line("R0", [(36, 74), (40, 100)])
    f.poly(CLOTH, [(14, 30), (30, 30), (36, 48), (32, 78), (24, 84), (16, 72), (12, 46)], r=5)
    f.line("O1", [(18, 36), (26, 62), (28, 78)])
    f.line("O1", [(16, 50), (20, 70)])
    f.taper(ROBE, [(32, 36), (40, 46)], [10, 8])
    f.taper(PALE_SKIN, [(40, 46), (50, 52)], [6, 5])
    f.mark(HAND_PALE, HERA_KEYS, 49, 49)
    f.mark(HERA_HEAD, HERA_KEYS, 14, 8)
    dots(f, 20, 66)
    return f


# Hera seated on her golden throne, facing right, her wrists bound to its arms by golden chains.
def hera_throne():
    f = Figure(110, 150)
    f.poly(THRONE, [(8, 6), (24, 6), (24, 112), (8, 112)], r=4)
    f.poly(THRONE, [(6, 0), (10, 6), (16, 2), (22, 6), (26, 0), (26, 8), (6, 8)], r=2)
    f.poly(["K0", "D0", "D1"], [(12, 12), (20, 12), (20, 104), (12, 104)], flat=True, bias=-0.3)
    f.poly(THRONE, [(8, 106), (78, 106), (78, 114), (8, 114)], r=3)
    f.taper(THRONE, [(14, 114), (14, 146)], [6, 6])
    f.taper(THRONE, [(72, 114), (72, 146)], [6, 6])
    f.limb(THRONE, [(14, 132), (72, 132)], 3)
    f.poly(THRONE, [(58, 140), (92, 140), (92, 147), (58, 147)], r=2)
    f.poly(CLOTH, [(18, 44), (28, 42), (30, 92), (18, 104)], r=3)
    f.poly(ROBE, [(20, 54), (38, 52), (46, 66), (44, 102), (20, 102), (18, 66)], r=5)
    f.taper(ROBE, [(64, 102), (67, 120), (69, 136)], [15, 13, 11])
    f.line("R0", [(64, 112), (66, 134)])
    f.poly(CLOTH, [(18, 88), (44, 84), (68, 88), (73, 98), (70, 108), (18, 109)], r=5)
    f.line("O1", [(28, 94), (66, 94)])
    f.line("O1", [(30, 102), (68, 102)])
    f.poly(THRONE, [(20, 80), (78, 80), (78, 86), (20, 86)], r=2)
    f.taper(THRONE, [(75, 86), (75, 106)], [5, 5])
    f.taper(PALE_SKIN, [(44, 70), (58, 78)], [7, 6])
    f.taper(ROBE, [(36, 58), (44, 72)], [11, 9])
    f.mark(HAND_PALE, HERA_KEYS, 57, 75)
    f.mark(["..000000.", ".0hhhhhH0", "0WWWWWWWO0", "0000000000"], HERA_KEYS, 62, 136)
    f.limb(GOLD, [(84, 140), (84, 24)], 2)
    f.oval(GOLD, (80, 18, 88, 26), r=2)
    f.mark(HERA_HEAD, HERA_KEYS, 21, 29)
    for y in (16, 42, 68, 94):
        f.mark(PEACOCK, PEACOCK_KEYS, 14, y)
    dots(f, 26, 62)
    dots(f, 58, 106)
    return f
