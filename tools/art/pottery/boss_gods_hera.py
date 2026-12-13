from PIL import Image

from . import boss_gods_kit as kit

W, H = 112, 136
ANCHOR = (56, 90)
GROUND = 128

SKIN = "W0"
GOLD = "F0"

HEAD = [
    "....HHHHHHHH........",
    "..HHHHHHHHHHHk......",
    ".HHHHHHHHHHHHwkk....",
    ".HHHHHHHHHHHwwwwk...",
    "HHHHHHHHHHHwwwwwwk..",
    "HHHHHHHHHHwwwwwwwk..",
    "HHHHHHHHHwwwkkkkwwk.",
    "HHHHHHHHHwwwwwwwwwk.",
    "HHHHHHHHwwwkkkkwwwwk",
    "HHHHHHHHwwwkwkkwwwwk",
    "HHHHoHHHwwwwkkwwwwwk",
    "HHHHHHHHwwwwwwwwwwwk",
    "HHHHHHHHHwwwwwwwwwk.",
    "HHHHHHHHHwwwwwwwwk..",
    ".HHHHHHHwwwwwwwkkk..",
    ".HHHHHHHwwwwwwwwwk..",
    "..HHHHHHwwwwwwwwk...",
    "..HHHHHHkwwwwwwk....",
    "...HHHHHkwwwwkk.....",
    "....HHHHkwwwk.......",
    ".....HHHkwwwk.......",
    "........kwwwk.......",
]
HEAD_SHOUT = HEAD[:13] + [
    "HHHHHHHHHwwwwwwwwk..",
    ".HHHHHHHwwwwwwwkkk..",
    ".HHHHHHHwwwwwwkRk...",
    "..HHHHHHwwwwwwkkk...",
    "..HHHHHHkwwwwwwk....",
] + HEAD[18:]
HEAD_NECK = (10, 21)
POLOS = [
    "kkkkkkkkkkkkkkkk",
    "kOkOkOkOkOkOkOkk",
    "kkkkkkkkkkkkkkkk",
    ".kooookoookooook",
    ".kokoookokoookok",
    ".kookokoookokook",
    ".kooookoookooook",
    ".kkkkkkkkkkkkkkk",
]
POLOS_AT = (-1, -6)

FIST_V = [
    ".kkkk.",
    "kwwwwk",
    "kwkwwk",
    "kwkwwk",
    "kwkwwk",
    ".kkkk.",
]
SCEPTRE_TOP = [
    "...k...",
    "..kOk..",
    ".kOoOk.",
    "kOkokOk",
    "kokkkok",
    ".kooook",
    "..kkkk.",
    "..kook.",
    "..kkkk.",
]
SPARK = [
    "k.....k",
    ".k.k.k.",
    "..kOk..",
    ".kOwOk.",
    "..kOk..",
    ".k.k.k.",
    "k.....k",
]
SPARK_DX = 6
PEACOCK = [
    "..kkk..",
    ".klllk.",
    "klluulk",
    "kluOulk",
    "klluulk",
    ".klllk.",
    "..klk..",
    "...k...",
]
PALMETTE = [
    "........k........",
    "..k....kok....k..",
    ".kok.k.kok.k.kok.",
    ".kook.kkokk.kook.",
    "..kook.kok.kook..",
    "...kkookokookk...",
    "....kkoooookk....",
    ".kkk..kkokk..kkk.",
    "kooook.kok.kooook",
    "kokkok.kok.kokkok",
    ".kkok..kok..kokk.",
    "....kkkkokkkk....",
]
SLEEVE = [(46, 46), (58, 46), (61, 50), (58, 56), (50, 54)]
ROSETTE = [
    ".X....",
    "XXX...",
    ".X....",
    "......",
    "....X.",
    "......",
]
PAW = [
    ".kooook.",
    "kooooook",
    "kokokokk",
    "kkkkkkk.",
]
FOOT = [
    "kkk....",
    "kwwkk..",
    "kwwwwk.",
    "kkkkkkk",
]

# Throne parts.
BACK = [(14, 20), (30, 18), (34, 88), (18, 88)]
PANEL = [(18, 26), (28, 24), (30, 82), (21, 82)]
PEACOCK_AT = [(20, 30), (21, 44), (22, 58)]
SEAT = (14, 86, 66, 7)
LEGS = [(16, 93, 7), (66, 93, 7)]
STRETCHER = (18, 110, 54, 3)
STOOL = (68, 120, 30, 6)

