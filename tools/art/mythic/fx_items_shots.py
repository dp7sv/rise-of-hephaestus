import math

SHOT_W, SHOT_H = 32, 16
CORE_X, CORE_Y = 22, 8
SHOT_FRAMES = 4
EDGE = 9


# Distance from point p to segment ab and the position t (0..1) of the nearest point along it.
def seg_dist(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    n = vx * vx + vy * vy
    t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / n)) if n else 0.0
    return math.hypot(px - ax - vx * t, py - ay - vy * t), t


# Value of a tapering polyline stroke at a point: r0 thick at the root, thin at the tip, fading toward the tip.
def stroke(px, py, pts, r0, v0, r1=0.5, fade=0.75):
    best = 0.0
    n = len(pts) - 1
    for i in range(n):
        d, t = seg_dist(px, py, *pts[i], *pts[i + 1])
        s = (i + t) / n
        r = r0 * (1 - s) + r1 * s
        if d < r:
            best = max(best, (1 - d / r) ** 0.6 * v0 * (1 - fade * s))
    return best


# Linear falloff of a disc (optionally squashed vertically) from 1 at the centre to 0 at radius r.
def disc(px, py, cx, cy, r, sy=1.0):
    return max(0.0, 1 - math.hypot(px - cx, (py - cy) * sy) / r)


# Level 1..n for value v against descending cut points, 0 below the last.
def quant(v, cuts):
    for i, c in enumerate(cuts):
        if v > c:
            return len(cuts) - i
    return 0


# Level grid with EDGE added on empty pixels 4-touching a level >= min_level, right of x_from.
def edged(g, min_level=1, x_from=0):
    out = [r[:] for r in g]
    for y in range(SHOT_H):
        for x in range(x_from, SHOT_W):
            if g[y][x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = x + dx, y + dy
                if 0 <= u < SHOT_W and 0 <= v < SHOT_H and EDGE != g[v][u] >= min_level:
                    out[y][x] = EDGE
                    break
    return out


# Fill a level grid from f(px, py) -> level at pixel centres.
def field(f):
    return [[f(x + 0.5, y + 0.5) for x in range(SHOT_W)] for y in range(SHOT_H)]


PH_TONGUES = [
    [[(19, 6.6), (13, 5.4), (7, 3.6)], [(19, 8.5), (11, 8.6), (2, 8.2)], [(19, 10.4), (13, 11.4), (8, 12.6)]],
    [[(19, 6.6), (12, 5.0), (5, 4.6)], [(19, 8.5), (12, 9.0), (4, 9.6)], [(19, 10.4), (14, 11.6), (10, 12.4)]],
    [[(19, 6.6), (14, 5.4), (9, 4.0)], [(19, 8.5), (11, 8.0), (1, 7.4)], [(19, 10.4), (12, 11.2), (6, 11.6)]],
    [[(19, 6.6), (13, 6.0), (7, 5.6)], [(19, 8.5), (12, 8.0), (3, 7.0)], [(19, 10.4), (14, 11.0), (8, 12.6)]],
]
PH_FLECKS = [[(4, 5), (10, 13)], [(2, 6), (7, 12)], [(6, 3), (3, 11)], [(1, 9), (11, 13)]]


# Phlegethon fire bolt: round white-hot head ringed in orange and red, three licking tongues behind.
def phlegethon(f):
    def lv(px, py):
        v = 0.0
        for i, pts in enumerate(PH_TONGUES[f]):
            v = max(v, stroke(px, py, pts, 3.0 if i == 1 else 2.2, 0.85 if i == 1 else 0.7))
        tail = quant(v, [0.62, 0.42, 0.22, 0.04])
        head = quant(disc(px, py, CORE_X + 0.5, CORE_Y + 0.5, 4.9), [0.55, 0.36, 0.17, 0.0])
        return max(tail, head + 1 if head else 0)
    g = field(lv)
    for x, y in PH_FLECKS[f]:
        g[y][x] = max(g[y][x], 1)
    return edged(g, 2, CORE_X - 4)


# True if point p lies inside the convex polygon pts (either winding).
def inside(px, py, pts):
    sign = 0
    n = len(pts)
    for i in range(n):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % n]
        c = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
        if c:
            if sign and (c > 0) != (sign > 0):
                return False
            sign = c
    return True


