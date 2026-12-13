import math

from .boss_gods_kit import Scene, clamp, dome, keygrid, lit, pick, polygon, strip_outline, tube

CELL_W, CELL_H = 112, 136
ANCHOR = (56, 90)

SKIN = ["K6", "H0", "H1", "O3"]
HAIR = ["K1", "K2", "K3", "K4"]
ROBE = ["K1", "R0", "R1", "R2"]
CLOTH = ["O0", "O1", "O2", "O3"]
GOLD = ["B0", "N0", "N1", "F2", "F3"]
PANEL = ["K1", "D0", "D1"]
VEIL = ["V0", "V1", "U0", "O3"]

CH = {
    "0": "K0", "1": "K1", "2": "K2", "3": "K3", "4": "K4",
    "s": "K6", "h": "H0", "H": "H1", "W": "O3", "w": "O2", "k": "K1",
    "l": "C0", "L": "R2",
    "n": "B0", "o": "N0", "p": "N1", "q": "F2", "r": "F3",
    "b": "D1", "B": "L1", "t": "T2", "T": "T3", "g": "R1", "G": "R3",
}

HEAD = [
    ".....0000000000.......",
    "...001122222221000....",
    "..01112223333222210...",
    ".0111222333332222210..",
    ".0111222222222hHH0....",
    "01112222222hHHHHH0....",
    "0111222222hHHHHHHH0...",
    "011122222hHH1222hHH0..",
    "01112222hHHHH0000HH0..",
    "0111222hHHHHhWkk0HHH0.",
    "011122hHH1hHHHHHHHHHH.",
    "01112hH11hHHHHHHHHHHHH",
    "0111hHH1hhHHHHHHHHHHh0",
    "0111hhHhhHHHHHHHHHHh0.",
    "011120phhhHHHHHHHHHll0",
    "0112..0shhhHHHHHHHk0..",
    "011...0shhhHHHHHHHL0..",
    "01....0sshhhHHHHHHH0..",
    "0.....0sshhhhHHHHHh0..",
    ".......0sshhhhhhhh0...",
    "........0sshhh0000....",
    "........0sshhh0.......",
    "........0sshhhh0......",
    "........0sshhhh0......",
]
HEAD_SHOUT = HEAD[:14] + [
    "011120phhhHHHHHHHHHl0.",
    "0112..0shhhHHHHHHkk0..",
    "011...0shhhHHHHHHL0...",
] + HEAD[17:]
CROWN = [
    "0000000000000000",
    "0qrrrqqqqqqqqpo0",
    "0pqqqppppppppoo0",
    ".0nnnnnnnnnnnn0.",
    ".0qpGGpqGGpqpo0.",
    ".0popgpopgpopn0.",
    ".0nnnnnnnnnnnn0.",
    ".0qqpppppppppo0.",
    ".0qppppppppppo0.",
    ".0pppppppppoon0.",
    "..0nnnnnnnnnn0..",
]
FIST = [
    ".0000.",
    "0hHHh0",
    "0HHHh0",
    "0hHhs0",
    "0shss0",
    ".0000.",
]
FIST_FAR = [
    ".0000.",
    "0shhs0",
    "0hhhs0",
    "0shs10",
    "01s110",
    ".0000.",
]
FINIAL = [
    "..000..",
    ".0qrp0.",
    "0pqrpo0",
    "0oppon0",
    ".0ooo0.",
    "00non00",
    "0q0p0o0",
    ".0qpo0.",
    "..0n0..",
]
EYE = [
    "....000....",
    "...0qpo0...",
    "..0pTTto0..",
    ".0pTTttto0.",
    ".0pTkkkto0.",
    "0pTkbBbkto0",
    "0pTkBBBkto0",
    "0pTkbBbkto0",
    ".0pTkkkto0.",
    ".0otTttto0.",
    "..0ottto0..",
    "...0ooo0...",
    "....000....",
]

