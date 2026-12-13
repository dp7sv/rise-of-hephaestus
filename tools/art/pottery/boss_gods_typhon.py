import math

from PIL import Image

from . import boss_gods_kit as kit

BODY_W, BODY_H = 160, 96
BODY_ANCHOR = (80, 60)
HEAD_W, HEAD_H = 32, 72
HEAD_ANCHOR = (16, 68)

DARK = {kit.rgba(k) for k in ("C0", "R0", "K1")} | {kit.HAIR}
LINE = kit.rgba("K0")

# Serpent legs: (x, y, tube radius) controls from the hip out to the tail tip, in drawing order.
LEGS = [
    [(70, 60, 9.5), (56, 72, 9.5), (38, 81, 8.5), (20, 82, 7), (9, 74, 5.5), (10, 64, 4), (17, 59, 3),
     (22, 61, 2), (22, 65, 1.5)],
    [(90, 60, 9.5), (104, 72, 9.5), (122, 81, 8.5), (140, 82, 7), (151, 75, 5.5), (153, 65, 4),
     (147, 59, 3), (142, 60, 2), (141, 64, 1.5)],
]
LEG_LIFT = 1
STEP = 0.5
STRIPE = 0.18
STRIPE_W = 2
BELLY = 0.7
SCUTE_STEP = 4
FLANK_STEP = 6

# Shoulders: arch from the left deltoid over the neck roots to the right one; the torso narrows to the waist.
TORSO = [(36, 44), (40, 34), (52, 28), (66, 25), (80, 24), (94, 25), (108, 28), (120, 34), (124, 44),
         (116, 50), (106, 54), (100, 66), (60, 66), (54, 54), (44, 50)]
MANE = [(38, 38), (44, 30), (58, 24), (80, 21), (102, 24), (116, 30), (122, 38), (116, 36), (112, 40),
        (106, 34), (100, 38), (94, 31), (88, 37), (80, 31), (72, 37), (66, 31), (60, 38), (54, 34),
        (48, 40), (44, 36)]
GIRDLE_TOP = 58
CHEST_LINES = [
    [(60, 36), (64, 42), (71, 45), (79, 44)], [(100, 36), (96, 42), (89, 45), (81, 44)],
    [(80, 33), (80, 57)], [(71, 49), (77, 49)], [(83, 49), (89, 49)], [(72, 53), (77, 53)],
    [(83, 53), (88, 53)], [(68, 47), (70, 56)], [(92, 47), (90, 56)],
    [(50, 36), (54, 42), (57, 48)], [(110, 36), (106, 42), (103, 48)],
    [(67, 41), (68, 41)], [(92, 41), (93, 41)],
]
# Arms: shoulder, elbow, wrist; hands claw the rock.
ARMS = [((45, 42), (35, 56), (37, 69)), ((115, 42), (125, 56), (123, 69))]
UPPER_ARM_W = 12
FOREARM_W = 10
CLAW = [
    ".kkkkkkk..",
    "kcccccccck",
    "kckcckcckk",
    "kckcckcck.",
    "kCkCkkCk..",
    ".k.k..k...",
]
CLAW_POS = [(32, 68), (119, 68)]

# Wings: polygon from the root behind the shoulder out to the tip, then the jagged trailing edge.
WING = [(58, 34), (46, 22), (30, 12), (14, 6), (3, 4), (6, 12), (2, 18), (8, 22), (4, 28), (12, 31),
        (8, 37), (18, 39), (16, 45), (28, 45), (30, 50), (42, 47)]
COVERTS = [(58, 34), (46, 22), (30, 12), (14, 6), (3, 4), (6, 12), (24, 20), (40, 30), (50, 40)]
PRIMARY_ENDS = [(4, 15), (6, 25), (10, 34), (17, 42), (29, 47)]
PRIMARY_ROOT = (50, 38)
COVERT_SCALES = [
    "X.....",
    ".X...X",
    "..XXX.",
]
WING_LIFT = 2

