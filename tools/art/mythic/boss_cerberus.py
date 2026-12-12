from hhart.atlas import Sheet

from . import boss_cerberus_heads as H
from . import boss_cerberus_parts as P
from .palette import PAL

CELL = 112
CX = 56
IDLE_FPS = 3
CHARGE_FPS = 8
STUN_FPS = 3
CHARGE_COLLAR_UP = 8

PAW = [
    "...334444433...",
    "..33444444443..",
    ".3344444444433.",
    "344144414431332",
    "334134413431322",
    "223123312331221",
    "112112211221111",
    ".7..878.878..7.",
]
PAW_PIVOT = (7, 7)
PAW_UP = PAW[:6] + [".1rr1rr11rr1rr.", "..1..1....1..1."]

HIND_PAW = [
    "..3344443..",
    ".334444443.",
    "33413441332",
    "22312331221",
    "11211221111",
    ".7..7.7..7.",
]
HIND_PIVOT = (5, 5)

SNAKE = [
    ".g..g.",
    "..gg..",
    "..33..",
    ".3443.",
    "344443",
    "3f44f3",
    "234432",
    ".2332.",
    "..22..",
]
SNAKE_PIVOT = (3, 8)

CHAIN = [
    ".n.",
    "n.B",
    "B.b",
    ".b.",
    ".n.",
    ".B.",
    ".n.",
    "n.B",
    "B.b",
    ".b.",
    ".n.",
    ".B.",
    ".n.",
    "n.B",
    "B..",
]

EYE_BOX = {"HOWL": (0, 7, 9, 10), "HOWL_SIDE": (8, 9, 15, 12)}
DIM_EYES = {"F0": "K6", "F1": "K7", "F2": "K7", "F3": "K8"}
MOUTH_ROW = 20
COOL_MOUTH = {"F2": "F0", "F3": "F1", "F1": "R3", "F0": "R2"}
HOT_MOUTH = {"R2": "R3", "F0": "F1", "F1": "F2", "F2": "F3"}


# Key rows from char rows using the head character set.
def rows(chars):
    return H.keys(chars)


# Head key grid for a state, lit from the left, sheared by turn, with per-head marks; returns (grid, pivot).
def head(state, turn=0, mark=None, recolor=None, from_row=0):
    if state == "LYING":
        g, (px, py) = head("PANT", 0, mark, recolor)
        g = [list(r) for r in zip(*g)][::-1]
        return g, (py, len(g) - 1 - px)
    px, py = H.PIVOTS[state]
    if state == "HOWL_SIDE":
        g = H.keys(H.HOWL_SIDE)
        if mark == "left":
            g = mark_left(g, state)
        if mark == "right":
            g = [list(reversed(r)) for r in g]
            px = len(g[0]) - 1 - px
    else:
        g = H.side_light(H.full(getattr(H, state)))
        if mark == "left":
            g = mark_left(g, state)
        elif mark == "right":
            g = mark_right(g, state)
    if recolor:
        g = [[recolor.get(k, k) if k and y >= from_row else k for k in r] for y, r in enumerate(g)]
    if turn:
        top = state == "HOWL"
        g, pad = shear(g, turn, py if not top else py + 2, top)
        px += pad
    return g, (px, py)


# Shear rows below start (or above it when top) sideways by up to amount px, growing away from start.
def shear(g, amount, start, top=False):
    h, w = len(g), len(g[0])
    pad = abs(amount)
    span = start if top else h - start
    out = []
    for y, row in enumerate(g):
        d = (start - y) if top else (y - start)
        s = round(amount * min(1.0, max(0, d) / max(1, span * 0.7)))
        new = [None] * (w + 2 * pad)
        for x, k in enumerate(row):
            if k is not None:
                new[x + pad + s] = k
        out.append(new)
    return out, pad


