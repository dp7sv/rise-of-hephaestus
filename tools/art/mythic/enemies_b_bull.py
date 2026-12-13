import math

from . import enemies_b_kit as kit

SIZE = 40
HOOF_Y = 34

BRONZE = [(0.9, "F2"), (0.58, "B2"), (0.12, "B1"), (-0.3, "B0"), (-0.62, "A0"), (-9, "K2")]
BRONZE_FAR = [(0.6, "B1"), (0.0, "B0"), (-0.4, "A0"), (-9, "K2")]
MUZZLE = [(0.5, "B1"), (-0.1, "B0"), (-9, "K2")]
HORN = [(0.3, "H1"), (-0.3, "H0"), (-9, "K6")]
HOOF = [(0.3, "K4"), (-9, "K2")]
SEAM_GLOW = {"F2": "F1", "B2": "F1", "B1": "F0", "B0": "R3", "K2": "R2", "K1": "R1"}
SEAM_DARK = {"F2": "B1", "B2": "B0", "B1": "B0", "B0": "K2", "K2": "K1"}
LEG_SEAM = {"F2": "F0", "B2": "F0", "B1": "R3", "B0": "R2", "K2": "R1", "K1": "R1"}

UPPER_R, LOWER_R = 2.5, 1.6
BODY_DIM = 0.2
FAR_SHIFT = -2

BODY = {"rump": (9.0, 19.0, 5.2, 5.2), "barrel": (16.5, 20.0, 10.0, 6.0), "hump": (23.5, 16.5, 6.8, 7.4), "chest": (26.0, 22.5, 4.2, 4.0)}
MASS = (18.0, 19.0, 13.0, 9.0)
SEAMS_X = (13.5, 19.5)
FLANK_Y = 22.5
HIPS = {"fore": (24.5, 23.5), "hind": (10.5, 22.0)}
HEAD = {"c": (30.5, 22.0), "r": (5.4, 4.0), "deg": -40}
EAR = (27.0, 17.5)


# Fill the body's blobs, moved by (dx, dy), shaded as one mass around a single large ellipse.
def _mass(cv, dx, dy, squash=1.0):
    mask = kit.new(SIZE, SIZE)
    for part in ("rump", "barrel", "chest", "hump"):
        cx, cy, rx, ry = BODY[part]
        kit.ellipse(mask, cx + dx, cy + dy, rx * (squash if part == "barrel" else 1.0), ry, "B1")
    mx, my, mrx, mry = MASS
    for y in range(SIZE):
        for x in range(SIZE):
            if mask.px[y][x]:
                nx = max(-1.0, min(1.0, (x + 0.5 - mx - dx) / mrx))
                ny = max(-1.0, min(1.0, (y + 0.5 - my - dy) / mry))
                cv.set(x, y, kit.band(kit.lam(nx * 0.9, ny) - BODY_DIM, BRONZE))


# Glowing plate seams down the flank and along the belly line, with rivets beside them.
def _seams(cv, dx, dy):
    for sx in SEAMS_X:
        for y in range(cv.h):
            x = int(sx + dx + 0.12 * (y - 19 - dy) ** 2 / 3)
            k = cv.px[y][x] if 0 <= x < cv.w else None
            if k in SEAM_GLOW and cv.px[y][x + 1] is not None and cv.px[y][x - 1] is not None:
                cv.set(x, y, SEAM_GLOW[k])
                if y % 3 == 0 and cv.px[y][x + 1] in kit.RIVET:
                    cv.set(x + 1, y, kit.RIVET[cv.px[y][x + 1]])
    y = int(FLANK_Y + dy)
    for x in range(int(8 + dx), int(29 + dx)):
        k = cv.px[y][x]
        if k in SEAM_DARK and cv.px[y + 1][x] is not None:
            cv.set(x, y, SEAM_DARK[k])


# One leg from the hip through a joint to the hoof; far legs are darker; seam glows at the joint.
def _leg(cv, hip, joint, hoof, far):
    bands = BRONZE_FAR if far else BRONZE
    kit.tube(cv, hip, joint, UPPER_R, bands)
    kit.tube(cv, joint, hoof, LOWER_R, bands, (0.12,), LEG_SEAM, LEG_SEAM)
    hx, hy = int(round(hoof[0])), int(round(hoof[1]))
    for x in range(hx - 1, hx + 3):
        cv.set(x, hy, kit.band(0.5 if x <= hx else -0.5, HOOF))
        cv.set(x, hy + 1, "K2" if far else "K3")


