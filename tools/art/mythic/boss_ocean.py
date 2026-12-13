import math

from PIL import Image, ImageDraw

from hhart.atlas import Sheet
from hhart.color import bayer
from hhart.grid import blank, outline, paste
from hhart.noise import hash01

from .palette import PAL
from . import boss_ocean_parts as P

KETOS = 128
CHARY = 104
CHARY_C = CHARY / 2
MAW_R, GUM_R, LIP_R = 4.5, 9.5, 11.5
TEETH, TOOTH_W, SHORT_TOOTH = 12, 0.34, 2.0
FUNNEL_R, RIM_R = 22.0, 51.0
ARMS, TWIST = 5, 2.6
BAND_W, FOAM_W = 0.55, 0.09
HALO = 0.5

OUTLINE = "K0"
LIGHT = (-0.55, -0.65, 0.52)
SCALE_RAMP = ["E0", "W1", "W2", "W3"]
BELLY_RAMP = ["K6", "H0", "H1"]
GLINT = "SK"
BELLY_S = 0.42
SCALE_A, SCALE_L = 6.0, 4.0
SCUTE = 3.0
CREST_PERIOD = 6.0
HEAD_BOX = (76, 68)
HEAD_PAD = (8, 20)
WATER_TOP = 117
WAVE = 1.6

RIM_MAP = {
    "E0": "W1", "W1": "W2", "W2": "W3", "W3": "SK", "K6": "H0", "H0": "H1",
    "R0": "R1", "R1": "R2", "R2": "R3", "L0": "L1", "L1": "L2",
}


# RGB of a palette key.
def col(key):
    return PAL[key]


# Lift pixels just inside the outer outline on the lit (top and left) sides one step.
def rim(img, dirs=((-1, 0), (0, -1))):
    out = img.copy()
    src, px = img.load(), out.load()
    w, h = img.size
    ok = col(OUTLINE)

    def outer(x, y):
        return not (0 <= x < w and 0 <= y < h) or src[x, y][3] == 0

    for y in range(h):
        for x in range(w):
            r, g, b, a = src[x, y]
            if not a or (r, g, b) == ok:
                continue
            for dx, dy in dirs:
                u, v = x + dx, y + dy
                if 0 <= u < w and 0 <= v < h and src[u, v][:3] == ok and src[u, v][3] and \
                        outer(u + dx, v + dy):
                    k = PAL.key_of((r, g, b))
                    if k in RIM_MAP:
                        px[x, y] = col(RIM_MAP[k]) + (255,)
                    break
    return out


# Outline a layer in K0 and rim-light it.
def finish(layer):
    return rim(outline(layer, col(OUTLINE)))


# Pick from ramp at t in [0, 1] with ordered dither at (x, y).
def pick(ramp, t, x, y):
    t = max(0.0, min(1.0, t)) * (len(ramp) - 1)
    i = int(t)
    if i + 1 < len(ramp) and t - i > bayer(x, y):
        i += 1
    return ramp[i]


# RGBA image of a part grid; body and belly letters are shaded top-lit along each column's run.
def part(rows, name="part"):
    h, w = len(rows), len(rows[0])
    img = blank(w, h)
    px = img.load()
    for x in range(w):
        y = 0
        while y < h:
            if rows[y][x] == ".":
                y += 1
                continue
            top = y
            while y < h and rows[y][x] != ".":
                y += 1
            bot = y - 1
            for v in range(top, bot + 1):
                ch = rows[v][x]
                t = 1.0 - (v - top) / max(1, bot - top)
                if ch == P.BODY:
                    k = SCALE_RAMP[min(3, int(t * 3.6 + 0.2))]
                elif ch == P.BELLY:
                    k = BELLY_RAMP[min(2, int(t * 2.6 + 0.3))]
                elif ch in P.CHARS:
                    k = P.CHARS[ch]
                else:
                    raise ValueError(f"{name}: unknown character {ch!r}")
                px[x, v] = col(k) + (255,)
    return img