# Rasterise a polyline 1 px wide into grid g; level(t) gives the level at fraction t along it (0 skips).
def plot(g, pts, level):
    n = len(pts) - 1
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        steps = int(max(abs(bx - ax), abs(by - ay)) * 2) + 1
        for k in range(steps + 1):
            t = k / steps
            x, y = int(ax + (bx - ax) * t), int(ay + (by - ay) * t)
            lv = level((i + t) / n)
            if lv and 0 <= x < SHOT_W and 0 <= y < SHOT_H and g[y][x] < lv:
                g[y][x] = lv


LE_CX, LE_CY = CORE_X + 0.5, CORE_Y + 0.5
LE_TIP, LE_UP, LE_BUP, LE_BACK, LE_BLO, LE_LO = (31.4, LE_CY), (23.0, 4.0), (17.0, 6.2), (14.6, LE_CY), (17.0, 10.8), (23.0, 13.0)
LE_FACETS = [((LE_TIP, LE_UP), 3), ((LE_UP, LE_BUP), 4), ((LE_BUP, LE_BACK), 3),
             ((LE_BACK, LE_BLO), 2), ((LE_BLO, LE_LO), 2), ((LE_LO, LE_TIP), 2)]
LE_BARBS = [[(18.4, 5.2), (12.6, 1.6), (15.0, 6.2)], [(18.4, 11.8), (12.6, 15.4), (15.0, 10.8)]]
LE_STREAKS = [(5, 12, 1), (8, 13, 5), (11, 10, 3)]
LE_GLINTS = [[(8, 3), (4, 13)], [(6, 4), (10, 14)], [(3, 3), (7, 13)], [(10, 3), (2, 12)]]


# Lethe frost bolt: a faceted ice shard with two back barbs, white core, straight streaks of cold mist behind.
def lethe(f):
    core = 2.4 if f % 2 == 0 else 1.9

    def lv(px, py):
        c = (LE_CX, LE_CY)
        for (a, b), level in LE_FACETS:
            if inside(px, py, [c, a, b]):
                if abs(px - LE_CX) + abs(py - LE_CY) * 1.5 < core:
                    return 5
                if abs(px - LE_CX) + abs(py - LE_CY) * 1.5 < 3.6:
                    return 4
                return level
        for b in LE_BARBS:
            if inside(px, py, b):
                return 3 if py < LE_CY else 2
        return 0
    g = field(lv)
    for y, x1, off in LE_STREAKS:
        for x in range(1, x1 + 1):
            if (x + f * 3 + off) % 7 < 5 and g[y][x] == 0:
                g[y][x] = 1 if x < x1 * 0.5 else 6
    for x, y in LE_GLINTS[f]:
        g[y][x] = 7
        g[y][x + 1] = 6
    return edged(g, 2, 12)


AC_MOTES = [[(9, 3), (5, 12), (13, 13)], [(7, 3), (3, 12), (11, 13)], [(5, 4), (13, 2), (9, 12)], [(3, 4), (11, 2), (7, 13)]]


# Acheron soul bolt: a pale teardrop wisp with two thin strands curling behind and drifting motes.
def acheron(f):
    ph = f * math.pi / 2
    wob = [0.0, 0.8, 0.0, -0.8][f]

    def lv(px, py):
        head = disc(px, py, LE_CX, LE_CY, 4.3, 1.05)
        if px < LE_CX:
            s = (LE_CX - px) / 9.0
            cy = LE_CY + wob * s * s * 3
            head = max(head, stroke(px, py, [(LE_CX, LE_CY), (LE_CX - 4.5, LE_CY + wob), (11.0, cy + wob)],
                                    4.2, 1.0, 0.8, 0.8))
        hl = quant(head, [0.6, 0.34, 0.0])
        return hl + 1 if hl else 0
    g = field(lv)
    for s in (-1, 1):
        pts = []
        for i in range(10):
            x = 17.5 - i * 1.5
            pts.append((x, LE_CY + s * (2.6 + i * 0.28) + 1.1 * math.sin(i * 0.9 - ph + (s + 1) * 0.9)))
        plot(g, pts, lambda t: 3 if t < 0.2 else (2 if t < 0.7 else 1))
    for x, y in AC_MOTES[f]:
        g[y][x] = max(g[y][x], 3)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            g[y + dy][x + dx] = max(g[y + dy][x + dx], 1)
    return edged(g, 2, CORE_X - 4)
