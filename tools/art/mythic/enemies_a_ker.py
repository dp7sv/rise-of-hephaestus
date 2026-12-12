import math

from PIL import Image, ImageDraw

from hhart.grid import blank, outline

from . import style
from .enemies_a_kit import frame, img
from .palette import PAL

CELL = (40, 40)
ANCHOR = (20, 22)
BODY_POS = (12, 7)
BOB = (0, -1, 0, 1)
LIT = ((-1, 0), (0, -1))

BODY = """
....000000..........
...01122210.........
..0112233210........
..0122332210........
.01223PPPpp0........
.0122PPPPpp0........
.0122PEPPEv0........
.0122pPPPpv0........
.01222vpRv0.........
.012220vv0..........
0122220vp000........
012220344430........
0122034444pP0.......
012034444pPPP000....
01203444430ppPPPP0..
.003EEEeE00.000vpp770
.0344444430.....0e0e0
.03344444330.....0.0.
.023344444330.......
.0223344443330......
.022233444330.......
.02222334330........
.0222223330.........
.02202223330........
.0210022030.........
.020.00230..........
.00...0200..........
......00............
"""

NEAR_WING = {"lead": "K6", "covert": "K5", "fill": "K4", "shade": "K3", "line": "K1", "lit": "K5"}
FAR_WING = {"lead": "K5", "covert": "K4", "fill": "K3", "shade": "K2", "line": "K1", "lit": "K4"}
WRIST = (-11, -3)
TIPS = [(-21, 1), (-19, 5), (-16, 8), (-12, 10), (-8, 10), (-4, 9), (-1, 6)]
NOTCH_PULL = 0.35
COVERT_W = 2.6


# Point p rotated by deg (counter-clockwise on screen) and scaled by sx, sy about the origin.
def turn(p, deg, sx=1.0, sy=1.0):
    a = math.radians(deg)
    x, y = p[0] * sx, p[1] * sy
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


# Distance from point p to segment ab.
def seg_dist(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / (ax * ax + ay * ay or 1)))
    return math.dist(p, (a[0] + ax * t, a[1] + ay * t))


# Key dict of one wing at root, rotated by deg and scaled: covert band along the arm, feathers carved by dark lines.
def wing(root, deg, sx=1.0, sy=1.0, tone=NEAR_WING):
    pts = lambda p: (root[0] + turn(p, deg, sx, sy)[0], root[1] + turn(p, deg, sx, sy)[1])
    wrist = pts(WRIST)
    tips = [pts(t) for t in TIPS]
    arm_pt = lambda i: pts((WRIST[0] * (1 - i / (len(TIPS) - 0.5)), WRIST[1] * (1 - i / (len(TIPS) - 0.5))))
    poly = [(root[0], root[1] - 1), wrist]
    notches = []
    for i, t in enumerate(tips):
        poly.append(t)
        if i + 1 < len(tips):
            m = ((t[0] + tips[i + 1][0]) / 2, (t[1] + tips[i + 1][1]) / 2)
            a = arm_pt(i + 0.5)
            n = (m[0] + (a[0] - m[0]) * NOTCH_PULL, m[1] + (a[1] - m[1]) * NOTCH_PULL)
            notches.append((n, a))
            poly.append(n)
    poly.append((root[0], root[1] + 2))
    mask = Image.new("1", CELL, 0)
    ImageDraw.Draw(mask).polygon(poly, fill=1)
    m = mask.load()
    px = {}
    lead = (root, wrist)
    for y in range(CELL[1]):
        for x in range(CELL[0]):
            if not m[x, y]:
                continue
            d = seg_dist((x + 0.5, y + 0.5), *lead)
            if d < 1.0:
                k = tone["lead"]
            elif d < COVERT_W:
                k = tone["covert"]
            elif d < COVERT_W + 4:
                k = tone["fill"]
            else:
                k = tone["shade"]
            px[(x, y)] = k
    for n, a in notches:
        steps = int(max(abs(n[0] - a[0]), abs(n[1] - a[1]))) + 1
        for j in range(steps + 1):
            t = j / steps
            x, y = int(a[0] + (n[0] - a[0]) * t), int(a[1] + (n[1] - a[1]) * t)
            if (x, y) in px and seg_dist((x + 0.5, y + 0.5), *lead) >= COVERT_W - 0.5:
                px[(x, y)] = tone["line"]
                if (x - 1, y) in px and px[(x - 1, y)] != tone["line"]:
                    px[(x - 1, y)] = tone["lit"]
    return px


# RGBA image of a key dict in the cell.
def paint(px):
    out = blank(*CELL)
    p = out.load()
    for (x, y), k in px.items():
        if 0 <= x < CELL[0] and 0 <= y < CELL[1]:
            p[x, y] = PAL.rgba(k)
    return out


WINGS = {"up": (-68, 1.0, 0.9), "level": (-28, 1.0, 1.0), "down": (12, 0.95, 0.8)}
FAR = {"up": (-95, 0.7, 0.7), "level": (-50, 0.7, 0.7), "down": (-10, 0.7, 0.6)}
ROOT = (18, 18)
FAR_ROOT = (20, 16)


# Ker fly frames (4): wingbeat up, level, down, level, with a one-pixel bob.
def fly_frames():
    body = style.rim_image(img(BODY, "ker.body", even=True), LIT)
    out = []
    for i, pose in enumerate(("up", "level", "down", "level")):
        dy = BOB[i]
        far = outline(paint(wing((FAR_ROOT[0], FAR_ROOT[1] + dy), *FAR[pose], FAR_WING)), PAL["K0"])
        near = outline(paint(wing((ROOT[0], ROOT[1] + dy), *WINGS[pose])), PAL["K0"])
        f = frame(*CELL, (far, 0, 0), (near, 0, 0), (body, BODY_POS[0], BODY_POS[1] + dy))
        out.append(f)
    return out


LUNGE_POS = (6, 12)
LUNGE_ROOT = (17, 18)
LUNGE_WINGS = [((-38, 1.0, 0.55), (-60, 0.7, 0.45)), ((-46, 1.05, 0.45), (-66, 0.7, 0.4))]

LUNGE = """
............000000............
.......00000111222000.........
..000011111111222333200.......
00111111112222223333P0........
.0000011112222222PPPpp0.......
..0222200111222PPPPPpp0.......
.02333440011220PEPPPEv0.......
0233444440012220pPPPpv0.......
.0233444440000220vRvv0........
..0023344440pPPp0vv000000.....
....023344440PPPPPPPPPPPP00...
.....02334430ppppppppppppp770.
......0233430vvvvvvvvvvvv0e0e0
.......022330000000000000.0.0.
........0220..................
.........00...................
"""


# Ker lunge frames (2): diving right, wings swept back, claws thrust forward.
def lunge_frames():
    body = style.rim_image(img(LUNGE, "ker.lunge"), LIT)
    out = []
    for i, (near_w, far_w) in enumerate(LUNGE_WINGS):
        far = outline(paint(wing((LUNGE_ROOT[0] + 3, LUNGE_ROOT[1] - 1), *far_w, FAR_WING)), PAL["K0"])
        near = outline(paint(wing(LUNGE_ROOT, *near_w)), PAL["K0"])
        out.append(frame(*CELL, (far, 0, 0), (near, 0, 0), (body, LUNGE_POS[0] + i, LUNGE_POS[1])))
    return out


# Sprites of this file by name, for previews.
def sprites():
    return {"ker.fly": fly_frames(), "ker.lunge": lunge_frames()}
