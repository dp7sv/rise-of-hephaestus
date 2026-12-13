from hhart.atlas import Sheet

from . import boss_ares_kit as kit
from .boss_ares_grids import GORGON, HELMET, HELMET_SIZE

W, H = 112, 136
ANCHOR = (56, 90)
IDLE_FPS = 3
WALK_FPS = 6
RUSH_FPS = 6
STUNNED_FPS = 3
STEM = "boss_ares"

GROUND = 127
HIP = (52, 90)
WAIST = 87
SHOULDER_Y = 56
FAR_SHOULDER = (56, 62)
HIP_SPREAD = 5
HELMET_AT = (45, 33)
NECK = (52, 51, 7, 8)
BELT_Y = 82
YOKE_Y = 63
THIGH_W = 9
SHIN_W = 7
UPPER_ARM_W = 6
FOREARM_W = 5
SLEEVE = 0.45
HAND_R = 3
SHAFT_W = 2
HEAD_LEN = 15
HEAD_HALF = 3.5
SHIELD_R = 20
RIM_W = 3
SKIN, FAR_SKIN = "C1", "C0"
BRONZE, FAR_BRONZE = "C2", "C1"

TORSO = [(43, 58), (52, 56), (60, 57), (65, 61), (67, 68), (66, 75), (63, 81), (64, 84), (66, 87),
         (38, 87), (40, 83), (38, 76), (38, 68), (40, 62)]
SKIRT = [(39, 87), (65, 87), (68, 98), (36, 98)]
CREST = [(15, 1), (17, -4), (15, -10), (8, -13), (0, -12), (-6, -8), (-10, -1), (-12, 8), (-9, 11), (-5, 4),
         (-1, 1), (5, 1)]
CLOAKS = {
    "hang": [(44, 57), (40, 59), (34, 70), (31, 85), (28, 99), (32, 102), (36, 98), (40, 103), (44, 95)],
    "sway": [(44, 57), (40, 59), (32, 70), (28, 85), (24, 98), (28, 101), (33, 97), (37, 102), (43, 95)],
    "stream": [(44, 57), (38, 58), (26, 60), (11, 62), (4, 69), (14, 71), (8, 78), (22, 77), (31, 82),
               (42, 77)],
}
SKIRT_STRIPS = ["X..", "X..", "X..", "X..", "X..", "XXX", ".X.", ".X.", ".X.", ".X.", ".X."]
RIM_DOTS = ["X.", ".."]
CHECK = ["XX..", "..XX"]


