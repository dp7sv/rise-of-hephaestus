import math

from hhart.noise import hash01

from . import enemies_b_kit as kit

CELL = (40, 40)
ANCHOR = (20, 22)

THORAX = (23.5, 19, 5.6, 5.4)
HEAD = (31, 20.5, 4.4, 4.6)
EYE = (32.1, 19.6, 3.5, 3.9)
WAIST = (19, 20.5)
ABDOMEN_R = (8.8, 6.6)
STRIPE_W = 3.1
WING_ROOT = (22.5, 15.0)
WING_LEN, WING_W = 15.0, 5.2
FAR_WING_SHIFT = (2, -1)

ABDOMEN_LIT = [(0.72, "B2"), (0.25, "B1"), (-0.25, "B0"), (-9, "A0")]
ABDOMEN_DARK = [(0.72, "K4"), (0.25, "K3"), (-0.25, "K2"), (-9, "K1")]
THORAX_LIT = [(0.8, "E2"), (0.42, "E1"), (0.0, "E0"), (-0.45, "A0"), (-9, "K2")]
HEAD_LIT = [(0.5, "E1"), (0.0, "E0"), (-9, "K2")]
EYE_LIT = [(0.82, "R3"), (0.3, "R2"), (-9, "R1")]
NEAR_TONE = {"edge": "U0", "fill": "V1", "tip": "V0", "vein": "K5"}
FAR_TONE = {"edge": "V1", "fill": "V0", "tip": "K5", "vein": "K4"}

FLY_POSES = [(98, 1.0, 0), (160, 1.0, 0), (238, 0.8, 1), (160, 1.0, 0)]
FAR_SPREAD = -14
LEG_SETS = {
    "tuck": [((20, 24), (19, 27), (21, 29)), ((23, 25), (23, 28), (25, 30)), ((26, 24), (27, 27), (29, 28))],
    "reach": [((20, 24), (22, 28), (25, 30)), ((23, 25), (26, 28), (29, 29)), ((26, 24), (29, 26), (32, 27))],
}


# Screen-space normal of local oval coordinates (u along an axis at deg).
def _normal(u, w, deg):
    a = math.radians(deg)
    return u * math.cos(a) + w * math.sin(a), -u * math.sin(a) + w * math.cos(a)


