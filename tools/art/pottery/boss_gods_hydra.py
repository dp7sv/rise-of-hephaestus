import math

from . import boss_gods_kit as kit

BODY_W, BODY_H = 160, 96
BODY_ANCHOR = (80, 60)
HEAD_W, HEAD_H = 32, 72
HEAD_ANCHOR = (16, 68)

# Hump dome (cx, cy, rx, ry) and its breathing (dcy, drx, dry).
HUMP = (80, 52, 46, 22)
HUMP_BREATH = (-1, 1, 1)
# The coils are one serpent path: (x, y, tube radius, breathing lift); segments before HUMP_AFTER
# pass behind the hump.
PATH = [
    (66, 57, 8, 0), (44, 61, 9, 0), (28, 67, 10, 0), (23, 75, 10, 0), (33, 82, 10, 0), (60, 84, 10, 0),
    (96, 84, 10, 0), (126, 81, 10, 0), (142, 73, 10, 0), (143, 64, 9, 1), (130, 59, 9, 1),
    (106, 63, 9, 1), (78, 67, 9, 1), (54, 71, 9, 0), (38, 78, 8, 0), (26, 84, 6, 0),
    (16, 87, 4.5, 0), (9, 85, 3, 0), (7, 80, 2, 0), (9, 77, 1.5, 0),
]
HUMP_AFTER = 3
STEEP = 0.35
STEP = 0.5
LAYER_GAP = 80
HUMP_SCALES = [
    "X.......",
    "X.......",
    ".X.....X",
    "..XXXXX.",
]
ZIGZAG = [
    "X.....",
    ".X...X",
    "..X.X.",
    "...X..",
]
STRIPE_TOP = 0.17
BELLY_W = 4
SCUTE_STEP = 4

NECK_X = 11
NECK_BOTTOM = HEAD_H - 1
NECK = [
    "kGGGllGGGk",
    "kGGGllGGGk",
    "kkGGllGGkk",
    "kGkkllkkGk",
    "kGGkllkGGk",
    "kGGGkkGGGk",
]

HEAD_TOP_ROWS = [
    ".....kkkkkkkkkk.....",
    "...kkGGGGllGGGGkk...",
    "..kGGGGGGllGGGGGGk..",
    ".kGGGGGGGllGGGGGGGk.",
    "kGGGGGGGGllGGGGGGGGk",
    "kGkkkkGGGllGGGkkkkGk",
    "kkookkkGGllGGkkkookk",
    "kGkokGGGGllGGGGkokGk",
    ".kGGGGGGGllGGGGGGGk.",
    ".kGGGGGGGllGGGGGGGk.",
    ".kGGGGGGGGGGGGGGGGk.",
    "..kGGGGGGGGGGGGGGk..",
    "..kGGkGGGGGGGGkGGk..",
]
HEAD_SHUT = HEAD_TOP_ROWS + [
    "...kGGGGGGGGGGGGk...",
    "....kkkkkkkkkkkk....",
    ".....kGGGGGGGGk.....",
    "......kkkRRkkk......",
    ".........RR.........",
    ".........RR.........",
    "........R..R........",
    ".......R....R.......",
]
HEAD_OPEN = HEAD_TOP_ROWS + [
    "...kGGGGGGGGGGGGk...",
    "...kkkkkkkkkkkkkk...",
    "...kwkRRRRRRRRkwk...",
    "...kwkRRrrrrRRkwk...",
    "...kkRRrrrrrrRRkk...",
    "....kRRrrrrrrRRk....",
    "....kRRRrrrrRRRk....",
    "....kwkRRRRRRkwk....",
    "....kkkkkkkkkkkk....",
    ".....kGGGGGGGGk.....",
    "......kkkkkkkk......",
]
HEAD_ROWS = len(HEAD_TOP_ROWS)
CUT = [
    "..kkkkkk..",
    ".kRRRRRRk.",
    "kRRrrrrRRk",
    "kRRRRRRRRk",
    "kGkRkkRkGk",
]
DROPS = [(9, 6), (21, 4), (7, 12), (23, 13)]
DROP = ["kRk", "kRk", ".k."]
HEAD_TOP = 4
NECK_START = HEAD_TOP + HEAD_ROWS
STUMP_HEIGHT = 32
STUMP_TOP = HEAD_ANCHOR[1] - STUMP_HEIGHT


# Key for a tube pixel at fraction u across (0 top, 1 belly) and arc length t, or None for the plain fill:
# a V2 back stripe with a K0 zigzag, plain V1 flank, a slip belly with scutes.
def tube_key(u, t, w):
    w = round(w)
    j = int(u * w)
    lo = round(STRIPE_TOP * w)
    hi = lo + len(ZIGZAG) + 1
    bl = w - BELLY_W
    t = int(t)
    if j in (lo, hi, bl):
        return "K0"
    if lo < j < hi:
        return "K0" if ZIGZAG[j - lo - 1][t % len(ZIGZAG[0])] == "X" else "V2"
    if j > bl:
        return "K0" if t % SCUTE_STEP == 0 else "W1"
    return None


