import math

from hhart.noise import fbm, hash01

from .boss_gods_kit import (Scene, clamp, dome, keygrid, lit, mirror_rows, pick, polygon, strip_outline,
                            superellipse, tube)

BODY_W, BODY_H = 160, 96
BODY_ANCHOR = (80, 60)
HEAD_W, HEAD_H = 32, 72
HEAD_ANCHOR = (16, 68)
CX = 80

SKIN = ["K2", "W1", "W2", "W3", "SK"]
SCALE = ["K1", "K3", "K4", "K5", "K6", "K7"]
BELLY = ["E0", "E1", "E2", "B1", "B2"]
WING = ["K1", "K2", "R0", "A0", "W1", "W2"]
BONE = ["K2", "W1", "W2", "W3"]
ROCK = ["K1", "K2", "K3", "K4"]


# Lit value of a normal, with ground occlusion below y0.
def shade(n, y, y0=74, bias=0.0):
    return 0.02 + 0.95 * lit(*n[:3]) + bias - 0.25 * clamp((y - y0) / 16)


# Staggered scale pattern offset (negative on a scale's lower rim) in tube coordinates.
def scale_mark(s, a, w=5.0, h=4.0):
    row = math.floor(a / h)
    b = (s + (row % 2) * w / 2) % w
    ca = a % h
    return -1 if (ca >= h - 1 and 1 <= b < w - 1) or (b < 1 and ca >= h - 2) else 0


# Key one step down its list when the pattern marks it, kept off the darkest step.
def marked(keys, k, m):
    if not m or k not in keys:
        return k
    return keys[max(1, keys.index(k) - 1)]


# One bat wing: arm bone shoulder -> wrist, finger bones to the tips, scalloped membrane panels.
def wing(sc, shoulder, wrist, tips, side, lid):
    px = {}
    root = (shoulder[0] + side * 4, shoulder[1] + 16)
    for i in range(len(tips)):
        a = tips[i]
        b = tips[i + 1] if i + 1 < len(tips) else root
        panel = polygon([wrist, a, b] if i + 1 < len(tips) else [wrist, a, b, shoulder])
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        reach = math.hypot(mx - wrist[0], my - wrist[1])
        bite = math.hypot(b[0] - a[0], b[1] - a[1]) * 0.42
        tone = 0.7 - 0.08 * i + (0.08 if i % 2 else 0.0) - (0.2 if side > 0 else 0.0)
        for (x, y) in panel:
            dw = math.hypot(x + 0.5 - wrist[0], y + 0.5 - wrist[1])
            if math.hypot(x + 0.5 - mx, y + 0.5 - my) < bite and dw > reach - bite * 0.55:
                continue
            d = dw / max(1, reach)
            t = tone + 0.25 * (1 - d) - 0.1 * clamp((y - 30) / 30)
            vein = math.sin((x * 0.7 + y * 1.3) * 0.5 + i) > 0.93
            k = pick(WING, t, x, y, band=0.3)
            px[(x, y)] = WING[max(0, WING.index(k) - 1)] if vein else k
    sc.paint(px, lid)
    bl = sc.layer("K0", group=lid)
    bones = {}
    for a, b, r0, r1 in [(shoulder, wrist, 2.6, 1.8)] + [(wrist, t, 1.4, 0.6) for t in tips]:
        for (x, y), (s_, v, f, nx, ny, nz) in tube([a, b], lambda f: r0 + (r1 - r0) * f).items():
            bones[(x, y)] = pick(BONE, 0.2 + 0.8 * lit(nx, ny, nz) - (0.25 if side > 0 else 0), x, y, band=0.1)
    for j in range(3):
        cx = wrist[0] - side * (1 - j)
        cy = wrist[1] - 2 + j
        bones[(int(cx), int(cy))] = "K7" if side < 0 else "K5"
    sc.paint(bones, bl)


