import math

from hhart.noise import hash01

from . import enemies_b_kit as kit

ROLL = {"size": 40, "s": 1.0, "ground": 11.0, "knee": 1.5, "base": math.pi / 2}
PLANT = {"size": 56, "s": 1.4, "ground": 20.0, "knee": 3.0, "base": math.radians(50)}
RIM_RX, RIM_RY, BOWL_RY = 10.0, 3.6, 12.0
FOOT_DROP = 2.0
BOWL = [(0.86, "F2"), (0.52, "B2"), (0.1, "B1"), (-0.32, "B0"), (-0.62, "A0"), (-9, "K2")]
BOLTS = 12
ROLL_FRAMES = 4


# Geometry of the cauldron for a size preset: centre, radii and ground line.
def _geo(p):
    s = p["s"]
    rx, ry, ry2 = RIM_RX * s, RIM_RY * s, BOWL_RY * s
    c = p["size"] / 2
    cy = c - (ry2 - ry) / 2
    return {"s": s, "cx": c, "cy": cy, "rx": rx, "ry": ry, "ry2": ry2,
            "irx": rx - 1.6 * s, "iry": ry - 1.1 * s, "gy": cy + ry2 + FOOT_DROP * s}


# True if (x, y) is inside the cauldron silhouette (rim ellipse plus lower bowl).
def _in_bowl(g, x, y):
    if kit.inside(x, y, g["cx"], g["cy"], g["rx"], g["ry"]):
        return True
    return y + 0.5 >= g["cy"] and kit.inside(x, y, g["cx"], g["cy"], g["rx"], g["ry2"])


