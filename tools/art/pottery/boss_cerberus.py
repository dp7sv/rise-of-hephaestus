from hhart.atlas import Sheet
from hhart.grid import recolor

from . import boss_cerberus_heads as H
from . import boss_cerberus_parts as P
from .palette import PAL

CELL = 112
CX = 56
IDLE_FPS = 3
CHARGE_FPS = 8
STUN_FPS = 3
BLACK = "K0"
BODY = "R0"

BARREL = (CX, 70, 29, 13)
CHEST = (CX, 76, 19, 17)
HAUNCH_R = (9, 12)
HAUNCH_UP = 13
GROUND_Y = 106
HIND_Y = 105
NECK_R = {"side": (8, 7), "mid": (9, 8)}
COLLAR_FROM_HEAD = 7
COLLAR_W = 3
LEG_R = (5.5, 4)
LEG_SHORT = 6
TAIL_R = (3.5, 2)
FUR_STEP = 4

IDLE_TAIL = ((80, 84), (102, 90), (108, 64), (98, 52))


# Fur ticks along both edges of a neck tube: short incised strokes slanting down the neck.
def fur(t, length):
    pts = []
    for (x, y), (s, d, r) in t.items():
        if s > length - COLLAR_FROM_HEAD - 1 or s < 4:
            continue
        if r - 2.8 < abs(d) < r - 0.9 and int(s + abs(d)) % FUR_STEP == 0:
            pts.append((x, y))
    return pts


# Red collar band with slip studs across a neck tube, measured back from the head end.
def collar(t, length):
    out = {}
    s0 = length - COLLAR_FROM_HEAD
    for p, (s, d, r) in t.items():
        if s0 <= s < s0 + COLLAR_W:
            mid = abs(s - (s0 + COLLAR_W / 2)) < 0.55
            out[p] = "W0" if mid and round(d) % 3 == 0 else "R1"
    return out


# Incised chevrons down the middle of the chest.
def chest_marks(cx, cy):
    pts = []
    for k in range(3):
        y0 = cy + 4 * k
        for i in range(4):
            pts += [(cx - i, y0 - i), (cx + i, y0 - i)]
    return pts


# Scale bands across the snake tail.
def scales(t):
    return [p for p, (s, d, r) in t.items() if int(s) % 5 == 0 and s > 3 and abs(d) < r - 0.4]