# The round shield, face on: bronze rim with a dot row, slip field and the gorgoneion blazon.
def shield_img():
    size = 2 * SHIELD_R + 3
    c = size // 2
    img = kit.new(size, size)
    disc = lambda r: kit.mellipse(kit.mask(size, size), c, c, r, r)
    kit.part(img, disc(SHIELD_R), BRONZE)
    kit.band(img, kit.minus(disc(SHIELD_R - 1), disc(SHIELD_R - 2)), RIM_DOTS, "K0")
    kit.part(img, disc(SHIELD_R - RIM_W - 1), "W0")
    g = kit.grid(GORGON)
    kit.put(img, g, c - g.width // 2, c - g.height // 2)
    return img


SHIELD = shield_img()
HELM_PAD = 12


# The helmet with its crest, as one image with the helmet grid at (HELM_PAD, HELM_PAD).
def helmet_img():
    img = kit.new(HELMET_SIZE[0] + 2 * HELM_PAD, HELMET_SIZE[1] + 2 * HELM_PAD)
    crest = kit.mpoly(kit.mask(*img.size), [(x + HELM_PAD, y + HELM_PAD) for x, y in CREST])
    kit.part(img, crest, "R1")
    core = kit.minus(crest, kit.inner(crest))
    kit.fill(img, kit.inner(core), "K0")
    kit.put(img, kit.grid(HELMET), HELM_PAD, HELM_PAD)
    return img


HELM = helmet_img()


# Paste the helmet with its top left at (x, y), tilted by tilt degrees about its centre.
def helmet(img, x, y, tilt=0):
    h = HELM
    if tilt:
        h = kit.rotate(h, tilt, HELM_PAD + HELMET_SIZE[0] / 2, HELM_PAD + HELMET_SIZE[1] / 2)
    kit.put(img, h, x - HELM_PAD, y - HELM_PAD)


# A leg from hip to knee to ankle with a bare foot pointing right; far legs take the darker tones.
def leg(img, hip, knee, ankle, far=False):
    skin, bronze = (FAR_SKIN, FAR_BRONZE) if far else (SKIN, BRONZE)
    ax, ay = ankle
    foot = kit.mpoly(kit.mask(W, H), [(ax - 3, ay - 1), (ax + 2, ay), (ax + 8, GROUND - 1), (ax + 8, GROUND),
                                      (ax - 3, GROUND)])
    kit.part(img, foot, skin)
    shin = kit.mline(kit.mask(W, H), [knee, (ax, ay - 1)], SHIN_W)
    kit.part(img, shin, bronze)
    u, n = kit.axis(knee, ankle)
    kit.line(img, [kit.at(knee, u, n, 5, 2), kit.at(knee, u, n, 12, 1)], "K0", shin)
    thigh = kit.mline(kit.mask(W, H), [hip, knee], THIGH_W)
    kit.part(img, thigh, skin)
    u, n = kit.axis(hip, knee)
    kit.line(img, [kit.at(hip, u, n, 6, -1), kit.at(hip, u, n, 13, -2)], "K0", thigh)


# An arm through the given joints, a red chiton sleeve at the shoulder and a fist at the end.
def arm(img, pts, key=SKIN):
    m = kit.mline(kit.mask(W, H), pts[:2], UPPER_ARM_W)
    kit.mline(m, pts[1:], FOREARM_W)
    kit.part(img, m, key)
    (x0, y0), (x1, y1) = pts[:2]
    sleeve = kit.mline(kit.mask(W, H), [(x0, y0), (x0 + (x1 - x0) * SLEEVE, y0 + (y1 - y0) * SLEEVE)],
                       UPPER_ARM_W + 1)
    kit.part(img, sleeve, "R1")
    fist(img, pts[-1], key)


# A fist at p.
def fist(img, p, key=SKIN):
    kit.part(img, kit.mellipse(kit.mask(W, H), p[0], p[1], HAND_R, HAND_R), key)


# The spear from butt to tip: ash shaft, leaf-shaped bronze head with a midrib, bronze butt spike.
def spear(img, butt, tip):
    u, n = kit.axis(butt, tip)
    neck = kit.at(tip, u, n, -HEAD_LEN)
    shaft = kit.mline(kit.mask(W, H), [kit.at(butt, u, n, 3), neck], SHAFT_W)
    kit.part(img, shaft, "W1")
    spike = kit.mline(kit.mask(W, H), [butt, kit.at(butt, u, n, 4)], SHAFT_W)
    kit.part(img, spike, BRONZE)
    head = kit.mpoly(kit.mask(W, H), [neck, kit.at(neck, u, n, 5, HEAD_HALF), tip])
    kit.mpoly(head, [neck, kit.at(neck, u, n, 5, -HEAD_HALF), tip])
    kit.part(img, head, BRONZE)
    kit.line(img, [kit.at(neck, u, n, 2), kit.at(tip, u, n, -2)], "K0", head)


# A base point at height y moved by the hip offset, plus the lean scaled from none at the waist to full at the shoulders.
def shifted(p, off, lean):
    t = max(0.0, min(1.0, (WAIST - p[1]) / (WAIST - SHOULDER_Y)))
    return (p[0] + off[0] + lean * t, p[1] + off[1])


# The cloak hanging from the back shoulder, with fold lines fanning from the neck.
def cloak(img, shape, off, lean):
    pts = [shifted(p, off, lean) if i < 2 else (p[0] + off[0] + lean * 0.5, p[1] + off[1])
           for i, p in enumerate(CLOAKS[shape])]
    m = kit.mpoly(kit.mask(W, H), pts)
    kit.part(img, m, "R1")
    top = pts[0]
    for p in pts[3:-2:2]:
        kit.line(img, [top, ((top[0] + 2 * p[0]) / 3, (top[1] + 2 * p[1]) / 3)], "K0", kit.minus(m, kit.inner(m)))


# The linen corselet with red shoulder yoke, check band and belt, the neck, and the pteryges below.
def body(img, off, lean):
    s = lambda x, y: shifted((x, y), off, lean)
    skirt = kit.mpoly(kit.mask(W, H), [(x + off[0], y + off[1]) for x, y in SKIRT])
    kit.part(img, skirt, "W0")
    kit.band(img, skirt, SKIRT_STRIPS, "K0", ox=-round(off[0]), oy=-(WAIST + 1 + round(off[1])))
    nx, ny, nw, nh = NECK
    kit.part(img, kit.mpoly(kit.mask(W, H), [s(nx, ny), s(nx + nw, ny), s(nx + nw, ny + nh), s(nx, ny + nh)]), SKIN)
    torso = kit.mpoly(kit.mask(W, H), [s(x, y) for x, y in TORSO])
    kit.part(img, torso, "W0")
    belt = kit.both(torso, kit.mpoly(kit.mask(W, H), [s(30, BELT_Y), s(80, BELT_Y), s(80, BELT_Y + 2),
                                                       s(30, BELT_Y + 2)]))
    kit.fill(img, belt, "R1")
    for y in (BELT_Y - 1, BELT_Y + 3):
        kit.line(img, [s(30, y), s(80, y)], "K0", torso)
    yoke = kit.both(torso, kit.mpoly(kit.mask(W, H), [s(30, 50), s(80, 50), s(80, YOKE_Y + 1), s(56, YOKE_Y + 2),
                                                       s(30, YOKE_Y)]))
    kit.fill(img, yoke, "R1")
    kit.line(img, [s(38, YOKE_Y + 1), s(56, YOKE_Y + 3), s(70, YOKE_Y + 2)], "K0", torso)
    kit.band(img, kit.both(torso, kit.mpoly(kit.mask(W, H), [s(30, BELT_Y - 5), s(80, BELT_Y - 5),
                                                              s(80, BELT_Y - 3), s(30, BELT_Y - 3)])),
             CHECK, "K0", ox=-round(off[0] + lean * 0.2))
    kit.line(img, [s(41, YOKE_Y + 4), s(42, BELT_Y - 7)], "K0", torso)
    kit.line(img, [s(48, YOKE_Y + 6), s(49, BELT_Y - 7)], "K0", torso)
    cx, cy = s(57, YOKE_Y + 9)
    kit.line(img, [(cx - 1, cy), (cx + 1, cy)], "K0")
    kit.line(img, [(cx, cy - 1), (cx, cy + 1)], "K0")


# One frame of Ares from a pose dict.
def figure(p):
    img = kit.new(W, H)
    hx0, hy0 = p["hip"]
    off = (hx0 - HIP[0], hy0 - HIP[1])
    lean = p.get("lean", 0)
    cloak(img, p.get("cloak", "hang"), off, lean)
    leg(img, (hx0 - HIP_SPREAD, hy0 + 3), *p["far"], far=True)
    if "spear_back" in p:
        spear(img, *p["spear_back"])
    body(img, off, lean)
    leg(img, (hx0 + HIP_SPREAD, hy0 + 3), *p["near"])
    hx, hy = shifted(HELMET_AT, off, lean)
    dx, dy, tilt = p.get("helm", (0, 0, 0))
    helmet(img, hx + dx, hy + dy, tilt)
    if "arm" in p:
        arm(img, [shifted(FAR_SHOULDER, off, lean)] + p["arm"])
    if "shield" in p:
        sx, sy = p["shield"]
        kit.put(img, SHIELD, sx - SHIELD.width // 2, sy - SHIELD.height // 2)
    if "spear" in p:
        spear(img, *p["spear"])
        if "arm" in p:
            fist(img, p["arm"][-1])
    return kit.finish(img)


IDLE = [
    dict(hip=(52, 90), near=((61, 108), (63, 123)), far=((45, 108), (42, 123)), shield=(71, 79),
         arm=[(68, 84), (93, 79)], spear=((93, 126), (93, 8))),
    dict(hip=(52, 91), lean=-1, near=((61, 108), (63, 123)), far=((45, 109), (42, 123)), shield=(70, 80),
         arm=[(67, 85), (92, 80)], spear=((92, 126), (92, 9))),
]

WALK = [
    dict(hip=(52, 91), cloak="sway", near=((64, 107), (69, 123)), far=((44, 108), (36, 123)), shield=(72, 80),
         arm=[(69, 84), (93, 79)], spear=((93, 124), (93, 8))),
    dict(hip=(53, 89), cloak="sway", near=((55, 106), (54, 123)), far=((59, 102), (51, 115)), shield=(73, 78),
         arm=[(70, 82), (94, 77)], spear=((94, 122), (94, 6))),
    dict(hip=(52, 91), cloak="sway", near=((45, 108), (37, 123)), far=((62, 107), (67, 123)), shield=(72, 80),
         arm=[(69, 84), (93, 79)], spear=((93, 124), (93, 8))),
    dict(hip=(53, 89), cloak="sway", near=((61, 103), (54, 116)), far=((52, 106), (52, 123)), shield=(73, 78),
         arm=[(70, 82), (94, 77)], spear=((94, 122), (94, 6))),
]

THRUST = [
    dict(hip=(47, 91), lean=-5, near=((63, 108), (68, 123)), far=((39, 108), (32, 123)), shield=(70, 86),
         arm=[(36, 68), (26, 62)], spear=((0, 62), (80, 62))),
    dict(hip=(60, 92), lean=9, near=((76, 106), (78, 123)), far=((50, 109), (35, 123)), shield=(60, 93),
         arm=[(83, 65), (94, 65)], spear=((50, 65), (111, 65))),
]

RUSH = [
    dict(hip=(50, 98), lean=7, cloak="stream", near=((65, 108), (63, 123)), far=((40, 110), (38, 123)),
         spear_back=((88, 118), (88, 18)), shield=(74, 84)),
    dict(hip=(55, 96), lean=13, cloak="stream", near=((74, 108), (74, 123)), far=((42, 111), (26, 123)),
         spear_back=((95, 116), (99, 16)), shield=(84, 82)),
]

THROW = [
    dict(hip=(47, 91), lean=-5, near=((63, 108), (68, 123)), far=((39, 108), (32, 123)), shield=(70, 84),
         arm=[(38, 52), (34, 38)], spear=((2, 48), (94, 22))),
    dict(hip=(60, 92), lean=9, near=((75, 106), (77, 123)), far=((49, 109), (37, 123)), shield=(58, 90),
         arm=[(80, 68), (94, 76)]),
]

STUNNED = [
    dict(hip=(48, 93), lean=-11, near=((54, 110), (50, 119)), far=((43, 109), (41, 123)), helm=(-2, 2, -24),
         arm=[(60, 74), (75, 79)], spear=((58, 63), (108, 102)), shield=(64, 108)),
    dict(hip=(50, 94), lean=-6, near=((57, 111), (58, 123)), far=((43, 110), (40, 123)), helm=(-1, 2, -14),
         arm=[(63, 75), (78, 80)], spear=((61, 64), (109, 102)), shield=(65, 109)),
]


# Every Ares sprite as name -> (poses, fps).
def sprites():
    return {
        "ares.idle": (IDLE, IDLE_FPS), "ares.walk": (WALK, WALK_FPS), "ares.thrust": (THRUST, 0),
        "ares.rush": (RUSH, RUSH_FPS), "ares.throw": (THROW, 0), "ares.stunned": (STUNNED, STUNNED_FPS),
    }


# Ares sprites into the boss_ares sheet.
def build(out_dir):
    sheet = Sheet()
    for name, (poses, rate) in sprites().items():
        frames = [kit.checked(figure(p), f"{name}[{i}]") for i, p in enumerate(poses)]
        sheet.add(name, frames, ANCHOR, rate)
    sheet.save(out_dir, STEM)
