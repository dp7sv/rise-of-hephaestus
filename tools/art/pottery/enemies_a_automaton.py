from .enemies_a_kit import frame, img, ring

CELL = (32, 44)
ANCHOR = (16, 29)
GROUND = 42
BLADE = {"W": "W0"}
LEG_W = 6
FAR_SHADE = ("C", "c")
STRIDE = 3
SWING = 4
WALK_BOB = (0, -1, 0, -1)
WALK_LEGS = ((STRIDE, -STRIDE), (0, 0), (-STRIDE, STRIDE), (0, 0))
NEAR_LEG_X = 15
FAR_LEG_X = 10
TORSO_POS = (8, 17)
PELVIS_POS = (9, 27)
NECK_POS = (13, 15)
HEAD_POS = (12, 7)
BACK_ARM_POS = (9, 18)
BLADE_ARM_POS = (17, 18)

LUNGE_CELL = (48, 44)
LUNGE_BACK_REACH = -4
LUNGE_BACK_ARM = (8, 19)
LUNGE_NEAR_LEG_X = 16
LUNGE_TORSO = (10, 18)
LUNGE_PELVIS = (10, 28)
LUNGE_NECK = (15, 16)
LUNGE_HEAD = (15, 8)
LUNGE_THRUST = (18, 20)

PILE_CELL = (32, 16)
PILE_ANCHOR = (16, 10)
PILE_LEG = (1, 9)
PILE_TORSO = (9, 3)
PILE_ARM = (17, 4)
PILE_HEAD = (22, 6)

RISE_HEAP = ((-1, 31), (20, 32), (22, 35))
RISE_TORSO_Y = 19
RISE_ARM = (18, 36)
RISE_HEAD = (1, 35)
RISE_HEAD_LIFT = 3

HEAD = """
..kkkkk..
.kcCCCCk.
kcCCCCkCk
kcCCCCkCk
kkkkkkkCk
kcCkCCkCk
kcCCCCkCk
.kcCCCkk.
..kkkkk..
"""

NECK = """
.kbbk.
.kbbk.
"""

TORSO = """
...kkkkkkkk...
..kcCCCCCCCk..
.kcCCCCCCCCCk.
kcCCkCCCCCkCCk
kcCCCCCCCCCCCk
kckkkkkkkkkkkk
kcCCCCCCCCCCk.
.kcCkCCCCCkCk.
.kkkkkkkkkkkk.
..kcCCCCCCCk..
..kcCkCCCkCk..
...kkkkkkkk...
"""

PELVIS = """
..kkkkkkkkk..
.kcCCCCCCCCk.
.kcCkCCCkCCk.
..kbbk.kbbk..
"""

LEG = """
.kkkk.
kcCCCk
kcCCCk
kcCCCk
kcCCCk
.kbbk.
.kbbk.
kcCCCk
kcCCCk
kcCCCk
kcCCCk
kcCCCCk
kkkkkkk
"""

BLADE_ARM = """
.kkkk.......
kcCCCk......
kcCkCk......
kkkkkk......
.kcCk.......
.kcCk.......
.kbbkk......
.kbbbCk.....
..kkcCCk....
....kcCCk...
.....kkkkk..
......kWWk..
.......kWWk.
........kWWk
.........kWk
..........kk
"""

BACK_ARM = """
.kkkk.
kcCCCk
kcCkCk
kkkkkk
.kcCk.
.kcCk.
.kbbk.
.kbbk.
.kcCk.
.kcCk.
.kcCk.
..kk..
"""

THRUST_ARM = """
.kkkk...................
kcCCCkkkkkkkkkk.........
kcCkCkbbkcCCCCkkkkkkkk..
kkkkkkbbkcCCCCkWWWWWWWkk
.kkkk.kkkkkkkkkkkkkkkk..
"""


# Rows of a block string or a row list.
def _rows(block):
    return block.strip("\n").splitlines() if isinstance(block, str) else list(block)


# Rows recoloured as a far limb: bronze dropped to the darker clay.
def _far(block):
    return [r.replace(*FAR_SHADE) for r in _rows(block)]


# Rows of a straight limb angled by sliding each row one pixel per step rows: right if step > 0, else left.
def _lean(block, step):
    rows = _rows(block)
    if not step:
        return rows
    n = abs(step)
    m = (len(rows) - 1) // n
    out = []
    for y, r in enumerate(rows):
        d = y // n
        out.append("." * d + r + "." * (m - d) if step > 0 else "." * (m - d) + r + "." * d)
    return out


# Rows turned a quarter clockwise.
def _turn(block):
    rows = _rows(block)
    w = max(len(r) for r in rows)
    rows = [r.ljust(w, ".") for r in rows]
    return ["".join(rows[len(rows) - 1 - c][x] for c in range(len(rows))) for x in range(w)]


# Rows turned a quarter anticlockwise.
def _turn_back(block):
    return _turn(_turn(_turn(block)))


# Image of a part.
def _part(block, name):
    return img(_rows(block), f"automaton.{name}", extra=BLADE)


