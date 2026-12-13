import math

from hhart.atlas import Sheet

from . import boss_talos_heads as H
from . import boss_talos_parts as P
from .palette import PAL

CELL = 112
CX = 56
IDLE_FPS = 3
CHARGE_FPS = 6
STUN_FPS = 3
IDLE_SWAY = ((0, 0, 1), (1, 1, 2), (0, 0, 1), (-1, 1, 0))
VEIN_OFF = (-3, 0)
PEC_RX, PEC_RY = 8, 5
BELT_H = 3
HEAD_BIAS = 0.1
HEAD_FLAT = 0.35
HEAD_VSCALE = 0.55
KILT_STRIP = 4


# Arm entry: shoulder, elbow, wrist, hand kind, pauldron (x, y, rx, ry); back arms are drawn behind the body.
def arm(sh, el, wr, hand="fist", pauldron=None, back=False, hand_at=None):
    return {"sh": sh, "el": el, "wr": wr, "hand": hand, "pauldron": pauldron, "back": back,
            "hand_at": hand_at or wr}


# Leg entry: hip, knee, ankle, foot kind, knee cap radius.
def leg(hip, knee, ankle, foot="foot", cap=5, foot_at=None):
    return {"hip": hip, "knee": knee, "ankle": ankle, "foot": foot, "cap": cap, "foot_at": foot_at or ankle}


# The standing pose every other pose starts from.
def base():
    return {
        "head": (CX, 6), "face": "calm",
        "neck": (CX, 24, 32, 6),
        "torso": (CX, 29, 57, 18, 12, 0.0),
        "belt": 57, "kilt": (61, 72, 14, 16),
        "arms": [arm((37, 40), (33, 55), (34, 67), pauldron=(38, 37, 9, 8)),
                 arm((75, 40), (79, 55), (78, 67), pauldron=(74, 37, 9, 8))],
        "legs": [leg((49, 66), (46, 85), (45, 100)), leg((63, 66), (66, 85), (67, 100))],
        "vein": 1, "vein_off": VEIN_OFF, "extras": [],
    }