# Bronze exterior of the bowl with an engraved band.
def _bowl(cv, g):
    cx, cy, rx, ry2 = g["cx"], g["cy"], g["rx"], g["ry2"]
    for y in range(int(cy - g["ry"]) - 1, int(cy + ry2) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if not _in_bowl(g, x, y):
                continue
            nx = (x + 0.5 - cx) / rx
            ny = max(0.0, (y + 0.5 - cy)) / ry2
            v = kit.lam(nx * 0.95, ny * 0.9 - 0.15)
            cv.set(x, y, kit.band(v, BOWL))
    s = g["s"]
    for x in range(int(cx - rx) + 1, int(cx + rx)):
        nx = (x + 0.5 - cx) / rx
        if abs(nx) > 0.93:
            continue
        y = int(cy + 1.6 * s + g["ry"] * 0.95 * math.sqrt(1 - nx * nx))
        cv.set(x, y, "K1" if nx > 0.35 else "B0")
        lo = cv.get(x, y + 1)
        cv.set(x, y + 1, {"B0": "B1", "B1": "B2", "A0": "B0", "K2": "A0"}.get(lo, lo))


# Vents on the bowl front: lit slits (heat 1..2) or hanging-open hatches (heat 0).
def _vents(cv, g, heat):
    s, cx, cy = g["s"], g["cx"], g["cy"]
    w = 2 if s < 1.2 else 3
    for nx in (-0.48, 0.0, 0.48):
        x0 = int(round(cx + nx * g["rx"] - w / 2))
        y0 = int(cy + 4.0 * s + g["ry"] * 0.75 * math.sqrt(1 - nx * nx))
        if heat:
            glow = ["F1", "F2"] if heat == 1 else ["F2", "F3"]
            for i in range(w):
                cv.set(x0 + i, y0 - 1, "K0")
                cv.set(x0 + i, y0, glow[1] if i == w // 2 else glow[0])
                cv.set(x0 + i, y0 + 1, "R2" if heat == 1 else "F0")
                cv.set(x0 + i, y0 + 2, "K0")
            cv.set(x0 - 1, y0, "K0")
            cv.set(x0 + w, y0, "K0")
            cv.set(x0 - 1, y0 + 1, "K0")
            cv.set(x0 + w, y0 + 1, "K0")
        else:
            for i in range(-1, w + 1):
                cv.set(x0 + i, y0 - 1, "K0")
                cv.set(x0 + i, y0, "K0")
                cv.set(x0 + i, y0 + 1, "R0" if 0 <= i < w else "K0")
            for i in range(w):
                cv.set(x0 + i, y0 + 2, "B1")
                cv.set(x0 + i, y0 + 3, "B0")
                cv.set(x0 + i, y0 + 4, "K0")


# Ring handles on both sides of the bowl just below the rim.
def _handles(cv, g):
    s, cx, cy = g["s"], g["cx"], g["cy"]
    for side in (-1, 1):
        hx = cx + side * (g["rx"] + 0.6 * s)
        r = 2.0 * s
        kit.ellipse(cv, hx, cy + 2.0 * s, r * 0.9, r,
                    lambda nx, ny, x, y: None if nx * nx + ny * ny < 0.25 else
                    ("B2" if nx + ny < -0.3 else "B1" if nx + ny < 0.5 else "B0"))


# Rim lip, dark inner wall and the ember bed; heat 0 dim, 1 glowing, 2 blazing.
def _rim(cv, g, heat, phase):
    cx, cy, rx, ry, irx, iry = g["cx"], g["cy"], g["rx"], g["ry"], g["irx"], g["iry"]
    icy = cy + 0.35 * g["s"]
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if not kit.inside(x, y, cx, cy, rx, ry):
                continue
            nx = (x + 0.5 - cx) / rx
            if kit.inside(x, y, cx, icy, irx, iry):
                ny = (y + 0.5 - icy) / iry
                cv.set(x, y, _core(nx, ny, x, y, heat, phase))
            elif y + 0.5 < cy:
                cv.set(x, y, "B1" if nx < 0.2 else "B0")
            else:
                cv.set(x, y, "F2" if -0.75 < nx < -0.35 else ("B2" if nx < 0.45 else "B1"))
    for y in range(int(icy - iry) - 1, int(icy + iry) + 2):
        for x in range(int(cx - irx) - 1, int(cx + irx) + 2):
            if kit.inside(x, y, cx, icy, irx, iry) and not all(
                    kit.inside(x + a, y + b, cx, icy, irx, iry) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                cv.set(x, y, "K0" if y + 0.5 > icy else "K1")


# Ember-bed key at a point of the opening: hot centre, cooler toward the back wall, dark coal lumps.
def _core(nx, ny, x, y, heat, phase):
    d = math.hypot(nx * 0.9, (ny - 0.25) * 1.1)
    lump = hash01(x // 2, y + phase, 11) < 0.22
    if ny < -0.45:
        return "K1" if heat < 2 else "R1"
    if heat == 0:
        if lump:
            return "K2"
        return "R1" if d < 0.45 else ("R0" if d < 0.8 else "K1")
    hot = [(0.25, "F3"), (0.5, "F2"), (0.72, "F1"), (0.95, "F0"), (9, "R2")] if heat == 2 else \
        [(0.2, "F2"), (0.45, "F1"), (0.7, "F0"), (0.9, "R2"), (9, "R1")]
    k = next(kk for t, kk in hot if d < t)
    if lump and d > 0.3:
        k = {"F3": "F2", "F2": "F1", "F1": "F0", "F0": "R2", "R2": "R1", "R1": "R0"}[k]
    return k


# Flame tongues licking above the ember bed when blazing; phase alternates their heights.
def _flames(cv, g, phase):
    s, cx, cy = g["s"], g["cx"], g["cy"]
    tongues = [(-0.45, 3, 0), (-0.05, 6, 1), (0.4, 4, 0)] if phase == 0 else [(-0.45, 5, 1), (-0.05, 4, 0), (0.4, 6, 1)]
    for nx, h, lean in tongues:
        x0 = cx + nx * g["irx"]
        base = cy + g["iry"] * 0.3
        for j in range(h):
            t = j / h
            w = 3 if t < 0.34 else (2 if t < 0.67 else 1)
            x = int(round(x0 - w / 2 + (lean if t > 0.5 else 0)))
            for i in range(w):
                edge = i == 0 or i == w - 1
                k = "F3" if (not edge and t < 0.5) or (w == 1 and t < 0.9) else ("F2" if t < 0.5 else "F1")
                cv.set(x + i, int(base) - j, k)


# Glowing empty ports on the front lip, where no bolt would read against the bowl.
def _front_ports(cv, g, phase):
    cx, cy, rx, ry = g["cx"], g["cy"], g["rx"], g["ry"]
    for j in range(BOLTS):
        a = (j + 0.5) * 2 * math.pi / BOLTS
        if math.sin(a) <= 0.45:
            continue
        x = int(round(cx - 0.5 + math.cos(a) * (rx - 1)))
        y = int(round(cy - 0.5 + math.sin(a) * (ry - 0.6)))
        cv.set(x, y, "F3" if phase else "F2")
        cv.set(x + 1, y, "K0")


# Wheel at (x, y): bronze tyre and hub with a spoke mark turned by phase.
def _wheel(cv, x, y, r, phase):
    kit.ellipse(cv, x, y, r, r, lambda nx, ny, px, py: "K3" if nx + ny < -0.5 else "K2")
    kit.ellipse(cv, x, y, r - 1, r - 1, "B1")
    hx, hy = int(x - 0.5), int(y - 0.5)
    cv.set(hx, hy, "B2")
    ang = phase * math.pi / 4
    for a in (ang, ang + math.pi):
        cv.set(int(round(hx + math.cos(a) * (r - 1))), int(round(hy + math.sin(a) * (r - 1))), "K1")


# Legs from under the bowl out to the ground, each with a knee and a wheel; returns the legs canvas.
def _legs(g, p, base, phase, planted):
    size = p["size"]
    s, cx = g["s"], g["cx"]
    out = kit.new(size, size)
    legs = sorted(((base + i * 2 * math.pi / 3) % (2 * math.pi) for i in range(3)), key=lambda a: math.sin(a))
    for a in legs:
        leg = kit.new(size, size)
        ca, sa = math.cos(a), math.sin(a)
        ax, ay = cx + ca * g["rx"] * 0.62, g["cy"] + g["ry2"] * 0.5 + sa * g["ry"] * 0.6
        fx, fy = cx + ca * p["ground"], g["gy"] + sa * p["ground"] * 0.4
        kx = ax + (fx - ax) * 0.55 + ca * p["knee"]
        ky = ay + (fy - ay) * 0.4 - p["knee"]
        lit = "B2" if ca < 0.3 else "B1"
        for x0, y0, x1, y1 in ((ax, ay, kx, ky), (kx, ky, fx, fy)):
            kit.line(leg, x0, y0 + 1, x1, y1 + 1, "B0")
            if s > 1.2:
                kit.line(leg, x0 + 1, y0 + 1, x1 + 1, y1 + 1, "B0")
            kit.line(leg, x0, y0, x1, y1, lit)
        if s > 1.2:
            kit.ellipse(leg, kx + 0.5, ky + 0.5, 1.6, 1.6, lambda nx, ny, x, y: "B2" if nx + ny < 0 else "B1")
        else:
            leg.set(int(round(kx)), int(round(ky)), "B2")
        if planted:
            kit.ellipse(leg, fx, fy + 0.5, 2.6 * s, 1.6 * s,
                        lambda nx, ny, px, py: "B1" if ny < 0 else "B0")
            leg.set(int(fx), int(fy + 0.5 + 1.6 * s), "K6")
        else:
            _wheel(leg, fx + 0.5, fy + 0.5, 2.6 * s, phase + int(a * 2))
        kit.outline(leg)
        kit.put(out, leg)
    return out


# Bolts bristling from ports around the rim; front True draws the near half, False the far half.
def _bolts(g, size, phase, front, loaded):
    cv = kit.new(size, size)
    s, cx, cy, rx, ry = g["s"], g["cx"], g["cy"], g["rx"], g["ry"]
    reach = (4.0 + phase) * s
    for j in range(BOLTS):
        a = (j + 0.5) * 2 * math.pi / BOLTS
        ca, sa = math.cos(a), math.sin(a)
        if (sa >= 0) != front:
            continue
        if sa > 0.45:
            continue
        bx, by = cx - 0.5 + ca * (rx - 0.5), cy - 0.5 + sa * (ry - 0.3)
        if loaded:
            dx, dy = ca * 0.8, 0.45 * sa - 0.3 * (1 - sa) - 0.2
            n = math.hypot(dx, dy)
            tx, ty = bx + dx / n * reach, by + dy / n * reach
            lit = "K7" if ca < 0.2 else "K6"
            kit.line(cv, bx, by, tx, ty, lambda t, lit=lit: "F3" if t > 0.92 and phase else
                     ("F2" if t > 0.8 else lit))
    kit.outline(cv)
    return cv


# Dark port holes in the rim lip (exposed state).
def _ports(cv, g):
    cx, cy, rx, ry = g["cx"], g["cy"], g["rx"], g["ry"]
    for j in range(BOLTS):
        a = (j + 0.5) * 2 * math.pi / BOLTS
        if math.sin(a) < 0.15:
            continue
        cv.set(int(round(cx - 0.5 + math.cos(a) * (rx - 1))), int(round(cy - 0.5 + math.sin(a) * (ry - 0.8))), "K0")


# Smoke puffs rising from the ember bed and drifting right (exposed state).
def _smoke(cv, g):
    s, cx, cy = g["s"], g["cx"], g["cy"]
    for dx, dy, r in ((-1.0, -2.5, 2.3), (1.5, -7.5, 2.0), (4.0, -12.0, 1.5), (5.5, -15.5, 0.9)):
        kit.ellipse(cv, cx + dx * s, cy + dy * s, r * s, r * s * 0.8,
                    lambda nx, ny, x, y: "K7" if nx + ny < -0.5 else ("K6" if nx + ny < 0.45 else "K5"))


# One tripod frame: mode "roll" (phase 0..3), "plant" (phase 0..1) or "exposed".
def tripod(mode, phase=0):
    p = ROLL if mode == "roll" else PLANT
    size = p["size"]
    g = _geo(p)
    bob = -1 if mode == "roll" and phase % 2 else 0
    g["cy"] += bob
    base = p["base"] + (phase * (2 * math.pi / 3) / ROLL_FRAMES if mode == "roll" else 0)
    out = _legs(g, p, base, phase, mode != "roll")
    heat = {"roll": 1, "plant": 2, "exposed": 0}[mode]
    if mode == "plant":
        kit.put(out, _bolts(g, size, phase, False, True))
    bowl = kit.new(size, size)
    _handles(bowl, g)
    _bowl(bowl, g)
    _vents(bowl, g, heat)
    _rim(bowl, g, heat, phase)
    if mode == "exposed":
        _ports(bowl, g)
    if mode == "plant":
        _front_ports(bowl, g, phase)
    kit.outline(bowl)
    bowl = kit.lit(bowl)
    if mode == "plant":
        _flames(bowl, g, phase)
    kit.put(out, bowl)
    if mode == "plant":
        kit.put(out, _bolts(g, size, phase, True, True))
    if mode == "exposed":
        smoke = kit.new(size, size)
        _smoke(smoke, g)
        kit.put(out, smoke)
    return out
