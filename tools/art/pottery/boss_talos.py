import math

from hhart.atlas import Sheet

from . import boss_talos_grids as G
from . import boss_talos_parts as P
from .palette import PAL

CELL = 112
CX = 56
GROUND_Y = 106
WAIST_Y = 56
IDLE_FPS = 3
CHARGE_FPS = 6
STUN_FPS = 3

BRONZE = "C2"
PLATE = "C0"
INK = "K0"
BODY_KEYS = ("C2", "C0", "C1")

SHOULDER = (20, -21)
HIP = (8, 9)
NECK_BASE = (0, -24)
CHIN_UP = 29
UPPER_ARM = ((0, 7.5), (0.4, 7.0), (1, 5.5))
FOREARM = ((0, 5.5), (0.35, 6.0), (1, 4.5))
THIGH = ((0, 8.5), (0.5, 8.0), (1, 6.0))
SHIN = ((0, 6.0), (0.3, 6.5), (1, 4.0))
NECK_R = ((0, 6.0), (1, 5.0))
FACET = 2.6
FLANK = 3

TRUNK = ((-7, -27), (7, -27), (17, -25), (21, -20), (20, -12), (16, -4), (14, 0), (15, 4), (15, 10),
         (8, 14), (0, 15), (-8, 14), (-15, 10), (-15, 4), (-14, 0), (-16, -4), (-20, -12), (-21, -20),
         (-17, -25))
KILT = ((-15, 3), (15, 3), (17, 15), (-17, 15))
KILT_STRIP = 4
BELT = (0, 4)
RIVET_STEP = 3

VEIN_TRUNK = ((-4, -24), (-8, -18), (-10, -10), (-11, -2), (-11, 6))


# Map torso-local coordinates (origin at the waist, y up negative) to the cell, leaning the top by lean.
def tf(pose, x, y):
    wx, wy = pose["waist"]
    a = pose.get("rot", 0)
    x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
    return (wx + x - pose.get("lean", 0) * y, wy + y)


# Default hanging arm for one side (-1 left, 1 right) from its shoulder.
def hanging(pose, side):
    sx, sy = tf(pose, side * SHOULDER[0], SHOULDER[1])
    return ((sx + side * 3, sy + 17), (sx + side * 3, sy + 31), "FIST")


# Default standing leg for one side, foot on the ground.
def standing(pose, side):
    hx, _ = tf(pose, side * HIP[0], HIP[1])
    ax = CX + side * 10
    return (((hx + ax) / 2 + side * 1, 86), (ax, GROUND_Y - 4), "FOOT")


# Pixels of a limb mask on its screen-right facet.
def facet(t, prof, side=1):
    return {p for p, (s, d) in t.items() if side * d > P.radius(prof, max(0, min(1, s))) - FACET}


# Draw one leg: thigh, shin, foot; returns its joints.
def leg(cv, pose, side):
    knee, ankle, foot = pose.get("legs", {}).get(side) or standing(pose, side)
    hip = tf(pose, side * HIP[0], HIP[1])
    th = P.limb(hip, knee, THIGH)
    sh = P.limb(knee, ankle, SHIN)
    cv.part(sh, BRONZE, shade=facet(sh, SHIN))
    cv.part(th, BRONZE, shade=facet(th, THIGH))
    rows, piv = getattr(G, foot)
    cv.stamp(rows, round(ankle[0]), round(ankle[1]), piv, G.CHARS)
    kx, ky = knee
    cv.line([(kx - 3, ky - 1), (kx, ky + 2), (kx + 3, ky - 1)])
    cv.line([P.along(hip, knee, 0.45, -side * 4), P.along(hip, knee, 0.8, -side * 2)])
    cv.line([P.along(knee, ankle, 0.3, side * 2.5), P.along(knee, ankle, 0.75, side * 1.5)])
    seam(cv, hip, knee, 0.3, 7)
    return hip, knee, ankle


# Plate seam across a limb at fraction t: an incised line with a row of rivets just below it.
def seam(cv, p0, p1, t, r):
    cv.line([P.along(p0, p1, t, -r), P.along(p0, p1, t, r)])
    cv.dots([tuple(map(round, P.along(p0, p1, t + 2.5 / math.dist(p0, p1), o)))
             for o in range(-r + 2, r - 1, RIVET_STEP)])


# Draw one arm: upper arm, forearm, hand.
def arm(cv, pose, side):
    elbow, wrist, hand = pose.get("arms", {}).get(side) or hanging(pose, side)
    sh = tf(pose, side * SHOULDER[0], SHOULDER[1])
    up = P.limb(sh, elbow, UPPER_ARM)
    fo = P.limb(elbow, wrist, FOREARM)
    cv.part(fo, BRONZE, shade=facet(fo, FOREARM))
    cv.part(up, BRONZE, shade=facet(up, UPPER_ARM))
    cv.part(P.ellipse(sh[0] + side * 1, sh[1] + 1, 6.5, 5.5), BRONZE)
    seam(cv, sh, elbow, 0.55, 6)
    cv.line([P.along(elbow, wrist, 0.05, -3), P.along(elbow, wrist, 0.05, 3)])
    rows, piv = getattr(G, hand)
    cv.stamp(rows, round(wrist[0]), round(wrist[1]), piv, G.CHARS, flip=side < 0 and hand == "REACH")