# Shear an image vertically: column x moves by round((x - pivot) * k).
def shear(img, k, pivot):
    w, h = img.size
    lift = int(math.ceil(abs(k) * w)) + 1
    out = blank(w, h + 2 * lift)
    src, px = img.load(), out.load()
    for x in range(w):
        dy = int(round((x - pivot) * k)) + lift
        for y in range(h):
            if src[x, y][3]:
                px[x, y + dy] = src[x, y]
    return out, lift


# Ketos head: snout tilted by tilt (negative lifts the snout), lower jaw dropped by gape; returns the layer and the neck joint.
def head(tilt, gape, glob=False):
    hx, hy = P.HEAD_HINGE
    ox, oy = HEAD_PAD
    upper, ul = shear(part(P.HEAD, "head"), tilt, hx)
    jaw, jl = shear(part(P.JAW, "jaw"), tilt + gape, 0)
    out = blank(*HEAD_BOX)
    up_y = oy - ul
    jaw_x, jaw_y = ox + hx, oy + hy + 1 - jl
    tip_x, tip_y = P.HEAD_TIP
    upper_tip = (ox + tip_x, oy + tip_y + round((tip_x - hx) * tilt))
    jw = len(P.JAW[0])
    lower_tip = (jaw_x + jw - 2, oy + hy + 1 + round((jw - 2) * (tilt + gape)))
    hinge = (ox + hx, oy + hy)
    jaw_top = oy + hy + 1
    mouth = Image.new("RGBA", HEAD_BOX, (0, 0, 0, 0))
    d = ImageDraw.Draw(mouth)
    d.polygon([hinge, upper_tip, (lower_tip[0], lower_tip[1] + 1), (jaw_x, jaw_top + 2)], fill=col("R0") + (255,))
    mid = ((upper_tip[0] + lower_tip[0]) / 2, (upper_tip[1] + lower_tip[1]) / 2)
    d.polygon([hinge, ((hinge[0] + mid[0]) / 2, mid[1] - 1), ((hinge[0] + mid[0]) / 2, mid[1] + 1)], fill=col("K1") + (255,))
    tongue_y = lower_tip[1] - 2
    if gape > 0.15:
        d.polygon([(jaw_x + 4, jaw_top + 3), (lower_tip[0] - 8, tongue_y - 1), (lower_tip[0] - 6, tongue_y + 1),
                   (jaw_x + 6, jaw_top + 5)], fill=col("R1") + (255,))
    gx, gy = P.GILL_AT
    out = paste(out, part(P.GILL, "gill"), ox + gx, oy + gy + round((gx - hx) * tilt))
    out = Image.alpha_composite(out, mouth)
    out = paste(out, jaw, jaw_x, jaw_y)
    out = paste(out, upper, ox, up_y)
    if glob:
        g = part(P.GLOB, "glob")
        gx = int(mid[0]) - g.width + 3
        gy = int(mid[1]) - g.height // 2
        out = paste(out, g, gx, gy)
    nx, ny = P.HEAD_NECK
    neck = (ox + nx, oy + ny + round((nx - hx) * tilt))
    return out, neck


# Point on a cubic Bezier at t.
def bez(p, t):
    u = 1 - t
    return tuple(u * u * u * p[0][i] + 3 * u * u * t * p[1][i] + 3 * u * t * t * p[2][i] + t * t * t * p[3][i]
                 for i in range(2))


# Samples along a cubic Bezier: (x, y, unit tangent, arc length, t), about three per pixel.
def path(ctrl):
    approx = sum(math.dist(ctrl[i], ctrl[i + 1]) for i in range(3))
    n = max(8, int(approx * 3))
    pts = [bez(ctrl, i / n) for i in range(n + 1)]
    out, length = [], 0.0
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n, i + 1)]
        tl = math.dist(a, b) or 1.0
        if i:
            length += math.dist(pts[i - 1], p)
        out.append((p[0], p[1], ((b[0] - a[0]) / tl, (b[1] - a[1]) / tl), length, i / n))
    return out