# Left head marks: notched left ear and a scar with a dead left eye.
def mark_left(g, state):
    g = [r[:] for r in g]
    if state in ("CLOSED", "PANT", "OPEN"):
        for x, y in ((0, 3), (0, 4), (1, 4)):
            g[y][x] = None
    eye = {"F0", "F1", "F2", "F3"}
    x0, y0, x1, y1 = EYE_BOX.get(state, (0, 11, 13, 15))
    for y in range(y0, y1):
        for x in range(x0, x1):
            if g[y][x] in eye:
                g[y][x] = "K6" if g[y][x] in ("F2", "F3") else "K5"
    sx, sy = {"HOWL_SIDE": (9, 7), "HOWL": (3, 7), "DROOP": (4, 8)}.get(state, (4, 10))
    for i in range(6):
        x, y = sx + i, sy + i
        if y < len(g) and g[y][x] in ("K1", "K2", "K3", "K4", "K5"):
            g[y][x] = "K6" if i % 2 == 0 else "K5"
    return g


# Right head marks: clipped right ear tip with a bronze ring.
def mark_right(g, state):
    g = [r[:] for r in g]
    w = len(g[0])
    if state in ("CLOSED", "PANT", "OPEN"):
        for y in range(2):
            for x in range(w - 4, w):
                g[y][x] = None
        g[4][w - 2] = "B2"
        g[5][w - 2] = "B1"
    return g