# Draw one frame from a pose dictionary; returns an RGBA image.
def draw(pose):
    lay = P.Layer(CELL, CELL)
    dy = pose.get("dy", 0)
    b = pose.get("breath", 0)

    path = P.bezier(*[(x, y + dy) for x, y in pose.get("tail", IDLE_TAIL)])
    tt = P.tube(path, *TAIL_R)
    lay.put(P.solid(tt))
    lay.mark(scales(tt), "C1")
    hx, hy = path[-1]
    lay.put(P.grid_part(H.SNAKE_HEAD[0], round(hx), round(hy), H.SNAKE_HEAD[1], H.CHARS))

    for i, (px, py) in enumerate(pose.get("hind", ((30, HIND_Y), (82, HIND_Y)))):
        sx = px + (2 if i == 0 else -2)
        lay.put(P.ellipse(sx, py - HAUNCH_UP + dy // 2, *HAUNCH_R))
        a0, a1 = (190, 260) if i == 0 else (280, 350)
        lay.mark(P.arc(sx, py - HAUNCH_UP + dy // 2, HAUNCH_R[0] - 3, HAUNCH_R[1] - 3, a0, a1), "C1")
        lay.put(P.grid_part(H.HIND_PAW[0], px, py, H.HIND_PAW[1], H.CHARS), dirs=((0, -1),))

    bx, by, brx, bry = BARREL
    lay.put(P.ellipse(bx, by + dy + b, brx, bry))
    for k in range(2):
        lay.mark(P.arc(bx, by + dy + b + 1, brx - 3 - 3 * k, bry - 3, 110, 250), "C1")
        lay.mark(P.arc(bx, by + dy + b + 1, brx - 3 - 3 * k, bry - 3, -70, 70), "C1")

    cx, cy, crx, cry = CHEST
    lay.put(P.ellipse(cx, cy + dy + b, crx, cry))
    lay.mark(chest_marks(cx, cy + dy + b + 2), "C1")

    heads = pose["heads"]
    roots = pose.get("roots", ((46, 64), (CX, 62), (66, 64)))
    necks = []
    for i in (0, 2, 1):
        kind, ex, ey = heads[i][:3]
        rx, ry = roots[i]
        r0, r1 = NECK_R["mid" if i == 1 else "side"]
        t = P.capsule(rx, ry + dy + b, ex, ey, r0, r1)
        length = max(s for s, d, r in t.values())
        lay.put(P.solid(t))
        lay.mark(fur(t, length), "C1")
        necks.append((i, t, length))

    for sx, sy, px, py, lifted in pose.get("fore", ((45, 80, 44, GROUND_Y, False), (67, 80, 68, GROUND_Y, False))):
        lay.put(P.solid(P.capsule(sx, sy + dy + b, px, py - LEG_SHORT, *LEG_R)))
        paw = H.LIFTED_PAW if lifted else H.FRONT_PAW
        lay.put(P.grid_part(paw[0], px, py, paw[1], H.CHARS), dirs=((0, -1),))

    for i, t, length in necks:
        if heads[i][3].get("collar", True):
            lay.put(collar(t, length), seam=None)

    for i in pose.get("order", (0, 2, 1)):
        kind, ex, ey, opt = heads[i]
        front = i == 1 or opt.get("front", False)
        rows, pivot = (H.FRONT if front else H.PROFILE)[kind]
        lay.put(P.grid_part(rows, ex, ey, pivot, H.CHARS, flip=(i == 0 and not front)))

    lay.contour()
    img = lay.image()
    PAL.check(img, "cerberus")
    return img


# Head entry: (grid name, pivot x, pivot y, options).
def hd(kind, x, y, **opt):
    return (kind, x, y, opt)


# Idle: four breathing frames, side heads swaying, right head panting.
def idle():
    out = []
    for b, lx, rx, rk, tip in ((0, 0, 0, "PANT", 0), (-1, -1, 0, "PANT", -1),
                              (-1, -1, 1, "PANT", -1), (0, 0, 1, "CLOSED", 0)):
        tail = IDLE_TAIL[:3] + ((IDLE_TAIL[3][0] + tip, IDLE_TAIL[3][1] + tip),)
        out.append(draw({"breath": b, "tail": tail,
                         "heads": [hd("CLOSED", 31 + lx, 42 + b), hd("CLOSED", CX, 33 + b),
                                   hd(rk, 81 + rx, 42 + b)]}))
    return out


# Bark: frame 0 jaws gaping with heads drawn up, frame 1 thrust forward and out.
def bark():
    out = []
    for f in range(2):
        out.append(draw({"breath": -1 + f,
                         "heads": [hd("OPEN", 30 - 2 * f, 39 + f), hd("OPEN", CX, 30 + 2 * f),
                                   hd("OPEN", 82 + 2 * f, 39 + f)]}))
    return out


# Charge: lowered body, heads low and forward with ears back, forelegs and hind legs alternating.
def charge():
    out = []
    for f in range(2):
        fore = []
        for i, (sx, px) in enumerate(((45, 44), (67, 68))):
            if i == f:
                fore.append((sx, 78, px + (3 if i == 0 else -3), GROUND_Y - 8, True))
            else:
                fore.append((sx, 80, px + (-2 if i == 0 else 2), GROUND_Y, False))
        hind = ((30, HIND_Y - 3 * (1 - f)), (82, HIND_Y - 3 * f))
        tail = ((80, 84), (100, 80), (108, 62), (96 + 2 * f, 50 + f))
        out.append(draw({"dy": 3, "fore": fore, "hind": hind, "tail": tail,
                         "heads": [hd("SNARL", 28, 52 + f), hd("SNARL", CX, 48 - f),
                                   hd("SNARL", 84, 52 - f + 1)]}))
    return out


# Stunned: slumped low, legs splayed, heads hanging with shut eyes and tongues out, slight sway.
def stunned():
    out = []
    for f in range(2):
        out.append(draw({"dy": 8,
                         "fore": ((45, 80, 38, GROUND_Y, False), (67, 80, 74, GROUND_Y, False)),
                         "hind": ((24, HIND_Y), (88, HIND_Y)),
                         "roots": ((46, 66), (CX, 64), (66, 66)),
                         "tail": ((80, 92), (100, 100), (106, 90), (95, 82 + f)),
                         "heads": [hd("DROOP", 29 - f, 80 + f, front=True), hd("DROOP", CX, 60 + f),
                                   hd("DROOP", 83, 80, front=True)]}))
    return out


# Howl: necks stretched up, all three muzzles thrown back to the sky.
def howl():
    return [draw({"breath": -1,
                  "heads": [hd("HOWL", 30, 36), hd("HOWL", CX, 30), hd("HOWL", 82, 36)]})]


# Frames with the black glaze repainted in dark glaze, so the hound is a solid shape on the black Hades floor.
def solid(frames):
    return [recolor(f, {PAL[BLACK]: PAL[BODY]}) for f in frames]


# Add all Cerberus sprites to a sheet and save it.
def build(out_dir):
    sheet = Sheet()
    sheet.add("cerberus.idle", solid(idle()), fps=IDLE_FPS)
    sheet.add("cerberus.bark", solid(bark()), fps=0)
    sheet.add("cerberus.charge", solid(charge()), fps=CHARGE_FPS)
    sheet.add("cerberus.stunned", solid(stunned()), fps=STUN_FPS)
    sheet.add("cerberus.howl", solid(howl()), fps=0)
    sheet.save(out_dir, "boss_cerberus")
