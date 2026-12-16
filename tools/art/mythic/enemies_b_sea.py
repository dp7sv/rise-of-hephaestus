import math

from . import enemies_b_kit as kit

URCHIN_ROLL = {"size": 40, "body": 8.6, "long": 17.5, "short": 14.0, "n": 12}
URCHIN_PLANT = {"size": 56, "body": 11.6, "long": 26.5, "short": 21.5, "n": 16}
URCHIN_BODY = [(0.78, "K6"), (0.5, "K5"), (0.18, "K4"), (-0.22, "K3"), (-9, "K2")]
URCHIN_SOFT = [(0.72, "C1"), (0.3, "C0"), (-0.15, "R1"), (-9, "R0")]
URCHIN_FRAMES = 4


# Key of a spine pixel: lit shaft on the top-left side, tip colours over the last pixels.
def _spine_key(ang, t, length, tips):
    side = -math.cos(ang) * 0.55 - math.sin(ang) * 0.65
    shaft = "K7" if side > 0.35 else ("K6" if side > -0.45 else "K5")
    from_tip = (1.0 - t) * length
    for d, k in tips:
        if from_tip < d:
            return k
    return shaft


# Spines radiating from the centre: angles from rot, alternating long/short lengths, with tip colours.
def _spines(cv, c, p, rot, tips, grow=0.0):
    n = p["n"]
    for i in range(n):
        ang = rot + i * 2 * math.pi / n
        length = (p["long"] if i % 2 == 0 else p["short"]) + grow
        r0 = p["body"] - 1.5
        span = length - r0

        def key(t, ang=ang, span=span):
            return _spine_key(ang, t, span, tips)
        kit.line(cv, c + 0.0 + math.cos(ang) * r0, c + math.sin(ang) * r0,
                 c + math.cos(ang) * length, c + math.sin(ang) * length, key)


# Short stubby secondary spines around the rim, between the main spines.
def _stubs(cv, c, p, rot, length):
    n = p["n"]
    for i in range(n):
        ang = rot + (i + 0.5) * 2 * math.pi / n
        r0 = p["body"] - 1
        kit.line(cv, c + math.cos(ang) * r0, c + math.sin(ang) * r0,
                 c + math.cos(ang) * (r0 + length), c + math.sin(ang) * (r0 + length),
                 lambda t, a=ang: _spine_key(a, t, 1, ()) if t < 1 else "K5")


# The test (shell): dark violet sphere with rows of tubercles turned by rot; soft shows pink flesh between plates.
def _body(cv, c, p, rot, soft=False):
    r = p["body"]

    def fn(nx, ny, x, y):
        v = kit.lam(nx, ny)
        d = math.hypot(nx, ny)
        if soft:
            a = math.atan2(ny, nx) - rot
            plate = math.cos(5 * a) > 0.72 and d > 0.45
            return kit.band(v - 0.15, URCHIN_BODY) if plate else kit.band(v, URCHIN_SOFT)
        return kit.band(v, URCHIN_BODY)
    kit.ellipse(cv, c, c, r, r, fn)
    if soft:
        return
    for ring, count in ((0.38, 5), (0.7, 10)):
        for i in range(count):
            a = rot + i * 2 * math.pi / count + ring * 2
            x = int(round(c - 0.5 + math.cos(a) * r * ring))
            y = int(round(c - 0.5 + math.sin(a) * r * ring))
            v = kit.lam((x + 0.5 - c) / r, (y + 0.5 - c) / r)
            cv.set(x, y, "K7" if v > 0.45 else ("K6" if v > 0.0 else "K5"))
            cv.set(x + 1, y + 1, "K2" if v > 0.0 else "K1")


# Two small ember eyes just below the centre; hot makes them brighter.
def _eyes(cv, c, p, hot):
    s = 1 if p["size"] < 50 else 2
    y = int(c + s)
    lo, hi = ("F1", "F3") if hot else ("R3", "F2")
    for x0, order in ((int(c - 2 - s), (lo, hi)), (int(c + 1 + s - 1), (hi, lo))):
        cv.set(x0, y, order[0])
        cv.set(x0 + 1, y, order[1])
        cv.set(x0, y - 1, "K1")
        cv.set(x0 + 1, y - 1, "K1")


# Mouth (Aristotle's lantern) in the centre: dark ring with five pale teeth.
def _mouth(cv, c, r):
    kit.ellipse(cv, c, c, r, r, "R0")
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        cv.set(int(round(c - 0.5 + math.cos(a) * (r - 1))), int(round(c - 0.5 + math.sin(a) * (r - 1))), "H1")
    cv.set(int(c - 0.5), int(c - 0.5), "K0")
    cv.set(int(c), int(c - 0.5), "K0")
    cv.set(int(c - 0.5), int(c), "K0")
    cv.set(int(c), int(c), "K0")


