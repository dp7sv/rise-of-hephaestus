import math

from PIL import Image

from hhart.atlas import Sheet
from hhart.color import bayer
from hhart.grid import blank, compose, grid, mirror, outline, paste
from hhart.noise import hash01

from .palette import PAL
from . import boss_ocean_parts as P

# EXTRA colours: pale sea-green skin for Scylla (mid and light), between T3 and the pale ramps.
EXTRA = {"Z0": (128, 176, 164), "Z1": (190, 222, 208)}

SCYLLA = 128
CENTRE = SCYLLA // 2
CHARY = 104
CHARY_C = CHARY / 2
MAW_R, GUM_R, LIP_R = 4.5, 9.5, 11.5
TEETH, TOOTH_W, SHORT_TOOTH = 12, 0.34, 2.0
FUNNEL_R, RIM_R = 22.0, 51.0
ARMS, TWIST = 5, 2.6
BAND_W, FOAM_W = 0.55, 0.09
HALO = 0.5

NECK_RAMP = ["D0", "D1", "D2", "T3"]
NECK_R0, NECK_R1 = 7.0, 3.5
NECK_ENTRY = 12
TORSO_Y = 60
HAIR_W, HAIR_H = 26, 34
DITHER_CONTRAST = 2.2
OUTLINE = "K0"
LIGHT = (-0.55, -0.65, 0.52)

RIM_MAP = {
    "D0": "D1", "D1": "D2", "D2": "T3", "T0": "T1", "T1": "T2", "T2": "T3",
    "T3": "Z0", "Z0": "Z1", "C0": "C1", "R1": "C0", "H0": "H1",
}


# RGB of a palette key or one of this module's EXTRA colours.
def col(key):
    return EXTRA[key] if key in EXTRA else PAL[key]


# Key of an exact RGB among the palette and EXTRA colours, or None.
def key_of(rgb):
    for k, v in EXTRA.items():
        if v == tuple(rgb[:3]):
            return k
    return PAL.key_of(rgb)


# RGBA image of one of the hand-drawn part grids.
def part(rows, name="part"):
    return grid(rows, {c: col(k) for c, k in P.CHARS.items()}, name)


# Raise if img uses colours outside the palette and EXTRA.
def check(img, name):
    bad = {c for c in PAL.stray(img) if c not in EXTRA.values()}
    if bad:
        raise ValueError(f"{name}: off-palette colours {sorted(bad)[:6]}")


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
                    k = key_of((r, g, b))
                    if k in RIM_MAP:
                        px[x, y] = col(RIM_MAP[k]) + (255,)
                    break
    return out


# Outline a layer in K0 and rim-light it.
def finish(layer):
    return rim(outline(layer, col(OUTLINE)))


# Point on a cubic Bezier at t.
def bez(p, t):
    u = 1 - t
    return tuple(u * u * u * p[0][i] + 3 * u * u * t * p[1][i] + 3 * u * t * t * p[2][i] + t * t * t * p[3][i]
                 for i in range(2))


# Serpent neck along a cubic Bezier: a tube from radius r0 to r1, shaded with a ramp, ordered dither and belly bands.
def tube(size, ctrl, r0, r1, ramp=NECK_RAMP, band=4.0):
    w, h = size
    approx = sum(math.dist(ctrl[i], ctrl[i + 1]) for i in range(3))
    n = max(8, int(approx * 3))
    best = {}
    length = 0.0
    prev = bez(ctrl, 0)
    for i in range(n + 1):
        t = i / n
        p = bez(ctrl, t)
        q = bez(ctrl, min(1, t + 1e-3)) if t < 1 else p
        o = bez(ctrl, max(0, t - 1e-3))
        tx, ty = q[0] - o[0], q[1] - o[1]
        tl = math.hypot(tx, ty) or 1
        tx, ty = tx / tl, ty / tl
        length += math.dist(prev, p)
        prev = p
        r = r0 + (r1 - r0) * t
        for y in range(int(p[1] - r - 1), int(p[1] + r + 2)):
            for x in range(int(p[0] - r - 1), int(p[0] + r + 2)):
                if not (0 <= x < w and 0 <= y < h):
                    continue
                dx, dy = x + 0.5 - p[0], y + 0.5 - p[1]
                d = math.hypot(dx, dy) / r
                if d <= 1.0 and d < best.get((x, y), (9,))[0]:
                    s = dx * -ty + dy * tx
                    best[(x, y)] = (d, s / r, length, (-ty, tx))
    img = blank(w, h)
    px = img.load()
    lx, ly, lz = LIGHT
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    for (x, y), (d, s, ln, (nx, ny)) in best.items():
        s = max(-1.0, min(1.0, s))
        z = math.sqrt(max(0.0, 1 - s * s))
        v = (s * nx * lx + s * ny * ly + z * lz) / ll
        v = max(0.0, min(1.0, v * 0.95 + 0.1))
        if s * ny > 0.35 and (ln % band) < 1.0:
            v *= 0.55
        idx = v * (len(ramp) - 1)
        i = int(idx)
        f = max(0.0, min(1.0, (idx - i - 0.5) * DITHER_CONTRAST + 0.5))
        if i + 1 < len(ramp) and f > bayer(x, y):
            i += 1
        px[x, y] = col(ramp[i]) + (255,)
    return img


