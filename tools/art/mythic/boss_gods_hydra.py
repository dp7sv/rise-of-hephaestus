import math

from .boss_gods_kit import Scene, clamp, dome, flip, keygrid, lit, mirror_rows, pick, superellipse, tube

BODY_W, BODY_H = 160, 96
BODY_ANCHOR = (80, 60)
HEAD_W, HEAD_H = 32, 72
HEAD_ANCHOR = (16, 68)

SKIN = ["K1", "G0", "G1", "G2", "G3"]
BELLY = ["G0", "G1", "G2", "G3", "B2"]
HUMP_CX, HUMP_TOP, HUMP_RX = 80, 30, 56

CH = {
    "0": "K0", "1": "K1", "a": "G0", "b": "G1", "c": "G2", "d": "G3",
    "e": "B1", "f": "B2", "g": "E2",
    "k": "K5", "h": "K7", "H": "K8",
    "y": "F2", "Y": "F3", "x": "X0", "X": "X1",
    "r": "R0", "R": "R1", "q": "R2", "Q": "R3", "p": "C0", "P": "C1", "w": "O2",
}
DARKER = {"d": "c", "c": "b", "b": "a", "H": "h", "h": "k", "f": "e", "Y": "y"}

FOOT_HALF = [
    "....00000000",
    "...0cccccccc",
    "..0cdddcccbb",
    ".0cdccccbbbb",
    ".0ccc0ccbb0b",
    "0ccbb0cbbb0b",
    "0cbbb0cbbb0b",
    "0bbb0hbbb0Hb",
    "0hb0hH0b0hHh",
    ".0h0hh00.0hh",
    "..0.00....00",
]


# Clawed forefoot (left); right foot is the mirror with the shaded side swapped.
def foot(right=False):
    rows = mirror_rows(FOOT_HALF, DARKER)
    keys = keygrid(rows, CH)
    return flip(keys) if right else keys


# Light value for skin with ground occlusion toward the bottom of the body.
def skin_t(n, y, bias=0.0):
    t = 0.02 + 0.92 * lit(*n[:3]) + bias
    t -= 0.22 * clamp((y - 80) / 14)
    return t


