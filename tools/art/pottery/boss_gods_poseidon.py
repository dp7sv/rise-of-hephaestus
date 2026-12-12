from PIL import Image

from . import boss_gods_kit as kit
from . import seed

W, H = 112, 136
ANCHOR = (56, 90)

SKIN = "C1"
ROBE = "W0"
WAIST = 62
HEM = 99
HEM_W = 8

HEAD_CALM = [
    "............k...k...k...k..",
    "...........kok.kok.kok.kok.",
    "..........koookoookoookook.",
    ".........kooooooooooooooook",
    "........HHkkkkkkkkkkkkkkk..",
    ".......HHHHHHHHHHccccccck..",
    "......HHHHHHHHHHHcccccccck.",
    ".....HHHHHHHHHHHHcckkkkcck.",
    ".....HHHHHHHHHHHHcckwkkcck.",
    "....HHHHHHHkkHHHHccccccccck",
    "....HHHHHHkcckHHcccccccccck",
    "....HHHHHHkcckHHccccccckkk.",
    "....HHHHHHHkkHHcccccccck...",
    "....HHHHHHHHHHHHHHHHHHHk...",
    "....HHHHHHHHHHHHHHHHHHHHHk.",
    "....HHcHHHHHHkccHHHHHHHHHHk",
    "....HHcHHHHkccccHHHHcHHHHHk",
    ".....HcHHHkccccHHHHHcHHHHk.",
    ".....HHcHHkccccHHHHHcHHHk..",
    "......HcHkcccccHHHHHcHHk...",
    "......HHkccccccHHHcHHHk....",
    ".......kkcccccckHHHHHHk....",
    "........kcccccck.HHHHHk....",
    "........kcccccck..HHHk.....",
    "........kcccccck...Hk......",
    "........kcccccck...........",
]
HEAD_WIND = [
    "............k...k...k...k..",
    "...........kok.kok.kok.kok.",
    "..........koookoookoookook.",
    ".........kooooooooooooooook",
    "......HHHHkkkkkkkkkkkkkkk..",
    "..HHHHHHHHHHHHHHHccccccck..",
    "HHHHHHHHHHHHHHHHHcccccccck.",
    "..HHHHHHHHHHHHHHHcckkkkcck.",
    "......HHHHHHHHHHHcckwkkcck.",
    ".HHHHHHHHHHkkHHHHccccccccck",
    "HHHHHHHHHHkcckHHcccccccccck",
    "...HHHHHHHkcckHHccccccckkk.",
    "......HHHHHkkHHcccccccck...",
    "..HHHHHHHHHHHHHHHHHHHHHk...",
    "HHHHHHHHHHHHHHHHHHHHHHHHHk.",
    "...HHHcHHHHHHkccHHHHHHHHHHk",
    "......cHHHHkccccHHHHcHHHHHk",
    "......cHHHkccccHHHHHcHHHHk.",
    ".......cHHkccccHHHHHcHHHk..",
    ".......cHkcccccHHHHHcHHk...",
    "........kccccccHHHcHHHk....",
    ".......kkcccccckHHHHHHk....",
    "........kcccccck.HHHHHk....",
    "........kcccccck..HHHk.....",
    "........kcccccck...Hk......",
    "........kcccccck...........",
]
HEAD_NECK = (12, 25)

TRIDENT_HEAD = [
    ".k.....kk.....k.",
    "kok...kook...kok",
    "kok...kook...kok",
    "kok...kook...kok",
    "kok...kook...kok",
    "kokkkkkookkkkkok",
    "kooooooooooooook",
    ".kkkkkkookkkkkk.",
    "......kook......",
    ".....kooook.....",
    "......kook......",
]
TRIDENT_MID = 7

FIST = [
    ".kkkkk.",
    "kcccckk",
    "kckkcck",
    "kccccck",
    "kckkcck",
    "kccccck",
    "kckkcck",
    ".kkkkk.",
]

# Wave tiers from the top: (centre x, top y, half width, half height).
WAVE_TIERS = [(57, 103, 30, 6), (54, 113, 24, 5), (50, 120, 17, 5), (46, 126, 10, 4)]


# Paint a char grid onto img at (x, y).
def stamp(img, rows, x, y):
    kit.put(img, kit.grid(rows), x, y)


# Mask of a polygon on the frame.
def poly(pts):
    return kit.mpoly(kit.mask(W, H), pts)


# Mask of a thick polyline on the frame.
def line(pts, width=1):
    return kit.mline(kit.mask(W, H), pts, width)