# One neck and its head as a layer: base point, first control point, head anchor (where the neck meets the skull), facing and jaws.
def neck_layer(base, c1, head_at, face, jaws_open, r0=NECK_R0, r1=NECK_R1):
    head = part(P.HEAD_OPEN if jaws_open else P.HEAD_SHUT, "head")
    nx, ny = P.HEAD_NECK
    if face < 0:
        head = mirror(head)
        nx = head.width - 1 - nx
    hx, hy = head_at
    entry = (hx - face * NECK_ENTRY, hy + 3)
    layer = tube((SCYLLA, SCYLLA), [base, c1, entry, (hx, hy)], r0, r1)
    return paste(layer, head, hx - nx, hy - ny)


# Long wet hair hanging behind her head and shoulders: wavy strands of dark sea-green, shifted by sway.
def hair_back(sway=0):
    img = blank(HAIR_W, HAIR_H)
    px = img.load()
    for x in range(HAIR_W):
        strand = x // 2
        length = HAIR_H - 6 + int(hash01(strand, 0, 11) * 6)
        top = int(abs(x - HAIR_W / 2 + 0.5) * 0.7)
        for y in range(top, length):
            wob = int(round(math.sin(y / 5.0 + strand * 1.3) * 0.8 + sway * y / HAIR_H))
            u = x + wob
            if not 0 <= u < HAIR_W:
                continue
            k = "T0"
            if (y + strand * 3) % 9 < 2 and strand % 2:
                k = "D1"
            elif strand % 3 == 1:
                k = "T1"
            px[u, y] = col(k) + (255,)
    return img


# The woman's figure: torso, head and arms on one layer; wide arms for the attack pose.
def woman_layer(wide, bob=0, hair=0):
    torso = part(P.WOMAN_TORSO, "torso")
    head = part(P.WOMAN_HEAD, "whead")
    tx = CENTRE - torso.width // 2
    ty = TORSO_Y + bob
    if wide:
        arm = part(P.ARM_WIDE, "armw")
        parts = [(arm, tx - arm.width + 6, ty - 4), (mirror(arm), tx + torso.width - 6, ty - 4)]
    else:
        arm = part(P.ARM_IDLE, "armi")
        parts = [(arm, tx - 6, ty + 5), (mirror(arm), tx + torso.width - arm.width + 6, ty + 5)]
    hb = hair_back(hair)
    parts = [(hb, CENTRE - HAIR_W // 2 - 1, ty - 12)] + parts
    parts += [(torso, tx, ty), (head, CENTRE - head.width // 2 - 1, ty - head.height + 2)]
    return compose(blank(SCYLLA, SCYLLA), *parts)


# Necks: base below the waterline, first control point, idle head anchor, attack head anchor, facing, in front of her.
HEADS = [
    ((60, 140), (50, 70), (44, 24), (38, 16), -1, False),
    ((68, 140), (78, 70), (84, 24), (90, 16), 1, False),
    ((56, 140), (40, 92), (30, 54), (24, 48), -1, False),
    ((72, 140), (88, 92), (98, 54), (104, 48), 1, False),
    ((80, 140), (70, 82), (28, 88), (24, 92), -1, True),
    ((48, 140), (58, 82), (100, 88), (104, 92), 1, True),
]


# One Scylla frame: per-head offsets, attack pose (heads lunged, jaws open, arms wide), body bob and hair shift.
def scylla_frame(sway, attack, bob=0, hair=0):
    back, front = [], []
    for i, (base, c1, idle_at, lunge_at, face, fr) in enumerate(HEADS):
        hx, hy = lunge_at if attack else idle_at
        dx, dy = sway[i]
        layer = finish(neck_layer(base, (c1[0] + dx, c1[1]), (hx + dx, hy + dy), face, attack))
        (front if fr else back).append(layer)
    out = blank(SCYLLA, SCYLLA)
    for layer in back:
        out = Image.alpha_composite(out, layer)
    out = Image.alpha_composite(out, finish(woman_layer(attack, bob, hair)))
    for layer in front:
        out = Image.alpha_composite(out, layer)
    return out


# Scylla's idle (2) and attack (2) frames.
def scylla():
    s0 = [(0, 0)] * 6
    s1 = [(1, 1), (-1, 1), (-1, -1), (1, -1), (1, -1), (-1, -1)]
    idle = [scylla_frame(s0, False), scylla_frame(s1, False, bob=1, hair=1)]
    a1 = [(-2, -2), (2, -2), (-2, 0), (2, 0), (-2, 2), (2, 2)]
    attack = [scylla_frame(s0, True, hair=-1), scylla_frame(a1, True, bob=-1, hair=-2)]
    return idle, attack


# Pick from ramp at t in [0, 1] with ordered dither at (x, y).
def pick(ramp, t, x, y):
    t = max(0.0, min(1.0, t)) * (len(ramp) - 1)
    i = int(t)
    if i + 1 < len(ramp) and t - i > bayer(x, y):
        i += 1
    return ramp[i]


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


# Add the Ocean bosses to the boss_ocean sheet.
def build(out_dir):
    sheet = Sheet()
    idle, attack = scylla()
    spin = charybdis()
    for name, frames, fps in (("scylla.idle", idle, 3), ("scylla.attack", attack, 4), ("charybdis.spin", spin, 8)):
        for i, f in enumerate(frames):
            check(f, f"{name}[{i}]")
        sheet.add(name, frames, fps=fps)
    sheet.save(out_dir, "boss_ocean")
