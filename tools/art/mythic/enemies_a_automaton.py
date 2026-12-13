import math

from . import enemies_b_kit as kit

CELL = (32, 44)
ANCHOR = (16, 29)
LUNGE_CELL = (48, 44)
PILE_CELL = (32, 16)
PILE_ANCHOR = (16, 10)
GROUND = 41

BRONZE = [(0.97, "F2"), (0.6, "B2"), (0.05, "B1"), (-0.4, "B0"), (-9, "K2")]
BRONZE_FAR = [(0.75, "B1"), (0.1, "B0"), (-0.4, "K2"), (-9, "K1")]
IRON = [(0.6, "K6"), (0.15, "K5"), (-0.3, "K4"), (-9, "K3")]
IRON_FAR = [(0.5, "K4"), (-9, "K3")]
STEEL = {"edge": "K8", "face": "K7", "back": "K6"}
CORE = [".f.", "fYf", ".f."]
CORE_KEYS = {"f": "F0", "Y": "F2"}

UPPER_R, FORE_R, THIGH_R, SHIN_R, BALL_R = 1.7, 1.6, 2.1, 1.9, 1.5
HEAD_R = (3.4, 3.8)
TORSO_TOP_W, TORSO_BOT_W = 5.6, 3.9

STAND = {
    "head": (16.5, 11.5), "neck": (16, 16.2), "chest": (15.5, 18.0), "waist": (15.5, 26.5),
    "pelvis": (15.5, 28.5),
    "far_sh": (11.5, 19.0), "far_el": (10.5, 24.0), "far_ha": (11.0, 28.5),
    "near_sh": (20.0, 19.0), "near_el": (21.5, 24.0), "near_wr": (23.5, 27.5), "blade": (28.5, 36.0),
    "far_hip": (13.5, 29.5), "far_kn": (13.0, 35.0), "far_ft": (13.0, 40.0),
    "near_hip": (17.5, 29.5), "near_kn": (18.0, 35.0), "near_ft": (18.0, 40.0),
}


# An iron ball joint.
def _ball(cv, p, r=BALL_R, bands=IRON):
    kit.ellipse(cv, p[0], p[1], r, r, lambda nx, ny, x, y: kit.band(kit.lam(nx, ny), bands))


# The faceless egg-shaped helm, a seam across its jaw and a ridge facing forward; tilt shifts the crown.
def _head(cv, p, tilt=0):
    rx, ry = HEAD_R

    def fn(nx, ny, x, y):
        k = kit.band(kit.lam(nx - 0.1, ny), BRONZE)
        if abs(ny - 0.42) < 0.14:
            k = kit.SEAM.get(k, k)
        return k
    kit.ellipse(cv, p[0], p[1], rx, ry, fn)
    ridge_x = int(p[0] + rx * 0.55)
    for dy in range(-3, 2):
        cv.set(ridge_x + (1 if dy < -1 and tilt > 0 else 0), int(p[1]) + dy, "B0")
    cv.set(int(p[0] - rx * 0.6), int(p[1] + ry * 0.42), "B2")


# The riveted barrel torso between chest and waist, plate seams across it and the forge core.
def _torso(cv, chest, waist, lean=0.0):
    h = waist[1] - chest[1]
    for y in range(int(chest[1]), int(waist[1]) + 1):
        f = (y + 0.5 - chest[1]) / h
        cx = chest[0] + (waist[0] - chest[0]) * f
        hw = TORSO_TOP_W + (TORSO_BOT_W - TORSO_TOP_W) * f ** 1.4
        top = f < 0.12
        for x in range(int(cx - hw) - 1, int(cx + hw) + 2):
            nx = (x + 0.5 - cx) / hw
            if abs(nx) > 1.0:
                continue
            ny = -0.6 if top else (0.25 if f > 0.85 else -0.1)
            k = kit.band(kit.lam(nx * 0.95 - 0.1, ny), BRONZE)
            if y in (int(chest[1] + h * 0.42), int(chest[1] + h * 0.72)):
                k = kit.RIVET.get(k, k) if int(x - cx) % 3 == 0 and abs(nx) < 0.85 else kit.SEAM.get(k, k)
            cv.set(x, y, k)
    cx, cy = int(chest[0] + 1), int(chest[1] + h * 0.22)
    for j, r in enumerate(CORE):
        for i, c in enumerate(r):
            if c != ".":
                cv.set(cx - 1 + i, cy + j, CORE_KEYS[c])


