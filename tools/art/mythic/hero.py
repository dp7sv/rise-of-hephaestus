import math

from hhart.atlas import Sheet

from . import hero_back as B
from . import hero_hermes
from . import hero_front as F
from . import hero_side as S
from . import hero_kit as K
from .hero_kit import Part

CELL = 48
DEAD_GROUND = 37
DEAD_SWORD = (25, 40)
WALK_FPS = 9
SPARK_R = 3
IDLE_FPS = 3
SPARK = """
...n...
...y...
..yoy..
nyoooyn
..yoy..
...y...
...n...
"""


# Sword part: grip in the hand at (hx, hy), blade of the given length along direction (dx, dy).
def sword(hx, hy, dx, dy, length=13):
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    ox, oy = (-1, 0) if abs(uy) > abs(ux) else (0, -1)
    grid = [[None] * CELL for _ in range(CELL)]

    def put(t, key, off=0):
        x = round(hx + ux * t) + ox * off
        y = round(hy + uy * t) + oy * off
        if 0 <= x < CELL and 0 <= y < CELL:
            grid[y][x] = key
    put(-2, "F2")
    put(-1, "B0")
    put(0, "B0")
    for off in (-1, 0, 1, 2):
        put(1, "B2" if off <= 0 else "B1", off)
    for t in range(2, length + 1):
        put(t, "K6")
        if t < length:
            put(t, "K8", 1)
    if length >= 8:
        put(length - 4, "K7", -1)
    return Part(grid, 0, 0)


# White-gold spark overlaid centred on (x, y), after the outline so it reads as light.
def spark(px, x, y):
    return K.overlay(px, SPARK, x - SPARK_R, y - SPARK_R)


# Front-facing frames (down): idle 2, walk 4, cast 2, slash 2.
def front():
    p = F.parts()

    def body(dy=0, legs=(0, 0), arms=(0, 0), arm_l=None, arm_r=None, extra=()):
        al = arm_l if arm_l is not None else p["arm_l"].at(0, dy + arms[0])
        ar = arm_r if arm_r is not None else p["arm_r"].at(0, dy + arms[1])
        return [p["leg_l"].at(0, legs[0]), p["leg_r"].at(0, legs[1]), p["torso"].at(0, dy),
                p["head"].at(0, dy), *extra, al, ar]
    idle = [body(), body(1)]
    walk = [body(0, (0, -2), (-1, 1)), body(-1, (0, -1)), body(0, (-2, 0), (1, -1)), body(-1, (-1, 0))]
    cast0 = body(arm_l=Part(F.ARM_CAST_BACK, 10, 15))
    cast1 = body(arm_l=Part(F.ARM_REACH, 14, 19))
    slash0 = body(arm_l=Part(F.ARM_RAISE, 12, 10), extra=[sword(14, 10, 0, -1, 10)])
    slash1 = body(arm_l=Part(F.ARM_SWING, 14, 19), extra=[sword(21, 28, 1, 1, 12)])
    return {
        "idle": [K.figure(f) for f in idle],
        "walk": [K.figure(f) for f in walk],
        "cast": [K.figure(cast0), spark(K.figure(cast1), 20, 31)],
        "slash": [K.figure(slash0), K.figure(slash1)],
    }


# Right-profile frames (side): idle 2, walk 4, cast 2, slash 2.
def side():
    P = S.pose
    idle = [P(), P(breath=1)]
    walk = [P("fwd", "back", "back", "fwd"), P("stand", "lift", "hang", "hang", dy=-1),
            P("back", "fwd", "fwd", "back"), P("lift", "stand", "hang", "hang", dy=-1)]

    def stance(arm_part, extra=()):
        return P("fwd", "back")[:-1] + list(extra) + [arm_part]
    cast0 = stance(Part(S.ARM_DRAWN, 15, 19))
    cast1 = stance(Part(S.ARM_THRUST, 21, 19))
    slash0 = stance(Part(S.ARM_UP, 15, 7), [sword(16, 7, -3, -1, 11)])
    slash1 = stance(Part(S.ARM_THRUST, 21, 19), [sword(35, 21, 1, 0, 11)])
    return {
        "idle": [K.figure(f) for f in idle],
        "walk": [K.figure(f) for f in walk],
        "cast": [K.figure(cast0), spark(K.figure(cast1), 38, 21)],
        "slash": [K.figure(slash0), K.figure(slash1)],
    }


