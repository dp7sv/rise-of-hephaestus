import math
from dataclasses import dataclass, replace

from hhart.atlas import Sheet

from .boss_ares_kit import Scene, keygrid
from .boss_ares_parts import cloak, foot, helmet, joint, kilt, shield, shin, skin_limb, spear, torso
from .palette import PAL

CELL_W, CELL_H = 112, 136
ANCHOR = (56, 90)
GROUND = 128
THIGH, SHIN, ANKLE_UP = 15.5, 14.5, 4
UPPER, FORE = 12.5, 12.0
STREAM_SWEEP = 135
FPS = {"idle": 3, "walk": 6, "thrust": 0, "rush": 6, "throw": 0, "stunned": 3}

Z_CLOAK, Z_FAR_LEG, Z_ARM_BACK, Z_NEAR_LEG, Z_KILT, Z_TORSO = 1, 2, 3, 4, 5, 6
Z_CREST, Z_HELM, Z_SPEAR, Z_ARM_FRONT, Z_SHIELD = 6.5, 7, 8, 8.5, 9


@dataclass
class Pose:
    hip: tuple = (45, 94)
    sh: tuple = (46, 62)
    head: tuple = (51, 49)
    tilt: float = 0.0
    turn: float = 0.0
    far_foot: tuple = (39, 128)
    near_foot: tuple = (54, 128)
    far_dir: int = 1
    near_dir: int = 1
    hand: tuple = (93, 80)
    elbow: int = 1
    arm_z: float = Z_ARM_BACK
    spear: tuple = (-90, 70, 46)
    spear_z: float = Z_SPEAR
    shield: tuple = (70, 81)
    shield_z: float = Z_SHIELD
    cloak: tuple = (112, 15, 52, 0.0)
    kilt_sway: float = 0.0
    fist: bool = True
    fist_z: float = Z_SHIELD + 0.5


# Shift every pixel of a layer one ramp step darker.
def darken(s, lid):
    for y in range(s.h):
        for x in range(s.w):
            if s.z[y][x] == lid and s.k[y][x] not in ("K0", "K1"):
                s.k[y][x] = PAL.step(s.k[y][x], -1)


# Draw one leg from its hip joint to a foot on the ground; the far leg is shaded one step darker.
def leg(s, hipj, foot_at, direction, z, far=False):
    lid = s.layer("K1", z=z)
    ankle = (foot_at[0], foot_at[1] - ANKLE_UP)
    knee = joint(hipj, ankle, THIGH, SHIN, side=-direction)
    skin_limb(s, hipj, knee, 4.6, 3.8, lid)
    shin(s, knee, ankle, lid)
    foot(s, ankle, direction, lid)
    if far:
        darken(s, lid)