POSES = {
    "idle0": dict(head=(45, 25), shout=False, near=((52, 57), (58, 73), (71, 76)), rod=((72, 128), (72, 22)),
                  far=None, spark=False),
    "idle1": dict(head=(46, 24), shout=False, near=((52, 57), (58, 72), (71, 74)), rod=((72, 126), (72, 20)),
                  far=None, spark=False),
    "cast0": dict(head=(45, 25), shout=False, near=((52, 57), (40, 70), (40, 58)), rod=((18, 61), (64, 53)),
                  far=None, spark=False),
    "cast1": dict(head=(46, 25), shout=True, near=((52, 57), (67, 59), (82, 59)), rod=((71, 59), (106, 59)),
                  far=None, spark=True),
    "storm": dict(head=(45, 26), shout=True, near=((54, 57), (76, 49), (80, 29)), rod=((70, 41), (96, 6)),
                  far=((46, 59), (62, 69), (75, 79)), spark=True),
}
FAR_HAND = (59, 83)
GIRDLE_Y = 73
SEAT_FRONT = (66, 93)


# Gold key for a lit value; shaded parts of the throne turn toward bronze.
def gold(t, x, y):
    return pick(GOLD, t, x, y, band=0.2)


# Box of gold seen from the side: lit top and left faces, darker front and bottom.
def gold_box(px, x0, y0, x1, y1, base=0.55):
    for y in range(y0, y1):
        for x in range(x0, x1):
            t = base
            if y == y0:
                t = base + 0.35
            elif x == x0:
                t = base + 0.2
            elif x == x1 - 1 or y == y1 - 1:
                t = base - 0.3
            px[(x, y)] = gold(t, x, y)


# The throne: high back with peacock eyes and a palmette crest, seat, turned legs, stretcher and footstool.
def throne(sc):
    lid = sc.layer("K0")
    px = {}
    back = polygon([(17, 14), (35, 14), (37, 92), (19, 92)])
    for (x, y) in back:
        edge = x < 20 + (y - 14) * 2 / 78 or x > 33 + (y - 14) * 2 / 78 or y < 17
        if edge:
            t = 0.85 if x < 21 + (y - 14) * 2 / 78 or y < 16 else 0.35
            px[(x, y)] = gold(t, x, y)
        else:
            px[(x, y)] = pick(PANEL, 0.75 - 0.6 * (y - 17) / 75, x, y, band=0.2)
    crest = polygon([(14, 15), (17, 8), (21, 11), (26, 3), (31, 11), (35, 8), (38, 15)])
    for (x, y) in crest:
        px[(x, y)] = gold(0.75 - 0.4 * (x - 14) / 24 - 0.2 * ((x + y) % 5 == 0), x, y)
    gold_box(px, 15, 88, 76, 94, 0.6)
    gold_box(px, 19, 94, 26, 128, 0.55)
    gold_box(px, 66, 94, 73, 128, 0.5)
    gold_box(px, 26, 108, 66, 112, 0.45)
    for x in range(17, 76, 4):
        px[(x, 91)] = "B0"
        px[(x + 1, 91)] = "N0"
    for x0, x1 in ((19, 26), (66, 73)):
        for y in (100, 118):
            for x in range(x0, x1):
                px[(x, y)] = "B0" if x > x0 else "N0"
                px[(x, y + 1)] = "F2" if x == x0 else "N1"
    gold_box(px, 17, 126, 28, 131, 0.5)
    gold_box(px, 64, 126, 75, 131, 0.5)
    sc.paint(px, lid)
    el = sc.layer(None, group=lid)
    for k, cy in enumerate((30, 50, 70)):
        sc.blit(strip_outline(keygrid(EYE, CH)), 21, cy - 6, el, fixed=True)


# Footstool under her feet.
def footstool(sc):
    px = {}
    gold_box(px, 70, 122, 104, 127, 0.6)
    gold_box(px, 72, 127, 77, 131, 0.45)
    gold_box(px, 97, 127, 102, 131, 0.45)
    for x in range(73, 102, 3):
        px[(x, 124)] = "N0"
    sc.paint(px, sc.layer("K0"))


# Robe key: wine ramp lit by a fold-modulated normal, with a staggered rosette pattern in gold.
def robe_key(nx, ny, nz, x, y, fold=0.0):
    t = 0.12 + 0.9 * lit(nx, ny, nz) + fold
    k = pick(ROBE, t, x, y, band=0.08)
    row = y // 5
    cx = (x + (row % 2) * 3) % 6
    if y % 5 == 2 and cx == 2:
        return "N1" if t > 0.45 else "N0"
    if (y % 5 in (1, 3) and cx == 2) or (y % 5 == 2 and cx in (1, 3)):
        return "R2" if t > 0.55 else ROBE[max(1, ROBE.index(k))]
    return k


