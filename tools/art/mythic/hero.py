from hhart.atlas import Sheet

from . import hero_back as B
from . import hero_front as F
from . import hero_hermes
from . import hero_kit as K
from . import hero_side as S
from .hero_kit import hp

IDLE_FPS = 3
WALK_FPS = 9
HAMMER_LEN = 14
RAISED_LEN = 7
SMASH_LEN = 9
DEAD_GROUND = 39
DEAD_DX = 2
DEAD_CAP = (2, 13)
DEAD_HAMMER = (30, 39)


# Front frame from the standing parts with optional offsets and replacement arms.
def front_frame(dy=0, dx=0, good=(0, 0), lame=(0, 0), hang=None, carry=True, hang_dy=0, extra=()):
    p = F.parts()
    out = [p["leg_good"].at(*good), p["leg_lame"].at(*lame), p["torso"].at(dx, dy), p["head"].at(dx, dy)]
    out.append(hang if hang is not None else p["arm_hang"].at(dx, dy + hang_dy))
    if carry:
        gx, gy = F.HAMMER_GRIP
        out += [p["arm_carry"].at(dx, dy), K.hammer(gx + dx, gy + dy, 0, -1, HAMMER_LEN), p["fist"].at(dx, dy)]
    return out + list(extra)


# Front-facing frames (down): idle 2, walk 4, cast 2, slash 2.
def front():
    f = front_frame
    idle = [f(), f(dy=1, hang_dy=0)]
    walk = [f(lame=(0, -1), hang_dy=-1),
            f(dy=-1, lame=(0, -1)),
            f(dy=1, dx=1, good=(0, -1), hang_dy=1),
            f(dy=1, dx=1, good=(0, -3))]
    cast0 = f(hang=hp(F.ARM_CAST_UP, *F.ARM_CAST_UP_XY))
    cast1 = f(hang=hp(F.ARM_CAST_OUT, *F.ARM_CAST_OUT_XY))
    slash0 = f(carry=False, extra=[K.hammer(*F.RAISE_GRIP, 0, -1, RAISED_LEN), hp(F.ARM_RAISE, *F.ARM_RAISE_XY)])
    slash1 = f(dy=1, carry=False, hang_dy=-1,
               extra=[hp(F.ARM_SMASH, *F.ARM_SMASH_XY).at(0, 1), K.hammer(*F.SMASH_GRIP, 0, 1, SMASH_LEN, tail=1),
                      hp(F.FIST, F.SMASH_GRIP[0] - 1, F.SMASH_GRIP[1] - 1)])
    return {
        "idle": [K.hero(x) for x in idle],
        "walk": [K.hero(x) for x in walk],
        "cast": [K.hero(cast0), K.spark(K.hero(cast1), *F.CAST_SPARK)],
        "slash": [K.hero(slash0), K.hero(slash1)],
    }


# Side frame (facing right) from leg and arm poses, a body offset and replacement near-arm parts.
def side_frame(near="stand", lame="stand", far="hang", dy=0, dx=0, near_arm=None, extra=()):
    out = [S.far_arm(far, dy).at(dx, 0), S.lame(lame), S.leg(near),
           hp(S.TORSO, *S.TORSO_XY).at(dx, dy), hp(S.HEAD, *S.HEAD_XY).at(dx, dy)]
    if near_arm is None:
        gx, gy = S.HAMMER_GRIP
        out += [hp(S.ARM_CARRY, *S.ARM_CARRY_XY).at(dx, dy), K.hammer(gx + dx, gy + dy, -1, -1, 12),
                hp(S.FIST, *S.FIST_XY).at(dx, dy)]
    else:
        out += list(near_arm)
    return out + list(extra)


# Right-profile frames (side): idle 2, walk 4, cast 2, slash 2.
def side():
    f = side_frame
    idle = [f(), f(dy=1)]
    walk = [f("fwd", "back", "back"), f("stand", "drag", "hang", dy=-1),
            f("back", "fwd", "fwd", dy=2), f("lift", "stand", "hang", dy=1)]
    cast0 = f("fwd", "back", "hang", dx=-1, extra=[hp(S.ARM_WIND, *S.ARM_WIND_XY).recolor(K.FAR)])
    cast1 = f("fwd", "back", "hang", dx=1, extra=[hp(S.ARM_THRUST, *S.ARM_THRUST_XY).at(1, 0)])
    slash0 = f("fwd", "back", "fwd", dx=-1, near_arm=[
        K.hammer(*S.BACK_GRIP, -1, 0, 10), hp(S.ARM_REACH_BACK, *S.ARM_REACH_BACK_XY),
        hp(S.FIST, S.BACK_GRIP[0] - 1, S.BACK_GRIP[1] - 1)])
    slash1 = f("fwd", "back", "back", dx=1, dy=1, near_arm=[
        hp(S.ARM_STRIKE, *S.ARM_STRIKE_XY).at(1, 1), K.hammer(S.STRIKE_GRIP[0] + 1, S.STRIKE_GRIP[1] + 1, 1, 0, 9),
        hp(S.FIST, S.STRIKE_GRIP[0], S.STRIKE_GRIP[1])])
    return {
        "idle": [K.hero(x) for x in idle],
        "walk": [K.hero(x) for x in walk],
        "cast": [K.hero(cast0), K.spark(K.hero(cast1), *S.CAST_SPARK)],
        "slash": [K.hero(slash0), K.hero(slash1)],
    }


