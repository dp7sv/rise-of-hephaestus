import math

from hhart.atlas import Sheet

from . import boss_ocean_grids as G
from . import boss_ocean_kit as kit
from . import seed
from . import style
from .palette import rgba

CHARY = 104
CHARY_C = CHARY / 2
CHARY_FRAMES = 4
MAW_R, TOOTH_R, GUM_R = 4.5, 11.5, 13.5
TEETH = 10
# Rings from the maw outwards: inner radius, outer radius, water key, crest key, crests per turn, spiral phase.
RINGS = [
    (14.5, 25.0, "S0", "W0", 6, 0.0),
    (26.0, 37.0, "S1", "W0", 9, 0.35),
    (38.0, 50.0, "S2", "W0", 12, 0.7),
]
CREST_FACE, CREST_TOP, LIP_END, LIP_LOW, BASE = 0.45, 0.82, 0.62, 0.55, 0.1

SCYLLA = 128
HEAD_AT = (57, 24)
NECK_BOX = (62, 40, 6, 8)
TORSO = [(53, 47), (75, 47), (75, 55), (72, 64), (71, 80), (57, 80), (56, 64), (53, 55)]
NECKLINE = [(52, 46), (76, 46), (76, 49), (74, 51), (64, 55), (54, 51), (52, 49)]
HAIR = [(57, 36), (62, 38), (58, 52), (55, 62), (48, 60), (50, 48)]
FOLDS = (60, 64, 68)
FOLD_TOP, GIRDLE_Y = 58, 76
SKIRT = [(55, 80), (73, 80), (79, 90), (49, 90)]
SKIRT_FOLDS = (54, 59, 64, 69, 74)
GIRDLE_X, GIRDLE_W = 56, 16
CHEST_LINE = [(54, 51), (64, 55), (74, 51)]
ARM_R = 1.8
# Shoulder, elbow, hand (x, y) for the left arm; the right arm mirrors it.
ARM_IDLE = [(52, 49), (44, 63), (56, 74)]
ARM_UP = [(52, 49), (40, 42), (34, 32)]
NECK_R0, NECK_R1 = 4.2, 3.0
# Hounds: neck base, idle head joint, attack head joint, facing, colours, drawn in front of the coil.
DOGS = [
    ((58, 86), (36, 70), (24, 54), -1, G.BLACK_HOUND, False),
    ((70, 86), (92, 70), (104, 54), 1, G.CLAY_HOUND, False),
    ((54, 87), (28, 88), (19, 82), -1, G.CLAY_HOUND, True),
    ((74, 87), (100, 88), (109, 82), 1, G.BLACK_HOUND, True),
    ((60, 91), (40, 104), (28, 106), -1, G.BLACK_HOUND, True),
    ((68, 91), (88, 104), (100, 106), 1, G.CLAY_HOUND, True),
]
TAIL_BACK = [(62, 100), (36, 100), (16, 76), (30, 42)]
TAIL_BACK_R = (6.5, 3.0)
TRUNK = [(57, 86), (71, 86), (74, 128), (54, 128)]
HUMPS = [[(10, 134), (16, 98), (42, 98), (48, 134)], [(80, 134), (86, 98), (112, 98), (118, 134)]]
HUMP_R = 5.0
FIN_AT = (24, 28)
FOAM_Y, FOAM_REACH, FOAM_PHASE = 119, 3, 3
SCALE_TILE = ["X.....", ".X...X", "..XXX.", "......"]
SCALES = SCALE_TILE + [r[3:] + r[:3] for r in SCALE_TILE]


# True if the point (t along one crest period, d up from the band's base) lies in a breaking-wave crest.
def crest(t, d):
    if d < BASE:
        return True
    if t < CREST_FACE:
        return d < BASE + (CREST_TOP - BASE) * t / CREST_FACE
    return t < LIP_END and LIP_LOW <= d < CREST_TOP


# Key of the toothed maw at radius r and angle th, or None outside it.
def maw(r, th):
    if r < MAW_R:
        return "K0"
    if r < TOOTH_R:
        a = (th * TEETH / (2 * math.pi)) % 1.0
        half = 0.45 * (r - MAW_R) / (TOOTH_R - MAW_R)
        return "W0" if abs(a - 0.5) < half else "K0"
    if r < GUM_R:
        return "R1"
    return "K0" if r < RINGS[0][0] else None


# Key of Charybdis at pixel (x, y) turned by phase (in crest periods), or None outside.
def chary_pixel(x, y, phase):
    dx, dy = x + 0.5 - CHARY_C, y + 0.5 - CHARY_C
    r = math.hypot(dx, dy)
    th = math.atan2(dy, dx)
    m = maw(r, th)
    if m:
        return m
    for r0, r1, water, foam, n, off in RINGS:
        if r < r0:
            return "K0"
        if r < r1:
            t = (th * n / (2 * math.pi) - phase - off) % 1.0
            return foam if crest(t, (r1 - r) / (r1 - r0)) else water
    return None