# Catmull-Rom points through (x, y, r) controls, about STEP px apart: (x, y, r, length so far, segment).
def spline(ctrl):
    pts = [ctrl[0]] + ctrl + [ctrl[-1]]
    out, t = [], 0.0
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        n = max(1, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / STEP))
        for k in range(n):
            f = k / n
            q = [0.5 * (2 * b + (-a + c) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (-a + 3 * b - 3 * c + d) * f ** 3)
                 for a, b, c, d in zip(p0, p1, p2, p3)]
            if out:
                t += math.hypot(q[0] - out[-1][0], q[1] - out[-1][1])
            out.append((q[0], q[1], q[2], t, i - 1))
    return out


# Add path samples to a layer map {(x, y): (depth, key, object, d2)}, depth = sample index: later stretches lie
# on top; stripes are measured vertically so the belly stays underneath; steep turns are left plain.
def add_path(layers, samples):
    for i, (x, y, r, t, seg) in enumerate(samples):
        j0, j1 = max(i - 1, 0), min(i + 1, len(samples) - 1)
        tx, ty = samples[j1][0] - samples[j0][0], samples[j1][1] - samples[j0][1]
        n = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / n, tx / n
        if ny < 0:
            nx, ny = -nx, -ny
        d = i
        for py in range(int(y - r) - 1, int(y + r) + 2):
            for px_ in range(int(x - r) - 1, int(x + r) + 2):
                d2 = (px_ - x) ** 2 + (py - y) ** 2
                if d2 <= (r + 0.5) ** 2 and 0 <= px_ < BODY_W and 0 <= py < BODY_H:
                    old = layers.get((px_, py))
                    if old and old[2] == "path" and abs(d - old[0]) <= LAYER_GAP and old[3] <= d2:
                        continue
                    if old and old[0] > d:
                        continue
                    if ny < STEEP:
                        key = "V1"
                    else:
                        a = ((px_ - x) * nx + (py - y) * ny) * ny
                        u = min(max((a + r) / (2 * r), 0.0), 0.999)
                        key = tube_key(u, t, 2 * r) or "V1"
                    layers[(px_, py)] = (d, key, "path", d2)


# Add the hump at one depth: a broad dome of overlapping scales.
def add_hump(layers, c, depth):
    cx, cy, rx, ry = c
    m = kit.mellipse(kit.mask(BODY_W, BODY_H), cx, cy, rx, ry).load()
    for y in range(BODY_H):
        for x in range(BODY_W):
            if not m[x, y]:
                continue
            row = (y - (cy - ry)) // len(HUMP_SCALES)
            sx = (x - cx + (row % 2) * 4) % 8
            sy = (y - (cy - ry)) % len(HUMP_SCALES)
            key = "V1"
            if HUMP_SCALES[sy][sx] == "X":
                key = "K0"
            elif sy == len(HUMP_SCALES) - 2 and 2 <= sx <= 6:
                key = "V2"
            if (x, y) not in layers or layers[(x, y)][0] < depth:
                layers[(x, y)] = (depth, key, "hump", 0)


# Image of a layer map, with K0 on the lower side wherever another object or a much later stretch of path lies over it.
def render(layers):
    img = kit.new(BODY_W, BODY_H)
    px = img.load()
    for (x, y), (d, k, o, _) in layers.items():
        px[x, y] = kit.rgba(k)
    k0 = kit.rgba("K0")
    for (x, y), (d, k, o, _) in layers.items():
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q in layers and layers[q][0] > d and (layers[q][2] != o or layers[q][0] - d > LAYER_GAP):
                px[x, y] = k0
                break
    return kit.finish(img)


# Hydra body frame: the scaly hump with the serpent's coils looped round its foot; breathing in frame 1.
def body(frame):
    hc = tuple(v + d * frame for v, d in zip(HUMP, (0,) + HUMP_BREATH))
    ctrl = [(x, y - lift * frame, r) for x, y, r, lift in PATH]
    samples = spline(ctrl)
    split = next(i for i, smp in enumerate(samples) if smp[4] >= HUMP_AFTER)
    layers = {}
    add_path(layers, samples)
    add_hump(layers, hc, split - 0.5)
    return render(layers)


# Neck column from y0 down to the base.
def neck(img, y0):
    for y in range(y0, NECK_BOTTOM + 1):
        row = NECK[(NECK_BOTTOM - y) % len(NECK)]
        for i, ch in enumerate(row):
            img.putpixel((NECK_X + i, y), kit.rgba(kit.seed.CHARS[ch]))


# Hydra head frame: 0 idle, 1 spitting, 2 severed stump.
def head(frame):
    img = kit.new(HEAD_W, HEAD_H)
    if frame == 2:
        neck(img, STUMP_TOP + len(CUT) - 1)
        kit.put(img, kit.grid(CUT), NECK_X, STUMP_TOP)
        for x, y in DROPS:
            kit.put(img, kit.grid(DROP), x - 1, STUMP_TOP + y)
        return kit.finish(img)
    h = kit.grid(HEAD_OPEN if frame == 1 else HEAD_SHUT)
    neck(img, NECK_START)
    kit.put(img, h, (HEAD_W - h.width) // 2, HEAD_TOP)
    return kit.finish(img)