# Pelvis block with two hanging plate tassets.
def _pelvis(cv, p):
    kit.ellipse(cv, p[0], p[1], 3.6, 1.8, lambda nx, ny, x, y: kit.band(kit.lam(nx, ny), IRON))
    for dx in (-2.2, 2.0):
        kit.tube(cv, (p[0] + dx, p[1] - 0.5), (p[0] + dx * 1.1, p[1] + 2.6), 1.5, BRONZE)


# A foot plate under an ankle point, toe to the right.
def _foot(cv, p, bands):
    for x in range(int(p[0]) - 2, int(p[0]) + 3):
        cv.set(x, int(p[1]), kit.band(0.6 if x < p[0] else 0.0, bands))
        cv.set(x, int(p[1]) + 1, kit.band(-0.4, bands))
    cv.set(int(p[0]) + 3, int(p[1]) + 1, kit.band(-0.4, bands))


# The blade fixed to the forearm, from the wrist to the tip.
def _blade(cv, wrist, tip):
    ln = math.dist(wrist, tip)
    tx, ty = (tip[0] - wrist[0]) / ln, (tip[1] - wrist[1]) / ln
    px, py = -ty, tx
    for i in range(int(ln * 2) + 1):
        t = i / (ln * 2)
        w = 1.25 * (1 - t) ** 0.8 + 0.25
        x0, y0 = wrist[0] + tx * ln * t, wrist[1] + ty * ln * t
        for j in range(-4, 5):
            s = j / 4 * w
            k = STEEL["edge"] if s > w * 0.4 else STEEL["face"] if s > -w * 0.3 else STEEL["back"]
            cv.set(int(x0 + px * s + 0.5), int(y0 + py * s + 0.5), k)
    _ball(cv, wrist, 1.4, BRONZE)


# One leg: thigh and shin plates with an iron knee, foot at the end.
def _leg(cv, hip, knee, ankle, far):
    bands = BRONZE_FAR if far else BRONZE
    kit.tube(cv, hip, knee, THIGH_R, bands, (0.35,))
    kit.tube(cv, knee, ankle, SHIN_R, bands, (0.3,))
    _ball(cv, knee, BALL_R, IRON_FAR if far else IRON)
    _foot(cv, ankle, bands)


# One arm: upper arm and forearm plates with iron shoulder and elbow.
def _arm(cv, sh, el, ha, far):
    bands = BRONZE_FAR if far else BRONZE
    kit.tube(cv, sh, el, UPPER_R, bands, (0.5,))
    kit.tube(cv, el, ha, FORE_R, bands)
    _ball(cv, el, BALL_R - 0.2, IRON_FAR if far else IRON)
    _ball(cv, sh, BALL_R + 0.5, IRON_FAR if far else IRON)


# Draw a posed automaton onto a canvas; parts drops whole parts ("head", "torso", "arms") for the rise.
def _figure(cv, j, parts=("legs", "torso", "arms", "head"), tilt=0):
    if "arms" in parts:
        _arm(cv, j["far_sh"], j["far_el"], j["far_ha"], True)
    if "legs" in parts:
        _leg(cv, j["far_hip"], j["far_kn"], j["far_ft"], True)
        _leg(cv, j["near_hip"], j["near_kn"], j["near_ft"], False)
        _pelvis(cv, j["pelvis"])
    if "torso" in parts:
        kit.tube(cv, j["neck"], (j["neck"][0], j["neck"][1] + 2.5), 1.3, IRON)
        _torso(cv, j["chest"], j["waist"])
    if "head" in parts:
        _head(cv, j["head"], tilt)
    if "arms" in parts:
        _arm(cv, j["near_sh"], j["near_el"], j["near_wr"], False)
        _blade(cv, j["near_wr"], j["blade"])


# Outline and rim-light a canvas.
def _finish(cv):
    kit.despeckle(cv)
    kit.outline(cv)
    return kit.lit(cv)


# A pose: the stand joints with offsets for some joints, the upper body moved by (ux, uy) and a crouch of c px.
def _pose(moves=None, ux=0.0, uy=0.0, c=0.0):
    upper = {"head", "neck", "chest", "waist", "far_sh", "far_el", "far_ha", "near_sh", "near_el", "near_wr", "blade"}
    j = {}
    for k, (x, y) in STAND.items():
        if k in upper:
            x, y = x + ux, y + uy
        j[k] = (x, y)
    if c:
        for k in upper | {"pelvis", "far_hip", "near_hip"}:
            j[k] = (j[k][0], j[k][1] + c)
        for k in ("far_kn", "near_kn"):
            j[k] = (j[k][0] + c * 0.8, j[k][1] + c * 0.45)
    for k, (dx, dy) in (moves or {}).items():
        j[k] = (j[k][0] + dx, j[k][1] + dy)
    return j