# Ink a 1 px K0 line on the water side of every crest edge.
def crest_lines(img):
    px = img.load()
    foam = {rgba(r[3]) for r in RINGS}
    water = {rgba(r[2]) for r in RINGS} - foam
    marks = []
    for y in range(img.height):
        for x in range(img.width):
            if px[x, y] in water and any(px[x + dx, y + dy] in foam for dx, dy in kit.NB4):
                marks.append((x, y))
    for p in marks:
        px[p] = rgba("K0")


# One Charybdis frame turned by phase.
def chary_frame(phase):
    img = kit.new(CHARY, CHARY)
    px = img.load()
    for y in range(CHARY):
        for x in range(CHARY):
            k = chary_pixel(x, y, phase)
            if k:
                px[x, y] = rgba(k)
    for r in RINGS:
        kit.despeckle(img, r[3], r[2])
    crest_lines(img)
    return style.contour(img, "K0")


# Charybdis frames: every ring advances a quarter crest per frame, so four frames loop.
def charybdis():
    return [chary_frame(f / CHARY_FRAMES) for f in range(CHARY_FRAMES)]


# Back half of the fish tail rising behind her to a forked fin.
def tail_back():
    img = kit.new(SCYLLA, SCYLLA)
    kit.tube(img, TAIL_BACK, *TAIL_BACK_R, "S2")
    kit.pattern_on(img, SCALES, "S2", "K0")
    fin = kit.g(G.FIN)
    kit.put(img, fin, *FIN_AT)
    return kit.ink(img)


# Trunk of the fish body under the skirt and two coils humping above the waterline.
def tail_front():
    img = kit.new(SCYLLA, SCYLLA)
    for ctrl in HUMPS:
        kit.tube(img, ctrl, HUMP_R, HUMP_R, "S2")
    kit.pattern_on(img, SCALES, "S2", "K0", ox=2)
    for ctrl in HUMPS:
        kit.bez_line(img, [(x, y + 4) for x, y in ctrl], "S1", 0.1, 0.9)
    trunk = kit.new(SCYLLA, SCYLLA)
    kit.poly(trunk, TRUNK, "S2")
    kit.pattern_on(trunk, SCALES, "S2", "K0", ox=1)
    out = kit.ink(img)
    out.alpha_composite(kit.ink(trunk))
    return out