# Back-facing frames (up): idle 2, walk 4, cast 2, slash 2.
def back():
    p = B.parts()

    def body(dy=0, legs=(0, 0), arms=(0, 0), arm_l=None, arm_r=None, extra=()):
        al = arm_l if arm_l is not None else p["arm_l"].at(0, dy + arms[0])
        ar = arm_r if arm_r is not None else p["arm_r"].at(0, dy + arms[1])
        return [p["leg_l"].at(0, legs[0]), p["leg_r"].at(0, legs[1]), p["torso"].at(0, dy),
                p["sheath"].at(0, dy), p["head"].at(0, dy), *extra, al, ar]
    idle = [body(), body(1)]
    walk = [body(0, (0, -2), (-1, 1)), body(-1, (0, -1)), body(0, (-2, 0), (1, -1)), body(-1, (-1, 0))]
    cast0 = body(arm_r=Part(F.ARM_CAST_BACK, 10, 15).mirror(CELL))
    cast1 = body(arm_r=Part(F.ARM_RAISE, 12, 8).mirror(CELL))
    slash0 = body(arm_r=Part(F.ARM_SWING, 14, 19).mirror(CELL).at(4, 0), extra=[sword(31, 28, 1, 1, 10)])
    slash1 = body(arm_r=Part(F.ARM_RAISE, 12, 8).mirror(CELL), extra=[sword(33, 8, 0, -1, 8)])
    return {
        "idle": [K.figure(f) for f in idle],
        "walk": [K.figure(f) for f in walk],
        "cast": [K.figure(cast0), spark(K.figure(cast1), 33, 7)],
        "slash": [K.figure(slash0), K.figure(slash1)],
    }


# Kneeling on one knee in profile, head bowed, a hand on the pommel of the sword planted point down.
def kneel():
    d = 6
    parts = [S.arm("hang", True).at(0, d), Part(S.LEG_KNEEL_FAR, 14, 34, group="legs"),
             Part(S.LEG_KNEEL_NEAR, 22, 31, group="legs"), Part(S.TORSO, *S.TORSO_XY).at(1, d),
             Part(S.HEAD_BOW, *S.HEAD_XY).at(2, d + 2), sword(34, 27, 0, 1, 12),
             Part(S.ARM_THRUST, 21, 19).at(1, d)]
    return K.figure(parts)


# Lying dead: the profile figure transposed (head to the left, face to the viewer), sword dropped beside him.
def dead():
    parts = S.pose("back", "fwd", "fwd", "back")
    parts[-2] = Part(S.HEAD_DEAD, *S.HEAD_XY, sep=False)
    px = K.figure(parts, rim=False, outline=False)
    rot = [[px[x][y] for x in range(CELL)] for y in range(CELL)]
    box = [(x, y) for y in range(CELL) for x in range(CELL) if rot[y][x]]
    x0, x1 = min(x for x, _ in box), max(x for x, _ in box)
    y1 = max(y for _, y in box)
    dx, dy = 24 - (x0 + x1 + 1) // 2, DEAD_GROUND - y1
    g = [[None] * CELL for _ in range(CELL)]
    for x, y in box:
        if 0 <= x + dx < CELL and 0 <= y + dy < CELL:
            g[y + dy][x + dx] = rot[y][x]
    return K.figure([Part(g, 0, 0, sep=False), sword(*DEAD_SWORD, 1, 0, 11)])


# Item get: facing down, both arms straight up, beaming.
def itemget():
    p = F.parts()
    raise_l = Part(F.ARM_V, 10, 8)
    raise_r = Part(F.ARM_V, 10, 8).mirror(CELL)
    parts = [p["leg_l"], p["leg_r"], p["torso"], Part(F.HEAD_JOY, *F.HEAD_XY), raise_l, raise_r]
    return K.figure(parts)


# All hero sprites as name -> (key-grid frames, fps).
def sprites():
    out = {}
    for facing, frames in (("down", front()), ("side", side()), ("up", back())):
        out[f"hero.idle.{facing}"] = (frames["idle"], IDLE_FPS)
        out[f"hero.walk.{facing}"] = (frames["walk"], WALK_FPS)
        out[f"hero.cast.{facing}"] = (frames["cast"], 0)
        out[f"hero.slash.{facing}"] = (frames["slash"], 0)
    out["hero.kneel"] = ([kneel()], 0)
    out["hero.dead"] = ([dead()], 0)
    out["hero.itemget"] = ([itemget()], 0)
    return out


# Draw the hero and Hermes into the "hero" sheet.
def build(out_dir):
    sheet = Sheet()
    for name, (frames, fps) in sprites().items():
        sheet.add(name, [K.image(f, name) for f in frames], fps=fps)
    sheet.add("npc.hermes", [K.image(f, "npc.hermes") for f in hero_hermes.frames()], fps=hero_hermes.FPS)
    sheet.save(out_dir, "hero")