# Back frame from the standing parts with optional offsets and replacement right arm.
def back_frame(dy=0, dx=0, good=(0, 0), lame=(0, 0), hang=None, carry=True, hang_dy=0, extra=()):
    p = B.parts()
    out = []
    if carry:
        gx, gy = B.HAMMER_GRIP
        out.append(K.hammer(gx + dx, gy + dy, 0, -1, HAMMER_LEN + 1))
    out += [p["leg_good"].at(*good), p["leg_lame"].at(*lame), p["torso"].at(dx, dy), p["head"].at(dx, dy)]
    out.append(hang if hang is not None else p["arm_hang"].at(dx, dy + hang_dy))
    if carry:
        out.append(p["upper_arm"].at(dx, dy))
    return out + list(extra)


# Back-facing frames (up): idle 2, walk 4, cast 2, slash 2.
def back():
    f = back_frame
    idle = [f(), f(dy=1)]
    walk = [f(lame=(0, -1), hang_dy=-1),
            f(dy=-1, lame=(0, -1)),
            f(dy=1, dx=-1, good=(0, -1), hang_dy=1),
            f(dy=1, dx=-1, good=(0, -3))]
    cast0 = f(hang=hp(F.ARM_CAST_UP, *F.ARM_CAST_UP_XY).mirror())
    cast1 = f(hang=hp(F.ARM_UP_DRAPED, *F.ARM_UP_DRAPED_XY).mirror())
    slash0 = f(dx=1, carry=False, extra=[K.hammer(*B.LOW_GRIP, 1, 1, 8), hp(B.ARM_LOW, *B.ARM_LOW_XY),
                                        hp(F.FIST, B.LOW_GRIP[0] - 1, B.LOW_GRIP[1] - 1)])
    slash1 = f(dy=-1, carry=False, extra=[K.hammer(*B.RAISE_GRIP, 0, -1, RAISED_LEN),
                                         hp(F.ARM_RAISE, *F.ARM_RAISE_XY).mirror()])
    return {
        "idle": [K.hero(x) for x in idle],
        "walk": [K.hero(x) for x in walk],
        "cast": [K.hero(cast0), K.spark(K.hero(cast1), *B.CAST_SPARK)],
        "slash": [K.hero(slash0), K.hero(slash1)],
    }


# Wing pair at hubs (hx, hy) and its mirror: spread (frame 0) or swept back (frame 1).
def wings(frame, hx, hy):
    if frame == 0:
        w = hp(K.WING_SPREAD, 0, 0)
        w = w.at(hx - len(w.grid[0]) + 1, hy - len(w.grid) + 1)
    else:
        w = hp(K.WING_SWEPT, 0, 0)
        w = w.at(hx - len(w.grid[0]) + 1, hy - len(w.grid) + 1)
    return [w, w.mirror()]


# Front dash frame: seated on the winged chair, wheels edge-on at his sides.
def dash_front(frame):
    p = F.parts()
    d = F.SEAT_DY
    wheel = hp(K.WHEEL_EDGE, F.HUB[0] + 1, F.HUB[1] - 4)
    gx, gy = F.HAMMER_GRIP
    return K.hero(wings(frame, *F.HUB) + [wheel, wheel.mirror(), hp(F.SEAT, *F.SEAT_XY),
                  p["torso"].at(0, d), p["head"].at(0, d), hp(F.ARM_REST, *F.ARM_HANG_XY).at(0, d),
                  p["arm_carry"].at(0, d), K.hammer(gx, gy + d, 0, -1, HAMMER_LEN), p["fist"].at(0, d),
                  hp(F.SHINS, *F.SHINS_XY)])


# Back dash frame: the chair's backrest hides his lower back.
def dash_back(frame):
    p = B.parts()
    d = F.SEAT_DY
    wheel = hp(K.WHEEL_EDGE, F.HUB[0] + 1, F.HUB[1] - 4)
    gx, gy = B.HAMMER_GRIP
    return K.hero([K.hammer(gx, gy + d, 0, -1, HAMMER_LEN + 1)] + wings(frame, *F.HUB) +
                  [wheel, wheel.mirror(), p["torso"].at(0, d), p["head"].at(0, d), p["arm_hang"].at(0, d + 1),
                   p["upper_arm"].at(0, d), hp(B.BACKREST, *B.BACKREST_XY)])