# One urchin frame: mode "roll", "plant" or "exposed"; phase picks the rotation or pulse.
def urchin(mode, phase):
    p = URCHIN_PLANT if mode in ("plant", "exposed") else URCHIN_ROLL
    size = p["size"]
    c = size / 2
    n = p["n"]
    back = kit.new(size, size)
    if mode == "roll":
        rot = phase * (4 * math.pi / n) / URCHIN_FRAMES - math.pi / 2
        _spines(back, c, p, rot, ((1.2, "R3"), (2.2, "R2")))
    elif mode == "plant":
        rot = -math.pi / 2
        hot = ((1.2, "F3"), (2.2, "F1"), (3.4, "F0")) if phase else ((1.2, "F2"), (2.2, "F0"), (3.2, "R3"))
        _spines(back, c, p, rot, hot, grow=1.0 if phase else 0.0)
        _stubs(back, c, p, rot, 3)
    else:
        rot = -math.pi / 2
        q = dict(p, long=p["body"] + 4.0, short=p["body"] + 3.0)
        _spines(back, c, q, rot, ((1.0, "K4"),))
        _stubs(back, c, p, rot, 2)
    kit.outline(back)
    body = kit.new(size, size)
    _body(body, c, p, rot, soft=(mode == "exposed"))
    if mode == "exposed":
        _mouth(body, c, 3.6)
    else:
        _eyes(body, c, p, mode == "plant" and phase == 1)
    kit.outline(body)
    body = kit.lit(body)
    kit.put(back, body)
    return back


JELLY_W, JELLY_H = 32, 44
JELLY_CX, JELLY_RIM = 16, 21
JELLY_BELLS = [(10.0, 10, -0.12), (8.6, 12, 0.12), (7.0, 14, 0.3), (8.8, 12, -0.05)]
JELLY_BELL = ["L3", "L2", "S1", "L1", "V0", "M0"]
JELLY_CUTS = [0.62, 0.42, 0.12, -0.2, -0.55]
JELLY_THIN = [(-0.82, 19), (-0.45, 22), (0.45, 21), (0.82, 18)]
JELLY_ORAL = [(-0.16, 11), (0.16, 10)]


# Half-width of a bell at row y: a dome from the top, pinched (or flared) toward the rim.
def _bell_w(rx, h, pinch, y):
    t = (y + 0.5 - (JELLY_RIM - h)) / h
    if t < 0 or t > 1:
        return 0.0
    return rx * math.sqrt(max(0.0, 1 - (1 - t) ** 2)) * (1 - pinch * t ** 4)


# The bell: lit dome, glowing four-lobed gonads, pale rim with dots.
def _bell(cv, rx, h, pinch):
    top = JELLY_RIM - h
    for y in range(top, JELLY_RIM + 1):
        w = _bell_w(rx, h, pinch, y)
        t = (y + 0.5 - top) / h
        for x in range(int(JELLY_CX - w - 1), int(JELLY_CX + w + 1)):
            nx = (x + 0.5 - JELLY_CX) / max(w, 0.5)
            if abs(nx) > 1:
                continue
            if y >= JELLY_RIM - 1:
                k = "L3" if nx < 0.3 else "L2"
                if y == JELLY_RIM and (x % 3 == 1):
                    k = "M2"
            else:
                v = kit.lam(nx * 0.95, -(1 - t) * 0.6) - 0.5
                i = next((n for n, c in enumerate(JELLY_CUTS) if v >= c), len(JELLY_CUTS))
                canal = abs(math.asin(max(-1.0, min(1.0, nx))) * 4 / math.pi % 1 - 0.5) < 0.12 and 0.25 < t
                k = JELLY_BELL[min(i + (1 if canal else 0), len(JELLY_BELL) - 1)]
            cv.set(x, y, k)
    for x in range(int(JELLY_CX - rx * 0.45), int(JELLY_CX + rx * 0.45) + 1):
        y = JELLY_RIM - 2 - int(h * 0.12 * (1 - ((x + 0.5 - JELLY_CX) / (rx * 0.5)) ** 2))
        cv.set(x, y, "M1" if x > JELLY_CX else "M2")