# Scale pattern offset at screen pixel (x, y): staggered small u-shaped crescents.
def scale_bias(x, y, w=6, h=4):
    row = y // h
    cx = (x + (row % 2) * (w // 2)) % w
    cy = y % h
    if (cy == h - 1 and cx in (2, 3)) or (cy == h - 2 and cx in (1, 4)):
        return -0.14
    return 0.0


# Skin key stepped down (scale edge) or up (scale glint) one step when the pattern says so, in the mid tones.
def scaled(k, bias, t):
    if bias == 0 or not 0.2 < t < 0.95:
        return k
    i = SKIN.index(k)
    return SKIN[max(1, i - 1)] if bias < 0 else SKIN[min(len(SKIN) - 1, i + 1)] if t < 0.7 else k


# Scale offset in tube coordinates (s along, a across, both in px).
def tube_scale(s, a):
    row = math.floor(a / 4)
    b = (s + (row % 2) * 2.5) % 5
    ca = a % 4
    if b >= 4 and 1 <= ca < 3:
        return -0.14
    return 0.0


# The trunk: wide convex shoulder whose crest sits at HUMP_TOP, with pale chest plates down its front.
def hump(sc, breath):
    lid = sc.layer("K1", z=0)
    top = 62 - HUMP_TOP + breath
    mask = superellipse(HUMP_CX, 62, 50 + breath, top, 14, 2.6)
    nm = dome(mask, 24)
    px = {}
    for (x, y), n in nm.items():
        t = skin_t(n, y)
        px[(x, y)] = scaled(pick(SKIN, t, x, y), scale_bias(x, y), t)
    for (x, y), n in nm.items():
        hw = 11 + (y - 38) * 0.42
        dx = x + 0.5 - HUMP_CX
        if y < 38 - breath or abs(dx) > hw:
            continue
        py = y + breath + 0.045 * dx * dx
        t = 0.25 + 0.75 * lit(*n[:3])
        k = pick(BELLY, t, x, y, band=0.08)
        if y < 42 + breath and k == "B2":
            k = "G3"
        ph = py % 5
        if ph < 1 or abs(dx) > hw - 1:
            k = BELLY[max(0, BELLY.index(k) - 2)]
        px[(x, y)] = k
    sc.paint(px, lid)


# Coil samples: (x, y, depth, radius, turn) along a two-turn helix winding down and out from the trunk.
def helix(breath):
    out = []
    a0, a1 = -math.pi / 2, 3.0 * math.pi
    n = 900
    for i in range(n + 1):
        u = i / n
        th = a0 + (a1 - a0) * u
        q = (th - a0) / (2 * math.pi)
        rad = 42 + 12 * q + breath * 0.5
        cy = 57 + 11 * q
        x = HUMP_CX + rad * math.cos(th)
        y = cy + rad * 0.29 * math.sin(th)
        r = 11.5 - 1.5 * q
        depth = math.sin(th) * rad * 0.3
        if u > 0.86:
            r *= max(0.15, 1 - (u - 0.86) / 0.14) ** 0.7
        if u > 0.9:
            w = (u - 0.9) / 0.1
            x += 5 * w * w
            y -= 9 * w * w
            depth += 30 * w
        out.append((x, y, depth, r, 0 if th < 1.5 * math.pi else 1))
    return out


# The coils: two turns of the tail wound under the trunk, scaled, with a spined ridge on the front arcs.
def coils(sc, breath):
    hs = helix(breath)
    bins = 48
    for turn in (0, 1):
        seg = [p for p in hs if p[4] == turn]
        if turn == 1:
            seg = [hs[hs.index(seg[0]) - 1]] + seg
        pts = [(p[0], p[1]) for p in seg]
        rs = [p[3] for p in seg]
        ds = [p[2] for p in seg]
        last = len(seg) - 1
        tb = tube(pts, lambda f: rs[min(last, int(f * last + 0.5))], step=0.35)
        lids = {}
        px = {}
        for (x, y), (s_, v, f, nx, ny, nz) in tb.items():
            i = min(last, int(f * last + 0.5))
            b_ = min(bins - 1, int(f * bins))
            if b_ not in lids:
                lids[b_] = sc.layer("K1", group=1000 + turn, z=sum(ds[int(b_ / bins * last):int((b_ + 1) / bins * last) + 1]) / max(1, len(ds[int(b_ / bins * last):int((b_ + 1) / bins * last) + 1])))
            t = skin_t((nx, ny, nz), y)
            k = scaled(pick(SKIN, t, x, y), tube_scale(s_, v * rs[i]), t)
            px.setdefault(b_, {})[(x, y)] = k
        for b_ in sorted(px):
            sc.paint(px[b_], lids[b_])
    spines(sc, hs)


# Dorsal spines along the upper edge of the coils' front arcs.
def spines(sc, hs):
    lid = sc.layer("K1", group=2000, z=100)
    sp = {}
    last = -99.0
    acc = 0.0
    for i in range(1, len(hs) - 1):
        x, y, depth, r, turn = hs[i]
        acc += math.hypot(x - hs[i - 1][0], y - hs[i - 1][1])
        if depth < 6 or acc - last < 10 or r < 5:
            continue
        last = acc
        tx, ty = hs[i + 1][0] - hs[i - 1][0], hs[i + 1][1] - hs[i - 1][1]
        m = math.hypot(tx, ty) or 1
        tx, ty = tx / m, ty / m
        size = 4 + r * 0.15
        for k in range(int(size) + 1):
            half = (size - k) * 0.42
            for w in range(-2, 3):
                if abs(w) > half + 0.01:
                    continue
                fx = x + w - tx * k * 0.7
                fy = y - r + 1 - k
                key = "X0" if k >= size - 1.5 else ("G2" if w < 0 else "G1")
                sp[(int(math.floor(fx)), int(fy))] = key
    sc.paint(sp, lid)


# Hydra body frame: 0 or 1 (breathing in).
def body(frame):
    sc = Scene(BODY_W, BODY_H)
    hump(sc, frame)
    coils(sc, frame)
    return sc.finish()


HEAD_TOP = [
    "...00.........",
    "..0hH0........",
    "..0hHk0.......",
    "...0hHk0......",
    "...0khHk000000",
    "....0khk0ccddd",
    "....00k0cddddd",
    "...0b0bccddcdd",
    "..0bb0bccdddcd",
    "..0bc01bccdddd",
    ".0bb0a11bcccdd",
    ".0b0aY0y1bcccc",
    "0hb0ayyy1bcccc",
    "0hhb0a111bbccc",
    ".00hb0abbbbccc",
    "...00.0abbbccc",
    "......0abbbccc",
    "......0abbbbcc",
]
HEAD_CLOSED = HEAD_TOP + [
    ".......0abbbcc",
    ".......0abbbcc",
    "........0abbbc",
    "........0abb0c",
    "........01abbb",
    ".........01aab",
    "..........0000",
]
HEAD_OPEN = HEAD_TOP + [
    ".......0abb0cc",
    "......0H1abbbb",
    "......0H000000",
    "......0h0rRRRR",
    "......00rRqqxx",
    "......0H0rqxXX",
    "......0h0rRqxx",
    ".......0H0rRRR",
    ".......00aaabb",
    "........0abbbb",
    ".........00000",
]
WOUND = [
    "....000000....",
    "..00RRRRRR00..",
    ".0RRqqqqqqRR0.",
    "0RqqQQQQQQqqR0",
    "0RqQQPPwPQQqR0",
    "0RqqQQQQQQqqR0",
    ".0RRqqqqqqRR0.",
    "..0R0RqqR0R0..",
    "..0q0.0q0.0...",
    "...0..0q0.....",
    "......00......",
]
NECK_W = 12
NECK_COLS = ["c", "d", "c", "b", "d", "d", "d", "d", "c", "b", "a", "a"]
NECK_BOTTOM = 66
HEAD_X = 2


# Key grid with its outer ring of K0 removed (the scene redraws the outline).
def strip_outline(keys):
    h, w = len(keys), len(keys[0])
    out = [r[:] for r in keys]
    for y in range(h):
        for x in range(w):
            if keys[y][x] != "K0":
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = x + dx, y + dy
                if not (0 <= u < w and 0 <= v < h) or keys[v][u] is None:
                    out[y][x] = None
                    break
    return out


# The neck from top down to its rounded base: lit left side, pale belly plates down the front.
def neck(sc, top, shade_to=None):
    lid = sc.layer("K1")
    x0 = HEAD_W // 2 - NECK_W // 2
    r = NECK_W / 2
    for y in range(top, HEAD_H):
        for i, c in enumerate(NECK_COLS):
            x = x0 + i
            if y > NECK_BOTTOM:
                dx = x + 0.5 - HEAD_W / 2
                if dx * dx + (y + 0.5 - NECK_BOTTOM) ** 2 > r * r:
                    continue
            k = CH[c]
            if 4 <= i <= 8 and (y - top) % 4 == 3:
                k = "G1" if i in (4, 8) else "G2"
            elif (i < 4 or i > 8) and scale_bias(x, y, 4, 3) < 0 and c != "a":
                k = CH[DARKER.get(c, c)]
            if shade_to and top <= y < shade_to:
                k = "G0" if k in ("G1", "G0", "K1") else "G1"
            if y > NECK_BOTTOM + 2:
                k = {"G3": "G2", "B2": "B1", "B1": "E2", "G2": "G1", "G1": "G0", "E2": "E1"}.get(k, k)
            sc.put(x, y, k, lid)


# Hydra head frame: 0 mouth closed, 1 jaws open spitting, 2 severed stump.
def head(frame):
    sc = Scene(HEAD_W, HEAD_H)
    if frame == 2:
        top = 40
        neck(sc, top)
        lid = sc.layer("K0")
        w = strip_outline(keygrid(WOUND, CH))
        sc.blit(w, HEAD_W // 2 - 7, top - 3, lid, fixed=True)
        return sc.finish()
    neck(sc, 18, 26 if frame == 0 else 31)
    rows = mirror_rows(HEAD_OPEN if frame == 1 else HEAD_CLOSED, DARKER)
    lid = sc.layer("K0")
    sc.blit(strip_outline(keygrid(rows, CH)), HEAD_X, 0, lid)
    return sc.finish()
