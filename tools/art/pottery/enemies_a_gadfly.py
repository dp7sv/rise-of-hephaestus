from .enemies_a_kit import frame, hatch, img, ring

CELL = (40, 40)
ANCHOR = (20, 22)
PANE = "W2"
ROOT_MARK = "X"
WING_KEYS = {ROOT_MARK: "W0", "e": PANE}
BODY_POS = (1, 14)
ROOT = (20, 17)
FAR_WING = (-4, 1)
FLY_POSES = ("up", "level", "down", "level")
FLY_BOB = (-1, 0, 1, 0)
WAIST_COL = 15
WARN_ABDOMEN = (8, 17)
WARN_FRONT = (17, 11)
WARN_ROOT = (21, 13)
DIVE_ABDOMEN = (11, 22)
DIVE_FRONT = (16, 16)
DIVE_ROOT = (19, 19)

BODY = """
...........................b..b...
....................bbbb....bb....
..................bbbbbbbb.kkkkk..
.................bbbbbbbbbkRRRRRk.
........bbbbbb..bbbccccbbbkRrRrRRk
......bCCbbCCbbkbbcbbbbcbbkrRrRrRk
.....bbCCbbCCbbkbcbbbbbbcbkRrRrRRk
....bbbCCbbCCbbkbcbbbbbbbbkrRrRrRk
....bbbCCbbCCbbkbbcbbbbbbbbkRrRRkb
....bbbCCbbCCbbkbbbbbbbbbbbbkkkkbb
....bbbCCbbCCbbkbbbbbbbbkkbbbbbbbc
.....bbCCbbCCbk.kbbbbbkcckkbbbbk.c
.....bbCCbbCCk...kkkkkc..ckkkcc...
....CCbbCCbk........c..c....c.....
...CCC.kkk..........c...c..c......
..CC.C..............cc..cc..cc....
.CC...............................
CC................................
"""

HANG = """
...bbbb....
..bbbbbbb..
.CCCCCbbbb.
.bbbbCCCCCb
bbbbbbbbbbb
CCCCCCbbbbb
bCCCCCCCCCb
bbbbbbCCCCb
.bbbbbbbbbb
.CCCCCCbbb.
..bCCCCCCC.
...bbbbbb..
....bbbb...
....CC.....
...CCC.....
..CC.C.....
.CC........
"""

CURL = """
..bbbb.................
.bbbbCC................
bbbbCCbbb..............
bbbCCbbCCb.............
bbCCbbCCbbb............
.CCbbCCbbCCb...........
.CbbCCbbCCbbb..........
..bCCbbCCbbCCb.........
...CbbCCbbCCbb.........
....bCCbbCCbbb.........
.....bbbCCbbbb.........
.......bbbbbbCCCCCCCCCC
.............C..C..C...
"""

LEVEL_WING = """
....wwwwwwwwwwwwwX.
..wweeeeeweeeeeeeww
.weeeeeeeweeeeeeeew
weeeeeeeewwwwwwwwww
.weeeeeeeweeeeeeew.
..wweeeeeweeeeww...
....wwwwwwwww......
"""

UP_WING = """
..www....
.weeew...
.weeeew..
weeeeew..
weeeeeew.
weeeeeew.
weeeweew.
.weeweew.
.wwwwwww.
.weeewew.
..weewew.
..weewew.
..weeweww
...weweew
...weweew
....wweew
.....wwew
......wwX
"""


# Rows of a block string.
def _rows(block):
    return block.strip("\n").splitlines()


WINGS = {"level": _rows(LEVEL_WING), "up": _rows(UP_WING), "down": _rows(UP_WING)[::-1]}


# Wing image for a pose and the pixel where it joins the shoulder.
def _wing(pose):
    rows = WINGS[pose]
    root = next((r.index(ROOT_MARK), y) for y, r in enumerate(rows) if ROOT_MARK in r)
    return img(rows, f"gadfly.wing.{pose}", extra=WING_KEYS), root


# A wing part placed so its root lands on (x, y).
def _wing_at(pose, x, y):
    wing, (rx, ry) = _wing(pose)
    return wing, x - rx, y - ry


# Finished frame: contour round the whole fly, then the wing panes thinned to a glassy hatch.
def _finish(f):
    return hatch(ring(f), PANE, None)


# Gadfly fly frames (4): wings up (with the far wing showing), level, down across the abdomen, level.
def fly_frames():
    body = img(_rows(BODY), "gadfly.body")
    out = []
    for pose, dy in zip(FLY_POSES, FLY_BOB):
        rx, ry = ROOT[0], ROOT[1] + dy
        parts = [(body, BODY_POS[0], BODY_POS[1] + dy), _wing_at(pose, rx, ry)]
        if pose == "up":
            parts.insert(0, _wing_at(pose, rx + FAR_WING[0], ry + FAR_WING[1]))
        out.append(_finish(frame(*CELL, *parts)))
    return out


# Gadfly lunge frames (2): rearing with the abdomen swinging under and both wings up, then diving with the
# abdomen curled forward so the barbed sting leads, wings swept back.
def lunge_frames():
    front = img([r[WAIST_COL:] for r in _rows(BODY)], "gadfly.front")
    warn = frame(*CELL, _wing_at("up", WARN_ROOT[0] + FAR_WING[0], WARN_ROOT[1] + FAR_WING[1]),
                 (img(_rows(HANG), "gadfly.hang"), *WARN_ABDOMEN), (front, *WARN_FRONT),
                 _wing_at("up", *WARN_ROOT))
    dive = frame(*CELL, (img(_rows(CURL), "gadfly.curl"), *DIVE_ABDOMEN), (front, *DIVE_FRONT),
                 _wing_at("level", *DIVE_ROOT))
    return [_finish(warn), _finish(dive)]