# Spiked bronze collar band centred at (cx, cy), half width hw, tilted by tilt px per px.
def collar(cx, cy, hw, tilt=0.0):
    out = {}
    for dx in range(-hw, hw + 1):
        x = cx + dx
        sag = round(2 * (1 - (dx / hw) ** 2))
        y = cy + sag + round(tilt * dx)
        out[(x, y)] = "B2"
        out[(x, y + 1)] = "B1"
        out[(x, y + 2)] = "B0"
        if dx % 4 == 2 and abs(dx) < hw - 1:
            out[(x, y + 3)] = "B1"
            out[(x, y + 4)] = "B0"
    for dx in (-hw // 2, 0, hw // 2):
        x = cx + dx
        y = cy + round(2 * (1 - (dx / hw) ** 2)) + round(tilt * dx)
        out[(x, y + 1)] = "F2"
    return out


# The broken bronze chain hanging from the centre collar, top centre at (x, y).
def chain(x, y, length=len(CHAIN)):
    return P.grid_part(rows(CHAIN[:length]), x, y, (1, 0))


# Serpent tail with its snake head at the end.
def tail(p0, p1, p2, p3, layer):
    layer.put(P.serpent(p0, p1, p2, p3, 4.5, 2.2, -0.05), seam="K0")
    layer.put(P.grid_part(rows(SNAKE), round(p3[0]), round(p3[1]), SNAKE_PIVOT), seam="K0")


# Foreleg from shoulder (x0, y0) to paw ground point (x1, y1); lifted legs are shorter and paw-up.
def foreleg(layer, x0, y0, x1, y1, bias=0.0, lifted=False):
    layer.put(P.capsule(x0, y0, x1, y1 - 8, 7.5, 5.5, bias, fall=0.15))
    paw = PAW_UP if lifted else PAW
    layer.put(P.grid_part(rows(paw), x1, y1, PAW_PIVOT), seam="K0", seam_dirs=((0, -1), (-1, 0), (1, 0)))


# Draw one Cerberus frame from a pose dictionary; returns an RGBA image.
def draw(pose):
    lay = P.Layer(CELL, CELL)
    b = pose.get("breath", 0)
    dy = pose.get("dy", 0)
    tp = pose.get("tail", ((88, 74), (110, 80), (112, 58), (104, 50)))
    tail(*[(x, y + dy) for x, y in tp], lay)
    lay.put(P.ellipse(CX, 62 + dy + b, 40, 15, -0.12, tuft=0.06, count=22))
    for hx, hy in pose.get("hind", ((22, 100), (90, 100))):
        lay.put(P.ellipse(hx + (3 if hx < CX else -3), hy - 16, 10, 13, -0.08, fall=0.35, tuft=0.1, count=12))
        lay.put(P.grid_part(rows(HIND_PAW), hx, hy, HIND_PIVOT), seam="K0", seam_dirs=((0, -1), (-1, 0), (1, 0)))
    heads = pose["heads"]
    roots = pose.get("roots", ((41, 60), (CX, 60), (71, 60)))
    for i in (0, 2):
        st, ex, ey = heads[i][:3]
        rx, ry = roots[i]
        lay.put(P.capsule(rx, ry + dy + b, ex, ey + 8, 10, 8, 0.0 if i == 0 else -0.08, fall=-0.1), seam="K1")
    lay.put(P.ellipse(CX, 72 + dy + b, 22, 19, 0.0, tuft=0.12, count=18, fall=0.35), seam="K0")
    st, ex, ey = heads[1][:3]
    rx, ry = roots[1]
    lay.put(P.capsule(rx, ry + 2 + dy + b, ex, ey + 9, 13, 9, 0.05, fall=-0.1), seam="K0",
            seam_dirs=((1, 0), (-1, 0)))
    lay.put(P.ellipse(CX, 61 + dy + b, 26, 10, 0.2, tuft=0.38, count=13, fall=0.15, phase=0.5), seam="K1",
            seam_dirs=((0, 1),))
    fore = pose.get("fore", ((37, 74, 37, 106), (75, 74, 75, 106)))
    for lx, ly, px, py in fore:
        lay.put(P.ellipse(lx, ly + dy + b, 12, 14, 0.02 if lx < CX else -0.06, fall=0.3, tuft=0.1, count=16),
                seam="K1", seam_dirs=((1, 0),) if lx < CX else ((-1, 0),))
    for lx, ly, px, py in fore:
        foreleg(lay, lx, ly + 4 + dy + b, px, py, 0.0 if lx < CX else -0.06, py < 100)
    body = {(x, y) for y in range(CELL) for x in range(CELL) if lay.px[y][x] is not None}
    P.strands(lay, body, CX)
    grids = []
    for i, (st, ex, ey, *rest) in enumerate(heads):
        opt = rest[0] if rest else {}
        mark = ("left", None, "right")[i]
        g, pv = head(st, opt.get("turn", 0), mark, opt.get("recolor"), opt.get("from_row", 0))
        grids.append((g, pv, ex, ey, opt))
    for i, (g, pv, ex, ey, opt) in enumerate(grids):
        if not opt.get("collar", True):
            continue
        hw = 9 if i == 1 else 8
        cy = ey + len(g) - pv[1] - opt.get("collar_up", 4)
        tilt = -0.15 if i == 0 else 0.15 if i == 2 else 0.0
        cx = ex + opt.get("collar_dx", 0)
        lay.put(collar(cx, cy, hw, tilt), seam="K0")
        if i == 1 and opt.get("chain", True):
            lay.put(chain(cx - 1, cy + 5, opt.get("chain_len", len(CHAIN))), seam="K0")
    for i in pose.get("order", (0, 2, 1)):
        g, pv, ex, ey, opt = grids[i]
        lay.put(P.grid_part(g, ex, ey, pv), seam="K0")
    for x, y, k in pose.get("sparks", ()):
        lay.set(x, y, k)
    P.outline(lay)
    P.rim2(lay)
    P.rim(lay, P.FUR_RIM)
    img = lay.image()
    PAL.check(img, "cerberus")
    return img


# Head entry helper: (state, eye x, eye y, options).
def hd(state, x, y, **opt):
    return (state, x, y, opt)


# The four idle frames: breathing, left head glancing aside, right head panting.
def idle():
    poses = []
    for b, lt, ldy, cdy, rst, rdy in ((0, -2, 0, 0, "PANT", 0), (-1, -2, -1, -1, "PANT", 0),
                                      (-1, -4, -1, -1, "PANT", -1), (0, -4, 0, 0, "CLOSED", 0)):
        poses.append({"breath": b, "heads": [hd("CLOSED", 25 + (lt == -4) * -1, 36 + ldy, turn=lt),
                                             hd("CLOSED", CX, 27 + cdy),
                                             hd(rst, 87, 36 + rdy, turn=2)]})
    return [draw(p) for p in poses]


# Bark: frame 0 the warning (heads drawn back, throats smouldering), frame 1 thrust forward with fire and embers.
def bark():
    out = []
    for f in range(2):
        glow = HOT_MOUTH if f else COOL_MOUTH
        j = 3 * f - 1
        sparks = [] if not f else [(CX - 3, 47, "F2"), (CX + 3, 49, "F1"), (25, 55, "F2"), (88, 54, "F1"),
                                   (CX + 1, 51, "F3"), (30, 57, "F1"), (83, 57, "F2"), (CX - 1, 53, "F1")]
        heads = [hd("OPEN", 27 + f, 37 + j, turn=-2, recolor=glow, from_row=MOUTH_ROW),
                 hd("OPEN", CX, 29 + j, recolor=glow, from_row=MOUTH_ROW),
                 hd("OPEN", 85 - f, 37 + j, turn=2, recolor=glow, from_row=MOUTH_ROW)]
        out.append(draw({"breath": -1 + f, "heads": heads, "sparks": sparks}))
    return out


# Charge: galloping at the viewer, heads low and level, forelegs alternating.
def charge():
    out = []
    for f in range(2):
        up = (37, 75)[f]
        fore = []
        for lx in (37, 75):
            if lx == up:
                fore.append((lx, 70, lx + (3 if lx < CX else -3), 90))
            else:
                fore.append((lx, 76, lx + (-3 if lx < CX else 3), 106))
        hind = ((22, 97), (90, 100)) if f == 0 else ((22, 100), (90, 97))
        tail = ((88, 74), (108, 70), (110, 52), (100 + 2 * f, 46))
        out.append(draw({"dy": 2, "fore": fore, "hind": hind, "tail": tail,
                         "heads": [hd("SNARL", 28, 44 - f, turn=-1, collar_up=CHARGE_COLLAR_UP),
                                   hd("SNARL", CX, 38 + f, collar_up=CHARGE_COLLAR_UP),
                                   hd("SNARL", 84, 43 + f, turn=1, collar_up=CHARGE_COLLAR_UP)]}))
    return out


# Stunned: slumped on the chest, heads lolling with dull eyes and tongues out, slight sway.
def stunned():
    out = []
    for f in range(2):
        s = (0, 1)[f]
        out.append(draw({"dy": 8, "breath": 0,
                         "fore": ((37, 80, 34, 107), (75, 80, 84, 107)),
                         "hind": ((14, 104), (98, 104)),
                         "roots": ((41, 62), (CX, 62), (71, 62)),
                         "tail": ((88, 84), (106, 96), (112, 84), (108, 76 + s)),
                         "heads": [hd("LYING", 16, 86 + s, recolor=DIM_EYES, collar=False),
                                   hd("DROOP", CX - s, 60 + s, turn=-1 - s, recolor=DIM_EYES),
                                   hd("DROOP", 89 + s, 66, turn=3 + s, recolor=DIM_EYES)]}))
    return out


# Howl: all three heads thrown back, muzzles to the sky.
def howl():
    return [draw({"breath": -1, "heads": [hd("HOWL_SIDE", 24, 33),
                                          hd("HOWL", CX, 22),
                                          hd("HOWL_SIDE", 88, 33)]})]


# Add all Cerberus sprites to a sheet and save it.
def build(out_dir):
    sheet = Sheet()
    sheet.add("cerberus.idle", idle(), fps=IDLE_FPS)
    sheet.add("cerberus.bark", bark(), fps=0)
    sheet.add("cerberus.charge", charge(), fps=CHARGE_FPS)
    sheet.add("cerberus.stunned", stunned(), fps=STUN_FPS)
    sheet.add("cerberus.howl", howl(), fps=0)
    sheet.save(out_dir, "boss_cerberus")
