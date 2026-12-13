from . import enemies_b_kit as kit

CELL = 40
HORN = {"W": "W0"}
FAR_SHADE = ("C", "c")
GROUND = 33
LEG_H = 9
BODY_POS = (2, 9)
HEAD_POS = (26, 15)
LEGS = (("fh", 8, True), ("ff", 23, True), ("nh", 5, False), ("nf", 20, False))
LEANS = {"m": 0, "f": 4, "b": -4, "F": 2, "B": -2}
WALK_CYCLE = "fmbm"
WALK_ORDER = ("nh", "nf", "fh", "ff")
WALK_BOB = (0, 1, 0, 1)
CHARGE = (
    {"legs": {"nh": "F", "fh": "f", "nf": "B", "ff": "b"}, "lift": {"fh": 1, "ff": 1}, "head": (27, 17), "body": 10},
    {"legs": {"nh": "B", "fh": "b", "nf": "F", "ff": "f"}, "lift": {"nf": 2, "ff": 1, "nh": 1}, "head": (27, 17),
     "body": 9},
)
BRACED = {"nh": "b", "fh": "b", "nf": "f", "ff": "f"}
BREATH_HEAD = ((26, 14), (27, 14))

BODY = """
...................kkkkk........
................kkkCkCkCkk......
....kkkkk....kkkCCCCCCCCCCk.....
...kCCCCCkkkkCCCCkCCCCCCCCCk....
..kCCCCCCCCCCCCCkCkCCCCCCCCCk...
..kCCCCCCkCCCCCCkCCCCCCCCCCCk...
.kkCCCCCCkCCCCCkCCkCCCCCCCCCCk..
k.kCCCCCCkCCCCCkCCCCCCCCCCCCCk..
k.kCCCCCCkCCCCCkCCkCCCCCCCCCCk..
k.kCCCCCCkCCCCCCkCCCCCCCCCCCCCk.
k.kkkkkkkkkkkkkkkkkkkkkkkCCCCCk.
kk.kcccckcocococckcccccckCCCCCk.
kk.kcccckcccccccckccccccckCCCCk.
....kccckcccccccckcccccccckCCCk.
.....kkkkkkkkkkkkkkccccccckcCck.
...................kkcccccckcck.
.....................kkkkkkkkk..
"""

BROW = """
........kk.
.......kWWk
........kWk
..kkkkkkWWk
.kWWWWWWWk.
kCCkkkkkkCk
kCCCCCCCCCk
kCCkkCCCCCk
kCCCCCCCCCk
"""

MUZZLE = """
.kcCCCCCCCk
..kcCCCCOok
...kccCCkk.
....kkkk...
"""

MUZZLE_AJAR = """
.kcCCCCCOok
..kcCCkkkkk
...kcCkoOOk
...kccCkkk.
....kkkk...
"""

MUZZLE_FIRE = """
.kcCCCCCOok..
..kcCkkkkkk..
...kcCkoOOOOO
...kcCkOOOOo.
...kcCCkooo..
....kcCCkk...
.....kkkk....
"""

FORELEG = """
kCCCk
kCCCk
kCCCk
.kCCk
.kCk.
.kCk.
.kCk.
kbbk.
kkkk.
"""

HINDLEG = """
kCCCCk
kCCCCk
.kCCCk
..kCk.
..kCk.
.kCk..
.kCk..
kbbk..
kkkk..
"""


# Rows of a block string.
def _rows(block):
    return block.strip("\n").splitlines()


# Rows of a straight limb angled by sliding each row one pixel per |step| rows: right if step > 0, else left.
def _lean(rows, step):
    if not step:
        return rows
    n = abs(step)
    m = (len(rows) - 1) // n
    return ["." * (y // n) + r + "." * (m - y // n) if step > 0 else "." * (m - y // n) + r + "." * (y // n)
            for y, r in enumerate(rows)]


# Image of a part.
def _part(rows, name):
    return kit.g(rows, HORN, f"bull.{name}")


# A leg part in a pose, its x offset (so a backward lean keeps the hip in place).
def _leg(key, pose):
    src = _rows(HINDLEG if key.endswith("h") else FORELEG)
    rows = _lean(src, LEANS[pose])
    if key.startswith("f"):
        rows = [r.replace(*FAR_SHADE) for r in rows]
    dx = 0 if LEANS[pose] >= 0 else len(src[0]) - max(len(r) for r in rows)
    return _part(rows, f"leg.{key}"), dx


# A bull frame: far legs, body, near legs, head; poses maps each leg to a pose and lift raises a hoof.
def _bull(poses, muzzle=MUZZLE, head=HEAD_POS, body_y=BODY_POS[1], lift=None):
    lift = lift or {}
    img = kit.new(CELL, CELL)
    for i, (key, x, _) in enumerate(LEGS):
        if i == 2:
            img = kit.put(img, _part(_rows(BODY), "body"), BODY_POS[0], body_y)
        part, dx = _leg(key, poses[key])
        img = kit.put(img, part, x + dx, GROUND + 1 - LEG_H - lift.get(key, 0))
    img = kit.put(img, _part(_rows(BROW) + _rows(muzzle), "head"), *head)
    return kit.contour(img)


# Bull walk frames (4): a four-beat plod, near hind, near fore, far hind, far fore, the body dipping a pixel.
def walk(i):
    poses = {key: WALK_CYCLE[(i + n) % 4] for n, key in enumerate(WALK_ORDER)}
    b = WALK_BOB[i]
    return _bull(poses, head=(HEAD_POS[0], HEAD_POS[1] + b), body_y=BODY_POS[1] + b)


# Bull charge frames (2): head down, legs gathered under the body, then flung out in a gallop.
def charge(i):
    c = CHARGE[i]
    return _bull(c["legs"], head=c["head"], body_y=c["body"], lift=c["lift"])


# Bull breath frames (2): braced on spread legs, jaws parting on a glow, then thrust open with fire at the lips.
def breath(i):
    return _bull(BRACED, muzzle=(MUZZLE_AJAR, MUZZLE_FIRE)[i], head=BREATH_HEAD[i])
