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

KETOS = 128
SCALE_TILE = ["X.......", ".X.....X", "..XXXXX.", "........"]
SCALES = SCALE_TILE + [r[4:] + r[:4] for r in SCALE_TILE]
BELLY_OFF, BELLY_R, VENT_STEP = 0.62, 0.45, 4.0
CREST_H, CREST_STEP, CREST_LEAN = 8, 7.0, 4.0
FOAM_Y, FOAM_REACH, FOAM_PHASE = 119, 3, 3

HEAD_W, HEAD_H = 72, 64
HINGE = (24, 32)
UPPER_LEN, LOWER_LEN = 28, 24
# Jaw outlines in jaw space: x along the jaw from the hinge, y away from the mouth line (negative is up).
UPPER = [(-6, -10), (4, -8), (UPPER_LEN - 6, -5), (UPPER_LEN - 3, -7), (UPPER_LEN, -7), (UPPER_LEN + 1, -4),
         (UPPER_LEN, 0), (0, 0)]
LOWER = [(0, 0), (LOWER_LEN, 0), (LOWER_LEN, 2), (LOWER_LEN - 6, 3), (4, 6), (-6, 8)]
NOSTRIL = (UPPER_LEN - 3, -4)
MUZZLE = [(2, -4), (UPPER_LEN - 12, -3)]
TOOTH_FROM, TOOTH_STEP, TOOTH_LEN, TOOTH_SHUT = 6, 4, 3, 2
BEARD = [(-5, 5), (14, 5), (11, 8), (5, 14), (1, 17), (-3, 11)]
BEARD_LINES = [[(1, 7), (1, 14)], [(5, 7), (4, 12)], [(9, 7), (7, 10)]]
SPIT = (12, 3.5)
GAPE_MIN = 0.05

NECK_R = (11.0, 6.5)
TAIL_R = (6.0, 3.5)
HUMP_R = (6.5, 6.5)
TAIL_FIN_AT = (0, -12)
FLIPPER_AT = (58, 96)
# Pose: neck control points ending at the head joint, jaw angles (radians, up and down), hump and tail offsets.
POSES = {
    "idle0": ([(56, 134), (60, 100), (22, 84), (44, 50)], 0.0, 0.0, 0, 0),
    "idle1": ([(56, 134), (60, 100), (24, 84), (47, 51)], 0.16, 0.2, 1, 1),
    "attack0": ([(56, 134), (58, 100), (14, 82), (36, 38)], 0.55, 0.35, 1, -1),
    "attack1": ([(56, 134), (58, 100), (20, 80), (44, 36)], 0.7, 0.45, 0, -2),
}
HUMP = [(74, 134), (78, 84), (120, 84), (124, 134)]
TAIL = [(30, 134), (24, 106), (2, 110), (10, 84)]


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


# Point at distance d along the normal of ctrl at t, on the given side (+1 is left of the direction of travel).
def off(ctrl, t, d, side):
    x, y = kit.bez(ctrl, t)
    tx, ty = kit.bez_tan(ctrl, t)
    return x - ty * d * side, y + tx * d * side


# Serpent body along ctrl: clay tube, slip belly on `side` with optional ventral lines, clay scales; inked.
def serpent(ctrl, r0, r1, side, scale_ox=0, vents=True):
    img = kit.new(KETOS, KETOS)
    kit.tube(img, ctrl, r0, r1, "C1")
    belly = kit.new(KETOS, KETOS)
    n = 120
    for i in range(n + 1):
        t = i / n
        r = r0 + (r1 - r0) * t
        x, y = off(ctrl, t, r * BELLY_OFF, side)
        kit.disc(belly, x, y, r * BELLY_R, "W0")
    img.alpha_composite(kit.clip(belly, img))
    kit.pattern_on(img, SCALES, "C1", "K0", ox=scale_ox)
    kit.seam(img, "C1", "W0")
    length = sum(math.dist(ctrl[i], ctrl[i + 1]) for i in range(3))
    steps = int(length / VENT_STEP) if vents else 0
    lines = kit.new(KETOS, KETOS)
    for i in range(1, steps):
        t = i / steps
        r = r0 + (r1 - r0) * t
        kit.line(lines, [off(ctrl, t, r * (BELLY_OFF - BELLY_R) + 1, side), off(ctrl, t, r + 1, side)], "K0")
    img.alpha_composite(kit.clip(kit.clip(lines, img), belly))
    return kit.ink(img)


# Spiny red frill along the outer side of ctrl between t0 and t1, with a K0 ray to every spine; inked.
def frill(ctrl, r0, r1, side, t0, t1):
    img = kit.new(KETOS, KETOS)
    length = sum(math.dist(ctrl[i], ctrl[i + 1]) for i in range(3)) * (t1 - t0)
    spines = max(2, int(length / CREST_STEP))
    base, edge, rays = [], [], []
    for i in range(spines * 2 + 1):
        t = t0 + (t1 - t0) * i / (spines * 2)
        r = r0 + (r1 - r0) * t
        tx, ty = kit.bez_tan(ctrl, t)
        b = off(ctrl, t, -(r - 2), side)
        base.append(b)
        if i % 2:
            p = off(ctrl, t, -(r + CREST_H), side)
            tip = (p[0] - tx * CREST_LEAN, p[1] - ty * CREST_LEAN)
            edge.append(tip)
            rays.append((b, tip))
        else:
            edge.append(off(ctrl, t, -(r + 1), side))
    kit.poly(img, base + edge[::-1], "R1")
    for b, tip in rays:
        kit.line(img, [b, tip], "K0")
    return kit.ink(img)


# Rotate the jaw-space points by angle a and move them to the hinge.
def jaw_pts(pts, a):
    c, s = math.cos(a), math.sin(a)
    return [(HINGE[0] + x * c - y * s, HINGE[1] + x * s + y * c) for x, y in pts]