# A leg standing on the ground line at x, angled one pixel per |stride| rows (forward > 0, back < 0).
def _leg(stride, x, far):
    rows = _lean(LEG, stride)
    rows = _far(rows) if far else rows
    dx = 0 if stride >= 0 else LEG_W - max(len(r) for r in rows)
    return _part(rows, "leg"), x + dx, GROUND + 1 - len(rows)


# The back arm swinging against the near leg.
def _back_arm(near):
    return _far(_lean(BACK_ARM, SWING if near > 0 else -SWING if near < 0 else 0))


# Automaton walk frames (4): a stiff scissor march on straight legs, blade arm held forward.
def walk_frames():
    out = []
    for i, (near, far) in enumerate(WALK_LEGS):
        bob = WALK_BOB[i]
        f = frame(*CELL,
                  (_part(_back_arm(near), "back_arm"), BACK_ARM_POS[0], BACK_ARM_POS[1] + bob),
                  _leg(far, FAR_LEG_X, True), _leg(near, NEAR_LEG_X, False),
                  (_part(TORSO, "torso"), TORSO_POS[0], TORSO_POS[1] + bob),
                  (_part(PELVIS, "pelvis"), PELVIS_POS[0], PELVIS_POS[1] + bob),
                  (_part(NECK, "neck"), NECK_POS[0], NECK_POS[1] + bob),
                  (_part(HEAD, "head"), HEAD_POS[0], HEAD_POS[1] + bob),
                  (_part(BLADE_ARM, "blade_arm"), BLADE_ARM_POS[0], BLADE_ARM_POS[1] + bob + (i == 2)))
        out.append(ring(f))
    return out


# The scattered parts of the heap, offset by (dx, dy).
def _heap(dx=0, dy=0):
    return [(_part(_far(_turn(LEG)), "pile.leg"), PILE_LEG[0] + dx, PILE_LEG[1] + dy),
            (_part(_turn_back(TORSO), "pile.torso"), PILE_TORSO[0] + dx, PILE_TORSO[1] + dy),
            (_part(_turn(BLADE_ARM), "pile.arm"), PILE_ARM[0] + dx, PILE_ARM[1] + dy),
            (_part(_turn(HEAD), "pile.head"), PILE_HEAD[0] + dx, PILE_HEAD[1] + dy)]


# Automaton pile: a heap of bronze limbs, cuirass, blade arm and the fallen head.
def pile_frames():
    return [ring(frame(*PILE_CELL, *_heap()))]


# Automaton rise frames (3): the legs stand among the scrap, then the cuirass and back arm lock on,
# then the head drops onto the neck and the blade arm swings up.
def rise_frames():
    legs = [_leg(0, FAR_LEG_X, True), _leg(0, NEAR_LEG_X, False), (_part(PELVIS, "pelvis"), *PELVIS_POS)]
    torso, head, blade = _turn_back(TORSO), _turn(HEAD), _turn(BLADE_ARM)
    heap = [(_part(t, "rise.heap"), x, y) for t, (x, y) in zip((torso, blade, head), RISE_HEAP)]
    first = frame(*CELL, *legs, *heap)
    second = frame(*CELL, (_part(_far(BACK_ARM), "back_arm"), BACK_ARM_POS[0], RISE_TORSO_Y + 1), *legs[:2],
                   (_part(TORSO, "torso"), TORSO_POS[0], RISE_TORSO_Y), legs[2],
                   (_part(blade, "rise.arm"), *RISE_ARM), (_part(head, "rise.head"), *RISE_HEAD))
    third = frame(*CELL, (_part(_far(BACK_ARM), "back_arm"), *BACK_ARM_POS), *legs[:2],
                  (_part(TORSO, "torso"), *TORSO_POS), legs[2], (_part(NECK, "neck"), *NECK_POS),
                  (_part(HEAD, "head"), HEAD_POS[0], HEAD_POS[1] - RISE_HEAD_LIFT),
                  (_part(BLADE_ARM, "blade_arm"), BLADE_ARM_POS[0], BLADE_ARM_POS[1] + RISE_HEAD_LIFT))
    return [ring(f) for f in (first, second, third)]


# Automaton lunge frame: a long stride with the blade arm driven straight out to the right.
def lunge_frames():
    f = frame(*LUNGE_CELL, (_part(_far(_lean(BACK_ARM, SWING)), "back_arm"), *LUNGE_BACK_ARM),
              _leg(LUNGE_BACK_REACH, FAR_LEG_X, True), _leg(STRIDE, LUNGE_NEAR_LEG_X, False),
              (_part(TORSO, "torso"), *LUNGE_TORSO), (_part(PELVIS, "pelvis"), *LUNGE_PELVIS),
              (_part(NECK, "neck"), *LUNGE_NECK), (_part(HEAD, "head"), *LUNGE_HEAD),
              (_part(THRUST_ARM, "thrust"), *LUNGE_THRUST))
    return [ring(f)]