# Seated figure.
LAP = [(36, 76), (70, 74), (78, 78), (78, 88), (36, 90)]
SHIN = [(66, 82), (80, 80), (88, 114), (90, 120), (72, 120), (70, 100)]
HEM_TOP = 112
BODICE = [(37, 46), (59, 46), (63, 54), (62, 76), (37, 78), (35, 60)]
VEIL = [(42, 22), (36, 30), (32, 48), (32, 74), (40, 78), (40, 56), (44, 38), (48, 28)]
LAP_CHAIN = [(28, 84), (54, 79), (77, 79)]
WAIST_CHAIN = [(30, 62), (62, 62)]

POSES = {
    "idle": dict(neck=(52, 46), head=HEAD, near=((52, 50), (58, 64), (70, 62)), sceptre=((72, 120), (72, 18)),
                 grip=(70, 62), far=((46, 54), (48, 70), (64, 76)), tether=(70, 86)),
    "back": dict(neck=(50, 47), head=HEAD, near=((50, 51), (40, 62), (48, 62)), sceptre=((26, 60), (70, 56)),
                 grip=(48, 59), far=((46, 55), (48, 70), (64, 76)), tether=(70, 86)),
    "thrust": dict(neck=(54, 46), head=HEAD_SHOUT, near=((54, 50), (70, 54), (84, 54)),
                   sceptre=((64, 54), (96, 54)), grip=(84, 54), far=((46, 54), (48, 70), (64, 76)),
                   tether=(70, 86)),
    "storm": dict(neck=(50, 47), head=HEAD_SHOUT, near=((56, 50), (72, 36), (72, 16)),
                  sceptre=((44, 28), (96, 12)), grip=(72, 15), far=((46, 54), (56, 68), (70, 60)),
                  tether=(70, 86)),
}


# Mask of a polygon on the frame.
def poly(pts):
    return kit.mpoly(kit.mask(W, H), pts)


# Mask of a thick polyline on the frame.
def line(pts, width=1):
    return kit.mline(kit.mask(W, H), pts, width)


# Mask of a rectangle (x, y, w, h).
def box(r):
    x, y, w, h = r
    return poly([(x, y), (x + w - 1, y), (x + w - 1, y + h - 1), (x, y + h - 1)])


# Paint a char grid onto img at (x, y).
def stamp(img, rows, x, y):
    kit.put(img, kit.grid(rows), x, y)


# Fine gold chain along a path: a 1 px gold line in a K0 ring with K0 links.
def chain(img, pts):
    m = line(pts)
    kit.part(img, m, GOLD)
    kit.band(img, m, ["X...", "....", "..X.", "...."], "K0")