WALK = [
    ({}, 0),
    ({"near_kn": (3, -4), "near_ft": (4, -2), "far_kn": (-1, 0), "far_ft": (-3, 0),
      "far_el": (1.5, 0), "far_ha": (3, -1), "near_el": (-1, 0), "near_wr": (-2, 0), "blade": (-4, 1)}, -1),
    ({"near_kn": (0, 0), "near_ft": (-1, 0), "far_kn": (0, 0), "far_ft": (1, 0)}, 0),
    ({"far_kn": (3, -4), "far_ft": (4, -2), "near_kn": (-1, 0), "near_ft": (-3, 0),
      "far_el": (-1, 0), "far_ha": (-2, 0), "near_el": (1, -1), "near_wr": (2, -2), "blade": (4, -3)}, -1),
]


# Automaton walk frames (4): a stiff march, each knee raised in turn, arms swinging rigidly.
def walk_frames():
    out = []
    for moves, bob in WALK:
        cv = kit.new(*CELL)
        _figure(cv, _pose(moves, 0, bob))
        out.append(_finish(cv))
    return out


LUNGE_MOVES = {
    "near_hip": (1, 0), "near_kn": (5, -1), "near_ft": (8, 0),
    "far_hip": (-1, 0), "far_kn": (-4, -1), "far_ft": (-8, 0),
    "near_sh": (1, 1), "near_el": (4, -4), "near_wr": (9, -7), "blade": (17, -14),
    "far_el": (-3, -1), "far_ha": (-5, -4),
}


# Automaton lunge frame: wide stance, leaning in, blade arm driven straight out to the right.
def lunge_frames():
    cv = kit.new(*LUNGE_CELL)
    _figure(cv, _pose(LUNGE_MOVES, 2, 2))
    return [_finish(cv)]


# One loose part drawn alone on a canvas of size and outlined, so it stays distinct where parts overlap.
def _part(size, kind, x, y):
    cv = kit.new(*size)
    if kind == "thigh":
        kit.tube(cv, (x - 4.5, y), (x + 4.5, y - 1), THIGH_R, BRONZE_FAR, (0.4,))
        _ball(cv, (x + 4.5, y - 1), BALL_R, IRON_FAR)
    elif kind == "forearm":
        kit.tube(cv, (x - 4, y), (x + 3.5, y + 0.5), FORE_R, BRONZE, (0.5,))
        _ball(cv, (x - 4, y), BALL_R - 0.2, IRON)
    elif kind == "torso":
        kit.tube(cv, (x - 3.5, y), (x + 3.5, y), 3.2, BRONZE, (0.3, 0.68))
        _ball(cv, (x + 5.5, y), BALL_R + 0.3)
        for j, r in enumerate(CORE):
            for i, c in enumerate(r):
                if c != ".":
                    cv.set(int(x) - 2 + i, int(y) - 2 + j, CORE_KEYS[c])
    elif kind == "blade":
        _blade(cv, (x - 4, y + 1.5), (x + 5, y - 1.5))
    elif kind == "head":
        _head(cv, (x, y))
    kit.outline(cv)
    return cv


# Composite outlined loose parts, each (kind, x, y), in order onto a canvas.
def _heap(cv, parts):
    for kind, x, y in parts:
        kit.put(cv, _part((cv.w, cv.h), kind, x, y))


PILE = [("thigh", 22, 12.5), ("forearm", 6, 13.5), ("torso", 15, 10.5), ("blade", 24, 7.5), ("head", 8, 11)]


# Automaton pile: its plates, limbs, head and blade heaped on the floor.
def pile_frames():
    cv = kit.new(*PILE_CELL)
    _heap(cv, PILE)
    return [kit.lit(cv)]


RISE = [
    (("legs",), 2, [("blade", 6, 34), ("torso", 5, 38.5), ("forearm", 27, 39.5), ("head", 26, 35.5)]),
    (("legs", "torso", "arms"), 1.5, [("head", 6, 37.5)]),
    (("legs", "torso", "arms", "head"), 0.5, []),
]
RISE_ARMS = {"far_el": (1, 1), "far_ha": (2, 2), "near_el": (-1, 1), "near_wr": (-2, 3), "blade": (-3, 4)}


# Automaton rise frames (3): legs stand up among the parts, the torso and arms lock on, the head clicks into place.
def rise_frames():
    out = []
    for parts, sink, heap in RISE:
        fig = kit.new(*CELL)
        _figure(fig, _pose(RISE_ARMS, 0, 0, sink), parts, tilt=1 if not heap else 0)
        kit.despeckle(fig)
        kit.outline(fig)
        cv = kit.new(*CELL)
        _heap(cv, heap)
        kit.put(cv, fig)
        out.append(kit.lit(cv))
    return out
