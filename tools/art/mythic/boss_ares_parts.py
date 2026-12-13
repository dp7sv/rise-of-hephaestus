import math

from .boss_ares_kit import LIGHT, clamp, keygrid, limb, lit, norm, pick, polygon, tube

METAL = ["K1", "B0", "B1", "B2"]
SPEC = ("F2", "F3")
SKIN = ["W1", "W2", "W3", "SK"]
LINEN = ["K5", "O0", "O1", "O2", "O3"]
RED = ["R0", "R1", "R2", "R3"]
CLOAK = ["K1", "R0", "R1", "R2", "R3"]
FIELD = ["K1", "K2", "K3"]
WOOD = ["E0", "E1", "E2"]
LEATHER = ["K1", "E0", "E1"]
HAIR = ["K1", "R0", "R1", "R2", "R3"]
CLOAK_HEM_STEPS = 24

HALF = norm(LIGHT[0], LIGHT[1], LIGHT[2] + 1.0)

GORGON = keygrid("""
....kkkkkkk....
..kkdmmmmmdkk..
.kdmllhllllmdk.
.kmlhlllllllmk.
kdmdkkdldkkdmdk
kmmkfekmkefkmmk
kmldkkdldkkdlmk
kmllmmdldmmllmk
kdmlmmdhdmmlmdk
.kdkkkkkkkkkdk.
.kdkwwkkkwwkdk.
..kkwkRrRkwkk..
...kkkRrRkkk...
.....kRrRk.....
......kRk......
.......k.......
""", {"k": "K0", "d": "B0", "m": "B1", "l": "B2", "h": "F2", "e": "F1", "f": "F0", "w": "O2", "r": "R3",
      "R": "R1"})
SNAKES = [
    [(-5, -6), (-8, -9), (-8, -12), (-5, -13.5), (-3, -12)],
    [(-6, -2), (-10, -3), (-12, -6), (-11.5, -9.5)],
    [(-6.5, 2), (-10.5, 2.5), (-13, 0), (-13.5, -3)],
    [(-5.5, 6), (-9, 8), (-12, 7), (-13, 4.5)],
    [(0, -7.5), (1, -11), (-0.5, -13.5)],
    [(5, -6), (8, -8.5), (11, -8), (12, -11)],
    [(6, -2), (10, -1.5), (12.5, -3.5), (12, -6.5)],
    [(6.5, 2), (10, 4), (13, 3), (13.5, 0)],
    [(5.5, 6), (8.5, 9), (11.5, 9), (12.5, 6.5)],
]

# Phong highlight of a surface normal: 0..1.
def spec(nx, ny, nz, power=24):
    d = nx * HALF[0] + ny * HALF[1] + nz * HALF[2]
    return max(0.0, d) ** power


# Polished bronze key for a normal at (x, y).
def metal(nx, ny, nz, x, y, gain=1.0):
    s = spec(nx, ny, nz)
    if s > 0.82:
        return SPEC[1] if s > 0.95 else SPEC[0]
    t = clamp(0.22 + lit(nx, ny, nz) * 1.1 * gain)
    return pick(METAL, t, x, y, band=0.25)


# Matte key from a ramp for a normal at (x, y), with ambient floor.
def matte(keys, nx, ny, nz, x, y, amb=0.12, gain=1.0, band=0.3):
    return pick(keys, clamp(amb + lit(nx, ny, nz) * gain), x, y, band)


# Rotate (u, v) by deg degrees clockwise on screen.
def rot(u, v, deg):
    a = math.radians(deg)
    return u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)


# Is (x, y) inside the float polygon pts.
def inside(pts, x, y):
    c = False
    n = len(pts)
    for i in range(n):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % n]
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


# Distance from p to segment ab.
def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = clamp(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy or 1.0))
    return math.hypot(px - ax - dx * t, py - ay - dy * t)


# Knee or elbow of a two-bone limb from a to b with bone lengths l1, l2; side picks the bend direction.
def joint(a, b, l1, l2, side=1):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = clamp(math.hypot(dx, dy), 0.1, l1 + l2 - 0.01)
    x = (d * d + l1 * l1 - l2 * l2) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))
    ux, uy = dx / (math.hypot(dx, dy) or 1), dy / (math.hypot(dx, dy) or 1)
    return a[0] + ux * x - uy * h * side, a[1] + uy * x + ux * h * side


