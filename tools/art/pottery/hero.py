from hhart.atlas import Sheet

from . import hero_back as B
from . import hero_front as F
from . import hero_hermes
from . import hero_side as S
from . import hero_kit as K
from .hero_kit import Part

CELL = K.CELL
FIG_X = 12
FIG_Y = 8
IDLE_FPS = 3
WALK_FPS = 9
DEAD_X = 7
DEAD_Y = 25
DEAD_SWORD = (18, 0)


# Side figure parts: cloak, legs, chiton, head, arm, extras; dy lifts or drops the upper body.
def side_parts(legs="stand", arm="hang", cloak="hang", dy=0, breath=0, head=S.HEAD, extra=(), arm_front=True):
    upper = [K.sink(S.CHITON, 0, 4, breath) if breath else S.CHITON]
    cl = K.sink(S.CLOAK[cloak], 0, 4, breath) if breath else S.CLOAK[cloak]
    parts = [cl.at(0, dy), S.LEGS[legs], upper[0].at(0, dy), head.at(0, dy + breath)]
    a = S.ARM[arm].at(0, dy + breath)
    if arm_front:
        parts += list(extra) + [a]
    else:
        parts += [a] + list(extra)
    return parts


# Side sword: pommel, grip, guard and a W0 blade from the hand (hx, hy) along (dx, dy); outlined.
def sword(hx, hy, dx, dy, length=9):
    cells = {}
    cells[(hx - dx, hy - dy)] = "o"
    cells[(hx, hy)] = "k"
    px, py = -dy, dx
    for s in (-1, 0, 1):
        cells[(hx + dx + px * s, hy + dy + py * s)] = "k"
    for t in range(2, length + 1):
        cells[(hx + dx * t, hy + dy * t)] = "w"
        if 3 <= t <= length - 2:
            cells[(hx + dx * t + (dx if dy else px), hy + dy * t + (0 if dy and dx else py))] = "w"
    x0 = min(x for x, _ in cells)
    y0 = min(y for _, y in cells)
    w = max(x for x, _ in cells) - x0 + 1
    h = max(y for _, y in cells) - y0 + 1
    rows = [["."] * w for _ in range(h)]
    for (x, y), ch in cells.items():
        rows[y - y0][x - x0] = ch
    return Part(["".join(r) for r in rows], x0, y0, True)


# Frame grid from figure parts, with an optional spark (rows, radius) centred at figure point (x, y).
def frame(parts, spark=None, fx=FIG_X, fy=FIG_Y):
    g = K.figure(parts, fx, fy)
    if spark:
        rows, r, x, y = spark
        g = K.overlay(g, rows, fx + x - r, fy + y - r)
    return g


# Right-profile frames: idle 2, walk 4, cast 2, slash 2.
def side():
    P = side_parts
    idle = [P(), P(breath=1)]
    walk = [P("stride", "fwd", "sway"), P("pass", "hang", "hang", dy=-1),
            P("stride", "back", "trail"), P("pass", "hang", "sway", dy=-1)]
    cast = [frame(P("lunge", "drawn", "billow")),
            frame(P("lunge", "thrust", "billow"), (S.SPARK, S.SPARK_R, 22, 10))]
    slash = [frame(P("lunge", "raise", "billow", extra=[sword(17, 5, -1, -1, 9)], arm_front=True)),
             frame(P("lunge", "thrust", "billow", extra=[sword(21, 10, 1, 0, 10)]))]
    return {
        "idle": [frame(f) for f in idle],
        "walk": [frame(f) for f in walk],
        "cast": cast,
        "slash": slash,
    }


# Kneeling on one knee in profile, head bowed, a hand on the raised knee.
def kneel():
    d = 6
    parts = [S.CLOAK["hang"].at(0, d), S.LEGS["kneel"], S.CHITON.at(0, d), S.HEAD_BOW.at(1, d),
             S.ARM["knee"].at(0, d)]
    return frame(parts)


# Lying dead on his back on his spread cloak: head left, face up, arm flung out, sword dropped beside him.
def dead():
    parts = [S.DEAD_CLOAK, S.DEAD_BODY, S.DEAD_ARM, sword(*DEAD_SWORD, 1, 0, 10)]
    return frame(parts, fx=DEAD_X, fy=DEAD_Y)


# All hero sprites as name -> (frame grids, fps).
def sprites():
    out = {}
    views = (("side", side()), ("down", F.frames()), ("up", B.frames()))
    for facing, fr in views:
        out[f"hero.idle.{facing}"] = (fr["idle"], IDLE_FPS)
        out[f"hero.walk.{facing}"] = (fr["walk"], WALK_FPS)
        out[f"hero.cast.{facing}"] = (fr["cast"], 0)
        out[f"hero.slash.{facing}"] = (fr["slash"], 0)
    out["hero.kneel"] = ([kneel()], 0)
    out["hero.dead"] = ([dead()], 0)
    out["hero.itemget"] = ([F.itemget()], 0)
    return out


# Draw the hero and Hermes into the "hero" sheet.
def build(out_dir):
    sheet = Sheet()
    for name, (frames, fps) in sprites().items():
        sheet.add(name, [K.image(f, name) for f in frames], fps=fps)
    sheet.add("npc.hermes", [K.image(f, "npc.hermes") for f in hero_hermes.frames()],
              anchor=hero_hermes.ANCHOR, fps=hero_hermes.FPS)
    sheet.save(out_dir, "hero")
