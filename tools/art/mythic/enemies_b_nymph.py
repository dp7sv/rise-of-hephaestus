import math

from . import enemies_b_kit as kit

W, H = 32, 44
CAST_H, CAST_PAD = 48, 4
BODY_AT = (5, 4)
CLOUD = ["O3", "U0", "S1", "V1", "V0"]
CLOUD_CUTS = [0.78, 0.45, 0.12, -0.28]
SEAM = "V0"

UPPER = [
    "..........000000......",
    "........00VSSSSV00....",
    "......00VVSSwwSSSV0...",
    ".....0vVVVSSSSSSVSV0..",
    "....0vvVVVKKKKKVSVV0..",
    "...0vVVVVKKKKKKKVVv0..",
    "..0vVVvv0KvKKKvKVvv0..",
    ".0vVvv0v0KKKKKKkvvv0..",
    "0vVv00.0vvKKKKKkvv0...",
    "0Vv0....0vKKKkv0......",
    ".00......00kkk00......",
    ".......00wwWkkWwwS00..",
    "......0KwwWWWkwwwSSk0.",
    ".....0KKwWWWwwwwSSSkk0",
    ".....0Kk0SSSSSSSSs0Vk0",
    ".....0kk0wWwwwwSSV0kk0",
    ".....0kk0gNNNNNNNg0k0.",
    ".....0Kk0wWwwwwSSVs0k0",
    "......0k0wwwwwSSVVs00.",
    ".......00wwwwwSSSVvv0.",
    ".......0wwwwwwSSSVVv0.",
]

UPPER_CAST = [
    "..........000000......",
    "........00VSSSSV00....",
    "......00VVSSwwSSSV0...",
    ".....0vVVVSSSSSSVSV0..",
    "....0vvVVVKKKKKVSVV0..",
    "...0vVVVVKKKKKKKVVv0..",
    "..0vVVvv0KvKKKvKVvv0..",
    ".0vVvv0v0KKKKKKkvvv0..",
    "0vVv00.0vvKKKKKkvv0...",
    "0Vv0....0vKKKkv0......",
    ".00......00kkk00......",
    ".......00wwWkkWwwS00..",
    "......0wwwWWWkwwwSS0..",
    "......0wwWWWwwwwSSS0..",
    ".......0SSSSSSSSSs0...",
    ".......0wWwwwwSSVV0...",
    ".......0gNNNNNNNNg0...",
    ".......0wWwwwwSSVs0...",
    ".......0wwwwwwSSVVs0..",
    ".......0wwwwwwSSSVv0..",
    ".......0wwwwwwSSSVVv0.",
]

# Cloud puffs (dx, dy, r) around the waist, back to front, and their roil offsets per idle frame.
PUFFS = [
    (-6.5, 1.0, 4.2), (6.5, 0.5, 4.0), (0.0, -1.0, 5.0), (-4.0, 5.0, 4.6), (4.5, 5.5, 4.4),
    (0.5, 8.0, 4.6), (-2.5, 11.5, 3.4), (2.5, 13.5, 2.6), (-0.5, 16.0, 1.8),
]
ROIL = [
    [(0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0)],
    [(-0.6, 0.4), (0.6, -0.4), (0.3, 0.3), (0.4, -0.3), (-0.5, 0.4), (-0.4, -0.2), (0.8, 0.0), (-0.7, 0.3), (1.0, 0.0)],
]
WAIST = (16.0, 27.5)


# Billowing cloud from overlapping puffs: lit spheres with violet seams where a front puff overlaps.
def cloud(cv, cx, cy, roil):
    puffs = [(cx + dx + ox, cy + dy + oy, r) for (dx, dy, r), (ox, oy) in zip(PUFFS, roil)]
    for y in range(cv.h):
        for x in range(cv.w):
            top = None
            for i, (px, py, r) in enumerate(puffs):
                if kit.inside(x, y, px, py, r, r):
                    top = i
            if top is None:
                continue
            px, py, r = puffs[top]
            nx, ny = (x + 0.5 - px) / r, (y + 0.5 - py) / r
            v = kit.lam(nx, ny)
            k = CLOUD[next((n for n, c in enumerate(CLOUD_CUTS) if v >= c), len(CLOUD_CUTS))]
            edge = nx * nx + ny * ny > (1 - 1.2 / r) ** 2
            under = any(kit.inside(x, y, qx, qy, qr, qr) for qx, qy, qr in puffs[:top])
            if edge and under and ny > -0.3:
                k = SEAM
            cv.set(x, y, k)


# Cloud layer at the waist for a roil frame, outlined.
def _cloud_layer(h, oy, frame):
    cv = kit.new(W, h)
    cloud(cv, WAIST[0], WAIST[1] + oy, ROIL[frame])
    kit.outline(cv)
    return cv


# Idle frame: the cloud roils and the upper body bobs one pixel.
def idle(phase):
    cv = _cloud_layer(H, 0, phase)
    upper = kit.new(W, H)
    kit.put(upper, kit.kgrid(UPPER), BODY_AT[0], BODY_AT[1] - phase)
    out = kit.new(W, H)
    kit.put(out, kit.lit(upper))
    kit.put(out, kit.lit(cv))
    return out


# Raised arms: upper arm out to the elbow, forearm up to a hand beside the orb.
def _arms(oy):
    cv = kit.new(W, CAST_H)
    for side in (-1, 1):
        sx, sy = 16 + side * 5.0, 16.5 + oy
        ex, ey = 16 + side * 7.5, 10.0 + oy
        hx, hy = 16 + side * 5.5, 4.0 + oy
        for x0, y0, x1, y1 in ((sx, sy, ex, ey), (ex, ey, hx, hy)):
            kit.line(cv, x0, y0, x1, y1, "P1")
            kit.line(cv, x0 + 1, y0, x1 + 1, y1, "P0")
        cv.set(int(hx), int(hy) - 1, "P1")
        cv.set(int(hx) + 1, int(hy) - 1, "P0")
    kit.outline(cv)
    return cv


# The orb between the hands: a white core with a blue-violet halo; size 0 small, 1 large.
def _orb(cv, cx, cy, size):
    r = 2.2 if size == 0 else 4.2
    kit.ellipse(cv, cx, cy, r, r, lambda nx, ny, x, y: "L3" if nx * nx + ny * ny < 0.3 else
                ("S1" if nx * nx + ny * ny < 0.65 else "L1"))
    kit.outline(cv, "L0")
    if size:
        for dx, dy in ((0, -1), (-1, 0), (0, 0)):
            cv.set(int(cx) - 1 + dx, int(cy) - 1 + dy, "O3")


# Cast frame: arms raised overhead with an orb forming between the hands (small, then large).
def cast(phase):
    oy = CAST_PAD
    out = kit.new(W, CAST_H)
    kit.put(out, kit.lit(_arms(oy)))
    upper = kit.new(W, CAST_H)
    kit.put(upper, kit.kgrid(UPPER_CAST), BODY_AT[0], BODY_AT[1] + oy)
    kit.put(out, kit.lit(upper))
    kit.put(out, kit.lit(_cloud_layer(CAST_H, oy, phase)))
    orb = kit.new(W, CAST_H)
    _orb(orb, 16.0, 3.5 + oy - phase, phase)
    kit.put(out, orb)
    return out