# Move the upper body (head, torso, belt, kilt, arms) by (dx, dy) and the hips by half that.
def sway(p, dx, dy):
    q = dict(p)
    hx, hy = p["head"]
    q["head"] = (hx + dx, hy + dy)
    nx, n0, n1, nr = p["neck"]
    q["neck"] = (nx + dx, n0 + dy, n1 + dy, nr)
    cx, y0, y1, w0, w1, t = p["torso"]
    q["torso"] = (cx + dx, y0 + dy, y1 + dy, w0, w1, t)
    q["belt"] = p["belt"] + dy
    k0, k1, kw0, kw1 = p["kilt"]
    q["kilt"] = (k0 + dy, k1 + dy, kw0, kw1)
    q["kilt_dx"] = p.get("kilt_dx", 0) + dx // 2
    mv = lambda pt: (pt[0] + dx, pt[1] + dy)
    q["arms"] = [dict(a, sh=mv(a["sh"]), el=mv(a["el"]), wr=mv(a["wr"]), hand_at=mv(a["hand_at"]),
                      pauldron=(a["pauldron"][0] + dx, a["pauldron"][1] + dy) + a["pauldron"][2:])
                 for a in p["arms"]]
    hx2 = dx // 2
    q["legs"] = [dict(g, hip=(g["hip"][0] + hx2, g["hip"][1] + dy),
                      knee=(g["knee"][0] + (dx + 1) // 3, g["knee"][1] + dy // 2)) for g in p["legs"]]
    return q


# Cylindrical band (belt, kilt) between rows y0..y1 with half widths hw0..hw1.
def band(cx, y0, y1, hw0, hw1, bias=0.0):
    out = {}
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        hw = hw0 + (hw1 - hw0) * t
        for x in range(int(cx - hw - 1), int(cx + hw + 2)):
            u = (x + 0.5 - cx) / hw
            if abs(u) <= 1:
                nx = math.copysign(abs(u) ** 1.6, u)
                out[(x, y)] = P.metal(P.norm((nx, 0.05, math.sqrt(max(0.05, 1 - nx * nx)))), bias)
    return out


# Draw one leg: thigh, shin, knee cap, foot.
def draw_leg(lay, g):
    (hx, hy), (kx, ky), (ax, ay) = g["hip"], g["knee"], g["ankle"]
    lay.put(P.capsule(hx, hy, kx, ky, 8.5, 6.5), seam=None)
    lay.put(P.capsule(kx, ky + 1, ax, ay, 6.5, 5, -0.04))
    lay.put(P.ellipsoid(kx, ky, g["cap"], g["cap"] - 1, 0.05, flat=0.3))
    fx, fy = g["foot_at"]
    mirror = hx > CX
    if g["foot"] == "foot":
        rows = P.mirror(H.FOOT) if mirror else H.FOOT
        lay.put(P.shaded_grid(rows, fx, fy, H.FOOT_PIVOT, H.KEYS, flat=0.4))
    elif g["foot"] == "up":
        rows = P.mirror(H.FOOT_UP) if mirror else H.FOOT_UP
        lay.put(P.shaded_grid(rows, fx, fy, H.FOOT_UP_PIVOT, H.KEYS, 0.05, flat=0.4))
    elif g["foot"] == "sole":
        lay.put(P.shaded_grid(H.SOLE, fx, fy, H.SOLE_PIVOT, H.KEYS, 0.08, flat=0.6))


# Draw one arm: upper arm, the pauldron over the shoulder, forearm, hand.
def draw_arm(lay, a):
    (sx, sy), (ex, ey), (wx, wy) = a["sh"], a["el"], a["wr"]
    lay.put(P.capsule(sx, sy, ex, ey, 6.5, 5.5), seam=None)
    if a["pauldron"]:
        draw_pauldron(lay, *a["pauldron"])
    lay.put(P.capsule(ex, ey, wx, wy, 6, 4.5, 0.02))
    hx, hy = a["hand_at"]
    if a["hand"] == "fist":
        lay.put(P.shaded_grid(H.FIST, hx, hy, H.FIST_PIVOT, H.KEYS, flat=0.3))
    elif a["hand"] == "palm":
        lay.put(P.shaded_grid(H.PALM, hx, hy, H.PALM_PIVOT, H.KEYS, 0.05, flat=0.5))
    elif a["hand"] == "flung":
        lay.put(P.shaded_grid(H.FLUNG, hx, hy, H.FLUNG_PIVOT, H.KEYS, 0.05, flat=0.5))


# Round shoulder plate with two banded seams and rivets.
def draw_pauldron(lay, cx, cy, rx, ry):
    lay.put(P.ellipsoid(cx, cy, rx, ry, 0.04, flat=0.1))
    for off in (3, 6):
        y = cy + off
        span = rx * math.sqrt(max(0.0, 1 - (off / ry) ** 2)) - 1
        P.seam(lay, (cx - span, y - 1), (cx, y), lit=True)
        P.seam(lay, (cx, y), (cx + span, y - 1), lit=True)
    for dx in (-rx + 3, 0, rx - 3):
        P.rivet(lay, round(cx + dx), cy + 1)


# Draw the torso plate, pectoral plates, abdominal seams, belt and kilt.
def draw_body(lay, p):
    cx, y0, y1, w0, w1, tilt = p["torso"]
    k0, k1, kw0, kw1 = p["kilt"]
    kx = cx + p.get("kilt_dx", 0)
    kilt = band(kx, k0, k1, kw0, kw1, -0.05)
    for (x, y) in list(kilt):
        col = int(x - kx + 100) % KILT_STRIP
        if col == 0:
            kilt[(x, y)] = "K2"
        elif col == 1 and kilt[(x, y)] in P.LIGHTER:
            kilt[(x, y)] = P.LIGHTER[kilt[(x, y)]]
        if y == k1 and (int(x - kx + 100) // KILT_STRIP) % 2:
            del kilt[(x, y)]
    lay.put(kilt)
    plate = P.torso(cx, y0, y1, w0, w1, tilt)
    lay.put({q: ("B2" if k == P.SPEC else k) for q, k in plate.items()}, seam=None)
    top = cx + tilt * (y0 - y1)
    for side in (-1, 1):
        pcx = top + side * (PEC_RX - 1) - tilt * 9
        lay.put(P.ellipsoid(pcx, y0 + 9, PEC_RX, PEC_RY, 0.03, flat=0.5), dirs=((0, 1),))
    mx = lambda y: cx + tilt * (y - y1)
    for dy in (17, 21, 25):
        y = y0 + dy
        if y < y1 - 1:
            P.seam(lay, (mx(y) - 6, y), (mx(y) + 6, y))
    P.seam(lay, (mx(y0 + 15), y0 + 15), (mx(y1 - 2), y1 - 2), lit=False)
    lay.put(band(cx, p["belt"], p["belt"] + BELT_H, w1 + 2, w1 + 2, 0.05))
    for x in range(int(cx - w1), int(cx + w1 + 1), 4):
        P.rivet(lay, x, p["belt"] + 1)


# Path of the vein: neck, down the left of the chest, the waist, then the outer side of the left leg.
def vein_path(p):
    nx, n0, n1, _ = p["neck"]
    cx, y0, y1, w0, w1, tilt = p["torso"]
    g = p["legs"][0]
    ox, oy = p["vein_off"]
    top = cx + tilt * (y0 - y1)
    pts = [(nx - 3, n1 - 4), (top - 0.45 * w0, y0 + 10), (cx - 0.6 * w1, y1 - 2), (cx - 0.7 * w1, p["belt"] + BELT_H + 1)]
    for key in ("hip", "knee", "ankle"):
        x, y = g[key]
        pts.append((x + ox, y + oy))
    return pts


# Draw the nail stopping the vein at the left heel.
def draw_nail(lay, p):
    g = p["legs"][0]
    if g["foot"] == "sole":
        fx, fy = g["foot_at"]
        nx, ny = fx - H.SOLE_PIVOT[0] + H.SOLE_NAIL[0], fy - H.SOLE_PIVOT[1] + H.SOLE_NAIL[1]
        lay.put(P.grid_part(H.NAIL, nx, ny, (3, 3), H.KEYS), seam="R0")
    else:
        ax, ay = g["ankle"]
        ox, oy = p["vein_off"]
        lay.put(P.grid_part(H.NAIL_SMALL, ax + ox, ay + 3 + oy, (1, 1), H.KEYS), seam="R0")


# Draw one Talos frame from a pose dictionary; returns an RGBA image.
def draw(p):
    lay = P.Layer(CELL, CELL)
    for a in p["arms"]:
        if a["back"]:
            draw_arm(lay, a)
    for g in sorted(p["legs"], key=lambda g: g.get("z", 0)):
        draw_leg(lay, g)
    draw_body(lay, p)
    nx, n0, n1, nr = p["neck"]
    lay.put(P.capsule(nx, n0, nx, n1, nr, nr + 1, -0.1))
    P.vein(lay, vein_path(p), p["vein"])
    draw_nail(lay, p)
    hx, hy = p["head"]
    head = P.shaded_grid(H.head(p["face"]), hx, hy, H.HEAD_PIVOT, H.KEYS, HEAD_BIAS, HEAD_FLAT, HEAD_VSCALE)
    if p.get("duck"):
        lay.put(head)
    for a in p["arms"]:
        if not a["back"]:
            draw_arm(lay, a)
    if not p.get("duck"):
        lay.put(head)
    for rows, x, y in p["extras"]:
        lay.put(P.grid_part(rows, x, y, (len(rows[0]) // 2, len(rows) // 2), H.KEYS), seam=None)
    P.outline(lay)
    P.rim(lay)
    img = lay.image()
    PAL.check(img, "talos")
    return img


# Idle: a slow heavy sway with the vein pulsing.
def idle():
    out = []
    for dx, dy, lvl in IDLE_SWAY:
        p = sway(base(), dx, dy)
        p["vein"] = lvl
        out.append(draw(p))
    return out


# Throw: frame 0 a gobbet of molten bronze held overhead, frame 1 hurled out to the right.
def throw():
    p = sway(base(), -1, 0)
    p["face"] = "shout"
    p["vein"] = 2
    p["arms"][1] = arm((75, 40), (86, 28), (79, 16), "palm", pauldron=(74, 37, 9, 8))
    p["extras"] = [(H.GOBBET, 78, 7)]
    p["legs"][0]["ankle"] = (44, 100)
    p["legs"][1]["ankle"] = (68, 100)
    q = sway(base(), 2, 0)
    q["face"] = "shout"
    q["vein"] = 2
    q["arms"][1] = arm((77, 40), (88, 40), (96, 39), "flung", pauldron=(76, 37, 9, 8))
    q["arms"][0] = arm((39, 40), (36, 54), (40, 64), pauldron=(40, 37, 9, 8))
    q["extras"] = [(H.GOBBET, 104, 22), (H.DROP, 96, 28), (H.DROP, 91, 25), (H.DROP, 101, 31)]
    q["legs"][0]["ankle"] = (44, 100)
    q["legs"][1]["ankle"] = (69, 100)
    return [draw(p), draw(q)]


# Charge: head ducked behind the lowered left shoulder, one knee driven high, arms pumping in turn.
def charge():
    out = []
    for f in range(2):
        s = 2 if f == 0 else -2
        p = base()
        p["head"] = (51 + s // 2, 24)
        p["face"] = "grim"
        p["duck"] = True
        p["neck"] = (52 + s // 2, 40, 44, 6)
        p["torso"] = (56 + s, 39, 63, 19, 13, 0.14)
        p["belt"] = 63
        p["kilt"] = (67, 77, 14, 16)
        p["kilt_dx"] = -s
        p["vein"] = 2
        lead = (39 + s, 46, 11, 9)
        if f == 0:
            p["arms"] = [arm((40 + s, 50), (36, 66), (47, 66), pauldron=lead, hand_at=(48, 63)),
                         arm((76 + s, 46), (85, 58), (88, 69), pauldron=(76 + s, 42, 9, 8), back=True)]
            p["legs"] = [leg((50 + s, 72), (48, 81), (48, 89), "up", cap=7),
                         leg((64 + s, 72), (70, 88), (73, 100))]
            p["legs"][0]["z"] = 1
        else:
            p["arms"] = [arm((40 + s, 50), (30, 62), (27, 73), pauldron=lead, back=True),
                         arm((76 + s, 46), (78, 63), (66, 60), pauldron=(76 + s, 42, 9, 8), hand_at=(65, 58))]
            p["legs"] = [leg((48 + s, 72), (42, 88), (39, 100)),
                         leg((62 + s, 72), (64, 81), (64, 89), "up", cap=7)]
            p["legs"][1]["z"] = 1
        out.append(draw(p))
    return out


# Stunned: sitting dazed after hitting a wall, left leg thrown out with the nailed heel toward the viewer.
def stunned():
    out = []
    for f in range(2):
        p = base()
        p["head"] = (57 + f, 29 + f)
        p["face"] = "dazed"
        p["neck"] = (57, 47 + f, 54, 6)
        p["torso"] = (57, 52 + f, 79, 18, 13, 0.0)
        p["belt"] = 79
        p["kilt"] = (83, 92, 15, 17)
        p["vein"] = 1 + f
        p["vein_off"] = (0, -3)
        p["arms"] = [arm((39, 63), (31, 76), (32, 86), pauldron=(39, 60 + f, 9, 8)),
                     arm((76, 63), (85, 74), (82, 82), pauldron=(76, 60 + f, 9, 8))]
        p["legs"] = [leg((48, 92), (34, 95), (22, 96), "sole", foot_at=(17, 105)),
                     leg((66, 92), (75, 80), (79, 100), cap=6)]
        p["legs"][1]["z"] = -1
        stars = ((38, 30, 76, 26), (42, 24, 73, 33))[f]
        p["extras"] = [(H.STAR, stars[0], stars[1]), (H.SPARK, stars[2], stars[3])]
        out.append(draw(p))
    return out


# Call: one arm raised high, open hand summoning the automatons.
def call():
    p = base()
    p["face"] = "shout"
    p["vein"] = 2
    p["arms"][1] = arm((75, 40), (83, 25), (80, 13), "palm", pauldron=(74, 37, 9, 8))
    p["extras"] = [(H.STAR, 91, 4), (H.SPARK, 69, 4), (H.SPARK, 94, 14)]
    return [draw(p)]


# Add all Talos sprites to a sheet and save it.
def build(out_dir):
    sheet = Sheet()
    sheet.add("talos.idle", idle(), fps=IDLE_FPS)
    sheet.add("talos.throw", throw(), fps=0)
    sheet.add("talos.charge", charge(), fps=CHARGE_FPS)
    sheet.add("talos.stunned", stunned(), fps=STUN_FPS)
    sheet.add("talos.call", call(), fps=0)
    sheet.save(out_dir, "boss_talos")