# Mask of rows y0..y1 inclusive.
def rows(y0, y1):
    return poly([(0, y0), (W, y0), (W, y1), (0, y1)]) if y1 > y0 else line([(0, y0), (W, y0)])


# Straight trident from butt to tip with a 2 px gold shaft; the head follows the main direction.
def trident(img, butt, tip):
    m = line([butt, tip], 2)
    kit.part(img, m, "F0")
    head = kit.grid(TRIDENT_HEAD)
    dx, dy = tip[0] - butt[0], tip[1] - butt[1]
    if abs(dx) > abs(dy):
        head = head.transpose(Image.Transpose.ROTATE_270 if dx > 0 else Image.Transpose.ROTATE_90)
        x = tip[0] - head.width + 1 if dx > 0 else tip[0]
        kit.put(img, head, x, tip[1] - TRIDENT_MID)
    else:
        kit.put(img, head, tip[0] - TRIDENT_MID, tip[1])


# Fist round a shaft at (cx, cy): vertical shaft, or horizontal when turned.
def fist(img, cx, cy, turned=False):
    g = kit.grid(FIST)
    if turned:
        g = g.transpose(Image.Transpose.ROTATE_90)
    kit.put(img, g, cx - g.width // 2, cy - g.height // 2)


# Clay arm through shoulder, elbow and wrist.
def arm(img, sh, el, wr):
    m = line([sh, el], 7)
    kit.mline(m, [el, wr], 5)
    kit.part(img, m, SKIN)


# The water below the hem: lens-shaped tiers of running wave scroll, narrowing and trailing back,
# sea fills with slip or K0 crests; phase rolls the scrolls and sway shifts the tiers.
def waves(img, phase, sway=0):
    for i, (cx, y0, hw, hh) in reversed(list(enumerate(WAVE_TIERS))):
        cx += sway * (1 if i % 2 else -1)
        m = kit.mellipse(kit.mask(W, H), cx, y0 + hh, hw, hh)
        kit.part(img, m, "S1" if i % 2 else "S2")
        crest = "W0" if i % 2 else "K0"
        kit.band(img, m, seed.WAVE, crest, ox=phase + 5 * i - cx, oy=-(y0 + hh - 3))


# Long skirt from the waist to the hem: slip with K0 folds, red and sea hem band; sweep moves the hem back.
def skirt(img, sweep=0, lean=0):
    m = poly([(48 + lean, WAIST), (72 + lean, WAIST), (78, 84), (84 + sweep // 2, HEM + HEM_W),
              (28 + sweep, HEM + HEM_W), (36 + sweep // 2, 84)])
    kit.part(img, m, ROBE)
    for xw, xh in ((54, 40), (59, 50), (64, 61), (68, 71), (72, 79)):
        kit.fill(img, kit.both(line([(xw + lean, WAIST + 4), (xh + sweep * (80 - xh) // 60, HEM)]), m), "K0")
    kit.fill(img, kit.both(m, rows(HEM, HEM)), "K0")
    kit.fill(img, kit.both(m, rows(HEM + 1, HEM + 2)), "R1")
    kit.band(img, kit.both(m, rows(HEM + 1, HEM + 2)), ["X..", "..."], "K0")
    kit.fill(img, kit.both(m, rows(HEM + 3, HEM + 3)), "K0")
    sea = kit.both(m, rows(HEM + 4, HEM + HEM_W))
    kit.fill(img, sea, "S2")
    kit.band(img, sea, ["XX..", "X..X", "XXXX"], "K0", oy=-(HEM + 4))


# Torso: bare clay chest, a little three-quarter, with K0 muscle lines.
def torso(img, o):
    x, y = o
    m = poly([(x - 14, y + 4), (x - 10, y), (x + 10, y), (x + 15, y + 4), (x + 15, y + 13),
              (x + 12, y + 24), (x - 10, y + 24), (x - 14, y + 12)])
    kit.part(img, m, SKIN)
    kit.fill(img, line([(x + 1, y + 9), (x + 4, y + 11), (x + 9, y + 11), (x + 13, y + 8)]), "K0")
    kit.fill(img, line([(x + 2, y + 13), (x + 2, y + 21)]), "K0")
    kit.fill(img, line([(x + 5, y + 16), (x + 10, y + 16)]), "K0")
    kit.fill(img, line([(x + 5, y + 19), (x + 10, y + 19)]), "K0")


# Himation over the back shoulder: a diagonal band across the chest to the front hip, and a hanging fall
# down the back with stacked zigzag folds and a red edge; fly streams the fall out behind.
def mantle(img, o, fly=False):
    x, y = o
    band = poly([(x - 16, y + 2), (x - 9, y - 2), (x - 4, y - 1), (x + 14, y + 19), (x + 14, y + 27),
                 (x + 7, y + 27), (x - 15, y + 12)])
    if fly:
        fall = poly([(x - 15, y + 1), (x - 26, y - 3), (x - 38, y - 7), (x - 49, y - 5), (x - 44, y),
                     (x - 51, y + 4), (x - 43, y + 8), (x - 48, y + 13), (x - 37, y + 14), (x - 39, y + 20),
                     (x - 27, y + 18), (x - 14, y + 16)])
    else:
        fall = poly([(x - 16, y + 2), (x - 20, y + 14), (x - 23, y + 30), (x - 26, y + 42), (x - 21, y + 40),
                     (x - 22, y + 46), (x - 16, y + 42), (x - 16, y + 48), (x - 11, y + 40), (x - 10, y + 22)])
    kit.part(img, fall, ROBE)
    kit.fill(img, kit.inner(fall), "R1")
    if fly:
        for ex, ey in ((-44, -2), (-44, 6), (-41, 12), (-33, 16)):
            kit.fill(img, kit.both(line([(x - 16, y + 8), (x + ex, y + ey)]), fall), "K0")
    else:
        for k in range(3):
            kit.fill(img, kit.both(line([(x - 13 - 3 * k, y + 8), (x - 15 - 3 * k, y + 44)]), fall), "K0")
    kit.part(img, band, ROBE)
    for k in range(3):
        kit.fill(img, kit.both(line([(x - 11 + 4 * k, y + 2 + k), (x + 4 + 4 * k, y + 24)]), band), "K0")


# Pose table: neck point, lean of the skirt top, hem sweep, arms (shoulder, elbow, wrist) and trident.
POSES = {
    "idle": dict(neck=(61, 38), head=HEAD_CALM, lean=1, sweep=-2,
                 front=((73, 43), (81, 56), (89, 51)), back=None,
                 trident=((90, 122), (90, 2)), grip=[((90, 51), False)]),
    "wind": dict(neck=(56, 39), head=HEAD_CALM, lean=-2, sweep=4,
                 front=((68, 44), (60, 58), (68, 50)), back=None,
                 trident=((12, 50), (90, 50)), grip=[((69, 50), True)]),
    "thrust": dict(neck=(66, 41), head=HEAD_CALM, lean=4, sweep=-8,
                   front=((78, 46), (89, 48), (98, 48)), back=None,
                   trident=((46, 48), (111, 48)), grip=[((99, 48), True)]),
    "storm": dict(neck=(60, 40), head=HEAD_WIND, lean=0, sweep=-6,
                  front=((72, 44), (82, 28), (78, 12)), back=((48, 44), (38, 28), (44, 12)),
                  trident=((14, 10), (106, 10)), grip=[((44, 10), True), ((78, 10), True)]),
}


# One Poseidon frame from a pose; dy lifts the upper body and phase shifts the waves.
def frame(pose, dy=0, phase=0):
    p = POSES[pose]
    img = kit.new(W, H)
    nx, ny = p["neck"]
    ny += dy
    storm = pose == "storm"
    if p["back"]:
        sh, el, wr = p["back"]
        arm(img, (sh[0], sh[1] + dy), el, wr)
    waves(img, phase, 1 if phase else 0)
    skirt(img, p["sweep"], p["lean"])
    torso(img, (nx, ny + 1))
    mantle(img, (nx, ny + 1), fly=storm)
    stamp(img, p["head"], nx - HEAD_NECK[0], ny - HEAD_NECK[1])
    sh, el, wr = p["front"]
    if storm:
        trident(img, *p["trident"])
    arm(img, (sh[0], sh[1] + dy), (el[0], el[1] + dy), (wr[0], wr[1] + dy))
    if not storm:
        (bx, by), (tx, ty) = p["trident"]
        trident(img, (bx, by + dy), (tx, ty + dy))
    for (gx, gy), turned in p["grip"]:
        fist(img, gx, gy + (0 if storm else dy), turned)
    return kit.finish(img)


# All Poseidon sprites: name -> frames.
def sprites():
    return {
        "poseidon.idle": [frame("idle"), frame("idle", -1, 4)],
        "poseidon.cast": [frame("wind"), frame("thrust")],
        "poseidon.storm": [frame("storm")],
    }
