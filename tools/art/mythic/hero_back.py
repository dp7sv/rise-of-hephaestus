from .hero_kit import LAME, hp
from . import hero_front as F

HEAD = """
...rReeRr...
.rReEEEeeRr.
rReEEEEeeeRr
rReEeeeeeeRr
rrRRRRRRRRrr
.3233232321.
W2322323232W
w2S332323S2w
.2SS3333SW2.
..SSSSSSSW..
...SSSSSW...
"""

TORSO = """
..hUUUUhsSSSSs....
.hUUUUUUhsSSSSs...
hUUUUUUUUhsSSSSSsW
hUUUUUUUUUhsSSSSSW
hUUUUUUUuUUhsSWSWW
hUUUUUUuUUUUhsSSWW
hUUUUUuUUUUUuhSSWW
hUUUUUuUUUUUuuhSWW
hUUUUUuUUUUUuuuhWW
ReEEEEeeeeeeeeeRRr
hUUUuUUUUuUUUuuutt
hUUUuUUUUuUUUuuutt
hUUuUUUUUuUUuuuttt
eEEeeeeeeeeeeeRRrr
"""

UPPER_ARM = """
.SSs
SSSW
SSSW
SSSW
SSWW
SSWw
.WWw
"""

ARM_LOW = """
.SSs.
SSSW.
SSSW.
SSSW.
.SSWW
.SSSW
.SSSW
..SSW
..SWw
"""

BACKREST = """
.nnnnnnnnnnnnnn.
nBBBBBBBBBBBBBBb
nBbbbbbbbbbbbbBb
nBbgGGGGGGGGgbBb
nBbGbbbbbbbbGbBb
nBbGbBBBBBBbGbBb
nBbGbbbbbbbbGbBb
nBbgGGGGGGGGgbBb
nBbbbbbbbbbbbbBb
bbbbbbbbbbbbbbbb
"""

BACKREST_XY = (16, 27)
HEAD_XY = (18, 5)
TORSO_XY = (15, 17)
UPPER_ARM_XY = (32, 17)
ARM_LOW_XY = (32, 17)
HAMMER_GRIP = (33, 22)
LOW_GRIP = (35, 26)
RAISE_GRIP = (34, 10)
CAST_SPARK = (12, 6)


# Back-facing parts in their standing positions: the front legs and free arm mirrored, lame leg on the left.
def parts():
    return {
        "leg_good": hp(F.LEG_GOOD, *F.LEG_GOOD_XY, sep=False, group="legs").mirror(),
        "leg_lame": hp(F.LEG_LAME, *F.LEG_LAME_XY, group="legs").recolor(LAME).mirror(),
        "torso": hp(TORSO, *TORSO_XY),
        "head": hp(HEAD, *HEAD_XY),
        "arm_hang": hp(F.ARM_HANG, *F.ARM_HANG_XY).mirror(),
        "upper_arm": hp(UPPER_ARM, *UPPER_ARM_XY),
    }