# Ketos head: skull grid, toothed jaws opened by up and down angles, beard under the jaw, optional spit in the gape.
def head(up, down, spit=False):
    img = kit.new(HEAD_W, HEAD_H)
    upper, lower = jaw_pts(UPPER, -up), jaw_pts(LOWER, down)
    tip_u, tip_l = upper[6], lower[1]
    kit.poly(img, jaw_pts(BEARD, down), "K0")
    for ln in BEARD_LINES:
        kit.line(img, jaw_pts(ln, down), "C1")
    kit.poly(img, lower, "C1")
    kit.poly(img, upper, "C1")
    gape = up + down > GAPE_MIN
    if gape:
        kit.poly(img, [HINGE, tip_u, tip_l], "R1")
        kit.poly(img, [HINGE, jaw_pts([(LOWER_LEN - 6, -1)], down)[0], jaw_pts([(4, -3)], down)[0]], "R0")
        if spit:
            kit.disc(img, *jaw_pts([(SPIT[0], 0)], (down - up) / 2)[0], SPIT[1], "S2")
    kit.line(img, [HINGE, tip_u], "K0")
    kit.line(img, [HINGE, tip_l], "K0")
    tooth = TOOTH_LEN if gape else TOOTH_SHUT
    for d in range(TOOTH_FROM, LOWER_LEN - 1, TOOTH_STEP):
        kit.poly(img, jaw_pts([(d - 1, 0), (d + 1, 0), (d, -tooth)], down), "W0")
    for d in range(TOOTH_FROM + TOOTH_STEP // 2, UPPER_LEN - 2, TOOTH_STEP):
        kit.poly(img, jaw_pts([(d - 1, 0), (d + 1, 0), (d, tooth)], -up), "W0")
    style.px(img, *[round(v) for v in jaw_pts([NOSTRIL], -up)[0]], "K0")
    kit.line(img, jaw_pts(MUZZLE, -up), "K0")
    sx, sy = G.SKULL_HINGE
    kit.put(img, kit.g(G.SKULL), HINGE[0] - sx, HINGE[1] - sy)
    return kit.ink(img)


# Top-left corner of the head canvas for a neck ending at joint.
def head_at(joint):
    nx, ny = G.SKULL_NECK
    sx, sy = G.SKULL_HINGE
    return joint[0] - (HINGE[0] - sx + nx), joint[1] - (HINGE[1] - sy + ny)


# Coil humping out of the water and the tail rising behind with its forked fin.
def coils(hump_dy, tail_dx):
    out = kit.new(KETOS, KETOS)
    tail = [(x + tail_dx * (i > 1), y) for i, (x, y) in enumerate(TAIL)]
    out.alpha_composite(frill(tail, *TAIL_R, 1, 0.25, 0.85))
    out.alpha_composite(serpent(tail, *TAIL_R, 1))
    fin = kit.ink(kit.g(G.TAIL_FIN))
    end = tail[3]
    kit.put(out, fin, end[0] - fin.width // 2 + TAIL_FIN_AT[0], end[1] + TAIL_FIN_AT[1])
    hump = [(x, y + hump_dy) for x, y in HUMP]
    out.alpha_composite(frill(hump, *HUMP_R, 1, 0.2, 0.8))
    out.alpha_composite(serpent(hump, *HUMP_R, 1, scale_ox=2, vents=False))
    return out


# One Ketos frame in the named pose.
def ketos_frame(pose, spit=False):
    neck, up, down, hump_dy, tail_dx = POSES[pose]
    out = coils(hump_dy, tail_dx)
    out.alpha_composite(frill(neck, *NECK_R, 1, 0.12, 0.92))
    out.alpha_composite(serpent(neck, *NECK_R, 1, scale_ox=1))
    kit.put(out, kit.ink(kit.g(G.FLIPPER)), *FLIPPER_AT)
    kit.put(out, head(up, down, spit), *head_at(neck[3]))
    out.alpha_composite(foam(out))
    return out


# Ketos idle (head sways, jaws part a little) and attack (neck reared, jaws wide, spit gathering) frames.
def ketos():
    idle = [ketos_frame("idle0"), ketos_frame("idle1")]
    attack = [ketos_frame("attack0"), ketos_frame("attack1", spit=True)]
    return idle, attack


# Foam along the waterline under every column the body reaches: a sea band with a slip wave scroll.
def foam(body):
    img = kit.new(KETOS, KETOS)
    a = body.getchannel("A").load()
    xs = [x for x in range(KETOS) if any(a[x, y] for y in range(FOAM_Y, KETOS))]
    lo, hi = max(1, xs[0] - FOAM_REACH), min(KETOS - 2, xs[-1] + FOAM_REACH)
    tile = seed.WAVE
    for x in range(lo, hi + 1):
        u = (x + FOAM_PHASE) % len(tile[0])
        top = min(j for j in range(len(tile)) if tile[j][u] == "X")
        for j in range(top, KETOS - FOAM_Y):
            style.px(img, x, FOAM_Y + j, "W0" if j < len(tile) and tile[j][u] == "X" else "S1")
    return kit.ink(img)


# Add Ketos and the whirlpool to the boss_ocean sheet.
def build(out_dir):
    sheet = Sheet()
    idle, attack = ketos()
    spin = charybdis()
    for name, frames, fps in (("ketos.idle", idle, 3), ("ketos.attack", attack, 4), ("whirlpool.spin", spin, 8)):
        for i, f in enumerate(frames):
            kit.check(f, f"{name}[{i}]")
        sheet.add(name, frames, fps=fps)
    sheet.save(out_dir, "boss_ocean")