# The golden throne: tall back with a palmette finial and a dark panel of peacock eyes, seat with a meander,
# turned legs on lion paws, a stretcher and the footstool.
def throne(img):
    back = poly(BACK)
    kit.part(img, back, GOLD)
    panel = poly(PANEL)
    kit.part(img, panel, "K1")
    for x, y in PEACOCK_AT:
        stamp(img, PEACOCK, x, y)
    stamp(img, PALMETTE, 24 - len(PALMETTE[0]) // 2, 18 - len(PALMETTE) + 1)
    for x, y, w in LEGS:
        leg = box((x, y, w, GROUND - 3 - y))
        kit.part(img, leg, GOLD)
        for ry in (y + 6, y + 8, y + 22):
            kit.fill(img, kit.both(leg, box((0, ry, W, 1))), "K0")
        stamp(img, PAW, x - 1, GROUND - 4)
    st = box(STRETCHER)
    kit.part(img, st, GOLD)
    kit.band(img, st, ["X..", "..."], "K0", oy=-STRETCHER[1] - 1)
    seat = box(SEAT)
    kit.part(img, seat, GOLD)
    kit.band(img, kit.both(seat, box((0, SEAT[1] + 2, W, 3))), ["XX.X", "X..X", "X.XX"], "K0",
             oy=-SEAT[1] - 2)
    sx, sy, sw, sh = STOOL
    stool = box(STOOL)
    kit.part(img, stool, GOLD)
    kit.fill(img, kit.both(stool, box((0, sy + 2, W, 1))), "K0")
    for lx in (sx + 1, sx + sw - 4):
        leg = box((lx, sy + sh, 3, GROUND - sy - sh))
        kit.part(img, leg, GOLD)


# Arm from shoulder through elbow to wrist in white slip.
def arm(img, sh, el, wr, cuff=False):
    m = line([sh, el], 6)
    kit.mline(m, [el, wr], 5)
    kit.part(img, m, SKIN)
    if cuff:
        c = kit.both(m, kit.mellipse(kit.mask(W, H), wr[0], wr[1], 2.5, 2.5))
        kit.fill(img, c, GOLD)


# Straight sceptre from butt to tip: gold shaft with a lotus finial on the tip end.
def sceptre(img, butt, tip):
    kit.part(img, line([butt, tip], 2), GOLD)
    top = kit.grid(SCEPTRE_TOP)
    dx, dy = tip[0] - butt[0], tip[1] - butt[1]
    if abs(dx) > abs(dy) * 2:
        top = top.transpose(Image.Transpose.ROTATE_270)
        kit.put(img, top, tip[0] - 2, tip[1] - top.height // 2)
    else:
        kit.put(img, top, tip[0] - top.width // 2, tip[1] - top.height + 2)


# Seated body: veil behind, red chiton with a dot pattern, slip mantle over the lap with folds and a
# meander hem, the skirt falling to the feet on the stool.
def figure(img, lean):
    veil = poly([(x + lean, y) for x, y in VEIL])
    kit.part(img, veil, "W0")
    kit.fill(img, kit.minus(kit.inner(veil), box((0, 0, W, 30))), "R1")
    for k in range(3):
        kit.fill(img, kit.both(line([(42 + lean - 2 * k, 30 + 2 * k), (35 + 2 * k, 74)]), veil), "K0")
    bod = poly([(x + (lean if y < 60 else 0), y) for x, y in BODICE])
    kit.part(img, bod, "R1")
    kit.band(img, bod, ROSETTE, "W0")
    shin = poly(SHIN)
    kit.part(img, shin, "R1")
    kit.band(img, shin, ROSETTE, "W0")
    hem = kit.both(shin, box((0, HEM_TOP, W, 8)))
    kit.fill(img, hem, "W0")
    for k in range(5):
        kit.fill(img, kit.both(line([(74 + 3 * k, HEM_TOP), (73 + 4 * k, 119)]), hem), "K0")
    kit.fill(img, kit.both(shin, box((0, HEM_TOP, W, 1))), "K0")
    stamp(img, FOOT, 88, STOOL[1] - 4)
    lap = poly(LAP)
    kit.part(img, lap, "W0")
    for a, b in (((44, 78), (60, 88)), ((52, 77), (70, 88)), ((60, 76), (76, 86))):
        kit.fill(img, kit.both(line([a, b]), lap), "K0")
    rim = kit.both(lap, box((0, 86, W, 4)))
    kit.fill(img, rim, "R1")
    kit.band(img, rim, ["X.XX", "X..X"], "K0", oy=-86)


# One Hera frame from a pose; dy nods the head and dx shifts the near hand.
def frame(pose, dy=0, dx=0):
    p = POSES[pose]
    img = kit.new(W, H)
    nx, ny = p["neck"]
    throne(img)
    strain = pose == "storm"
    fsh, fel, fwr = p["far"]
    if not strain:
        arm(img, fsh, fel, fwr, cuff=True)
    figure(img, nx - 52)
    chain(img, LAP_CHAIN)
    chain(img, WAIST_CHAIN)
    if strain:
        chain(img, [fwr, (66, 86)])
        arm(img, fsh, fel, fwr, cuff=True)
        stamp(img, FIST_V, fwr[0] - 3, fwr[1] - 3)
    stamp(img, p["head"], nx - HEAD_NECK[0], ny - HEAD_NECK[1] + dy)
    stamp(img, POLOS, nx - HEAD_NECK[0] + POLOS_AT[0], ny - HEAD_NECK[1] + POLOS_AT[1] + dy)
    sh, el, wr = p["near"]
    gx, gy = p["grip"]
    sceptre(img, *p["sceptre"])
    chain(img, [p["tether"], (wr[0] + dx, wr[1] + 2)])
    arm(img, sh, el, (wr[0] + dx, wr[1]), cuff=True)
    sleeve = poly([(x + sh[0] - 54, y + sh[1] - 50) for x, y in SLEEVE])
    kit.part(img, sleeve, "R1")
    kit.fill(img, kit.both(sleeve, line([(sh[0] - 4, sh[1] - 3), (sh[0] + 4, sh[1] - 3)])), "F0")
    stamp(img, FIST_V, gx - 3 + dx, gy - 3)
    if pose in ("thrust", "storm"):
        tx, ty = p["sceptre"][1]
        stamp(img, SPARK, tx + SPARK_DX, ty - len(SPARK) // 2)
    return kit.finish(img)


# All Hera sprites: name -> frames.
def sprites():
    return {
        "hera.idle": [frame("idle"), frame("idle", 1, -1)],
        "hera.cast": [frame("back"), frame("thrust")],
        "hera.storm": [frame("storm")],
    }