# Tentacles hanging from the rim: thin glowing threads and two frilled oral arms, swaying with phase.
def _tentacles(cv, rim_w, phase, oral):
    out = kit.new(cv.w, cv.h)
    for i, (u, length) in enumerate(JELLY_ORAL if oral else JELLY_THIN):
        x0 = JELLY_CX - 0.5 + u * rim_w
        for j in range(length):
            amp = 0.4 + j * 0.09
            x = x0 + u * j * 0.15 + amp * math.sin(j * 0.33 - phase * math.pi / 2 + i * 1.3)
            y = JELLY_RIM + 1 + j
            t = j / length
            if oral:
                k = "V1" if t < 0.35 else ("M1" if t < 0.8 else "M0")
                out.set(int(round(x)), y, k)
                if j % 4 in (1, 2) and t < 0.8:
                    out.set(int(round(x)) + 1, y, "M2" if j % 4 == 1 else "M1")
            else:
                k = "L2" if t < 0.3 else ("S1" if t < 0.6 else ("V1" if t < 0.85 else "M1"))
                out.set(int(round(x)), y, k)
    if oral:
        kit.outline(out, "D0")
    return out


# One jellyfish frame: bell shape from the pulse table, tentacles trailing one frame behind.
def jelly(phase):
    rx, h, pinch = JELLY_BELLS[phase]
    prx, ph, ppinch = JELLY_BELLS[(phase - 1) % len(JELLY_BELLS)]
    cv = kit.new(JELLY_W, JELLY_H)
    kit.put(cv, _tentacles(cv, _bell_w(prx, ph, ppinch, JELLY_RIM - 1), phase - 1, False))
    kit.put(cv, _tentacles(cv, _bell_w(prx, ph, ppinch, JELLY_RIM - 1), phase - 1, True))
    bell = kit.new(JELLY_W, JELLY_H)
    _bell(bell, rx, h, pinch)
    kit.outline(bell, "D0")
    kit.put(cv, bell)
    return cv


CRAB_W, CRAB_H = 40, 32
CRAB_CX, CRAB_CY = 20, 16
CRAB_RX, CRAB_RY = 12.6, 8.2
CRAB_SHELL = [(0.84, "C1"), (0.62, "C0"), (0.28, "R2"), (-0.12, "R1"), (-9, "R0")]
CRAB_LEGS = [(-0.66, -5.0, -3.5), (-0.22, -6.5, -1.5), (0.22, -6.5, 0.5), (0.66, -5.0, 2.5)]
CRAB_STEP = [(0, 1), (0, 0), (1, 0), (0, 0)]


# Thick line: a 1 px line plus a copy shifted by (ox, oy) over the first share of its length.
def _thick(cv, x0, y0, x1, y1, k, ox=0, oy=1, share=1.0):
    kit.line(cv, x0, y0, x1, y1, k)
    kit.line(cv, x0 + ox, y0 + oy, x0 + ox + (x1 - x0) * share, y0 + oy + (y1 - y0) * share, k)


# One walking leg on side s (-1 left, 1 right): femur out from the shell edge, then the dactyl down to its tip.
def _leg(cv, s, v, out, up, lift, slide):
    ry = CRAB_CY + v * CRAB_RY * 0.9
    rx = CRAB_CX + s * (CRAB_RX * math.sqrt(max(0.0, 1 - (v * 0.9) ** 2)) - 2)
    kx = rx + s * -out
    ky = ry + up - 2 - lift
    tx = kx + s * (2.2 + abs(v) * 1.2) + slide
    ty = ky + 6.5 - lift
    _thick(cv, rx, ry, kx, ky, lambda t: "R2" if t < 0.6 else "R1", 0, 1)
    kit.line(cv, kx, ky, tx, ty, lambda t: "C0" if t < 0.3 else ("R2" if t < 0.75 else "K2"))


# The shell: lit oval with a darker front lip, an H-shaped groove, spots and a toothed front margin.
def _shell(cv, bob):
    cy = CRAB_CY + bob

    def fn(nx, ny, x, y):
        v = kit.lam(nx, ny * 1.15, 0.75)
        k = kit.band(v, CRAB_SHELL)
        if ny > 0.62:
            k = {"C1": "C0", "C0": "R2", "R2": "R1", "R1": "R0", "R0": "R0"}[k]
        return k
    kit.ellipse(cv, CRAB_CX, cy, CRAB_RX, CRAB_RY, fn)
    for s in (-1, 1):
        for i in range(4):
            x = int(CRAB_CX + s * (CRAB_RX - 1.5 - i * 1.6)) - (1 if s < 0 else 0)
            y = int(cy + 2 + i * 1.6)
            cv.set(x, y, None)
        kit.line(cv, CRAB_CX + s * 2.5, cy - 4, CRAB_CX + s * 3.5, cy + 1, "R1")
    kit.line(cv, CRAB_CX - 3, cy - 1.5, CRAB_CX + 2, cy - 1.5, "R1")
    for x, y, k in ((15, -4, "H1"), (16, -5, "C1"), (12, -1, "C0"), (24, -3, "C0"), (27, 0, "R2"), (11, 2, "R2")):
        if cv.get(x, int(cy) + y) in ("C0", "C1", "R1", "R2"):
            cv.set(x, int(cy) + y, k)


