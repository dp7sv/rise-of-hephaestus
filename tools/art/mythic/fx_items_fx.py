import math

from PIL import Image

from hhart.color import bayer
from hhart.noise import hash01, value

from . import seed

ORB_SIZE = 16
SHADOW_W, SHADOW_H = 24, 10
SHADOW_ALPHA = (176, 124, 72)
SHADOW_BANDS = (0.52, 0.78, 1.0)
SHADOW_SOFT = 0.08
LIGHT_SIZE = 128
LIGHT_ALPHA = (255, 206, 160, 118, 82, 52, 26)
LIGHT_RADIUS = 61.0
LIGHT_SOFT = 0.4
PORTAL_SIZE = 64
PORTAL_FRAMES = 8
PORTAL_ARMS = 3
SLASH_W, SLASH_H = 48, 64
SLASH_OUTER = 37.0
SLASH_INNER_C, SLASH_INNER_R = -48.0, 73.0


# Neutral glowing orb level grid (keys Q0..Q3): white centre, grey body, darker rim; big makes the pulse frame.
def orb(big):
    r = 5.6 if big else 5.0
    core = 2.4 if big else 1.8
    out = []
    for y in range(ORB_SIZE):
        row = []
        for x in range(ORB_SIZE):
            d = math.hypot(x - 8, y - 8)
            dh = math.hypot(x - 7.4, y - 7.4)
            if d > r:
                row.append(None)
            elif d > r - 1.1:
                row.append("Q3")
            elif dh <= core:
                row.append("Q0")
            elif d > r - 2.3:
                row.append("Q2")
            else:
                row.append("Q1")
        out.append(row)
    return out


# Soft ground shadow: K0 ellipse whose alpha steps down in dithered bands toward the edge.
def shadow():
    img = Image.new("RGBA", (SHADOW_W, SHADOW_H), (0, 0, 0, 0))
    px = img.load()
    cx, cy = SHADOW_W / 2, SHADOW_H / 2
    rx, ry = SHADOW_W / 2 - 0.3, SHADOW_H / 2 - 0.3
    for y in range(SHADOW_H):
        for x in range(SHADOW_W):
            d = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
            i = next((j for j, e in enumerate(SHADOW_BANDS) if d <= e), None)
            if i is None:
                continue
            if i + 1 <= len(SHADOW_BANDS) and d > SHADOW_BANDS[i] - SHADOW_SOFT and bayer(x, y) < 0.5:
                i += 1
            if i < len(SHADOW_ALPHA):
                px[x, y] = (12, 8, 16, SHADOW_ALPHA[i])
    return img


# Pure white light disc: alpha falls in flat bands with dithered borders, reaching zero before the frame edge.
def light(white):
    img = Image.new("RGBA", (LIGHT_SIZE, LIGHT_SIZE), (0, 0, 0, 0))
    px = img.load()
    c = LIGHT_SIZE / 2
    n = len(LIGHT_ALPHA)
    band = LIGHT_RADIUS / n
    for y in range(LIGHT_SIZE):
        for x in range(LIGHT_SIZE):
            d = math.hypot(x + 0.5 - c, y + 0.5 - c) / band
            i = int(d)
            f = d - i
            if f > 1 - LIGHT_SOFT and bayer(x, y) < (f - (1 - LIGHT_SOFT)) / LIGHT_SOFT:
                i += 1
            if i < n:
                px[x, y] = tuple(white) + (LIGHT_ALPHA[i],)
    return img


# Ring key at polar position (r from centre, angle a) for the portal's worn stone rim with a meander band.
def portal_ring(x, y, r, a):
    lit = -math.cos(a + math.pi * 0.75)
    wear = hash01(x, y, 41) < 0.08
    if r > 31.0:
        return None
    if r > 30.0:
        return "K0"
    if r > 28.8:
        return "K6" if lit > 0.3 else ("K5" if lit > -0.4 else "K4")
    if r > 22.2:
        u = int(a / (2 * math.pi) * 168) % 8
        v = int((28.8 - r) / 6.6 * 6)
        k = "K5" if seed.GREEK_KEY[min(v, 5)][u] == "1" else "K2"
        if k == "K5" and lit < -0.5:
            k = "K4"
        if k == "K5" and lit > 0.5:
            k = "K6"
        return "K3" if wear and k != "K2" else k
    if r > 21.0:
        return "K4" if lit < 0 else "K3"
    if r > 20.0:
        return "K0"
    return ""


VORTEX = ["K1", "M0", "V0", "V1", "N1", "F2", "F3", "Q0"]
VORTEX_SOFT = 0.35


# Vortex key at polar position for frame f: spiral arms of pale gold over violet, brightening to the centre.
def portal_vortex(x, y, r, a, f):
    rot = f / PORTAL_FRAMES * 2 * math.pi / PORTAL_ARMS
    s = math.sin(PORTAL_ARMS * (a - rot) + r * 0.36)
    t = 0.12 + 0.36 * (s * 0.5 + 0.5) * min(1.0, r / 6.0) + 0.62 * max(0.0, 1 - r / 17.0) ** 1.5
    t -= 0.16 * max(0.0, (r - 15.0) / 5.0)
    t = max(0.0, min(0.999, t)) * len(VORTEX)
    i = int(t)
    fr = t - i
    if fr > 1 - VORTEX_SOFT and i + 1 < len(VORTEX) and bayer(x, y) < (fr - (1 - VORTEX_SOFT)) / VORTEX_SOFT:
        i += 1
    return VORTEX[i]


# One portal frame as a key grid: stone meander ring around a rotating vortex.
def portal(f):
    out = []
    c = PORTAL_SIZE / 2
    for y in range(PORTAL_SIZE):
        row = []
        for x in range(PORTAL_SIZE):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx) % (2 * math.pi)
            k = portal_ring(x, y, r, a)
            if k == "":
                k = portal_vortex(x, y, r, a, f)
            row.append(k)
        out.append(row)
    return out


SLASH_SPAN = [0.62, 1.0, 0.92]
SLASH_STEPS = [
    ["Q0", "F3", "F2"],
    ["Q0", "Q0", "F3", "F3", "F2", "F1", "F0", "R2"],
    ["F2", "F1", "F0", "R2"],
]


# One slash frame as a key grid: a crescent bulging right of (0, 32); 0 thin arc, 1 full crescent, 2 broken remnant.
def slash(f):
    out = []
    cy = SLASH_H / 2
    steps = SLASH_STEPS[f]
    for y in range(SLASH_H):
        row = []
        for x in range(SLASH_W):
            px, py = x + 0.5, y + 0.5 - cy
            ro = math.hypot(px, py)
            ri = math.hypot(px - SLASH_INNER_C, py) - SLASH_INNER_R
            ang = abs(math.atan2(py, px)) / math.radians(58)
            k = None
            if ro <= SLASH_OUTER and ri >= 0 and px > 0 and ang <= SLASH_SPAN[f]:
                depth = SLASH_OUTER - ro
                thick = depth + ri + 0.01
                t = depth / thick
                if f == 0:
                    t = depth / 3.2
                elif f == 2:
                    t = depth / 5.5
                end = ang / SLASH_SPAN[f]
                t += max(0.0, end - 0.6) * 1.2
                if f == 2 and (value(x, y, 3.0, 9) < 0.36 or t > 1.0):
                    t = 9
                if t < 1.0:
                    j = t * len(steps)
                    i = int(j)
                    if f != 0 and j - i > 0.5 and bayer(x, y) < (j - i - 0.5) * 2:
                        i += 1
                    if i < len(steps):
                        k = steps[i]
            row.append(k)
        out.append(row)
    return out