# Scaled serpent body along a Bezier: radius r(t), belly on the right of travel, crest of height crest(t) along the back.
def body(ctrl, radius, crest=None, seed=0):
    w = h = KETOS
    near = {}
    samples = path(ctrl)
    for sx, sy, (tx, ty), ln, t in samples:
        r = radius(t)
        reach = r + (crest(t) if crest else 0) + 1
        for y in range(int(sy - reach), int(sy + reach) + 2):
            for x in range(int(sx - reach), int(sx + reach) + 2):
                if not (0 <= x < w and 0 <= y < h):
                    continue
                dx, dy = x + 0.5 - sx, y + 0.5 - sy
                dist = math.hypot(dx, dy)
                if dist < near.get((x, y), (9e9,))[0]:
                    near[(x, y)] = (dist, dx * -ty + dy * tx, ln, r, t, (-ty, tx))
    img = blank(w, h)
    px = img.load()
    for (x, y), (dist, lat, ln, r, t, nrm) in sorted(near.items()):
        if dist <= r:
            s = max(-1.0, min(1.0, lat / r))
            if s > BELLY_S:
                v = shade(s, nrm)
                k = BELLY_RAMP[min(2, int(v * 2.2 + 0.9))]
                if ln % SCUTE < 1.0:
                    k = "K6" if k != "K6" else "E0"
            else:
                k = scale_key(lat, ln, r, nrm, seed)
            px[x, y] = col(k) + (255,)
        elif crest and lat < 0:
            hc = crest(t)
            f = (ln % CREST_PERIOD) / CREST_PERIOD
            top = hc * (1 - f) ** 0.8
            out = dist - r
            if out <= top:
                if f < 0.2:
                    k = "R3"
                elif out < 1.5:
                    k = "R1"
                else:
                    k = "R2" if f < 0.55 else "R1"
                px[x, y] = col(k) + (255,)
    return img


# Lit value in [0, 1] of the tube surface at lateral position s, for the tube's unit normal nrm.
def shade(s, nrm):
    lx, ly, lz = LIGHT
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    z = math.sqrt(max(0.0, 1 - s * s))
    v = (s * nrm[0] * lx + s * nrm[1] * ly + z * lz) / ll
    return max(0.0, min(1.0, v * 1.15 + 0.06))