# Broken crust round the base: back rim, glowing fissures beneath, front shards.
CRUST = (80, 82, 66, 11)
CHASM = [(62, 70), (98, 70), (104, 80), (92, 88), (68, 88), (56, 80)]
LAVA = [
    "..........",
    "XXX.......",
    "...XX...XX",
    ".....XXX..",
    "..........",
]
FISSURES = [
    [(66, 84), (52, 88), (40, 92), (26, 94)], [(52, 88), (46, 84)],
    [(94, 84), (108, 88), (120, 92), (134, 94)], [(108, 88), (114, 84)],
    [(80, 88), (78, 95)],
]
SHARDS = [
    [(52, 92), (56, 80), (64, 84), (68, 94)],
    [(92, 94), (96, 84), (104, 79), (108, 92)],
    [(70, 95), (74, 88), (86, 87), (90, 95)],
]
FACET = 3

NECK_X = 11
NECK_W = 10
NECK_BOTTOM = HEAD_H - 1
NECK = [
    "kbbCCCCbbk",
    "kbbCCCCbbk",
    "kbbkkkkbbk",
    "kkbCCCCbkk",
    "kbbCCCCbbk",
    "kbkkkkkkbk",
]
CREST = [
    ".........kk.........",
    "....k...kRRk...k....",
    "...kRk..kRRk..kRk...",
    ".k.kRRk.kRRk.kRRk.k.",
    "kRkkRRkkRkkRkkRRkkRk",
    ".kRkRkRkRkkRkRkRkRk.",
    "..kRRkRRkRRkRRkRRk..",
    "...kRRRRkRRkRRRRk...",
]
SKULL = [
    "....kkkkkkkkkkkk....",
    "...kbbbbbbbbbbbbk...",
    "..kbbkkbbbbbbkkbbk..",
    ".kbbkbbkbbbbkbbkbbk.",
    "kbkkbbbbkbbkbbbbkkbk",
    "kkOOkbbbbbbbbbbkOOkk",
    "kbkOkkbbbCCbbbkkOkbk",
    ".kbkkbbbbCCbbbbkkbk.",
    ".kbbbbbbCbbCbbbbbbk.",
    "..kbbbbbbCCbbbbbbk..",
    "..kbbbbbbbbbbbbbbk..",
    "...kbbkbbbbbbkbbk...",
]
JAW_SHUT = [
    "...kkkkkkkkkkkkkk...",
    "....kCCCCCCCCCCk....",
    ".....kkkkoOkkkk.....",
    "........kOOk........",
    ".......koOOok.......",
    "......ko.oo.ok......",
    "........k..k........",
]
JAW_OPEN = [
    "...kkkkkkkkkkkkkk...",
    "..kwkRRRRRRRRRRkwk..",
    "..kwkRROOOOOORRkwk..",
    "..kkRROOooooOORRkk..",
    "...kROOoOOOOoOORk...",
    "...kRROOOOOOOORRk...",
    "...kwkRRRRRRRRkwk...",
    "...kkkkkkkkkkkkkk...",
    "....kCCCCCCCCCCk....",
    ".....kkkkkkkkkk.....",
    ".......koOOok.......",
    "......kOo..oOk......",
    ".....ko......ok.....",
]
CUT = [
    "..kkkkkk..",
    ".kRRRRRRk.",
    "kRRooooRRk",
    "kRRRRRRRRk",
    "kbkRkkRkbk",
]
DROPS = [(9, 6), (21, 4), (7, 12), (23, 13)]
DROP = ["kRk", "kok", ".k."]
HEAD_TOP = 1
SKULL_TOP = HEAD_TOP + len(CREST)
NECK_START = SKULL_TOP + len(SKULL) - 2
STUMP_HEIGHT = 32
STUMP_TOP = HEAD_ANCHOR[1] - STUMP_HEIGHT


# Mask of a polygon on the body frame.
def poly(pts, dy=0, dx=0):
    return kit.mpoly(kit.mask(BODY_W, BODY_H), [(x + dx, y + dy) for x, y in pts])


# Mask of a thick polyline on the body frame.
def line(pts, width=1):
    return kit.mline(kit.mask(BODY_W, BODY_H), pts, width)


# Mirror x coordinates of points about the body's centre line.
def mirror(pts):
    return [(BODY_W - x, y) for x, y in pts]


# Contour outside the sprite: K0 beside light pixels, C1 beside dark fills and hair; lone K0 lines get none.
def finish(img):
    out = img.copy()
    src = img.load()
    px = out.load()
    w, h = img.size
    k0, c1 = kit.rgba("K0"), kit.rgba("C1")
    for y in range(h):
        for x in range(w):
            if src[x, y][3]:
                continue
            nb = [src[u, v] for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
                  if 0 <= u < w and 0 <= v < h and src[u, v][3]]
            if any(c not in DARK and c != LINE for c in nb):
                px[x, y] = k0
            elif any(c in DARK for c in nb):
                px[x, y] = c1
    for y in range(h):
        for x in range(w):
            if px[x, y] == kit.HAIR:
                px[x, y] = k0
    return out