# Two stalked ember eyes on the front margin; hot makes them brighter.
def _crab_eyes(cv, bob, hot):
    lo, hi = ("F1", "F3") if hot else ("R3", "F2")
    y = int(CRAB_CY + bob + CRAB_RY - 3)
    for x0, order in ((16, (hi, lo)), (23, (lo, hi))):
        cv.set(x0, y, order[0])
        cv.set(x0 + 1, y, order[1])
        cv.set(x0, y + 1, "R0")
        cv.set(x0 + 1, y + 1, "R0")


# One claw: arm from the shoulder to the palm, an oval palm and two dark-tipped fingers pointing along ang, spread by gap.
def _claw(cv, sx, sy, cx, cy, ang, gap, size=1.0):
    _thick(cv, sx, sy, cx, cy, lambda t: "C0" if t < 0.5 else "R1", 1, 0)
    _thick(cv, sx, sy + 1, cx, cy + 1, "R1", 1, 0)
    rx, ry = 4.4 * size, 3.2 * size

    def palm(u, w, x, y):
        nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / rx
        return kit.band(kit.lam(max(-1, min(1, nx)), max(-1, min(1, ny)), 0.8), CRAB_SHELL)
    kit.oval(cv, cx, cy, rx, ry, -math.degrees(ang), palm)
    for side, da, ln in ((-1, -gap, 6.5 * size), (1, gap * 0.8, 5.5 * size)):
        a = ang + da
        px, py = -math.sin(ang) * side, math.cos(ang) * side
        bx = cx + math.cos(ang) * rx * 0.7 + px * 1.3
        by = cy + math.sin(ang) * rx * 0.7 + py * 1.3
        tx, ty = bx + math.cos(a) * ln, by + math.sin(a) * ln
        kit.line(cv, bx, by, tx, ty, lambda t: "C0" if t < 0.35 else ("R2" if t < 0.75 else "K2"))
        kit.line(cv, bx - px, by - py, bx - px + (tx - bx) * 0.7, by - py + (ty - by) * 0.7,
                 lambda t: "R2" if t < 0.6 else "R1")


# One crab frame: mode "walk" (phase 0..3) or "snap" (0 claws raised wide, 1 claws snapped shut in front).
def crab(mode, phase):
    bob = 1 if mode == "walk" and phase % 2 == 1 else 0
    legs = kit.new(CRAB_W, CRAB_H)
    for s in (-1, 1):
        for i, (v, out, up) in enumerate(CRAB_LEGS):
            lift, slide = 0, 0
            if mode == "walk":
                group = (i + (0 if s < 0 else 1)) % 2
                lift = 2 * CRAB_STEP[phase][group]
                slide = (1 if phase in (0, 1) else -1) * (1 if group == 0 else -1)
            else:
                out += 1
            _leg(legs, s, v, out, up + bob, lift, slide)
    kit.outline(legs)
    cv = kit.new(CRAB_W, CRAB_H)
    kit.put(cv, kit.lit(legs))
    body = kit.new(CRAB_W, CRAB_H)
    _shell(body, bob)
    _crab_eyes(body, bob, mode == "snap")
    kit.outline(body)
    kit.put(cv, kit.lit(body))
    claws = kit.new(CRAB_W, CRAB_H)
    for s in (-1, 1):
        sx, sy = CRAB_CX + s * 8, CRAB_CY + 5 + bob
        size = 1.0
        if mode == "walk":
            d = 1 if (phase + (s > 0)) % 4 < 2 else 0
            cx, cy, ang, gap = CRAB_CX + s * 10, CRAB_CY + 10 + bob - d, math.pi / 2 + s * 0.95, 0.32
        elif phase == 0:
            cx, cy, ang, gap = CRAB_CX + s * 11.5, CRAB_CY - 6.5, -math.pi / 2 + s * 0.6, 0.55
            sx, sy = CRAB_CX + s * 10, CRAB_CY - 1
            size = 0.95
        else:
            cx, cy, ang, gap = CRAB_CX + s * 7, CRAB_CY + 10.5, math.pi / 2 + s * 1.3, 0.06
            size = 1.1
        _claw(claws, sx, sy, cx, cy, ang, gap, size)
    kit.outline(claws)
    kit.put(cv, kit.lit(claws))
    return cv