# Key of a scale pixel at lateral offset a and length ln: each scallop is lit flat from its centre, rimmed darker, lit ones glint.
def scale_key(a, ln, r, nrm, seed):
    row = int(ln // SCALE_L)
    acr = a + (row % 2) * SCALE_A / 2
    ci = math.floor(acr / SCALE_A)
    fu = ln - row * SCALE_L
    fa = acr - ci * SCALE_A - SCALE_A / 2
    centre = (ci + 0.5) * SCALE_A - (row % 2) * SCALE_A / 2
    v = shade(max(-1.0, min(1.0, centre / r)), nrm)
    i = min(3, int(v * 3.3 + 0.2))
    d = (fa / (SCALE_A / 2)) ** 2 + ((SCALE_L - fu) / SCALE_L) ** 2
    if 0.62 < d <= 1.25 and fu < SCALE_L * 0.6:
        i = max(0, i - 1)
    elif i == 3 and fu > SCALE_L - 1.0 and abs(fa) < 1.0 and hash01(row, ci, seed) > 0.5:
        return GLINT
    return SCALE_RAMP[i]


# Rounded band of churned water along the bottom edge: wavy foam crest over dark water, rougher where bodies break the surface.
def water(phase, splash):
    img = blank(KETOS, KETOS)
    px = img.load()
    for x in range(KETOS):
        end = min(x, KETOS - 1 - x)
        if end < 2:
            continue
        lift = sum(max(0.0, 3.0 - abs(x - sx) / 3.0) for sx in splash)
        top = WATER_TOP + WAVE * math.sin(x / 4.3 + phase) + max(0, 6 - end) - min(3.0, lift)
        for y in range(int(round(top)), KETOS):
            d = y - top
            if d < 1.0:
                k = "U0" if math.sin(x / 4.3 + phase) < -0.3 or lift > 1.0 else "L1"
            elif d < 2.0:
                k = "D2" if (x + int(phase * 3)) % 4 else "L1"
            else:
                k = pick(["D0", "D1", "D2"], 0.62 - (d - 2) / 9.0, x, y)
            px[x, y] = col(k) + (255,)
    return img


# Pose of one frame: head origin, snout tilt, jaw gape, glob, neck bend, tail sway, coil lift, water phase.
POSES = {
    "idle0": dict(at=(18, -9), tilt=0.0, gape=0.08, bend=(0, 0), tail=0, coil=0, wave=0.0),
    "idle1": dict(at=(20, -6), tilt=0.05, gape=0.13, bend=(2, 1), tail=2, coil=1, wave=1.6),
    "attack0": dict(at=(8, -17), tilt=-0.26, gape=0.6, bend=(-6, -2), tail=-2, coil=-2, wave=0.8),
    "attack1": dict(at=(46, 3), tilt=0.14, gape=0.45, bend=(8, 4), tail=3, coil=-1, wave=2.4, glob=True),
}

NECK_BASE = (54, 140)
NECK_R = (11.5, 7.5)
NECK_CREST = 5.5
COIL = [(72, 140), (74, 72), (118, 72), (121, 140)]
COIL_R = 9.5
COIL_CREST = 6.0
TAIL = [(18, 140), (16, 120), (8, 110), (11, 98)]
TAIL_R = (6.5, 3.0)
FIN_T = 0.42


# One Ketos frame for a pose: tail and coil behind, then neck, fin and head, water over all.
def ketos_frame(pose):
    p = POSES[pose]
    ax, ay = p["at"]
    hd, (nx, ny) = head(p["tilt"], p["gape"], p.get("glob", False))
    joint = (ax + nx, ay + ny)
    bx, by = p["bend"]
    tail_ctrl = [TAIL[0], TAIL[1], (TAIL[2][0] + p["tail"], TAIL[2][1]), (TAIL[3][0] + p["tail"], TAIL[3][1])]
    tail = body(tail_ctrl, lambda t: TAIL_R[0] + (TAIL_R[1] - TAIL_R[0]) * t, seed=3)
    fl = part(P.FLUKE, "fluke")
    sx, sy = P.FLUKE_STALK
    tail = paste(tail, fl, tail_ctrl[3][0] - sx, tail_ctrl[3][1] - sy)
    coil_ctrl = [COIL[0], (COIL[1][0], COIL[1][1] + p["coil"]), (COIL[2][0], COIL[2][1] + p["coil"]), COIL[3]]
    coil = body(coil_ctrl, lambda t: COIL_R, lambda t: COIL_CREST * min(1.0, 4 * t, 4 * (1 - t)), seed=5)
    neck_ctrl = [NECK_BASE, (32 + bx, 104 + by), (joint[0] - 22, joint[1] + 22), joint]
    neck = body(neck_ctrl, lambda t: NECK_R[0] + (NECK_R[1] - NECK_R[0]) * t,
                lambda t: NECK_CREST * min(1.0, 5 * t, 5 * (0.82 - t)) if t < 0.82 else 0, seed=7)
    fx, fy = bez(neck_ctrl, FIN_T)
    fr = NECK_R[0] + (NECK_R[1] - NECK_R[0]) * FIN_T
    neck = paste(neck, part(P.FIN, "fin"), int(fx + fr) - 4, int(fy) - 2)
    out = blank(KETOS, KETOS)
    for layer in (tail, coil, neck):
        out = Image.alpha_composite(out, finish(layer))
    out = paste(out, finish(hd), ax, ay)
    splash = [tail_ctrl[0][0], NECK_BASE[0], COIL[0][0] + 4, COIL[3][0] - 4]
    return Image.alpha_composite(out, water(p["wave"], splash))


# Ketos idle (2) and attack (2) frames.
def ketos():
    return [ketos_frame("idle0"), ketos_frame("idle1")], [ketos_frame("attack0"), ketos_frame("attack1")]


# Key of the toothed maw at radius r and angle th, or None outside it.
def maw(x, y, r, th):
    if r < MAW_R:
        return "K0"
    if r >= LIP_R:
        return None
    pos = th * TEETH / (2 * math.pi)
    a = pos % 1.0
    tip = MAW_R if int(math.floor(pos)) % 2 == 0 else MAW_R + SHORT_TOOTH
    half = TOOTH_W * (r - tip + 0.6) / (GUM_R - tip)
    if r < GUM_R and r >= tip and abs(a - 0.5) < half:
        side = (a - 0.5) / max(half, 1e-3)
        if r < tip + 1.5:
            return "O3"
        return "H0" if side > 0.35 else "H1"
    if r < GUM_R:
        return "R0" if r > GUM_R - 1.5 else "K0"
    return "R1" if r < LIP_R - 1 else "R0"


# Water key at (x, y) for Charybdis turned by phase (in arm periods); None is transparent.
def chary_pixel(x, y, phase):
    dx, dy = x + 0.5 - CHARY_C, y + 0.5 - CHARY_C
    r = math.hypot(dx, dy)
    th = math.atan2(dy, dx)
    if r > RIM_R:
        return None
    m = maw(x, y, r, th)
    if m:
        return m
    u = (ARMS * th / (2 * math.pi) - TWIST * math.log(r / LIP_R) + phase) % 1.0
    outer = max(0.0, (r - FUNNEL_R) / (RIM_R - FUNNEL_R))
    depth = min(1.0, (r - LIP_R) / (FUNNEL_R - LIP_R))
    band = BAND_W - 0.22 * outer
    if outer > 0:
        fade = (1 - outer) ** 1.3
        if u >= band:
            if HALO * (1 - outer) ** 2 > bayer(x, y):
                return "D0"
            return None
        if fade * (1.0 - 0.5 * u / band) <= bayer(x, y):
            return None
    if u < FOAM_W * (1 - 0.5 * outer):
        if depth < 0.25:
            return "D2"
        return "O3" if r < 26 and hash01(int(r), int(th * 6), 9) > 0.3 else ("U0" if r < 34 else "L2")
    if u < band:
        t = 1 - (u - FOAM_W) / (band - FOAM_W)
        t = t * (0.45 + 0.55 * depth) - 0.25 * outer
        return pick(["D0", "D1", "D2", "L1"], t, x, y)
    t = depth * 0.8 * (1 - (u - band) / (1 - band) * 0.5)
    return pick(["K0", "D0", "D1"], t, x, y)


# Charybdis frames: the whirlpool turned a quarter turn per frame.
def charybdis():
    frames = []
    for f in range(4):
        img = blank(CHARY, CHARY)
        px = img.load()
        for y in range(CHARY):
            for x in range(CHARY):
                k = chary_pixel(x, y, f / 4)
                if k:
                    px[x, y] = col(k) + (255,)
        frames.append(img)
    return frames


# Add Ketos and the whirlpool to the boss_ocean sheet.
def build(out_dir):
    sheet = Sheet()
    idle, attack = ketos()
    spin = charybdis()
    for name, frames, fps in (("ketos.idle", idle, 3), ("ketos.attack", attack, 4), ("whirlpool.spin", spin, 8)):
        for i, f in enumerate(frames):
            PAL.check(f, f"{name}[{i}]")
        sheet.add(name, frames, fps=fps)
    sheet.save(out_dir, "boss_ocean")