# Both wings, half spread behind the shoulders; lift raises the tips.
def wings(sc, lift):
    lid = sc.layer("K0", z=-10)
    wing(sc, (54, 38), (26, 10 - lift), [(3, 3 - lift * 2), (1, 24 - lift), (8, 44), (24, 52)], -1, lid)
    rid = sc.layer("K0", z=-10)
    wing(sc, (106, 38), (134, 10 - lift), [(157, 3 - lift * 2), (159, 24 - lift), (152, 44), (136, 52)], 1, rid)


# Normals of a mask raised by elliptical bumps (cx, cy, rx, ry, height) over a rounded edge of radius rad.
def sculpt(mask, rad, bumps):
    base = dome(mask, rad)

    def bump(x, y):
        h = 0.0
        for cx, cy, rx, ry, hh in bumps:
            e = 1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2
            if e > 0:
                h = max(h, hh * math.sqrt(e))
        return h
    out = {}
    for (x, y), (nx, ny, nz, d) in base.items():
        gx = (bump(x + 1.5, y + 0.5) - bump(x - 0.5, y + 0.5)) / 2
        gy = (bump(x + 0.5, y + 1.5) - bump(x + 0.5, y - 0.5)) / 2
        m = math.sqrt((nx / nz - gx) ** 2 + (ny / nz - gy) ** 2 + 1)
        out[(x, y)] = ((nx / nz - gx) / m, (ny / nz - gy) / m, 1 / m, d)
    return out


WAIST_BOTTOM = 86
HIP_Y = 77


# Scale-armoured hump over the shoulders: where the torso's skin gives way to the roots of the necks.
def hump_line(x):
    dx = (x + 0.5 - CX) / 36
    return 31 + 7 * dx * dx