# Side dash frame: seated in profile over the near wheel, the wing at its hub.
def dash_side(frame):
    d = S.SEAT_DY
    hub = (S.WHEEL_XY[0] + 5, S.WHEEL_XY[1] + 5)
    if frame == 0:
        wing = hp(K.WING_SPREAD, 0, 0)
        wing = wing.at(hub[0] - len(wing.grid[0]) + 1, hub[1] - len(wing.grid) + 1)
    else:
        wing = hp(K.rot_ccw(K.keys(K.WING_SWEPT, K.HERO_CHARS)), 0, 0)
        wing = wing.at(hub[0] - len(wing.grid[0]) + 1, hub[1] - len(wing.grid) // 2)
    gx, gy = S.HAMMER_GRIP
    return K.hero([S.far_arm("hang", d), hp(S.BACKREST, *S.BACKREST_XY), hp(S.TORSO, *S.TORSO_XY).at(0, d),
                   hp(S.HEAD, *S.HEAD_XY).at(0, d), hp(S.SEAT, *S.SEAT_XY), hp(S.SEAT_LEG, *S.SEAT_LEG_XY),
                   wing, hp(K.WHEEL, *S.WHEEL_XY), hp(S.ARM_CARRY, *S.ARM_CARRY_XY).at(0, d),
                   K.hammer(gx, gy + d, -1, -1, 12), hp(S.FIST, *S.FIST_XY).at(0, d)])


# Kneeling in profile on the lame (far) knee, the good leg planted forward, head bowed, hammer planted head down.
def kneel():
    d = S.KNEEL_DY
    gx, gy = S.KNEEL_GRIP
    return K.hero([S.far_arm("fwd", d).at(1, 0),
                   hp(S.KNEEL_REAR, *S.KNEEL_REAR_XY, group="legs").recolor(K.LAME).recolor(K.FAR),
                   hp(S.KNEEL_FRONT, *S.KNEEL_FRONT_XY, group="legs"),
                   hp(S.TORSO, *S.TORSO_XY).at(2, d), hp(S.HEAD_BOW, *S.HEAD_XY).at(3, d + 1),
                   K.hammer(gx, gy, 0, 1, 9, tail=1), hp(S.ARM_KNEEL, *S.ARM_KNEEL_XY).at(3, 0),
                   hp(S.FIST, gx - 1, gy - 1)])


# Fallen: a sprawled front pose (cap knocked off, arms flung, lame leg bent) seen from above, head to the left,
# with the cap and hammer lying beside him.
def dead():
    p = F.parts()
    sprawl = [p["leg_good"].at(-1, 0), p["leg_lame"].at(2, -1), p["torso"], hp(F.HEAD_BARE, *F.HEAD_XY),
              hp(F.ARM_UP_BARE, *F.ARM_UP_BARE_XY).at(0, 2), hp(F.ARM_CAST_OUT, *F.ARM_CAST_OUT_XY)]
    flat = K.rot_ccw(K.figure(sprawl, rim=False, outline=False))
    box = [(x, y) for y in range(K.CELL) for x in range(K.CELL) if flat[y][x]]
    x0, x1 = min(x for x, _ in box), max(x for x, _ in box)
    y1 = max(y for _, y in box)
    dx, dy = K.CELL // 2 - (x0 + x1 + 1) // 2 + DEAD_DX, DEAD_GROUND - y1
    body = K.Part(flat, dx, dy, sep=False)
    return K.hero([K.hammer(*DEAD_HAMMER, 1, 0, 9), body, hp(F.CAP, *DEAD_CAP)])


# Item get: facing down, both arms straight up, beaming.
def itemget():
    p = F.parts()
    return K.hero([p["leg_good"], p["leg_lame"], p["torso"], hp(F.HEAD_JOY, *F.HEAD_XY),
                   hp(F.ARM_UP_BARE, *F.ARM_UP_BARE_XY), hp(F.ARM_UP_DRAPED, *F.ARM_UP_DRAPED_XY)])


# All hero sprites as name -> (key-grid frames, fps).
def sprites():
    out = {}
    for facing, frames in (("down", front()), ("side", side()), ("up", back())):
        out[f"hero.idle.{facing}"] = (frames["idle"], IDLE_FPS)
        out[f"hero.walk.{facing}"] = (frames["walk"], WALK_FPS)
        out[f"hero.cast.{facing}"] = (frames["cast"], 0)
        out[f"hero.slash.{facing}"] = (frames["slash"], 0)
    out["hero.dash.down"] = ([dash_front(0), dash_front(1)], 0)
    out["hero.dash.side"] = ([dash_side(0), dash_side(1)], 0)
    out["hero.dash.up"] = ([dash_back(0), dash_back(1)], 0)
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
