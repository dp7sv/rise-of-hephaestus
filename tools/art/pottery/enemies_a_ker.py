from hhart.grid import blank

from .enemies_a_kit import frame, img, ring

CELL = (40, 40)
ANCHOR = (20, 22)
BODY_POS = (14, 6)
ARM_POS = (25, 16)
BOB = (0, -1, 0, 1)
ROOT = (19, 17)
WING_LEN = 15
FEATHERS = 3
FEATHER_ROWS = 2
FEATHER_STEP = 3
ROOT_TAPER = 1
TIP_ROUND = 1
ROOT_MARK = "X"
WING_SLOPES = {"raised": 1.0, "down": -1.0}
FLY_POSES = ("raised", "level", "down", "level")
LUNGE_POSES = ("level", "raised")
LUNGE_LEAN = 5
LUNGE_DROP = 1
LUNGE_ARM_POS = (28, 16)
LUNGE_ROOT_SHIFT = 3

BODY = """
......kkkk....
....kkkkkkkk..
...kkkkkkkkkk.
..kkkkkkkwwww.
.kkkkkkkwwkkww
kkkkkkkkwwwwwww
kk.kkkkkwwwwww.
k..kkkkkkwkkw..
...kk.kkkkww...
..kk...kkkw....
.......kkkkk...
......kkkkkkk..
.....kkckkkckk.
.....kkckkkckk.
....kkkckkkkckk
....kkckkkkkckk
....kkckkkkkckk
...kkkckkkkkkckk
...kkckkkkkkkckk
...kkckkkkkkkkckk
..kkkckkkkkkkkckk
..kcccccccccccccc
..kckckckckckckck
..kk.kkk.kkk.kkk.
...k..k..wk..wk..
........w.w.w.w..
"""

ARM = """
.wwwwww..w.
wwwwwwwwww.
.......w..w
"""

LUNGE_ARM = """
.wwwww......
wwwwwwwww...
.....wwwww.w
........wwww
.........w.w
"""


# Char rows of the wing spread level, pointing left from its root at the right: a slip-dotted covert band, then long
# feathers laid along the wing as black rows split by clay lines, each lower feather ending further from the tip.
def level_wing(length=WING_LEN):
    rows = []
    rows.append("." * TIP_ROUND * 2 + "k" * (length - TIP_ROUND * 2))
    rows.append("." * TIP_ROUND + "".join("w" if (length - 1 - x) % 2 == 1 and 1 < length - 1 - x < length - 3 else "k"
                                          for x in range(TIP_ROUND, length)))
    rows[1] = rows[1][:-1] + ROOT_MARK
    rows.append("k" * length)
    for i in range(FEATHERS):
        s0 = FEATHER_STEP * i + 1
        e0 = length - 1 - i * ROOT_TAPER
        rows.append("." * s0 + "c" * (e0 - s0 + 1))
        rows += ["." * s0 + "k" * (e0 - s0 + 1)] * FEATHER_ROWS
    return rows


# Rows sheared so each column further from the root (right end) rises by slope pixels per column.
def shear(rows, slope):
    w = max(len(r) for r in rows)
    rows = [r.ljust(w, ".") for r in rows]
    lift = [round((w - 1 - x) * abs(slope)) for x in range(w)]
    top = max(lift)
    h = len(rows) + top
    out = [["."] * w for _ in range(h)]
    for x in range(w):
        for y, r in enumerate(rows):
            if r[x] != ".":
                yy = y + top - lift[x] if slope > 0 else y + lift[x]
                out[yy][x] = r[x]
    return ["".join(r) for r in out]


# Rows rotated a quarter turn clockwise, so a left-pointing wing points up.
def rotate(rows):
    w = max(len(r) for r in rows)
    rows = [r.ljust(w, ".") for r in rows]
    return ["".join(rows[len(rows) - 1 - c][x] for c in range(len(rows))) for x in range(w)]


# Wing image for a pose name, padded by a pixel, with the pixel where it joins the shoulder.
def wing(pose):
    rows = level_wing()
    if pose == "up":
        rows = rotate(rows)
    elif pose != "level":
        rows = shear(rows, WING_SLOPES[pose])
    rows = [r for r in rows if r.strip(".")]
    root = next((r.index(ROOT_MARK), y) for y, r in enumerate(rows) if ROOT_MARK in r)
    image = img(rows, f"ker.wing.{pose}", extra={ROOT_MARK: "K0"})
    return ring(_pad(image), "C1"), (root[0] + 1, root[1] + 1)


# Image grown by one transparent pixel on every side.
def _pad(image):
    out = blank(image.width + 2, image.height + 2)
    out.alpha_composite(image, (1, 1))
    return out


# Ker in one wing pose: body, arms, wing joined at the shoulder; dy bobs the whole figure, dx moves the shoulder.
def _ker(pose, dy, body, arm, arm_pos, dx=0):
    w, root = wing(pose)
    wx, wy = ROOT[0] + dx - root[0], ROOT[1] - root[1] + dy
    f = frame(*CELL, (body, BODY_POS[0], BODY_POS[1] + dy), (arm, arm_pos[0], arm_pos[1] + dy), (w, wx, wy))
    return ring(f, "C1")


# Ker fly frames (4): wingbeat up, level, down, level, bobbing a pixel.
def fly_frames():
    body = img(BODY, "ker.body")
    arm = img(ARM, "ker.arm")
    return [_ker(FLY_POSES[i], BOB[i], body, arm, ARM_POS) for i in range(4)]


# Ker lunge frames (2): leaning into a dive, claws thrust forward and down, wings swept back.
def lunge_frames():
    rows = BODY.strip("\n").splitlines()
    h = len(rows)
    w = max(len(r) for r in rows) + LUNGE_LEAN
    lean = [("." * round((h - 1 - y) * LUNGE_LEAN / (h - 1)) + r).ljust(w, ".") for y, r in enumerate(rows)]
    body = img(lean, "ker.lunge.body")
    arm = img(LUNGE_ARM, "ker.lunge.arm")
    return [_ker(LUNGE_POSES[i], LUNGE_DROP, body, arm, LUNGE_ARM_POS, LUNGE_ROOT_SHIFT) for i in range(2)]