# Fist wrapped around the spear shaft at hand.
def fist(s, hand, lid, upright=True):
    hx, hy = int(round(hand[0])), int(round(hand[1]))
    grid = FIST_UP if upright else FIST_FLAT
    s.blit(grid, hx - len(grid[0]) // 2, hy - len(grid) // 2, lid)


# Render a pose into an image.
def render(p):
    s = Scene(CELL_W, CELL_H)
    sh, hip = p.sh, p.hip
    sweep, spread, length, phase = p.cloak
    streaming = sweep > STREAM_SWEEP
    cloak(s, (sh[0] - 8, sh[1] - 1), (sh[0] + 6, sh[1] - 2), sweep, spread, length, s.layer("K0", z=Z_CLOAK),
          folds=3 if streaming else 5, phase=phase, wave=4.0 if streaming else 2.2)
    leg(s, (hip[0] - 5, hip[1] + 1), p.far_foot, p.far_dir, Z_FAR_LEG, far=True)
    leg(s, (hip[0] + 5, hip[1] + 1), p.near_foot, p.near_dir, Z_NEAR_LEG)
    kilt(s, (hip[0], hip[1] - 2), s.layer("K1", z=Z_KILT), sway=p.kilt_sway)
    torso(s, sh, (hip[0], hip[1] - 2), s.layer("K1", z=Z_TORSO), turn=p.turn)
    arm = s.layer("K1", z=p.arm_z)
    shoulder = (sh[0] + 7, sh[1] + 2)
    elbow = joint(shoulder, p.hand, UPPER, FORE, side=p.elbow)
    skin_limb(s, shoulder, elbow, 3.7, 3.2, arm)
    skin_limb(s, elbow, p.hand, 3.2, 2.6, arm, band=0.25)
    hand_lid = s.layer("K1", z=p.fist_z)
    if p.fist:
        fist(s, p.hand, hand_lid, not p.spear or abs(math.sin(math.radians(p.spear[0]))) > 0.6)
    else:
        s.blit(PALM, int(round(p.hand[0])) - 2, int(round(p.hand[1])) - 2, hand_lid)
    if p.spear:
        spear(s, p.hand, *p.spear, s.layer("K0", z=p.spear_z))
    helmet(s, p.head[0], p.head[1], p.tilt, s.layer("K0", z=Z_CREST), s.layer("K0", z=Z_HELM))
    if p.shield:
        shield(s, p.shield[0], p.shield[1], s.layer("K0", z=p.shield_z))
    return s.image()


FIST_CHARS = {"S": "SK", "s": "W3", "w": "W2", "d": "W1"}
FIST_UP = keygrid("""
.sSs.
sSSSs
wdddw
sSSsw
wdddw
.www.
""", FIST_CHARS)
FIST_FLAT = keygrid("""
.ssSs.
sSdSdw
sSdSdw
.wdwd.
..ww..
""", FIST_CHARS)

PALM = keygrid("""
..sSs.ss
.sSSSSSs
sSSSSww.
wSSSw...
.www....
""", FIST_CHARS)

BASE = Pose()

WALK = [
    replace(BASE, hip=(45, 96), sh=(46, 64), head=(51, 51), far_foot=(30, 128), near_foot=(62, 128), hand=(93, 82),
            shield=(70, 83), cloak=(116, 15, 50, 0.0), kilt_sway=-1.5),
    replace(BASE, hip=(46, 93), sh=(47, 61), head=(52, 48), far_foot=(47, 121), near_foot=(48, 128), hand=(93, 79),
            shield=(71, 80), cloak=(120, 15, 49, 1.2), kilt_sway=0.5),
    replace(BASE, hip=(45, 96), sh=(46, 64), head=(51, 51), far_foot=(60, 128), near_foot=(31, 128), hand=(93, 82),
            shield=(70, 83), cloak=(116, 15, 50, 2.4), kilt_sway=1.5),
    replace(BASE, hip=(46, 93), sh=(47, 61), head=(52, 48), far_foot=(45, 128), near_foot=(50, 121), hand=(93, 79),
            shield=(71, 80), cloak=(120, 15, 49, 3.6), kilt_sway=-0.5),
]

THRUST = [
    replace(BASE, hip=(45, 97), sh=(41, 64), head=(46, 51), tilt=-4, far_foot=(32, 128), near_foot=(60, 128),
            hand=(40, 69), elbow=-1, arm_z=Z_ARM_FRONT, spear=(0, 36, 36), spear_z=Z_SHIELD + 0.2,
            shield=(68, 88), cloak=(108, 14, 52, 0.8)),
    replace(BASE, hip=(52, 99), sh=(60, 68), head=(66, 55), tilt=6, far_foot=(28, 128), near_foot=(72, 128),
            hand=(84, 70), elbow=1, arm_z=Z_ARM_FRONT, spear=(0, 25, 60), spear_z=Z_SHIELD + 0.2,
            shield=(48, 92), cloak=(138, 18, 52, 2.0), kilt_sway=-2),
]

RUSH = [
    replace(BASE, hip=(44, 105), sh=(53, 77), head=(60, 67), tilt=10, far_foot=(28, 128), near_foot=(60, 128),
            hand=(91, 88), spear=(-90, 62, 36), shield=(73, 88), cloak=(146, 20, 40, 0.5), kilt_sway=-3),
    replace(BASE, hip=(48, 101), sh=(61, 71), head=(68, 60), tilt=12, far_foot=(24, 128), near_foot=(68, 128),
            hand=(99, 84), spear=(-90, 62, 40), shield=(80, 86), cloak=(156, 18, 46, 2.2), kilt_sway=-4),
]

THROW = [
    replace(BASE, hip=(45, 96), sh=(42, 64), head=(47, 51), tilt=-6, far_foot=(32, 128), near_foot=(60, 128),
            hand=(46, 44), elbow=1, spear=(-12, 52, 40), spear_z=Z_HELM - 0.2, fist_z=Z_HELM - 0.1,
            shield=(68, 84), cloak=(110, 15, 52, 0.3)),
    replace(BASE, hip=(48, 96), sh=(55, 65), head=(61, 52), tilt=8, far_foot=(30, 128), near_foot=(64, 128),
            hand=(86, 70), elbow=1, arm_z=Z_ARM_FRONT, spear=None, fist=False, shield=(38, 88),
            shield_z=Z_TORSO + 0.3, cloak=(140, 15, 46, 1.9), kilt_sway=-2),
]

STUNNED = [
    replace(BASE, hip=(43, 97), sh=(38, 66), head=(41, 54), tilt=-16, far_foot=(33, 128), near_foot=(57, 128),
            hand=(78, 96), spear=(24, 30, 46), spear_z=Z_FAR_LEG + 0.5, shield=(63, 106), cloak=(104, 14, 50, 1.0), kilt_sway=2),
    replace(BASE, hip=(44, 98), sh=(41, 67), head=(46, 55), tilt=-6, far_foot=(33, 128), near_foot=(57, 128),
            hand=(79, 97), spear=(30, 28, 46), spear_z=Z_FAR_LEG + 0.5, shield=(64, 107), cloak=(100, 14, 50, 2.0), kilt_sway=-1),
]

POSES = {
    "idle": [BASE, replace(BASE, hip=(47, 95), sh=(48, 64), head=(54, 51), tilt=5, hand=(93, 82),
                           spear=(-90, 70, 46), shield=(71, 83), cloak=(108, 14, 51, 1.6), kilt_sway=1.5)],
    "walk": WALK,
    "thrust": THRUST,
    "rush": RUSH,
    "throw": THROW,
    "stunned": STUNNED,
}


# Ares sprites into the boss_ares sheet.
def build(out_dir):
    sheet = Sheet()
    for anim, poses in POSES.items():
        name = f"ares.{anim}"
        frames = [render(p) for p in poses]
        for i, f in enumerate(frames):
            PAL.check(f, f"{name}[{i}]")
        sheet.add(name, frames, ANCHOR, FPS[anim])
    sheet.save(out_dir, "boss_ares")
