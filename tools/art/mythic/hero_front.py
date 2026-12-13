from .hero_kit import LAME, hp

HEAD = """
...rReeRr...
.rReEEEeeRr.
rReEEEEeeeRr
rReEeeeeeeRr
rrRRRRRRRRrr
.WSSSSSWWWw.
.S0SsSSW0Sw.
.3sssWSSSW2.
.32s2WW2S22.
.3322222221.
.322211W221.
..3222222..
...32221...
"""

TORSO = """
..ssssSSSSShUUuu..
.ssssSSSSShUUUUuu.
sssssSSSShUUUUUuut
ssWWSSSShUUUUUuuut
sSSSWSShUUUUUUuuut
SSSSSShUUUUUUuUuut
SSSSShUUUUUUUuUutt
SSSShUUUUUUUUuUutt
WWWhUUUUUUUUuUuutt
ReEEEEeeeeeeeeeRRr
hUUUuUUUUuUUUuuutt
hUUUuUUUUuUUUuuutt
hUUuUUUUUuUUuuuttt
eEEeeeeeeeeeeeRRrr
"""

ARM_CARRY = """
.ssS..
sssSW.
sSSSW.
sSSW..
sSSW..
sSSW..
sSSWsS
.SWsSW
..WWw.
"""

FIST = """
sSW
SSW
WWw
"""

ARM_HANG = """
UUu.
UUut
Uuut
tttt
SSWw
sSWw
SSWw
SSWw
SSWw
sSWw
SSWw
.WWw
"""

LEG_GOOD = """
sSSWw.
sSSWw.
SSSWw.
.WSW..
.sSWw.
.sSWw.
.sSWw.
sSSWww
cddddc
"""

LEG_LAME = """
SSSWw...
SSSWw...
SSSWw...
.SSWw...
.SSWww..
..SSWw..
..SSWw..
..SSWWww
..cddddc
"""

HEAD_XY = (18, 5)
TORSO_XY = (15, 17)
ARM_CARRY_XY = (11, 17)
FIST_XY = (14, 23)
ARM_HANG_XY = (32, 17)
LEG_GOOD_XY = (17, 30)
LEG_LAME_XY = (25, 30)
HAMMER_GRIP = (15, 24)


# Front-facing parts in their standing positions.
def parts():
    return {
        "leg_good": hp(LEG_GOOD, *LEG_GOOD_XY, sep=False, group="legs"),
        "leg_lame": hp(LEG_LAME, *LEG_LAME_XY, group="legs").recolor(LAME),
        "torso": hp(TORSO, *TORSO_XY),
        "head": hp(HEAD, *HEAD_XY),
        "arm_carry": hp(ARM_CARRY, *ARM_CARRY_XY),
        "fist": hp(FIST, *FIST_XY),
        "arm_hang": hp(ARM_HANG, *ARM_HANG_XY),
    }

ARM_RAISE = """
.sS.
sSSW
SSWw
.sSW
.sSW
.sSW
sSSW
sSSW
sSSW
ssSW
sSSW
"""

ARM_SMASH = """
.ssS..
sssSW.
sSSSW.
.sSSSW
..sSSW
..sSSW
...sSW
"""

ARM_CAST_UP = """
.....sSs.
....sSSSW
.....SSW.
.....sSW.
.....sSW.
.....sSW.
.....sSW.
UUu..sSW.
UUutsSSW.
UuusSSWW.
tttSSWWw.
...WWWw..
"""

ARM_CAST_OUT = """
UUu.....
UUut....
Uuut....
ttSSW...
.sSSSW..
..sSSSW.
...sSSW.
....sSSW
...sSSSW
...SsSsW
....S.S.
"""

ARM_UP_BARE = """
sS....
sSS...
sSW...
.sSW..
.sSW..
.sSW..
..sSW.
..sSW.
..sSSW
..ssSW
...sSW
"""

ARM_UP_DRAPED = """
....Ss
...SSW
...SWw
..SSW.
..SSW.
..SSW.
.SSW..
.SSW..
UUUW..
UUuu..
Uuut..
"""

HEAD_JOY = """
...rReeRr...
.rReEEEeeRr.
rReEEEEeeeRr
rReEeeeeeeRr
rrRRRRRRRRrr
.WSSSSSWWWw.
.S1SsSSW1Sw.
.3sssWSSSW2.
.32s2WW2S22.
.332rrrr221.
.322rEEr221.
..32rrr22..
...32221...
"""

HEAD_BARE = """
....3232....
..23232323..
.2323232322.
.3232323232.
.2SSSSSSSS2.
.WSSSSSWWWw.
.S1WsSSW1Ww.
.3sssWSSSW2.
.32s2WW2S22.
.3322222221.
.322211W221.
..3222222..
...32221...
"""

CAP = """
...rReeRr...
.rReEEEeeRr.
rReEEEEeeeRr
rReEeeeeeeRr
rrRRRRRRRRrr
"""

SEAT = """
nnnnnnnnnnnnnnnB
BnBBBBBBBBBBBBBb
BygBBBBBBBBBBygb
BggBBBBBBBBBBggb
bbbbbbbbbbbbbbbb
"""

SHINS = """
sSSSs..sSSWs
sSSWw..sSSWw
.sSWw...SSWw
.sSWw...SSWw
sSSWww.SSWWww
cddddc.cddddc
"""

ARM_REST = """
UUu.
UUut
Uuut
tttt
SSWw
sSWw
SSWw
SSWw
.SSWw
.sSWw
.SWWw
"""

ARM_RAISE_XY = (12, 10)
ARM_SMASH_XY = (11, 17)
ARM_CAST_UP_XY = (32, 10)
ARM_CAST_OUT_XY = (32, 17)
ARM_UP_BARE_XY = (10, 7)
ARM_UP_DRAPED_XY = (32, 7)
CAST_SPARK = (40, 29)
RAISE_GRIP = (13, 11)
SMASH_GRIP = (17, 26)
SEAT_XY = (16, 29)
SHINS_XY = (18, 33)
SEAT_DY = 3
HUB = (12, 33)