HELM_FACE = [(11, -3), (11.7, 1), (11.5, 6), (10.9, 10), (10.3, 13.6), (8.9, 12.2), (7.6, 10.8), (6.4, 12.6),
             (3.8, 14.8), (1.2, 12.4), (-1.2, 11.2), (-3.5, 12.2), (-10, 14), (-11.4, 10.5), (-11, -3)]
HELM_DOME = (0.0, -3.0, 11.0, 10.5)
CHEEK_LINE = [(-0.4, 0.4), (-0.9, 4), (-0.8, 7.5), (-0.3, 11)]
EYES = ((3.0, 1.0, 3.6, 2.1, 0.16), (10.2, 0.9, 1.2, 1.6, 0.0))
NOSE = (6.5, 8.6, -2.2, 5.6)
SLIT = (6.5, 8.6, 5.6, 12.5)
PUPIL = (4.0, 1.3)
HELM_SCALE = 0.86
CREST = [(5, -11), (0, -16.5), (-7, -18.5), (-13.5, -15.5), (-17.5, -9), (-19, -1), (-18.5, 6)]


# Is local helmet point (u, v) inside the helmet silhouette.
def helm_in(u, v):
    cx, cy, rx, ry = HELM_DOME
    if v <= cy + 2 and ((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2 <= 1.0:
        return True
    return inside(HELM_FACE, u, v)


# Signed distance-like test for an almond eye hole: < 0 inside; also returns the hole's top edge v at u.
def almond(u, v, eye):
    ex, ey, hl, hh, slant = eye
    du = (u - ex) / hl
    if abs(du) >= 1:
        return 1.0, None
    vc = ey + (u - ex) * slant
    h = hh * (1 - du * du) ** 0.7
    return abs(v - vc) - h, vc - h


# Helmet surface key at local (u, v), screen (x, y), with the normal rotated by tilt.
def helm_key(u, v, x, y, tilt):
    for i, eye in enumerate(EYES):
        e, top = almond(u, v, eye)
        if e < 0:
            if i == 0 and math.hypot(u - PUPIL[0], v - PUPIL[1]) < 1.5:
                return "F1" if math.hypot(u - PUPIL[0] + 0.3, v - PUPIL[1] + 0.2) < 0.8 else "F0"
            return "K0"
        if top is not None and -1.6 < v - top < -0.6:
            return "F2" if i == 0 and u < eye[0] else "B2"
    x0, x1, y0, y1 = SLIT
    if x0 < u < x1 and y0 < v < y1 + 2:
        return "K0"
    nx, ny = (u - 1.0) / 13.0, (v + 1.0) / 14.0
    if v > 2:
        nx, ny = (u - 3.5) / 10.0, -0.1 + (v - 2) / 40.0
    nz = math.sqrt(max(0.05, 1 - nx * nx - ny * ny))
    rnx, rny = rot(nx, ny, tilt)
    x0, x1, y0, y1 = NOSE
    if x0 < u < x1 and y0 < v < y1:
        if v < y0 + 1.2:
            return "F2"
        return "B2" if u < (x0 + x1) / 2 else "B1"
    if any(seg_dist(u, v, *CHEEK_LINE[i], *CHEEK_LINE[i + 1]) < 0.55 for i in range(len(CHEEK_LINE) - 1)):
        return "B0"
    if v > 9 and not helm_in(u, v + 1.3):
        return "B2" if u < 6 else "B1"
    return metal(*norm(rnx, rny, nz), x, y)


# Crest radius at fraction f along it: swelling over the crown, tapering to the tail.
def crest_r(f):
    if f < 0.77:
        return 2.4 + 3.2 * math.sin(math.pi * min(1.0, f * 1.3))
    return 2.6 * (1 - f) / 0.23 + 1.4


# Corinthian helmet with crest centred at (cx, cy), tilted by tilt degrees, into layers crest_lid and helm_lid.
def helmet(scene, cx, cy, tilt, crest_lid, helm_lid, k=HELM_SCALE):
    pts = [(cx + p[0] * k, cy + p[1] * k) for p in (rot(u, v, tilt) for u, v in CREST)]
    for (x, y), (s, v, f, nx, ny, nz) in sorted(tube(pts, lambda f: k * crest_r(f)).items()):
        strand = 0.16 * math.cos(v * 7.5 + s * 0.25)
        t = 0.1 + lit(nx, ny, nz) * 1.05 + strand
        scene.put(x, y, pick(HAIR, t, x, y, 0.2), crest_lid)
    for y in range(int(cy - 18), int(cy + 18)):
        for x in range(int(cx - 18), int(cx + 18)):
            u, v = rot((x + 0.5 - cx) / k, (y + 0.5 - cy) / k, -tilt)
            if helm_in(u, v):
                scene.put(x, y, helm_key(u, v, x, y, tilt), helm_lid)


# Snake-hair key at offset (dx, dy) from the shield centre, or None.
def snake_key(dx, dy):
    for pts in SNAKES:
        hx, hy = pts[-1]
        if math.hypot(dx - hx, dy - hy) < 1.25:
            return "B2"
        for i in range(len(pts) - 1):
            if seg_dist(dx, dy, *pts[i], *pts[i + 1]) < 0.75:
                return "B1"
    return None


# Round shield of radius r centred at (cx, cy) with the gorgoneion, into layer lid.
def shield(scene, cx, cy, lid, r=20):
    rim_w = 4.2
    gw, gh = len(GORGON[0]), len(GORGON)
    gx, gy = int(round(cx - gw / 2)), int(round(cy - gh / 2))
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d = math.hypot(dx, dy)
            if d > r:
                continue
            ux, uy = (dx / d, dy / d) if d else (0.0, 0.0)
            if d > r - rim_w:
                w = (d - (r - rim_w)) / rim_w
                k = (w - 0.45) * 1.7
                nz = math.sqrt(max(0.0, 1 - k * k))
                key = metal(ux * k, uy * k, nz, x, y)
                if abs(d - (r - rim_w)) < 0.6:
                    key = "B0" if ux + uy > -0.6 else "B1"
            else:
                k = d / (r * 1.9)
                n = norm(ux * k, uy * k, 1.0)
                key = pick(FIELD, clamp(0.05 + lit(*n) * 0.75), x, y, 0.1)
                if abs(d - (r - rim_w - 0.9)) < 0.5:
                    key = "K1"
                sn = snake_key(dx, dy)
                if sn:
                    key = sn
                gi, gj = x - gx, y - gy
                if 0 <= gi < gw and 0 <= gj < gh and GORGON[gj][gi]:
                    key = GORGON[gj][gi]
            scene.put(x, y, key, lid)


# Two-pixel line from a to b (lit key on the upper-left pixel, shade on the other), clipped to t0..t1 of its length.
def shaft(scene, a, b, lit_key, shade_key, lid, t0=0.0, t1=None):
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1.0
    t1 = ln if t1 is None else t1
    steep = abs(dy) > abs(dx)
    lo, hi = sorted((a[1], b[1]) if steep else (a[0], b[0]))
    for i in range(int(math.floor(lo)), int(math.ceil(hi)) + 1):
        c = i + 0.5
        t = (c - (a[1] if steep else a[0])) / (dy if steep else dx)
        if not t0 <= t * ln <= t1:
            continue
        m = (a[0] + dx * t) if steep else (a[1] + dy * t)
        j = int(math.floor(m - 0.5))
        p0, p1 = ((j, i), (j + 1, i)) if steep else ((i, j), (i, j + 1))
        scene.put(*p0, lit_key, lid)
        scene.put(*p1, shade_key, lid)


# Spear gripped at hand, pointing at angle deg (0 = right, -90 = up): tip fore px ahead, butt aft px behind.
def spear(scene, hand, deg, fore, aft, lid):
    ux, uy = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    px, py = -uy, ux
    blade, bw, tail, collar = 12.0, 2.6, 5.0, 2.5
    length = aft + fore
    ax, ay = hand[0] - ux * aft, hand[1] - uy * aft
    bx, by = hand[0] + ux * fore, hand[1] + uy * fore
    shaft(scene, (ax, ay), (bx, by), "B2", "B1", lid, 0, tail)
    shaft(scene, (ax, ay), (bx, by), "E2", "E1", lid, tail, length - blade - collar)
    shaft(scene, (ax, ay), (bx, by), "B2", "B0", lid, length - blade - collar, length - blade + 1)
    for y in range(int(min(ay, by)) - 4, int(max(ay, by)) + 5):
        for x in range(int(min(ax, bx)) - 4, int(max(ax, bx)) + 5):
            qx, qy = x + 0.5 - ax, y + 0.5 - ay
            a = qx * ux + qy * uy
            b = qx * px + qy * py
            if not length - blade < a <= length + 0.5:
                continue
            f = (a - (length - blade)) / blade
            w = bw * (math.sin(math.pi * f / 0.8) if f < 0.4 else (1 - f) / 0.6 * 1.05)
            if abs(b) <= max(w, 0.6):
                if abs(b) < 0.5:
                    key = "F2" if f < 0.75 else "B2"
                else:
                    key = "B2" if b < 0 else "B0"
                scene.put(x, y, key, lid)


# Skin limb from a to b with radii ra, rb into layer lid; band adds a bronze arm ring at that fraction.
def skin_limb(scene, a, b, ra, rb, lid, band=None):
    for (x, y), (s, v, f, nx, ny, nz) in sorted(limb(a, b, ra, rb).items()):
        if band is not None and abs(f - band) < 0.07:
            key = metal(nx, ny, nz, x, y)
        else:
            key = matte(SKIN, nx, ny, nz, x, y, amb=0.15, gain=1.0)
        scene.put(x, y, key, lid)


# Greaved shin from knee to ankle, with a bare knee cap, into layer lid.
def shin(scene, knee, ankle, lid):
    for (x, y), (s, v, f, nx, ny, nz) in sorted(limb(knee, ankle, 3.6, 2.6).items()):
        if f < 0.12:
            key = matte(SKIN, nx, ny, nz, x, y, amb=0.15)
        else:
            key = metal(nx, ny + 0.15 * math.sin(f * 6), nz, x, y)
            if 0.12 <= f < 0.18:
                key = "B0"
        scene.put(x, y, key, lid)


# Sandalled foot at ankle pointing in dir (+1 right, -1 left) into layer lid.
def foot(scene, ankle, direction, lid):
    ax, ay = ankle
    pts = [(ax - 3 * direction, ay - 1), (ax + 2 * direction, ay - 1), (ax + 7 * direction, ay + 2.6),
           (ax + 7 * direction, ay + 4.4), (ax - 3.5 * direction, ay + 4.4)]
    for x, y in sorted(polygon(pts)):
        fy = y + 0.5 - ay
        if fy > 3.4:
            key = "E0"
        elif (x + 0.5 - ax) * direction > 3.5:
            key = "W3" if fy < 2.3 else "W2"
        else:
            key = "E1" if fy < 1 else "E0"
        scene.put(x, y, key, lid)


# Local (a, b) of point p in the frame running from s to h: a along (0 at s), b across in px.
def frame_of(px, py, s, h):
    dx, dy = h[0] - s[0], h[1] - s[1]
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    qx, qy = px - s[0], py - s[1]
    return (qx * ux + qy * uy) / ln, qx * uy - qy * ux, ln


# Linen corselet from shoulder centre sh to hip centre hip, with red yoke and belt, into layer lid.
def torso(scene, sh, hip, lid, turn=0.0):
    for y in range(int(min(sh[1], hip[1])) - 6, int(max(sh[1], hip[1])) + 3):
        for x in range(int(min(sh[0], hip[0])) - 18, int(max(sh[0], hip[0])) + 18):
            a, b, ln = frame_of(x + 0.5, y + 0.5, sh, hip)
            b = -b
            top = -4.0 / ln
            if a < top or a > 1.0:
                continue
            hw = 11.5 - 2.4 * a
            if a < 0.08:
                hw = 11.5 - 6 * ((0.08 - a) / (0.08 - top)) ** 1.6
            off = 1.2 * a + turn
            if abs(b - off) > hw:
                continue
            q = (b - off) / hw
            nx = q * 0.95 - 0.2 - turn * 0.05
            ny = -0.35 if a < 0.12 else 0.1 * (a - 0.5)
            nz = math.sqrt(max(0.05, 1 - nx * nx - ny * ny))
            n = norm(nx, ny, nz)
            yoke = a < 0.2 + 0.08 * (1 - abs(q)) ** 2
            if a > 0.85:
                key = matte(RED, *n, x, y, amb=0.2)
                if 0.88 < a < 0.97 and abs(q - 0.25) < 0.1:
                    key = metal(*n, x, y)
            elif yoke:
                key = matte(RED, *n, x, y, amb=0.18)
                if abs(a - (0.2 + 0.08 * (1 - abs(q)) ** 2)) < 0.025:
                    key = "R0"
            else:
                key = matte(LINEN, *n, x, y, amb=0.18, gain=0.95)
                if 0.6 < a < 0.72:
                    key = matte(RED, *n, x, y, amb=0.25)
                    wave = 0.66 + 0.035 * math.sin((b - off) * 1.3)
                    if abs(a - wave) < 0.018:
                        key = "O1"
                elif abs(a - 0.6) < 0.025 or abs(a - 0.72) < 0.025:
                    key = "O0"
                elif abs(q + 0.15) < 0.06 and a > 0.28:
                    key = "O0" if lit(*n) < 0.6 else "O1"
            scene.put(x, y, key, lid)


# Linen pteruges hanging from the belt at hip, swinging by sway px at the hem, into layer lid.
def kilt(scene, hip, lid, length=12, sway=0.0, width=12.0):
    hx, hy = hip
    for y in range(int(hy), int(hy + length + 2)):
        for x in range(int(hx - width - 4), int(hx + width + 4)):
            f = (y + 0.5 - hy) / length
            b = x + 0.5 - hx - sway * f
            hw = width + 1.6 * f
            if abs(b) > hw:
                continue
            strip = math.floor((b + hw) / (2 * hw) * 8)
            ln = length - (strip % 2) * 1.2
            if y + 0.5 - hy > ln:
                continue
            frac = ((b + hw) / (2 * hw) * 8) % 1
            if frac < 0.2:
                key = "K5"
            elif y + 0.5 - hy > ln - 2.2:
                key = "R2" if frac < 0.55 else "R1"
            else:
                key = pick(LINEN, clamp(0.85 - frac * 0.45 - 0.3 * (b + hw) / (2 * hw) + 0.1), x, y, 0.2)
            scene.put(x, y, key, lid)


# Red cloak hanging from pivot: hem arc of radius length, centred on sweep degrees (90 = straight down,
# 180 = straight back), spread degrees either side; folds radiate from the pivot. Into layer lid.
def cloak(scene, pivot, front, sweep, spread, length, lid, folds=5, phase=0.0, wave=2.2):
    px, py = pivot
    lo, hi = math.radians(sweep - spread), math.radians(sweep + spread)
    hem = []
    for i in range(CLOAK_HEM_STEPS + 1):
        t = lo + (hi - lo) * i / CLOAK_HEM_STEPS
        rr = length + wave * math.cos((t - lo) / (hi - lo) * folds * 2 * math.pi + phase)
        hem.append((px + math.cos(t) * rr, py + math.sin(t) * rr))
    pts = [front] + hem[::-1] + [(px - 2, py - 2)]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
        for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
            if not inside(pts, x + 0.5, y + 0.5):
                continue
            dx, dy = x + 0.5 - px, y + 0.5 - py
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx) % (2 * math.pi)
            ph = (ang - lo) / (hi - lo) * folds * 2 * math.pi + phase
            ph += 0.9 * math.sin(ph * 0.43 + 1.7) + 0.02 * r
            fade = clamp(r / 10.0)
            c = math.cos(ph) * fade
            light = 0.48 + 0.3 * c + 0.22 * math.sin(ph) * fade - 0.12 * clamp(r / length)
            if c < -0.82 and r > 8:
                light = 0.02
            scene.put(x, y, pick(CLOAK, light, x, y, 0.25), lid)