# Peplos over torso, lap and lower legs; a cream himation across the thighs; fringed hem and gold sandals.
def body(sc):
    lid = sc.layer("K1")
    px = {}
    legs = polygon([(56, 84), (78, 80), (82, 86), (84, 104), (87, 119), (66, 120), (64, 104), (62, 92)])
    for (x, y), n in dome(legs, 6).items():
        fold = 0.18 * math.sin((x - 0.25 * y) * 0.9) * clamp((y - 92) / 12)
        px[(x, y)] = robe_key(n[0], n[1], n[2], x, y, fold)
    for x in range(65, 89):
        for y in range(116, 121):
            if (x, y) in px:
                px[(x, y)] = "O2" if y == 116 else ("O1" if x % 2 else "O0") if y < 120 else "K1"
    torso = polygon([(37, 52), (55, 50), (61, 57), (66, 63), (65, 71), (61, 77), (63, 85), (36, 87), (35, 66)])
    for (x, y), n in dome(torso, 7).items():
        fold = 0.12 * math.sin((x + y * 0.6) * 0.7) * clamp((y - 68) / 10)
        px[(x, y)] = robe_key(n[0], n[1], n[2], x, y, fold)
    for (x, y) in torso:
        if y in (GIRDLE_Y, GIRDLE_Y + 1):
            px[(x, y)] = ("F2" if x < 46 else "N1") if y == GIRDLE_Y else "N0"
        elif (x, y - 1) not in torso and x > 46:
            px[(x, y)] = "N1"
    sc.paint(px, lid)
    hl = sc.layer("K1")
    hm = {}
    lap = polygon([(36, 80), (60, 77), (79, 78), (83, 84), (80, 90), (58, 92), (36, 92)])
    for (x, y), n in dome(lap, 4).items():
        fold = 0.2 * math.sin((x * 0.4 + y * 1.1))
        hm[(x, y)] = pick(CLOTH, 0.1 + 0.9 * lit(*n[:3]) + fold, x, y, band=0.2)
        if y == 90 or (y == 89 and x % 3 == 0):
            hm[(x, y)] = "O0"
    sc.paint(hm, hl)
    fl = sc.layer("K0")
    feet = {}
    for (x, y) in polygon([(80, 117), (90, 117), (95, 121), (80, 122)]):
        feet[(x, y)] = "H1" if y < 119 else "H0"
    for x in range(80, 96):
        feet[(x, 121)] = "N1" if x % 2 else "N0"
    sc.paint(feet, fl)


# Veil from the crown down the back to the shoulder blades.
def veil(sc, hx, hy):
    lid = sc.layer("K1")
    px = {}
    pts = [(hx + 4, hy - 2), (hx + 10, hy - 2), (hx + 3, hy + 10), (hx + 1, hy + 24), (hx + 4, hy + 36),
           (hx + 1, hy + 38), (hx - 3, hy + 36), (hx - 6, hy + 38), (hx - 9, hy + 34), (hx - 8, hy + 18),
           (hx - 4, hy + 4)]
    for (x, y), n in dome(polygon(pts), 4).items():
        fold = 0.22 * math.sin(x * 1.3 - y * 0.15)
        px[(x, y)] = pick(VEIL, 0.05 + 0.85 * lit(*n[:3]) + fold, x, y, band=0.1)
    sc.paint(px, lid)


# Arm in a sleeve from shoulder to elbow, bare forearm to the wrist; far arms are darker.
def arm(sc, sh, el, wr, far=False):
    lid = sc.layer("K1")
    px = {}
    bias = -0.25 if far else 0.0
    for (x, y), (s_, v, f, nx, ny, nz) in tube([el, wr], lambda f: 2.8 - 0.6 * f).items():
        px[(x, y)] = pick(SKIN, 0.15 + 0.9 * lit(nx, ny, nz) + bias, x, y, band=0.2)
    for (x, y), (s_, v, f, nx, ny, nz) in tube([sh, el], lambda f: 4.2 - 1.0 * f).items():
        px[(x, y)] = "N1" if f > 0.93 else robe_key(nx, ny, nz, x, y, bias)
    sc.paint(px, lid)
    hl = sc.layer("K0", group=lid)
    sc.blit(strip_outline(keygrid(FIST, CH)), int(wr[0]) - 3, int(wr[1]) - 3, hl)


