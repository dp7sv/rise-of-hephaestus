from .hero_kit import Part

HEAD = """
....122221....
..1123333221..
.123333333221.
.1233332222221
12333222222221
1232sss22ss221
12swwssssww221
Ssss0ssss0SSSW
SssssssSsssSSW
.sssssssssSSS.
..ssssssSSSS..
....sSSSSS....
"""

TORSO = """
.....sSSW.....
..eEEsSSWeeR..
.eEEEEsWeeeeR.
eEEEEEEeeeeeRR
eEEEEEeeeeeRRR
eEEEEeeeeeeRRR
eEEEeeeeeeRRRr
nyynnnnnnnBBbb
eEEeEeeReeRRRr
eEEeEeeReeRRRr
eEeeEeRReRRRrr
rRRRRRRRRRRrrr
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
.ynb
.nBb
.nBb
.nBb
.BBb
.bSb
nBBb
"""

LEG_R = """
SSW.
SSW.
SSW.
SSW.
SSW.
SSW.
nBb.
nBb.
nBb.
BBb.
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


# Front-facing parts in their standing positions: legs, torso, head, arms.
def parts():
    return {
        "leg_l": Part(LEG_L, *LEG_L_XY, sep=False, group="legs"),
        "leg_r": Part(LEG_R, *LEG_R_XY, sep=True, group="legs"),
        "torso": Part(TORSO, *TORSO_XY),
        "head": Part(HEAD, *HEAD_XY),
        "arm_l": Part(ARM_L, *ARM_L_XY),
        "arm_r": Part(ARM_R, *ARM_R_XY),
    }


ARM_CAST_BACK = """
.sSS...
sSSSW..
.sSW...
.ynb.E.
.nBbeEe
.sSeRee
.sSsSW.
.sSSW..
..SW...
"""

ARM_REACH = """
.Ee.....
eEEe....
eEee....
.RsS....
..sSSW..
..ynbb..
...nBBb.
..sSSSs.
..sSsSs.
...S.S..
"""

ARM_RAISE = """
.sS..
sSSW.
sSSW.
.ynb.
.nBb.
.sSW.
.sSW.
.sSW.
.eEE.
eEEe.
.eEe.
"""

ARM_SWING = """
.Ee..........
eEEe.........
eEee.........
.RsSS........
..sSSW.......
...sSSW......
....ynbb.....
.....nBBb....
......sSSW...
......sSSW...
.......SW....
"""

HEAD_JOY = """
....122221....
..1123333221..
.123333333221.
.1233332222221
12333222222221
1232sss22ss221
12ss0ssss0sS21
Ss0s0ss0s0SSSW
SssssssSsssSSW
.sssWssssWSSS.
..sssRRRRSSS..
....sSRRSS....
"""

ARM_V = """
sS....
sSS...
sSW...
ynb...
.nBb..
.sSW..
..sSW.
..sSW.
...sSW
...eEE
...eEe
..eEEe
..eEe.
"""