# Draw the trunk, kilt of hanging plates, belt and the incised anatomy.
def trunk(cv, pose):
    T = lambda x, y: tf(pose, x, y)
    body = P.polygon([T(x, y) for x, y in TRUNK])
    flank = {(x, y) for x, y in body if (x + FLANK, y) not in body and T(0, -18)[1] < y < T(0, 0)[1]}
    cv.part(body, BRONZE, shade=flank)

    kilt = P.polygon([T(x, y) for x, y in KILT])
    x0 = min(x for x, _ in kilt)
    strips = {(x, y) for x, y in kilt if ((x - x0) // KILT_STRIP) % 2 == 1}
    cv.part(kilt, BRONZE, shade=strips)
    for x in range(x0 + KILT_STRIP, x0 + 40, KILT_STRIP):
        cv.line([(x, T(0, 5)[1]), (x, T(0, 16)[1])])
    belt = P.polygon([T(-15, BELT[0]), T(15, BELT[0]), T(15, BELT[1]), T(-15, BELT[1])])
    cv.part(belt, PLATE)
    by = round(T(0, 2)[1])
    cv.dots([(round(T(x, 2)[0]), by) for x in range(-12, 13, RIVET_STEP)], BRONZE, only=(PLATE,))

    lines = [
        [(-3, -24), (-12, -22)], [(3, -24), (12, -22)],
        [(-1, -20), (-4, -15), (-10, -14), (-16, -17)], [(1, -20), (4, -15), (10, -14), (16, -17)],
        [(-12, -5), (-8, -10), (-3, -13), (0, -14), (3, -13), (8, -10), (12, -5)],
        [(0, -14), (0, -1)], [(-5, -8), (5, -8)], [(-6, -4), (6, -4)],
    ]
    for ln in lines:
        cv.line([T(x, y) for x, y in ln])
    cv.dots([tuple(map(round, T(x, -26))) for x in (-5, 5)])


# Draw the neck and the head grid.
def head(cv, pose):
    base = tf(pose, *NECK_BASE)
    chin = pose.get("head", (base[0], base[1] - 5))
    nk = P.limb(base, (chin[0], chin[1] + 1), NECK_R)
    cv.part(nk, BRONZE, shade=facet(nk, NECK_R))
    rows, piv = getattr(G, pose.get("face", "HEAD"))
    cv.stamp(rows, round(chin[0]), round(chin[1]), piv, G.CHARS)


# Draw the vein of fire from the neck to the nail at the left heel: a hot core in a black channel,
# with bright beads at the fractions in pose["beads"].
def vein(cv, pose, hip, knee, ankle, nail_at):
    pts = [tf(pose, x, y) for x, y in VEIN_TRUNK]
    pts += [P.along(hip, knee, t, -4) for t in (0.35, 0.75)]
    pts += [P.along(knee, ankle, t, -2.5) for t in (0.05, 0.5, 0.95)]
    path = P.polyline(pts)
    for x, y in path:
        for dx, dy in P.DIRS4:
            if cv.get(x + dx, y + dy) in BODY_KEYS:
                cv.set(x + dx, y + dy, INK)
    beads = pose.get("beads", ())
    n = len(path)
    for i, (x, y) in enumerate(path):
        hot = any(abs(i - b * n) < n * 0.06 for b in beads)
        cv.set(x, y, "F1" if hot else "F0")
    rows, piv = G.NAIL_BIG if pose.get("big_nail") else G.NAIL
    nx, ny = nail_at or path[-1]
    cv.stamp(rows, round(nx), round(ny), piv, G.CHARS)


# Draw one frame from a pose dictionary; returns an RGBA image.
def draw(pose):
    cv = P.Canvas(CELL, CELL)
    for item in pose.get("under", ()):
        item(cv)
    for side in (-1, 1):
        if side in pose.get("arms_behind", ()):
            arm(cv, pose, side)
    joints = {side: leg(cv, pose, side) for side in pose.get("leg_order", (1, -1))}
    trunk(cv, pose)
    vein(cv, pose, *joints[-1], pose.get("nail_at"))
    head(cv, pose)
    for side in pose.get("arm_order", (-1, 1)):
        if side not in pose.get("arms_behind", ()):
            arm(cv, pose, side)
    for rows, (x, y) in pose.get("over", ()):
        cv.stamp(rows[0], x, y, rows[1], G.CHARS)
    img = cv.image()
    PAL.check(img, "talos")
    return img


# Idle: four frames of a slow heavy sway, a bright pulse running down the vein.
def idle():
    out = []
    for f, (dx, lean, dy) in enumerate(((0, 0, 0), (-1, -0.04, 1), (0, 0, 0), (1, 0.04, 1))):
        pose = {"waist": (CX + dx, WAIST_Y + dy), "lean": lean, "beads": ((f / 4 + 0.05) % 1, (f / 4 + 0.55) % 1)}
        pose["head"] = (CX + dx + round(lean * 50), WAIST_Y + dy - CHIN_UP)
        out.append(draw(pose))
    return out


# Throw: frame 0 winds up with a molten gobbet held high, frame 1 hurls it out to the side.
def throw():
    out = []
    w0 = {"waist": (CX - 2, WAIST_Y + 1), "lean": -0.1, "beads": (0.2, 0.7)}
    w0["head"] = (CX - 6, WAIST_Y + 1 - CHIN_UP)
    w0["arms"] = {1: ((84, 22), (88, 10), "PALM"), -1: ((30, 46), (40, 56), "FIST")}
    w0["legs"] = {-1: ((44, 86), (42, GROUND_Y - 4), "FOOT"), 1: ((70, 86), (72, GROUND_Y - 4), "FOOT")}
    w0["over"] = ((G.GOBBET, (88, 4)),)
    out.append(draw(w0))
    w1 = {"waist": (CX + 2, WAIST_Y + 1), "lean": 0.08, "beads": (0.45, 0.95)}
    w1["head"] = (CX + 6, WAIST_Y + 1 - CHIN_UP)
    w1["arms"] = {1: ((90, 36), (101, 34), "REACH"), -1: ((32, 52), (36, 66), "FIST")}
    w1["legs"] = w0["legs"]
    w1["over"] = ((G.GOBBET, (106, 24)), (G.DROP, (96, 20)), (G.DROP, (92, 28)))
    out.append(draw(w1))
    return out


# Charge: head ducked under a lowered right shoulder, legs and arms pumping in alternation.
def charge():
    out = []
    for f in range(2):
        up = -1 if f == 0 else 1
        pose = {"waist": (CX, WAIST_Y + 5), "rot": 0.1, "face": "HEAD_DOWN", "beads": (0.3 + 0.4 * f,)}
        pose["head"] = (CX + 3, WAIST_Y + 5 - 17)
        fwd, back = -up, up
        pose["arms"] = {fwd: (tf(pose, fwd * 25, -4), tf(pose, fwd * 9, -2), "FIST"),
                        back: (tf(pose, back * 25, -3), tf(pose, back * 27, 11), "FIST")}
        pose["arm_order"] = (back, fwd)
        legs = {}
        for side in (-1, 1):
            ax = CX + side * 11
            if side == up:
                legs[side] = ((ax - side * 1, 80), (ax - side * 2, 94), "FOOT")
            else:
                legs[side] = ((ax + side * 2, 88), (ax + side * 2, GROUND_Y - 4), "FOOT")
        pose["legs"] = legs
        out.append(draw(pose))
    return out


# Stunned: knocked onto his seat, the left leg thrown out sideways with the heel and its nail bared.
def stunned():
    out = []
    for f in range(2):
        pose = {"waist": (CX + 4, WAIST_Y + 22 + f), "lean": 0.1, "face": "DAZED", "big_nail": True,
                "beads": (0.97,)}
        pose["head"] = (CX + 12 - f, WAIST_Y + 22 + f - CHIN_UP + 4)
        pose["arms"] = {-1: ((38, 76), (48, 84), "FIST"), 1: ((86, 82), (88, 95), "FIST")}
        pose["legs"] = {-1: ((42, 98), (24, 97), "HEEL"), 1: ((78, 82), (80, GROUND_Y - 4), "FOOT")}
        pose["nail_at"] = (24, 97)
        sparks = ((44 + 6 * f, 38 - 4 * f), (84 - 6 * f, 34 + 4 * f))
        pose["over"] = tuple((G.SPARK, s) for s in sparks)
        out.append(draw(pose))
    return out


# Call: right arm thrown up with the palm open, summoning the automatons.
def call():
    pose = {"waist": (CX, WAIST_Y), "lean": -0.04, "beads": (0.1, 0.5, 0.9)}
    pose["head"] = (CX - 2, WAIST_Y - CHIN_UP)
    pose["arms"] = {1: ((86, 26), (84, 14), "PALM")}
    pose["over"] = ((G.SPARK, (74, 6)), (G.SPARK, (84, 3)), (G.SPARK, (96, 8)))
    return [draw(pose)]


# Add all Talos sprites to a sheet and save it.
def build(out_dir):
    sheet = Sheet()
    sheet.add("talos.idle", idle(), fps=IDLE_FPS)
    sheet.add("talos.throw", throw(), fps=0)
    sheet.add("talos.charge", charge(), fps=CHARGE_FPS)
    sheet.add("talos.stunned", stunned(), fps=STUN_FPS)
    sheet.add("talos.call", call(), fps=0)
    sheet.save(out_dir, "boss_talos")
