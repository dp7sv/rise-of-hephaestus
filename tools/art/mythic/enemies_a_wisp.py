import math

from hhart.color import bayer
from hhart.noise import value

from . import enemies_b_kit as kit

CELL = (32, 40)
ANCHOR = (16, 22)

SMOKE = [(0.75, "K7"), (0.35, "K6"), (-0.05, "K5"), (-0.45, "K4"), (-9, "K3")]
GLOW = {"K3": "W1", "K4": "W1", "K5": "W2"}
GLOW_R = 5.0
RAG = 0.2
EMBERS = [(21.0, -3.0), (25.0, 2.0)]
SMOKE_KEYS = {"K3", "K4", "K5", "K6", "K7", "K8", "W1", "W2", "W3"}
SHADE_RIM = {"K3", "K4", "K5", "K6"}
LIT_RIM = {"K5", "K6", "K7", "K8"}
FACE = (4.6, 3.0)
EYE_DX = 2
HEART = ["..f..", ".fyf.", "fyYyf", ".fyf.", "..f.."]
HEART_DIM = ["..e..", ".fyf.", "efyfe", ".fyf.", "..e.."]
HEART_KEYS = {"f": "F0", "y": "F2", "Y": "F3", "e": "R3"}

FLOAT_SPINE = [(16, 3), (16, 10), (16.5, 18), (16, 26), (17, 31), (20, 35), (23.5, 35.5), (25, 33)]
FLOAT_SWAY = [0.0, 1.0, 0.0, -1.0]
TIP_SWAY = [1, 0, -1, 0]
FLOAT_BOB = [0, -1, -1, 0]
FLOAT_WIDTH = [(0, 0.4), (3, 3.2), (8, 7.4), (15, 7.6), (21, 5.6), (28, 2.6), (34, 1.2), (38, 0.5)]
FACE_AT, HEART_AT = 9.5, 17.0
FLOAT_ARMS = [[(10, 14), (7, 17), (5, 21), (6, 24)], [(22, 14), (25, 17), (27, 21), (26, 24)]]
ARM_WIDTH = [(0, 2.6), (6, 2.0), (11, 0.6)]
FLOAT_CINDERS = [[(6, 30), (26, 14), (9, 8)], [(5, 26), (27, 10), (10, 5)],
                 [(6, 22), (26, 6), (8, 32)], [(5, 18), (27, 30), (9, 28)]]

SWOOP_SPINE = [(27, 15), (21, 16), (14, 18), (8, 20), (4, 23), (2, 27), (4, 30)]
SWOOP_WIDTH = [(0, 0.5), (3, 4.4), (7, 7.0), (13, 6.6), (19, 4.2), (25, 2.0), (31, 0.6)]
SWOOP_FACE_AT, SWOOP_HEART_AT = 6.0, 13.0
SWOOP_CINDERS = [[(2, 12), (6, 33), (12, 8)], [(1, 16), (9, 34), (14, 6)]]
SWOOP_STRETCH = [0.0, 3.0]
SWOOP_ARMS = [[[(19, 20), (14, 23), (9, 25), (6, 25)]], [[(21, 20), (16, 24), (11, 27), (7, 27)]]]


# Width of the body at arc length s from the head tip, from a (s, width) profile.
def _width(profile, s):
    for (s0, w0), (s1, w1) in zip(profile, profile[1:]):
        if s <= s1:
            return w0 + (w1 - w0) * (s - s0) / (s1 - s0)
    return 0.0


# Nearest spine sample to (x, y): arc length, signed side distance and the spine direction there.
def _nearest(pts, x, y):
    best, acc = None, 0.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        ln = math.hypot(dx, dy) or 1.0
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (ln * ln)))
        px, py = ax + dx * t, ay + dy * t
        d = math.hypot(x - px, y - py)
        if best is None or d < best[0]:
            side = ((x - ax) * dy - (y - ay) * dx) / ln
            best = (d, acc + ln * t, -side, (dx / ln, dy / ln))
        acc += ln
    return best


# Point and direction at arc length s along the spine.
def _at(pts, s):
    acc = 0.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        ln = math.hypot(bx - ax, by - ay)
        if acc + ln >= s:
            t = (s - acc) / ln
            return (ax + (bx - ax) * t, ay + (by - ay) * t), ((bx - ax) / ln, (by - ay) / ln)
        acc += ln
    return pts[-1], (0.0, 1.0)


# Smoke body along spines (each a (points, profile) pair) with ragged puffy edges and flowing streaks.
def _smoke(cv, limbs, phase, seed):
    for y in range(cv.h):
        for x in range(cv.w):
            best = None
            for li, (pts, profile) in enumerate(limbs):
                d, s, side, tan = _nearest(pts, x + 0.5, y + 0.5)
                w = _width(profile, s)
                if w <= 0:
                    continue
                w *= 1.0 - RAG + 2 * RAG * value(s * 1.3 - phase * 8, (1 if side > 0 else -1) * 7 + li * 13, 2.2, seed)
                if d <= w and (best is None or d / w < best[0]):
                    best = (d / w, s, side, w, tan)
            if best is None:
                continue
            _, s, side, w, (tx, ty) = best
            across = max(-1.0, min(1.0, side / w))
            nx, ny = ty * across, -tx * across
            v = kit.lam(nx * 0.9, ny * 0.9 - 0.25)
            v += (value(s * 1.4 - phase * 6, across * 2.5, 2.5, seed + 1) - 0.5) * 1.2
            cv.set(x, y, kit.band(v, SMOKE))