# One arm from shoulder through elbow to hand, as a slip limb with a hand grid at the end.
def arm(img, pts, hand, flip):
    for a, b in zip(pts, pts[1:]):
        n = int(math.dist(a, b) * 2) + 1
        for i in range(n + 1):
            t = i / n
            kit.disc(img, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, ARM_R, "W0")
    h = kit.g(hand)
    if flip:
        h = h.transpose(0)
    kit.put(img, h, pts[-1][0] - h.width // 2, pts[-1][1] - h.height // 2)


# Mirror a point about the cell's centre line.
def mx(p):
    return (SCYLLA - 1 - p[0], p[1])


# The woman: hair, torso with red bodice, girdle, arms (raised in the attack) and head.
def woman(attack, bob=0):
    img = kit.new(SCYLLA, SCYLLA)
    kit.poly(img, [(x, y + bob) for x, y in HAIR], "K0")
    kit.poly(img, [mx((x, y + bob)) for x, y in HAIR[2:5]] + [mx((60, 40 + bob))], "K0")
    pts = ARM_UP if attack else ARM_IDLE
    hand = G.HAND_UP if attack else G.HAND_HIP
    body = kit.new(SCYLLA, SCYLLA)
    kit.poly(body, [(x, y + bob) for x, y in TORSO], "R1")
    kit.poly(body, [(x, y + bob) for x, y in NECKLINE], "W0")
    style.rect(body, NECK_BOX[0], NECK_BOX[1] + bob, NECK_BOX[2], NECK_BOX[3], "W0")
    for fx in FOLDS:
        style.rect(body, fx, FOLD_TOP + bob, 1, GIRDLE_Y - FOLD_TOP, "K0")
    gy = GIRDLE_Y + bob
    style.rect(body, GIRDLE_X, gy, GIRDLE_W, 4, "K0")
    style.rect(body, GIRDLE_X, gy + 1, GIRDLE_W, 2, "W0")
    style.pattern(body, ["X."], GIRDLE_X + 1, gy + 1, GIRDLE_W - 2, 2, "K0")
    kit.line(body, [(x, y + bob) for x, y in CHEST_LINE], "K0")
    kit.put(body, kit.g(G.WOMAN_HEAD), HEAD_AT[0], HEAD_AT[1] + bob)
    img = kit.ink(img)
    img.alpha_composite(kit.ink(body))
    arms = kit.new(SCYLLA, SCYLLA)
    arm(arms, [(x, y + bob) for x, y in pts], hand, False)
    arm(arms, [mx((x, y + bob)) for x, y in pts], hand, True)
    img.alpha_composite(kit.ink(arms))
    return img


# One hound: a tapering neck from base to head joint and the head at its end, facing out.
def hound(base, joint, face, colours, jaws_open):
    img = kit.new(SCYLLA, SCYLLA)
    body = colours["x"]
    c1 = (base[0] + face * 4, base[1] + 4)
    c2 = (joint[0] - face * 10, joint[1] + 4)
    kit.tube(img, [base, c1, c2, joint], NECK_R0, NECK_R1, body)
    kit.bez_line(img, [base, c1, c2, joint], colours["l"], 0.35, 0.9)
    head = kit.g(G.DOG_OPEN if jaws_open else G.DOG_SHUT, colours)
    nx, ny = G.DOG_NECK
    if face < 0:
        head = head.transpose(0)
        nx = head.width - 1 - nx
    kit.put(img, head, joint[0] - nx, joint[1] - ny)
    return kit.ink(img)


# Short red skirt over the roots of the hounds' necks: folds, a slip hem with a dot row, scalloped edge.
def skirt(bob=0):
    img = kit.new(SCYLLA, SCYLLA)
    kit.poly(img, [(x, y + bob) for x, y in SKIRT], "R1")
    top, y = SKIRT[0][1] + bob, SKIRT[2][1] + bob
    x0, w = SKIRT[3][0], SKIRT[2][0] - SKIRT[3][0] + 1
    mid = (SKIRT[0][0] + SKIRT[1][0]) / 2
    for fx in SKIRT_FOLDS:
        kit.line(img, [(fx + (fx - mid) * 0.1, top + 1), (fx + (fx - mid) * 0.4, y - 4)], "K0")
    style.rect(img, x0, y - 3, w, 1, "K0")
    style.rect(img, x0, y - 2, w, 3, "W0")
    style.pattern(img, ["X."], x0 + 1, y - 1, w - 2, 1, "K0")
    for x in range(x0, x0 + w, 3):
        style.rect(img, x, y + 1, 2, 1, "W0")
    return kit.ink(img)


# Foam along the waterline under every column the body reaches: a sea band with a slip wave scroll.
def foam(body):
    img = kit.new(SCYLLA, SCYLLA)
    a = body.getchannel("A").load()
    xs = [x for x in range(SCYLLA) if any(a[x, y] for y in range(FOAM_Y, SCYLLA))]
    lo, hi = max(1, xs[0] - FOAM_REACH), min(SCYLLA - 2, xs[-1] + FOAM_REACH)
    tile = seed.WAVE
    for x in range(lo, hi + 1):
        u = (x + FOAM_PHASE) % len(tile[0])
        top = min(j for j in range(len(tile)) if tile[j][u] == "X")
        for j in range(top, SCYLLA - FOAM_Y):
            style.px(img, x, FOAM_Y + j, "W0" if j < len(tile) and tile[j][u] == "X" else "S1")
    return kit.ink(img)


# One Scylla frame: heads at their idle or lunge joints nudged by sway, jaws and arms set by attack.
def scylla_frame(attack, sway, bob=0):
    out = kit.new(SCYLLA, SCYLLA)
    out.alpha_composite(tail_back())
    dogs = []
    for i, (base, idle_at, lunge_at, face, colours, front) in enumerate(DOGS):
        j = lunge_at if attack else idle_at
        dx, dy = sway[i]
        dogs.append((front, hound((base[0], base[1] + bob), (j[0] + dx, j[1] + dy + bob), face, colours, attack)))
    for front, d in dogs:
        if not front:
            out.alpha_composite(d)
    out.alpha_composite(woman(attack, bob))
    out.alpha_composite(tail_front())
    for front, d in dogs:
        if front:
            out.alpha_composite(d)
    out.alpha_composite(skirt(bob))
    out.alpha_composite(foam(out))
    return out


# Scylla's idle (heads sway) and attack (heads lunge, jaws wide, arms raised) frames.
def scylla():
    still = [(0, 0)] * len(DOGS)
    sway = [(1, -2), (-1, -2), (-1, 1), (1, 1), (0, -1), (0, -1)]
    lunge = [(-2, -1), (2, -1), (-1, -1), (1, -1), (-2, 1), (2, 1)]
    idle = [scylla_frame(False, still), scylla_frame(False, sway, bob=1)]
    attack = [scylla_frame(True, still), scylla_frame(True, lunge)]
    return idle, attack


# Add the Ocean bosses to the boss_ocean sheet.
def build(out_dir):
    sheet = Sheet()
    idle, attack = scylla()
    spin = charybdis()
    for name, frames, fps in (("scylla.idle", idle, 3), ("scylla.attack", attack, 4), ("charybdis.spin", spin, 8)):
        for i, f in enumerate(frames):
            kit.check(f, f"{name}[{i}]")
        sheet.add(name, frames, fps=fps)
    sheet.save(out_dir, "boss_ocean")
