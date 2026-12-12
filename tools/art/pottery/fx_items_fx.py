import math

from PIL import Image, ImageDraw

from . import style
from .palette import rgba

ORB_SIZE = 16
ORB_RADII = (5.0, 5.8)
ORB_CORE = (2.0, 2.6)
SHADOW_W, SHADOW_H = 48, 20
LIGHT_SIZE = 128
LIGHT_STEPS = ((14, 255), (26, 190), (40, 120), (54, 60), (62, 24))
PORTAL_SIZE = 64
PORTAL_FRAMES = 8
PORTAL_ARMS = 3
PORTAL_TONGUES = 24
PORTAL_R = {"outer": 31.0, "slip": 29.6, "band": 28.4, "inner": 22.6, "slip2": 21.6, "void": 20.4}
ARM_TWIST = 0.30
ARM_WIDTH = 0.42
CENTRE_R = 3.2
SLASH_W, SLASH_H = 48, 64
SLASH_OUTER = 38.0
SLASH_INNER = ((-16.0, 51.0), (-38.0, 67.0), (-30.0, 63.0))
SLASH_SPAN = (48, 64, 60)
SLASH_GAPS = (0.0, 0.0, 0.1)
SLASH_SHARDS = 5
SLASH_RULE = (0, 3, 0)


# Neutral orb grid of greys for the engine to tint: dark rim, grey body, white core (big is the pulse frame).
def orb(big, greys):
    white, light, dark = greys
    img = Image.new("RGBA", (ORB_SIZE, ORB_SIZE), (0, 0, 0, 0))
    r, core = ORB_RADII[big], ORB_CORE[big]
    c = ORB_SIZE / 2
    for y in range(ORB_SIZE):
        for x in range(ORB_SIZE):
            d = math.hypot(x + 0.5 - c, y + 0.5 - c)
            if d > r:
                continue
            col = dark if d > r - 1.2 else white if d <= core else light
            img.putpixel((x, y), col + (255,))
    return img


# Flat opaque K1 ellipse for the engine to fade and stretch.
def shadow():
    img = style.canvas(SHADOW_W, SHADOW_H)
    ImageDraw.Draw(img).ellipse([0, 1, SHADOW_W - 1, SHADOW_H - 2], fill=rgba("K1"))
    return img


# White radial light in hard rings of falling alpha.
def light(white):
    img = Image.new("RGBA", (LIGHT_SIZE, LIGHT_SIZE), (0, 0, 0, 0))
    c = LIGHT_SIZE / 2
    for y in range(LIGHT_SIZE):
        for x in range(LIGHT_SIZE):
            d = math.hypot(x + 0.5 - c, y + 0.5 - c)
            a = next((a for r, a in LIGHT_STEPS if d <= r), 0)
            if a:
                img.putpixel((x, y), tuple(white) + (a,))
    return img


# Key of the portal rim at radius r, angle a, frame f: K0 and slip rules around a turning band of clay tongues.
def portal_rim(r, a, f):
    R = PORTAL_R
    if r > R["outer"]:
        return None
    if r > R["slip"] or R["inner"] >= r > R["slip2"]:
        return "K0"
    if r > R["band"] or R["slip2"] >= r > R["void"]:
        return "W0"
    if r > R["inner"]:
        u = (a / (2 * math.pi) * PORTAL_TONGUES + f / PORTAL_FRAMES) % 1.0
        depth = (R["band"] - r) / (R["band"] - R["inner"])
        tongue = u < 0.62 and (depth < 0.72 or abs(u - 0.31) < 0.31 * (1 - (depth - 0.72) / 0.28 * 0.8))
        return "K0" if tongue else "C1"
    return ""


# Key of the swirling centre: flat spiral arms of one flame ramp, ruled in K0, turning against the rim.
def portal_vortex(r, a, f, dark, light):
    if r < CENTRE_R:
        return "W0"
    rot = f / PORTAL_FRAMES * 2 * math.pi / PORTAL_ARMS
    s = (PORTAL_ARMS * (a + rot) - r * ARM_TWIST) / (2 * math.pi) % 1.0
    if s < ARM_WIDTH:
        return light
    if s < ARM_WIDTH + 0.08:
        return "K0"
    return dark


# One portal frame: a soul-fire spiral inside a turning tongue band.
def portal(f, dark="M0", light="M1"):
    img = style.canvas(PORTAL_SIZE, PORTAL_SIZE)
    c = PORTAL_SIZE / 2
    for y in range(PORTAL_SIZE):
        for x in range(PORTAL_SIZE):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx) % (2 * math.pi)
            k = portal_rim(r, a, f)
            if k == "":
                k = portal_vortex(r, a, f, dark, light)
            if k:
                style.px(img, x, y, k)
    return img


# One slash frame: a slip crescent bulging right from (0, 32) with a K0 edge; 0 thin, 1 full, 2 broken in shards.
def slash(f):
    img = style.canvas(SLASH_W, SLASH_H)
    cy = SLASH_H / 2
    (icx, ir) = SLASH_INNER[f]
    span = math.radians(SLASH_SPAN[f])
    for y in range(SLASH_H):
        for x in range(1, SLASH_W - 1):
            px_, py = x + 0.5, y + 0.5 - cy
            ang = math.atan2(py, px_)
            if abs(ang) > span or math.hypot(px_, py) > SLASH_OUTER or math.hypot(px_ - icx, py) < ir:
                continue
            if SLASH_GAPS[f]:
                u = (ang + span) / (2 * span) * SLASH_SHARDS % 1.0
                if u < SLASH_GAPS[f] * SLASH_SHARDS / 2:
                    continue
            rule = SLASH_RULE[f] and abs(SLASH_OUTER - SLASH_RULE[f] - math.hypot(px_, py)) < 0.5
            style.px(img, x, y, "K0" if rule and abs(ang) < span * 0.8 else "W0")
    return style.contour(img)