# Gold sceptre from butt to tip with a lotus finial at the tip.
def sceptre(sc, butt, tip):
    lid = sc.layer("K0")
    px = {}
    dx, dy = tip[0] - butt[0], tip[1] - butt[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    for i in range(int(L * 2)):
        s = i / 2
        x, y = butt[0] + ux * s, butt[1] + uy * s
        px[(int(x), int(y))] = "N1"
        px[(int(x + uy), int(y - ux))] = "F2" if abs(ux) < 0.7 else "N0"
    sc.paint(px, lid)
    fl = sc.layer("K0", group=lid)
    g = keygrid(FINIAL, CH)
    ang = math.degrees(math.atan2(ux, -uy))
    if abs(ang) > 30:
        g = [list(r) for r in zip(*g[::-1])] if ang > 0 else [list(r) for r in zip(*g)][::-1]
    sc.blit(strip_outline(g), int(tip[0]) - len(g[0]) // 2, int(tip[1]) - len(g) // 2, fl)


# Fine gold chain between two points, alternating link colours.
def chain(sc, a, b, lid):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for i in range(n + 1):
        t = i / n
        x = int(round(a[0] + (b[0] - a[0]) * t))
        y = int(round(a[1] + (b[1] - a[1]) * t))
        sc.put(x, y, "F2" if i % 3 == 0 else "N1" if i % 3 == 1 else "B0", lid, fixed=True)


# Spark at the sceptre tip.
def spark(sc, at):
    lid = sc.layer("K0")
    x, y = at
    for d in range(1, 5):
        k = "F3" if d < 3 else "F2"
        for px, py in ((x + d, y), (x - d, y), (x, y + d), (x, y - d)):
            sc.put(px, py, k, lid, fixed=True)
    for px, py in ((x + 1, y + 1), (x - 1, y - 1), (x + 1, y - 1), (x - 1, y + 1)):
        sc.put(px, py, "F2", lid, fixed=True)
    sc.put(x, y, "F3", lid, fixed=True)


# One Hera frame from a pose name.
def frame(name):
    p = POSES[name]
    sc = Scene(CELL_W, CELL_H)
    hx, hy = p["head"]
    throne(sc)
    veil(sc, hx, hy)
    body(sc)
    footstool(sc)
    cl = sc.layer(None)
    chain(sc, (36, 74), (62, 76), cl)
    chain(sc, (36, 88), (80, 84), cl)
    far = p["far"]
    if far:
        arm(sc, *far, far=True)
        chain(sc, far[2], SEAT_FRONT, sc.layer(None))
    else:
        sc.blit(strip_outline(keygrid(FIST_FAR, CH)), FAR_HAND[0] - 3, FAR_HAND[1] - 3, sc.layer("K0"))
        chain(sc, FAR_HAND, SEAT_FRONT, sc.layer(None))
    sl = sc.layer("K0")
    sc.blit(strip_outline(keygrid(HEAD_SHOUT if p["shout"] else HEAD, CH)), hx, hy, sl)
    sc.blit(strip_outline(keygrid(CROWN, CH)), hx + 3, hy - 9, sc.layer("K0"))
    behind = name == "storm"
    if behind:
        sceptre(sc, *p["rod"])
    arm(sc, *p["near"])
    if not behind:
        sceptre(sc, *p["rod"])
        sc.blit(strip_outline(keygrid(FIST, CH)), int(p["near"][2][0]) - 3, int(p["near"][2][1]) - 3,
                sc.layer("K0"))
    if p["spark"]:
        spark(sc, p["rod"][1])
    return sc.finish()


# Frames per sprite.
def sprites():
    return {
        "hera.idle": [frame("idle0"), frame("idle1")],
        "hera.cast": [frame("cast0"), frame("cast1")],
        "hera.storm": [frame("storm")],
    }