# Catmull-Rom points through (x, y, r) controls about STEP px apart: (x, y, r, arc length).
def spline(ctrl):
    pts = [ctrl[0]] + ctrl + [ctrl[-1]]
    out, t = [], 0.0
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        n = max(1, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / STEP))
        for k in range(n):
            f = k / n
            q = [0.5 * (2 * b + (-a + c) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (-a + 3 * b - 3 * c + d) * f ** 3)
                 for a, b, c, d in zip(p0, p1, p2, p3)]
            if out:
                t += math.hypot(q[0] - out[-1][0], q[1] - out[-1][1])
            out.append((q[0], q[1], q[2], t))
    return out


# Key of a coil pixel at fraction u from the top of the tube (vertical measure) and arc length t:
# a K0-edged oxblood dorsal stripe, dark clay flank, a light clay belly with scutes.
def coil_key(u, t, w):
    j = int(u * w)
    lo = round(STRIPE * w)
    bl = round(BELLY * w)
    t = int(t)
    if j in (lo, lo + STRIPE_W + 1, bl):
        return "K0"
    if lo < j <= lo + STRIPE_W:
        return "R1"
    if j > bl:
        return "K0" if t % SCUTE_STEP == 0 else "C2"
    if j == (lo + STRIPE_W + bl) // 2 and t % FLANK_STEP < 2:
        return "K0"
    return "C0"


# Paint a serpent tube along controls onto img, later samples on top, with a K0 edge where it passes over itself.
def coil(img, ctrl):
    samples = spline(ctrl)
    depth = {}
    keys = {}
    for i, (x, y, r, t) in enumerate(samples):
        for py in range(int(y - r) - 1, int(y + r) + 2):
            for px_ in range(int(x - r) - 1, int(x + r) + 2):
                if (px_ - x) ** 2 + (py - y) ** 2 <= (r + 0.5) ** 2 and 0 <= px_ < BODY_W and 0 <= py < BODY_H:
                    u = min(max((py - (y - r)) / (2 * r + 1), 0.0), 0.999)
                    depth[(px_, py)] = i
                    keys[(px_, py)] = coil_key(u, t, 2 * r + 1) if r >= 3 else "C0"
    m = kit.mask(BODY_W, BODY_H)
    mp = m.load()
    for q in depth:
        mp[q] = 255
    kit.fill(img, kit.ring(m), "K0")
    px = img.load()
    for q, k in keys.items():
        px[q] = kit.rgba(k)
    gap = 2 * len(samples) // 5
    for (x, y), d in depth.items():
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q in depth and depth[q] - d > gap:
                px[x, y] = LINE
                break


# One wing (left as drawn, mirrored for the right): oxblood with clay scale coverts and long primaries.
def wing(img, flip, lift):
    f = mirror if flip else (lambda p: p)
    m = poly(f(WING), -lift)
    kit.part(img, m, "R0", ink="C1")
    cov = kit.both(poly(f(COVERTS), -lift), m)
    kit.band(img, cov, COVERT_SCALES, "C1", ox=3 if flip else 0)
    kit.fill(img, kit.both(kit.ring(cov), m), "C1")
    rx, ry = f([PRIMARY_ROOT])[0]
    for ex, ey in f(PRIMARY_ENDS):
        kit.fill(img, kit.both(line([(rx, ry - lift), (ex, ey - lift)]), kit.minus(m, cov)), "C1")


# Rock crust behind the body: K1 slab with a dark clay top facet, cut by glowing fissures.
def crust(img, frame):
    cx, cy, rx, ry = CRUST
    m = kit.mellipse(kit.mask(BODY_W, BODY_H), cx, cy, rx, ry)
    kit.part(img, m, "K1", ink=None)
    top = kit.minus(m, kit.mellipse(kit.mask(BODY_W, BODY_H), cx, cy + FACET, rx, ry))
    kit.fill(img, top, "C0")
    chasm = poly(CHASM)
    kit.part(img, chasm, "F0")
    kit.band(img, chasm, LAVA, "F1", ox=3 * frame, oy=-CHASM[0][1])
    for path in FISSURES:
        crack = line(path, 3)
        kit.part(img, crack, "F0")
        kit.fill(img, line(path, 1), "F1" if frame == 0 else "F0")


