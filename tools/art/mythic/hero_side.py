from .hero_kit import Part

HEAD = """
...12222211..
.112333333221
1233333333221
1233333322221
12333222222s.
123322221sss.
1232222swwss.
1222Wsss0sss.
.122WSssssssS
..12SSsssssS.
...SSSsssSS..
.....SSSSS...
"""

TORSO = """
....sSW....
..eEsSWeR..
.eEEEseeeR.
.eEEEEeeeRR
.eEEEeeeeRR
.eEEEeeeeRR
.eEEeeeeeRR
.nyynnnnBBb
.eEEeeeeRRR
eEEeEeeRRRr
eEeEeeReRRr
rRRRRRRRRrr
"""

ARM_HANG = """
.EE.
eEEe
eEee
.Ree
.sSW
.sSW
.ynb
.nBb
.sSW
.sSS
..SW
"""

ARM_FWD = """
.EE...
eEEe..
eEee..
.ReeS.
..sSW.
..sSSW
...ynb
...nBb
....sSW
....sSS
.....SW
"""

ARM_BACK = """
...EE.
..eEEe
..eEee
.sReR.
.sSW..
sSW...
ynb...
nBb...
sSW...
sSS...
SW....
"""

LEG_STAND = """
sSW..
sSW..
sSW..
sSW..
sSW..
sSW..
ynb..
nBb..
nBb..
nBb..
BBb..
bSb..
nBBbb
"""

LEG_FWD = """
sSW.....
sSW.....
.sSW....
.sSW....
..sSW...
..sSW...
..ynb...
...nBb..
...nBb..
...nBb..
....BBb.
....bSb.
....nBBb
"""

LEG_BACK = """
....sSW.
....sSW.
...sSW..
...sSW..
..sSW...
..sSW...
.ynb....
.nBb....
.nBb....
nBb.....
BBb.....
bSb.....
nBbb....
"""

LEG_LIFT = """
sSW....
sSSW...
.sSSW..
..sSSW.
...sSW.
...ynb.
..nBb..
.nBb...
nBb....
bSb....
nBBb...
"""

SHEATH = """
.....Bn
...ca..
.ca....
"""

HILT = """
.yn
nB.
"""

HEAD_XY = (18, 6)
TORSO_XY = (19, 18)
ARM_XY = (22, 19)
LEG_XY = (21, 26)
FAR_DX = -1
DARKER = {"SK": "W3", "W3": "W2", "W2": "W1", "W1": "K2", "F2": "B2", "B2": "B1", "B1": "B0", "B0": "K1",
          "R3": "R2", "R2": "R1", "R1": "R0"}


# Near leg part for pose name (stand, fwd, back, lift), placed relative to the hip.
def leg(pose, far=False):
    grids = {"stand": (LEG_STAND, 0, 0), "fwd": (LEG_FWD, 0, 0), "back": (LEG_BACK, -4, 0),
             "lift": (LEG_LIFT, -1, 0)}
    rows, dx, dy = grids[pose]
    p = Part(rows, LEG_XY[0] + dx + (FAR_DX if far else 0), LEG_XY[1] + dy, group="legs")
    return p.recolor(DARKER) if far else p


# Arm part for pose name (hang, fwd, back); far arms are darker and sit one pixel back.
def arm(pose, far=False):
    grids = {"hang": (ARM_HANG, 0), "fwd": (ARM_FWD, 0), "back": (ARM_BACK, -2)}
    rows, dx = grids[pose]
    p = Part(rows, ARM_XY[0] + dx + (FAR_DX if far else 0), ARM_XY[1])
    return p.recolor(DARKER) if far else p


# Side walk/idle frame from leg poses, arm poses and a body offset dy.
def pose(near_leg="stand", far_leg="stand", near_arm="hang", far_arm="hang", dy=0, breath=0):
    b = dy + breath
    return [arm(far_arm, True).at(0, b), leg(far_leg, True), leg(near_leg),
            Part(SHEATH, 20, 25 + b, sep=False), Part(TORSO, *TORSO_XY).at(0, b),
            Part(HILT, 28, 23 + b),
            Part(HEAD, *HEAD_XY).at(0, b), arm(near_arm).at(0, b)]

ARM_DRAWN = """
.......EE.
......eEEe
.....eEee.
....sReR..
...sSW....
..sSW.....
.ynb......
.nBb......
sSW.......
sSSW......
.SW.......
"""

ARM_THRUST = """
.EE.............
eEEeSsssynBsss..
eEeeSSSSnBBSSSs.
.Ree.WWWbbbSWW..
"""

ARM_UP = """
sS.......
sSW......
.nBb.....
.nBb.....
..sSW....
..sSW....
...sSW...
...sSW...
....sSW..
....sSW..
.....eEE.
.....eEEe
......eEe
......Ree
"""

HEAD_BOW = """
...12222211..
.112333333221
1233333333321
1233333333321
1233333322221
1233322222221
123322221sss.
1222Wsssssss.
.122WSssssss.
..12SSswwsss.
...SSSssssssS
.....SSSSSS..
"""

LEG_KNEEL_NEAR = """
sSW.......
sSSssSSW..
.sSSSSSWnb
.......nBb
.......nBb
.......BBb
.......bSb
.......nBBb
"""

LEG_KNEEL_FAR = """
.......sSW
.......sSW
......sSW.
.bBBBBnBb.
bBBBBBBBb.
"""

HEAD_DEAD = """
...12222211..
.112333333221
1233333333221
1233333322221
12333222222s.
123322221sss.
1232222sswws.
1222WsssWwss.
.122WSssssssS
..12SSsssssS.
...SSSsssSS..
.....SSSSS...
"""