# The striped abdomen hanging from the waist along angle deg (screen degrees, 180 = straight back).
def _abdomen(cv, deg):
    rx, ry = ABDOMEN_R
    a = math.radians(deg)
    cx, cy = WAIST[0] + math.cos(a) * rx * 0.92, WAIST[1] - math.sin(a) * rx * 0.92

    def fn(u, w, x, y):
        taper = 1.0 - 0.32 * max(0.0, u) ** 2
        if abs(w) > taper:
            return None
        nx, ny = _normal(u, w / taper, deg)
        v = kit.lam(nx * 0.9, ny)
        s = (1.0 - u) * rx + 1.4 * w * w
        stripe = int(s // STRIPE_W) % 2 == 1 and u < 0.78
        return kit.band(v, ABDOMEN_LIT if stripe else ABDOMEN_DARK)
    kit.oval(cv, cx, cy, rx, ry, deg, fn)
    tip = (cx + math.cos(a) * rx, cy - math.sin(a) * rx)
    return tip, a


# The barbed sting from the abdomen tip, bent down by droop degrees from the abdomen axis a (radians).
def _sting(cv, tip, a, length=6, droop=18):
    a -= math.radians(droop)
    dx, dy = math.cos(a), -math.sin(a)
    px, py = -dy, dx
    for i in range(length):
        x, y = tip[0] + dx * (i - 1), tip[1] + dy * (i - 1)
        cv.set(int(round(x)), int(round(y)), "K8" if i < length - 1 else "K7")
        if i < 2:
            cv.set(int(round(x + px)), int(round(y + py)), "K6")
    bx, by = tip[0] + dx * (length - 3), tip[1] + dy * (length - 3)
    cv.set(int(round(bx + px * 1.4)), int(round(by + py * 1.4)), "K7")


# The fuzzy round thorax.
def _thorax(cv):
    cx, cy, rx, ry = THORAX

    def fn(nx, ny, x, y):
        v = kit.lam(nx, ny) + (hash01(x, y, 5) - 0.5) * 0.35
        return kit.band(v, THORAX_LIT)
    kit.ellipse(cv, cx, cy, rx, ry, fn)


# The head with its big faceted red eye.
def _head(cv, dx=0, dy=0):
    cx, cy, rx, ry = HEAD
    kit.ellipse(cv, cx + dx, cy + dy, rx, ry, lambda nx, ny, x, y: kit.band(kit.lam(nx, ny), HEAD_LIT))
    ex, ey, erx, ery = EYE

    def eye(nx, ny, x, y):
        k = kit.band(kit.lam(nx, ny), EYE_LIT)
        if k == "R2" and (x + y) % 2:
            return "R1"
        return k
    kit.ellipse(cv, ex + dx, ey + dy, erx, ery, eye)
    cv.set(int(ex + dx) - 1, int(ey + dy) - 2, "F2")
    cv.set(int(HEAD[0] + dx) + 3, int(HEAD[1] + dy) + 4, "K3")
    cv.set(int(HEAD[0] + dx) + 3, int(HEAD[1] + dy) + 5, "K2")


# Three tucked legs, each a hip-knee-foot polyline.
def _legs(cv, legs, dy=0):
    for hip, knee, foot in legs:
        kit.line(cv, hip[0], hip[1] + dy, knee[0], knee[1] + dy, "K4")
        kit.line(cv, knee[0], knee[1] + dy, foot[0], foot[1] + dy, "K3")


# One glassy wing from the root along angle deg, length scaled by s.
def _wing(cv, root, deg, s, tone):
    ln, wd = WING_LEN * s, WING_W
    a = math.radians(deg)
    cx, cy = root[0] + math.cos(a) * ln / 2, root[1] - math.sin(a) * ln / 2

    def fn(u, w, x, y):
        if w < -0.55:
            return tone["edge"]
        if abs(w + 0.05 - u * 0.35) < 0.13 and -0.6 < u < 0.75:
            return tone["vein"]
        return tone["fill"] if u < 0.35 else tone["tip"]
    kit.oval(cv, cx, cy, ln / 2, wd / 2, deg, fn)


# A wing layer (canvas) outlined on its own, so wings stay separate from the body.
def _wing_layer(root, deg, s, tone):
    cv = kit.new(*CELL)
    _wing(cv, root, deg, s, tone)
    kit.outline(cv)
    return cv


# Body layer: abdomen, sting, thorax, head and legs, outlined and rim-lit.
def _body(abd_deg, legs, dy=0, sting_len=6, droop=18):
    cv = kit.new(*CELL)
    _legs(cv, legs, dy)
    tip, a = _abdomen(cv, abd_deg)
    _sting(cv, tip, a, sting_len, droop)
    _thorax(cv)
    _head(cv)
    kit.outline(cv)
    out = kit.moved(cv, 0, dy)
    return kit.lit(out)


# A full frame: far wing, body, near wing.
def _frame(body, wing_deg, s, dy):
    root = (WING_ROOT[0], WING_ROOT[1] + dy)
    far_root = (root[0] + FAR_WING_SHIFT[0], root[1] + FAR_WING_SHIFT[1])
    cv = kit.new(*CELL)
    kit.put(cv, _wing_layer(far_root, wing_deg + FAR_SPREAD, s * 0.85, FAR_TONE))
    kit.put(cv, body)
    kit.put(cv, _wing_layer(root, wing_deg, s, NEAR_TONE))
    return cv


# Gadfly fly frames (4): wings up, back, down, back, with a bob against the beat.
def fly_frames():
    out = []
    for deg, s, dy in FLY_POSES:
        out.append(_frame(_body(200, LEG_SETS["tuck"], dy), deg, s, dy))
    return out


# Gadfly lunge frames (2): wings high and abdomen swinging under, then diving with the sting thrust forward.
def lunge_frames():
    warn = _frame(_body(250, LEG_SETS["tuck"]), 105, 1.0, -1)
    strike = _frame(_body(318, LEG_SETS["reach"], 1, 7, -8), 172, 1.0, 1)
    return [warn, strike]
