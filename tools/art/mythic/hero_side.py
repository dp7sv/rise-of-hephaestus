from .hero_kit import FAR, LAME, hp

HEAD = """
...rReeRr...
.rReEEEeeRr.
rReEEEEeeeRr
rReEeeeeeeRr
rrRRRRRRRRRrr
.2SSSSSSsss..
.2SWwSSss0s..
.2SWWS3sssssS
..2SS32222Ss.
..322222221..
...32222221..
....3222221..
.....3221....
"""

HEAD_BOW = """
...rReeRr...
.rReEEEeeRr.
rReEEEEeeeRr
rReEeeeeeeRr
rrRRRRRRRRRr.
.32WSSSSSSs..
.32WSSSSsws..
.3WwWSSSssss.
.32WSS2222s..
..322222221..
...3222222...
....32222....
"""

TORSO = """
...sSSSSs....
..ssSSSSShUu.
.hUUSSSShUUUu
hUUUUSShUUUUu
hUUUUUhUUUUUu
hUUUUUUUUUUUu
hUUUUUUUUUUuu
hUUUUUUUUUuuu
hUUUUUUUUUuut
rReEEEEeeeeRr
hUUUUUUUUuuut
hUUUuUUUUuuut
hUUuUUUUUuutt
eEEeeeeeeeRRr
"""

ARM_CARRY = """
.sSS...
ssSSW..
sSSSW..
.sSSW..
.sSSW..
.sSSWsS
..SSsSW
...WWw.
"""

FIST = """
sSW
SSW
WWw
"""

ARM_HANG = """
.UU.
sSSW
sSSW
sSSW
sSSW
.sSW
.sSW
.sSW
.SSW
.SWw
"""

ARM_FWD = """
.UU...
sSSW..
sSSW..
.sSSW.
.sSSW.
..sSSW
..sSSW
..SSSW
...SWw
"""

ARM_BACK = """
...UU.
..sSSW
..sSSW
.sSSW.
.sSSW.
sSSW..
sSSW..
SSSW..
SWw...
"""

LEG_STAND = """
sSSW.
sSSW.
.sSW.
.sSW.
.sSWw
.sSW.
.sSW.
.sSSWW
.cdddc
"""

LEG_FWD = """
sSSW.....
.sSSW....
..sSW....
..sSSW...
...sSWw..
...sSW...
....sSW..
....sSSWW
....cdddc
"""

LEG_BACK = """
....sSSW
...sSSW.
...sSW..
..sSWw..
..sSW...
.sSW....
.sSW....
sSWW....
cddc....
"""

LEG_LIFT = """
sSSW...
.sSSSW.
..sSSSW
....sSW
....sSW
....sSW
...sSSWW
...cdddc
"""

LAME_STAND = """
sSSW.
sSSW.
sSSW.
.sSWw
.sSW.
.sSW.
.sSW.
.SSWw
cddc.
"""

LAME_FWD = """
sSSW...
.sSSW..
.sSSW..
..sSW..
..sSWw.
..sSW..
..sSW..
..SSWw.
.cddc..
"""

LAME_BACK = """
..sSSW
..sSSW
.sSSW.
.sSW..
.sSW..
sSW...
sSW...
SSWw..
cddc..
"""

LAME_DRAG = """
.sSSW.
.sSSW.
..sSW.
..sSWw
..sSW.
.sSW..
.sSW..
sSWw..
cddc..
"""

ARM_WIND = """
.....UU
....UUU
...sSS.
..sSS..
.sSS...
sSS....
sSSW...
.WW....
"""

ARM_THRUST = """
.UUsSSSSSSSsSs.
UUUSSSSSSSSSSSs
.UWWWWWWWWSSSW.
...........WW..
"""

ARM_REACH_BACK = """
....ssS.
...sssSW
..sSSSW.
.sSSSW..
sSSSW...
.WWW....
"""

ARM_STRIKE = """
.ssS...........
sssSSW.........
sSSSSSSsSSSs...
.WSSSSSSSSSSSW.
...WWWWWWWWWW..
"""

SEAT_LEG = """
sSSSSSSW..
.WSSSSSSW.
......sSW.
......sSW.
......sSW.
......sSSWW
......cdddc
"""

SEAT = """
BnnnnnnnnnnnnnB
bBBBBBBBBBBBBBb
.bb.........bb.
"""

BACKREST = """
nB
nB
nB
nB
nB
nB
nB
nB
nB
nB
nB
bb
"""

KNEEL_REAR = """
...sSSW
...sSSW
...sSSW
cdSSSSSW
cdWWWWWw
"""

KNEEL_FRONT = """
sSSSSSSSW.
.WSSSSSSSW
.......sSW
.......sSW
.......sSW
.......sSSW
.......cddc
"""

ARM_KNEEL = """
.ssS.............
sssSSW...........
sSSSSSSsSs.......
.WWSSSSSSSSSsSs..
....WWWWWWSSSSSSW
..........WWWWWW.
"""

SEAT_XY = (14, 28)
BACKREST_XY = (13, 16)
SEAT_LEG_XY = (22, 28)
WHEEL_XY = (18, 28)
SEAT_DY = -1
KNEEL_DY = 5
KNEEL_REAR_XY = (15, 34)
KNEEL_FRONT_XY = (25, 31)
KNEEL_GRIP = (40, 26)
ARM_KNEEL_XY = (20, 22)
ARM_WIND_XY = (13, 18)
ARM_THRUST_XY = (22, 18)
ARM_REACH_BACK_XY = (15, 17)
ARM_STRIKE_XY = (19, 18)
CAST_SPARK = (40, 19)
BACK_GRIP = (15, 22)
STRIKE_GRIP = (34, 21)
HEAD_XY = (18, 5)
TORSO_XY = (17, 17)
ARM_CARRY_XY = (20, 17)
FIST_XY = (26, 21)
HAMMER_GRIP = (27, 22)
ARM_FAR_XY = (19, 18)
HIP = (20, 30)
NEAR_DX = 2
LEGS = {"stand": (LEG_STAND, 0), "fwd": (LEG_FWD, 0), "back": (LEG_BACK, -4), "lift": (LEG_LIFT, 0)}
LAMES = {"stand": (LAME_STAND, 0), "fwd": (LAME_FWD, 0), "back": (LAME_BACK, -2), "drag": (LAME_DRAG, -1)}
ARMS = {"hang": (ARM_HANG, 0), "fwd": (ARM_FWD, 0), "back": (ARM_BACK, -2)}


# Near (good) leg in a pose, hip-relative, bottom on the ground line.
def leg(pose):
    rows, dx = LEGS[pose]
    p = hp(rows, HIP[0] + NEAR_DX + dx, 0, group="legs")
    return p.at(0, 39 - len(p.grid) - (1 if pose == "lift" else 0))


# Far (lame) leg in a pose: darker, foot shorter.
def lame(pose):
    rows, dx = LAMES[pose]
    p = hp(rows, HIP[0] + dx, 0, group="legs", sep=False).recolor(LAME).recolor(FAR)
    return p.at(0, 39 - len(p.grid))


# Far (free) arm in a pose, darker.
def far_arm(pose, dy=0):
    rows, dx = ARMS[pose]
    return hp(rows, ARM_FAR_XY[0] + dx, ARM_FAR_XY[1] + dy).recolor(FAR)
