from .hero_kit import Part

HEAD = """
....122221....
..1123333221..
.123333323221.
.1233233322221
12332333222121
12333233221221
12323322212221
S123322212221W
S122212221221W
.112212222211.
..1112222111..
....sSSSSW....
"""

TORSO = """
.....sSSW.....
..eEEESSWeeR..
.eEEEEEeeeecR.
eEEEEEEeeecaRR
eEEEEEeeecaRRR
eEEEEeeecaRRRR
eEEEeeecaRRRRr
nyynnncanBBBbb
eEEeEcaReeRRRr
eEEecaeReeRRRr
eEecaeRReRRRrr
rRRcaRRRRRRrrr
"""

SHEATH = """
yn............
.nB...........
..dca.........
....dca.......
......dca.....
........dca...
..........dca.
............nb
"""

ARM_L = """
..Ee
.EEe
.RRe
.sSS
.sSW
sSW.
ynb.
nBb.
sSW.
sSS.
.SW.
"""

ARM_R = """
eR..
eeR.
eRr.
SSW.
SSW.
.SSW
.nBb
.BBb
.SSW
.SWW
.SW.
"""

LEG_L = """
.sSW
.sSW
.sSW
.sSW
.sSW
.sSW
.nBb
.SSW
.nBb
.SSW
.nBb
.bWb
nBBb
"""

LEG_R = """
SSW.
SSW.
SSW.
SSW.
SSW.
SSW.
BBb.
SWW.
BBb.
SWW.
Bbb.
bWb.
BBbb
"""

HEAD_XY = (17, 6)
TORSO_XY = (17, 18)
ARM_L_XY = (13, 19)
ARM_R_XY = (31, 19)
LEG_L_XY = (19, 26)
LEG_R_XY = (25, 26)
SHEATH_XY = (17, 24)


# Back-facing parts in their standing positions.
def parts():
    return {
        "leg_l": Part(LEG_L, *LEG_L_XY, sep=False, group="legs"),
        "leg_r": Part(LEG_R, *LEG_R_XY, sep=True, group="legs"),
        "torso": Part(TORSO, *TORSO_XY),
        "sheath": Part(SHEATH, *SHEATH_XY),
        "head": Part(HEAD, *HEAD_XY),
        "arm_l": Part(ARM_L, *ARM_L_XY),
        "arm_r": Part(ARM_R, *ARM_R_XY),
    }