# The lowered head: skull, darker muzzle, glowing eye, ear and pale horns hooked forward; jaw opens it by px.
def _head(cv, c, deg, jaw=0, fire=False):
    rx, ry = HEAD["r"]
    a = math.radians(deg)
    ux, uy = math.cos(a), -math.sin(a)
    kit.ellipse(cv, EAR[0] + c[0] - HEAD["c"][0], EAR[1] + c[1] - HEAD["c"][1], 2.0, 1.4,
                lambda nx, ny, x, y: kit.band(kit.lam(nx, ny), BRONZE_FAR))
    kit.oval(cv, c[0], c[1], rx, ry, deg, lambda u, w, x, y: kit.band(kit.lam(*_n(u, w, deg)), BRONZE))
    mx, my = c[0] + ux * (rx - 0.5), c[1] + uy * (rx - 0.5)
    if jaw:
        jx, jy = mx - 1 + jaw * 0.3, my + 1.5 + jaw
        kit.oval(cv, jx, jy, 2.6, 1.3, deg + 25, lambda u, w, x, y: kit.band(kit.lam(u * 0.3, w), MUZZLE))
        for i in range(jaw + 1):
            cv.set(int(mx) + 1, int(my) + 1 + i, "F1" if fire else "R3")
            cv.set(int(mx), int(my) + 1 + i, "F0" if fire else "R2")
    kit.ellipse(cv, mx, my, 2.9, 2.5, lambda nx, ny, x, y: "K2" if nx * nx + ny * ny > 0.62 and nx < 0.2 else kit.band(kit.lam(nx, ny), MUZZLE))
    cv.set(int(mx) + 1, int(my) - 1, "K0")
    if not jaw:
        for i in range(-1, 2):
            cv.set(int(mx) + i, int(my) + 2, "K1")
    ex, ey = int(c[0] - 0.5), int(c[1] - 1.5)
    cv.set(ex, ey, "F2")
    cv.set(ex - 1, ey, "F0")
    cv.set(ex - 1, ey - 1, "K1")
    cv.set(ex, ey - 1, "K1")
    _horn(cv, (c[0] - 2.5, c[1] - 3.0), far=True)
    _horn(cv, (c[0] - 1.0, c[1] - 3.2), far=False)
    if fire:
        _fire(cv, int(mx) + 2, int(my) + 1 + jaw // 2)


# Screen normal of oval coordinates u, w for an oval turned by deg.
def _n(u, w, deg):
    a = math.radians(deg)
    return u * math.cos(a) + w * math.sin(a), -u * math.sin(a) + w * math.cos(a)


HORN_PATH = [(0, 0), (1.8, -1.6), (3.8, -2.4), (5.8, -2.2), (7.2, -1.2)]


# A pale horn sweeping out and forward from its root.
def _horn(cv, root, far):
    pts = [(root[0] + x * (0.8 if far else 1.0), root[1] + y) for x, y in HORN_PATH]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        r = 1.3 - 0.22 * i
        kit.tube(cv, a, b, max(0.55, r), [(0.3, "K7"), (-9, "K6")] if far else HORN)


FIRE = ["...f.", "..fyY.", ".fyYYY", "ffyYY", ".fyY", "..f"]
FIRE_KEYS = {"f": "F0", "y": "F1", "Y": "F2"}
FIRE_ROW = 3


# A small tongue of fire at the lips; the engine draws the cone beyond it.
def _fire(cv, x0, y0):
    for j, row in enumerate(FIRE):
        for i, c in enumerate(row):
            if c != ".":
                cv.set(x0 + i, y0 - FIRE_ROW + j, FIRE_KEYS[c])


TAIL = [(4.5, 15.0), (3.0, 18.0), (2.5, 22.0), (3.0, 25.0)]


# The tail hanging from the rump with a dark tuft; swing moves its end.
def _tail(cv, dx, dy, swing=0):
    pts = [(x + dx + (i / 3) * swing, y + dy) for i, (x, y) in enumerate(TAIL)]
    for a, b in zip(pts, pts[1:]):
        kit.line(cv, a[0], a[1], b[0], b[1], "B0")
    ex, ey = pts[-1]
    kit.ellipse(cv, ex, ey + 1, 1.2, 1.6, "K2")


# A full bull: legs is {name: (joint offset, hoof offset)} relative to the standing pose; body offset (dx, dy).
def _bull(legs, dx=0, dy=0, head=(0, 0), deg=HEAD["deg"], jaw=0, fire=False, swing=0, squash=1.0):
    cv = kit.new(SIZE, SIZE)
    stand = {
        "far_hind": (HIPS["hind"], (8.0, 28.0), (9.5, HOOF_Y)),
        "far_fore": (HIPS["fore"], (24.5, 28.5), (24.5, HOOF_Y)),
        "near_hind": (HIPS["hind"], (9.0, 28.0), (10.5, HOOF_Y)),
        "near_fore": (HIPS["fore"], (25.5, 28.5), (25.5, HOOF_Y)),
    }
    for name in ("far_hind", "far_fore", "near_hind", "near_fore"):
        hip, joint, hoof = stand[name]
        jo, ho = legs.get(name, ((0, 0), (0, 0)))
        far = name.startswith("far")
        sh = FAR_SHIFT if far else 0
        hp = (hip[0] + dx + sh, hip[1] + dy)
        jp = (joint[0] + sh + jo[0] + dx * 0.5, joint[1] + jo[1] + dy * 0.5)
        fp = (hoof[0] + sh + ho[0], hoof[1] + ho[1])
        _leg(cv, hp, jp, fp, far)
    _tail(cv, dx, dy, swing)
    _mass(cv, dx, dy, squash)
    _seams(cv, dx, dy)
    kit.despeckle(cv)
    kit.outline(cv)
    hd = kit.new(SIZE, SIZE)
    _head(hd, (HEAD["c"][0] + dx + head[0], HEAD["c"][1] + dy + head[1]), deg, jaw, fire)
    kit.outline(hd)
    kit.put(cv, hd)
    return kit.lit(cv)


# Lift and forward shift of each leg's hoof over the four-beat walk cycle.
WALK_STEP = [((0, 0), (2, 0)), ((0, 0), (0, 0)), ((0, 0), (-2, 0)), ((1, -2), (1, -3))]
WALK_PHASE = {"near_hind": 0, "near_fore": 1, "far_hind": 2, "far_fore": 3}
WALK_BOB = [0, 0, 1, 0]


# Bull walk frames (4): a plodding four-beat walk, one hoof raised at a time, the head nodding.
def walk(i):
    legs = {n: WALK_STEP[(i + p) % 4] for n, p in WALK_PHASE.items()}
    return _bull(legs, 0, WALK_BOB[i], (0, WALK_BOB[i]), swing=(-1, 0, 1, 0)[i])


CHARGE = [
    ({"near_fore": ((-2, 0), (-4, -2)), "far_fore": ((-3, 0), (-5, -1)),
      "near_hind": ((3, -1), (5, -2)), "far_hind": ((3, -1), (4, -1))}, 0, -1, (1, 2), -48),
    ({"near_fore": ((3, -1), (6, -2)), "far_fore": ((2, 0), (4, -1)),
      "near_hind": ((-2, 0), (-5, -1)), "far_hind": ((-1, 0), (-3, 0))}, 0, 1, (1, 2), -44),
]


# Bull charge frames (2): head down galloping, legs gathered under, then stretched out.
def charge(i):
    legs, dx, dy, head, deg = CHARGE[i]
    return _bull(legs, dx, dy, head, deg, swing=3, squash=1.06 if i else 0.95)


BREATH_LEGS = {"near_fore": ((2, 0), (3, 0)), "far_fore": ((2, 0), (3, 0)),
               "near_hind": ((-1, 0), (-2, 0)), "far_hind": ((-1, 0), (-2, 0))}


# Bull breath frames (2): braced with the head thrust forward, throat glowing, then jaws open with fire at the lips.
def breath(i):
    return _bull(BREATH_LEGS, -1, 0, (2, -1), -18, jaw=1 + i * 2, fire=i == 1, swing=-1)