# The hood's dark face hollow with two ember eyes at arc length s.
def _face(cv, pts, s, look=0):
    (cx, cy), _ = _at(pts, s)
    rx, ry = FACE
    kit.ellipse(cv, cx + look, cy, rx, ry, lambda nx, ny, x, y: "K1" if ny > -0.2 or abs(nx) < 0.7 else "K2")
    kit.ellipse(cv, cx + look, cy + 0.4, rx - 1.2, ry - 1.0, "K0")
    for side in (-1, 1):
        ex = int(round(cx + look + side * EYE_DX - 0.5))
        cv.set(ex, int(cy), "F3")
        cv.set(ex, int(cy) + 1, "F1")


# Ember heart at arc length s with warm dithered glow on the nearby smoke; bright toggles its size.
def _heart(cv, pts, s, bright):
    (cx, cy), _ = _at(pts, s)
    for y in range(cv.h):
        for x in range(cv.w):
            k = cv.px[y][x]
            t = 1.0 - math.hypot(x + 0.5 - cx, y + 0.5 - cy) / GLOW_R
            if k in GLOW and t > bayer(x, y) * 0.7:
                cv.set(x, y, GLOW[k])
    rows = HEART if bright else HEART_DIM
    x0, y0 = int(cx) - 2, int(cy) - 2
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != ".":
                cv.set(x0 + i, y0 + j, HEART_KEYS[c])


# Embers caught in the smoke: two-pixel glints at fixed spots along the spine that drift with phase.
def _embers(cv, pts, phase):
    for s, side in EMBERS:
        (cx, cy), (tx, ty) = _at(pts, s + phase * 4)
        x, y = int(cx - ty * side), int(cy + tx * side)
        if cv.get(x, y) in SMOKE_KEYS and cv.get(x, y + 1) in SMOKE_KEYS:
            cv.set(x, y, "F0")
            cv.set(x, y + 1, "R1")


# Cool smoke edge: pixels touching the outline turn pale violet on the lit top-left, dusky violet elsewhere.
def _cool_edge(cv):
    src = [r[:] for r in cv.px]
    for y in range(cv.h):
        for x in range(cv.w):
            k = src[y][x]
            if k not in SMOKE_KEYS:
                continue
            out = [(dx, dy) for dx, dy in ((-1, 0), (0, -1), (1, 0), (0, 1))
                   if not (0 <= x + dx < cv.w and 0 <= y + dy < cv.h) or src[y + dy][x + dx] in (None, "K0")]
            if not out:
                continue
            if any(d in ((-1, 0), (0, -1)) for d in out) and k in LIT_RIM:
                cv.set(x, y, "V1")
            elif k in SHADE_RIM:
                cv.set(x, y, "V0")


# Two-pixel rising cinders, placed after the outline so they float free.
def _cinders(cv, spots):
    for x, y in spots:
        if cv.get(x, y) is None and cv.get(x, y + 1) is None:
            cv.set(x, y, "F1")
            cv.set(x, y + 1, "R2")


# A finished wisp frame from its spine and profile.
def _wisp(pts, profile, face_at, heart_at, phase, bright, cinders, look=0, arms=()):
    cv = kit.new(*CELL)
    _smoke(cv, [(pts, profile)] + [(a, ARM_WIDTH) for a in arms], phase, 11)
    _heart(cv, pts, heart_at, bright)
    _embers(cv, pts, phase)
    kit.despeckle(cv)
    kit.outline(cv)
    cv = kit.lit(cv)
    _cool_edge(cv)
    _face(cv, pts, face_at, look)
    _cinders(cv, cinders)
    return cv


# Wisp float frames (4): drifting, the body swaying and the smoke tail flowing, heart pulsing.
def float_frames():
    out = []
    for i in range(4):
        sway = FLOAT_SWAY[i]
        pts = [(x + sway * min(1.0, max(0.0, (y - 14) / 12)) * (1 if y < 30 else 1.5), y + FLOAT_BOB[i])
               for x, y in FLOAT_SPINE]
        pts[0] = (pts[0][0] + TIP_SWAY[i], pts[0][1])
        arms = [[(x + sway * 0.5 * (j / 3) * side, y + FLOAT_BOB[i] + (j * sway * side * 0.3)) for j, (x, y) in enumerate(arm)]
                for arm, side in zip(FLOAT_ARMS, (-1, 1))]
        out.append(_wisp(pts, FLOAT_WIDTH, FACE_AT, HEART_AT, i / 4, i % 2 == 0, FLOAT_CINDERS[i], 0, arms))
    return out


# Wisp swoop frames (2): leaning out to the right, then stretched forward with the tail streaming.
def swoop_frames():
    out = []
    for i in range(2):
        st = SWOOP_STRETCH[i]
        pts = [(x + st * (1 - j / (len(SWOOP_SPINE) - 1)), y) for j, (x, y) in enumerate(SWOOP_SPINE)]
        out.append(_wisp(pts, SWOOP_WIDTH, SWOOP_FACE_AT, SWOOP_HEART_AT, i / 2, True, SWOOP_CINDERS[i], 1, SWOOP_ARMS[i]))
    return out