# Rock shards tilted up in front of the coils, with a hard top facet and fire showing at the foot.
def shards(img):
    for pts in SHARDS:
        m = poly(pts)
        kit.part(img, m, "K1", ink="K0")
        top = kit.minus(m, poly(pts, FACET))
        kit.fill(img, top, "C0")
        foot = kit.minus(poly(pts, 1), m)
        kit.fill(img, kit.both(foot, kit.minus(poly(pts, 2), poly(pts, -2))), "F0")


# Torso: clay chest and shoulders with K0 muscle lines, a scale girdle where the coils begin, a K0 mane over
# the shoulder arch where the necks root.
def torso(img, lift):
    m = poly(TORSO, -lift)
    kit.part(img, m, "C1")
    for path in CHEST_LINES:
        kit.fill(img, kit.both(line([(x, y - lift) for x, y in path]), m), "K0")
    girdle = kit.both(m, poly([(0, GIRDLE_TOP), (BODY_W, GIRDLE_TOP), (BODY_W, BODY_H), (0, BODY_H)]))
    kit.fill(img, girdle, "C0")
    kit.band(img, girdle, ["X...", ".X.X", "..X."], "K0", oy=-GIRDLE_TOP)
    kit.fill(img, kit.both(m, line([(0, GIRDLE_TOP), (BODY_W, GIRDLE_TOP)])), "K0")
    kit.fill(img, poly(MANE, -lift), "H")


# Arm from shoulder to wrist in clay with a biceps line, ending in a clawed hand on the rock.
def arms(img, lift):
    for (sh, el, wr), (hx, hy), flip in zip(ARMS, CLAW_POS, (False, True)):
        sh = (sh[0], sh[1] - lift)
        m = line([sh, el], UPPER_ARM_W)
        kit.mline(m, [el, wr], FOREARM_W)
        kit.part(img, m, "C1")
        mx, my = (sh[0] + el[0]) / 2, (sh[1] + el[1]) / 2
        side = 1 if flip else -1
        kit.fill(img, kit.both(line([(mx + 3 * side, my - 3), (mx - side, my + 3)]), m), "K0")
        kit.fill(img, kit.both(line([(el[0] - side, el[1] + 2), (el[0] + side * 2, el[1] - 1)]), m), "K0")
        claw = kit.grid(CLAW)
        if flip:
            claw = claw.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        kit.put(img, claw, hx, hy)


# Typhon body frame: wings, cracked crust, serpent legs, torso, arms, front shards; frame 1 heaves up.
def body(frame):
    img = kit.new(BODY_W, BODY_H)
    lift = frame
    for flip in (False, True):
        wing(img, flip, WING_LIFT * frame)
    crust(img, frame)
    for leg in LEGS:
        coil(img, [(x, y - (LEG_LIFT * frame if i > 3 else 0), r) for i, (x, y, r) in enumerate(leg)])
    torso(img, lift)
    arms(img, lift)
    shards(img)
    return finish(img)


# Neck column from y0 down to the base.
def neck(img, y0):
    for y in range(y0, NECK_BOTTOM + 1):
        row = NECK[(NECK_BOTTOM - y) % len(NECK)]
        for i, ch in enumerate(row):
            img.putpixel((NECK_X + i, y), kit.rgba(kit.seed.CHARS[ch]))


# Typhon head frame: 0 idle with fire on the lip, 1 jaws wide breathing fire, 2 severed stump.
def head(frame):
    img = kit.new(HEAD_W, HEAD_H)
    if frame == 2:
        neck(img, STUMP_TOP + len(CUT) - 1)
        kit.put(img, kit.grid(CUT), NECK_X, STUMP_TOP)
        for x, y in DROPS:
            kit.put(img, kit.grid(DROP), x - 1, STUMP_TOP + y)
        return finish(img)
    neck(img, NECK_START)
    x0 = (HEAD_W - len(SKULL[0])) // 2
    jaw = JAW_OPEN if frame == 1 else JAW_SHUT
    kit.put(img, kit.grid(jaw), x0, SKULL_TOP + len(SKULL))
    kit.put(img, kit.grid(SKULL), x0, SKULL_TOP)
    kit.put(img, kit.grid(CREST), x0, HEAD_TOP)
    return finish(img)