# Headless giant torso: deltoids and chest under a scaled hump, tapering into a scaled waist that sinks into the chasm.
def torso(sc, dy, lid):
    t = 26 + dy
    mask = superellipse(CX, t + 20, 34, 14, 26, 2.3)
    mask |= superellipse(47, t + 13, 11, 9, 11, 2.0) | superellipse(113, t + 13, 11, 9, 11, 2.0)
    mask |= polygon([(58, t + 36), (102, t + 36), (98, WAIST_BOTTOM), (62, WAIST_BOTTOM)])
    bumps = [(67, t + 18, 13, 8, 5), (93, t + 18, 13, 8, 5), (47, t + 13, 9, 8, 4), (113, t + 13, 9, 8, 4)]
    for j in range(3):
        for sx in (75.5, 84.5):
            bumps.append((sx, t + 29.5 + j * 4.6, 4.4, 2.5, 2.2))
    bumps += [(60, t + 31, 4, 9, 2), (100, t + 31, 4, 9, 2)]
    nm = sculpt(mask, 14, bumps)
    px = {}
    for (x, y), n in nm.items():
        top = hump_line(x) + dy + 2.5 * (hash01(x // 3, 0, 7) - 0.5)
        hip = HIP_Y + dy + 2.5 * (hash01(x // 3, 1, 7) - 0.5)
        if y < top or y > hip:
            m = scale_mark(x * 1.0, y * 1.0, 5, 3)
            k = pick(SCALE, 0.15 + 0.9 * lit(*n[:3]) - (0.2 if y > hip else 0), x, y)
            px[(x, y)] = marked(SCALE, k, m)
        elif y < top + 2 or y > hip - 2:
            px[(x, y)] = "K3" if (x + y) % 2 else "W1"
        else:
            px[(x, y)] = pick(SKIN, shade(n, y, bias=0.1), x, y, band=0.2)
    sc.paint(px, lid)


# Scaled mound over the shoulders, lobed where the necks take root, its ragged lower edge melting into the skin.
def hump(sc, dy, lid):
    mask = set()
    for x in range(CX - 42, CX + 43):
        dx = abs(x + 0.5 - CX)
        top = hump_line(x) - 5 + dy + 4 * clamp((dx - 36) / 6)
        bottom = hump_line(x) + 5 + dy + 3 * hash01(x // 2, 3, 11) - 4 * clamp((dx - 34) / 8)
        for y in range(int(top), int(bottom) + 1):
            mask.add((x, y))
    bumps = [(CX + k * 12, hump_line(CX + k * 12) - 1 + dy, 6.5, 5, 3) for k in range(-3, 4)]
    px = {}
    for (x, y), n in sculpt(mask, 5, bumps).items():
        m = scale_mark(x * 1.0, y * 1.0, 4, 3)
        k = pick(SCALE, 0.1 + 0.95 * lit(*n[:3]), x, y)
        px[(x, y)] = marked(SCALE, k, m)
    sc.paint(px, lid)


# Massive arm from shoulder through elbow to wrist.
def arm(sc, sh, el, wr, side, lid):
    px = {}
    bias = 0.0 if side < 0 else -0.1
    for (x, y), (s_, v, f, nx, ny, nz) in tube([el, wr], lambda f: 7.0 - 1.6 * f + 1.0 * math.sin(math.pi * min(1, f * 1.5))).items():
        px[(x, y)] = pick(SKIN, shade((nx, ny, nz), y, bias=bias), x, y, band=0.2)
    for (x, y), (s_, v, f, nx, ny, nz) in tube([sh, el], lambda f: 9.5 - 1.5 * f + 1.5 * math.sin(math.pi * clamp((f - 0.1) / 0.8))).items():
        px[(x, y)] = pick(SKIN, shade((nx, ny, nz), y, bias=bias + 0.05), x, y, band=0.2)
    sc.paint(px, lid)


HAND_CH = {"0": "K0", "1": "K1", "2": "K2", "a": "W1", "b": "W2", "c": "W3", "d": "SK", "w": "K7", "W": "K8"}
HAND = [
    "...0000000...",
    "..0cddccbb0..",
    ".0cdccbbbaa0.",
    "0cdcbbbabaa10",
    "0cc0bb0ba0a10",
    "0bc0ba0aa0a10",
    "0ba0ba0a10110",
    "0w0w0w0w0w0w0",
    "0W0W0w0w0w0w0",
    ".0.0.0.0.0.0.",
]


# Clawed hand planted on the rock, centred at (x, y); the right hand is mirrored.
def hand(sc, at, side, lid):
    g = keygrid(HAND, HAND_CH)
    if side > 0:
        g = [list(reversed(r)) for r in g]
        g = [[{"W3": "W2", "SK": "W3", "W2": "W1", "K8": "K7"}.get(k, k) if k else k for k in r] for r in g]
    sc.blit(g, at[0] - len(g[0]) // 2, at[1] - len(g) // 2, lid)


# Serpent tail along points with radius r(f): slate scales on top, bronze belly scutes underneath.
def serpent(sc, pts, radius, lid, bias=0.0):
    px = {}
    for (x, y), (s_, v, f, nx, ny, nz) in tube(pts, radius, step=0.35).items():
        r = radius(f)
        if ny > 0.42 and nz > 0.2:
            t = 0.2 + 0.8 * lit(nx, ny * 0.3, nz) + bias
            k = pick(BELLY, t, x, y, band=0.1)
            if (s_ % 4.0) < 1.0:
                k = BELLY[max(0, BELLY.index(k) - 2)]
        else:
            t = shade((nx, ny, nz), y, y0=84, bias=bias + 0.05)
            k = marked(SCALE, pick(SCALE, t, x, y), scale_mark(s_, v * r))
        px[(x, y)] = k
    sc.paint(px, lid)


# Lava key for the chasm at depth f (px from its rim).
def lava(f, x, y, phase):
    if f < 1.5:
        return "R0"
    if f < 3:
        return "R1"
    n = fbm(x + phase * 3, y * 1.6, 7.0, 31, 2)
    if n < 0.36:
        return "R2"
    if n < 0.5:
        return "F0"
    if n < 0.66:
        return "F1"
    return "F2" if n < 0.78 else "F3"


CHASM = (80, 87, 40, 9)
SHARDS = [(-36, 5, 9, 4), (-14, 8, 11, 3), (12, 8, 10, 3), (35, 5, 9, 4)]


# Pixels of the chasm ellipse mapped to their depth inside its rim.
def chasm_depth():
    cx, cy, rx, ry = CHASM
    out = {}
    for y in range(cy - ry - 1, min(BODY_H, cy + ry + 2)):
        for x in range(cx - rx - 1, cx + rx + 2):
            q = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2
            if q <= 1:
                out[(x, y)] = (1 - math.sqrt(q)) * ry
    return out


# The molten chasm the giant sinks into, with a few slabs of broken basalt along its front lip.
def chasm(sc, phase):
    lid = sc.layer("K0")
    sc.paint({p: lava(f, p[0], p[1], phase) for p, f in chasm_depth().items()}, lid, fixed=True)
    rl = sc.layer("K0")
    cx, cy = CHASM[:2]
    rock = {}
    for i, (ox, oy, w, h) in enumerate(SHARDS):
        sx, sy = cx + ox, cy + oy
        poly = [(sx - w, sy + h), (sx - w * 0.8, sy - h * 0.4), (sx - w * 0.2 + (i % 2) * 2, sy - h),
                (sx + w * 0.7, sy - h * 0.6), (sx + w, sy + h)]
        for (x, y) in polygon(poly):
            if y >= BODY_H:
                continue
            top = (y - (sy - h)) / (2 * h)
            k = pick(ROCK, 0.85 - 0.7 * top + (0.2 if x < sx else -0.1), x, y, band=0.15)
            if y <= sy - h + 1 and x < sx + w * 0.3:
                k = "R1"
            rock[(x, y)] = k
    sc.paint(rock, rl)


# Tail curves for the two great coils rising out of the chasm and curling at the sides.
TAILS = [
    [(50, 90), (30, 87), (14, 80), (5, 68), (7, 55), (16, 49), (23, 55), (20, 63), (13, 62), (13, 57)],
    [(110, 90), (130, 87), (146, 80), (155, 68), (153, 55), (144, 49), (137, 55), (140, 63), (147, 62), (147, 57)],
]
TAIL_R = (10.0, 1.5)
HEAVE = 2
ARMS = [(-1, (46, 38), (31, 54), (29, 75)), (1, (114, 38), (129, 54), (131, 75))]


# Typhon body frame: 0 rest, 1 heaving (torso, arms and wings lifted).
def body(frame):
    sc = Scene(BODY_W, BODY_H)
    dy = -HEAVE * frame
    wings(sc, frame * 3)
    r0, r1 = TAIL_R
    for pts in TAILS:
        serpent(sc, pts, lambda f: r1 + (r0 - r1) * (1 - f) ** 0.8, sc.layer("K1"))
    tl = sc.layer("K1")
    torso(sc, dy, tl)
    hump(sc, dy, sc.layer("K1", group=tl))
    chasm(sc, frame)
    for side, sh, el, wr in ARMS:
        al = sc.layer("K1")
        arm(sc, (sh[0], sh[1] + dy), (el[0], el[1] + dy), wr, side, al)
        hand(sc, (wr[0], wr[1] + 5), side, sc.layer("K0", group=al))
    return sc.finish()


CH = {
    "0": "K0", "1": "K1", "2": "K3", "a": "K4", "b": "K5", "c": "K6", "d": "K7", "e": "K8",
    "j": "E1", "J": "E2", "k": "B1", "K": "B2",
    "r": "R0", "R": "R1", "q": "R2", "Q": "R3",
    "y": "F2", "Y": "F3", "o": "F1", "f": "F0",
    "w": "O2", "W": "O3", "m": "R0",
}
DARKER = {"e": "d", "d": "c", "c": "b", "b": "a", "a": "2", "K": "k", "J": "j", "Q": "q", "q": "R", "W": "w"}

CREST = [
    "..0...........",
    ".0Q0......0...",
    ".0qQ0....0Q0..",
    "..0qQ0...0qQ0.",
    "..0RqQ0..0qQ00",
    "...0RqQ00RqQ0Q",
    "...0RRqQ0RqQqQ",
    "....0RRq0RRqqQ",
]
SKULL = [
    "....000000000R",
    "...0ddeeddddd0",
    "..0cdeeeddddcd",
    ".0cddddccccccc",
    "0bcc000ccccccb",
    "0bc0Yy100cccbb",
    "0bc0yyoy100cbb",
    "0bb00ooo1100bb",
    ".0bcc000000bbb",
    ".0abbcccbbbbba",
    "..0abbbbbbbbaa",
    "..0aabbbbbbaa2",
    "...0aabbbbbaa2",
    "...0aaabbbaaa2",
    "....0aaabba0a2",
    "....02aaaaaa22",
]
JAW_CLOSED = [
    "....0000000000",
    ".....02220W022",
    ".....0222220W0",
    "......0222220.",
    ".......000000.",
]
JAW_OPEN = [
    "....0000000000",
    "....0m0mmm0W0m",
    "....0mRRRRRW0R",
    "....0mRqqqffoo",
    "....0mRqfoyyyy",
    "....0mRqfoyYYY",
    "....0mRqqfoyyy",
    "....0mRRqqqW0f",
    ".....0mRRRW00q",
    ".....0000000mm",
    ".....02222220.",
    "......0222220.",
    ".......000000.",
]
WOUND = [
    "....00000000....",
    "..001RRRRRR100..",
    ".01RRqqqqqqRR10.",
    "01RqqQQQQQQqqR10",
    "01RqQQwWWwQQqR10",
    "01RqqQQQQQQqqR10",
    ".01RRqqqqqqRR10.",
    "..0R10RqqR01R0..",
    "..0q0.0qq0.0q0..",
    "...0..0q0...0...",
    "......00........",
]
HEAD_TOP = 0
NECK_TOP = 22
NECK_R = 6.0
NECK_BOTTOM = 66
STUMP_TOP = 38


# Neck from top to its rounded base: scaled sides lit from the left, bronze belly scutes down the front.
def neck(sc, top, shadow_to=None):
    lid = sc.layer("K1")
    cx = HEAD_W / 2
    px = {}
    for y in range(top, HEAD_H):
        for x in range(HEAD_W):
            r = NECK_R + 1.5 * clamp((y - 40) / 26)
            u = (x + 0.5 - cx) / r
            if abs(u) > 1:
                continue
            if y > NECK_BOTTOM and (x + 0.5 - cx) ** 2 + (y + 0.5 - NECK_BOTTOM) ** 2 > r ** 2:
                continue
            nz = math.sqrt(1 - u * u)
            t = 0.1 + 0.95 * lit(u, -0.1, nz)
            if abs(u) < 0.3:
                k = pick(BELLY[:4], t - 0.1, x, y, band=0.1)
                if (y - top) % 4 == 3:
                    k = BELLY[max(0, BELLY.index(k) - 2)]
            else:
                k = marked(SCALE, pick(SCALE, t, x, y, band=0.2), scale_mark(y * 1.0, (x + 0.5 - cx) * 1.0, 4, 3))
            if shadow_to and y < shadow_to:
                k = {"B2": "E2", "B1": "E1", "E2": "E1", "E1": "E0", "K7": "K5", "K6": "K4", "K5": "K3", "K4": "K3"}.get(k, k)
            px[(x, y)] = k
    sc.paint(px, lid)


# Typhon head frame: 0 jaws shut, 1 jaws open with fire in the throat, 2 severed stump.
def head(frame):
    sc = Scene(HEAD_W, HEAD_H)
    if frame == 2:
        neck(sc, STUMP_TOP)
        lid = sc.layer("K0")
        w = strip_outline(keygrid(WOUND, CH))
        sc.blit(w, HEAD_W // 2 - len(w[0]) // 2, STUMP_TOP - 4, lid, fixed=True)
        return sc.finish()
    jaw = JAW_OPEN if frame == 1 else JAW_CLOSED
    neck(sc, NECK_TOP, NECK_TOP + len(CREST) + len(SKULL) + len(jaw) - NECK_TOP + 3)
    rows = mirror_rows(CREST + SKULL + jaw, DARKER)
    lid = sc.layer("K0")
    sc.blit(strip_outline(keygrid(rows, CH)), HEAD_W // 2 - 14, HEAD_TOP, lid)
    return sc.finish()
