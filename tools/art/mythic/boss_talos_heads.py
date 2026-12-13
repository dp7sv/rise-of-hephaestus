KEYS = {
    "0": "K0", "1": "K1", "2": "K2", "e": "K8", "E": "H1",
    "r": "R1", "R": "R2", "g": "R3", "f": "F0", "F": "F1", "y": "F2", "Y": "F3",
}

# Front head, 21 wide; pivot is the top of the centre column. s = shaded bronze, d/D darker, l/L lighter.
HEAD = [
    ".......sssssss.......",
    ".....sssssLDssss.....",
    "....ssssssLDsssss....",
    "...sssssssLDssssss...",
    "..ssssssssLDsssssss..",
    "..ssssssssLDsssssss..",
    ".sssssssssLDssssssss.",
    ".lllllllllllllllllll.",
    ".sssssssssssssssssss.",
    ".DDDDDDDDDDDDDDDDDDD.",
    ".sDDDDDDDlsdDDDDDDDs.",
    ".sDDeEeeDlsdDeEeeDDs.",
    ".sDddeeddlsdddeeddDs.",
    ".sdsssssslsdssssssds.",
    ".sdssssslssdDsssssds.",
    ".sdsssssdDDDdsssssds.",
    ".sdsssDsssssssDsssds.",
    ".sdssssDDDDDDDssssds.",
    ".sdssssslllllsssssds.",
    "..Dsssssssssssssssd..",
    "...sssssssssssssss...",
    "....ddddddddddddd....",
    ".....ddddddddddd.....",
]
HEAD_PIVOT = (10, 0)

# Row replacements for face variants.
FACES = {
    "calm": {},
    "grim": {
        9: ".DDDDDDDDDDDDDDDDDDD.",
        10: ".sDDDDDDDlsdDDDDDDDs.",
        11: ".sDDdeEedlsdDeEedDDs.",
        12: ".sDdddddlssddddddDDs.",
        16: ".sdsssssssssssssssds.",
        17: ".sdssssDDDDDDDssssds.",
        18: ".sdsssssssssssssssds.",
    },
    "dazed": {
        11: ".sDDdDDdDlsdDdDDdDDs.",
        12: ".sDddeEedlsdddeEedDs.",
        16: ".sdsssssDDDDDsssssds.",
        17: ".sdsssssDrrrDsssssds.",
        18: ".sdssssslDDDlsssssds.",
    },
    "shout": {
        16: ".sdsssssDDDDDsssssds.",
        17: ".sdssssDDrrrDDssssds.",
        18: ".sdssssslDDDlsssssds.",
    },
}

# Fist hanging at the side, knuckles toward the viewer; pivot is the top centre (the wrist).
FIST = [
    ".sssssss.",
    "sssssssss",
    "sssssssss",
    "lllllllls",
    "sdsdsdsds",
    "sdsdsdsds",
    "sDsDsDsDs",
    ".ddddddd.",
]
FIST_PIVOT = (4, 0)

# Open hand, palm to the viewer, fingers up; pivot is the bottom centre (the wrist).
PALM = [
    "....ss.ss...",
    "....ss.ss...",
    ".ss.ss.ss.ss",
    ".ss.ss.ss.ss",
    ".ss.ss.ss.ss",
    ".ssdssdssdss",
    ".sssssssssss",
    "ssssssssssss",
    "ssssssssssss",
    ".sssssssssss",
    ".ssssssssss.",
    "..dddddddd..",
]
PALM_PIVOT = (6, 11)

# Open hand flung out to the right, fingers pointing right; pivot is the left middle (the wrist).
FLUNG = [
    "...sssss.....",
    ".ssssssssssss",
    "sssssssdddddd",
    "ssssssssssss.",
    "sssssssdddddd",
    "ssssssssssss.",
    ".sssssdddddd.",
    "..ssssssss...",
]
FLUNG_PIVOT = (0, 4)

# Foot seen from the front; pivot is the top centre (the ankle). Mirrored for the other foot.
FOOT = [
    "...sssssss...",
    "..sssssssss..",
    ".sssssssssss.",
    "lllllllllllll",
    "sdsdsdsssssss",
    "DDDDDDDDDDDDD",
]
FOOT_PIVOT = (6, 0)

# Foot raised in a stride, toes tipped down toward the viewer; pivot is the top centre.
FOOT_UP = [
    "..sssssssss..",
    ".sssssssssss.",
    "sssssssssssss",
    "sssssssssssss",
    "lllllllllllll",
    "sdsdsdsssssss",
    ".dDdDdDDDDDD.",
]
FOOT_UP_PIVOT = (6, 0)

# Sole turned to the viewer, toes up, heel down; the nail sits in the heel. Pivot is the heel's bottom centre.
SOLE = [
    "...........LLL..",
    ".....ll.ll.Lsss.",
    "..ll.ss.ss.ssss.",
    "..ss.ss.ss.ssss.",
    "..sssssssssssss.",
    ".ssssssssssssss.",
    ".ssssssssssssss.",
    ".DDDDDDDDDDDDDD.",
    ".sssssssssssss..",
    "..ssssssssssss..",
    "..sssssssssss...",
    "...ssssssssss...",
    "...ssssssssss...",
    "..ssssssssssss..",
    "..DDDDDDDDDDDD..",
    ".ssssssssssssss.",
    ".ssssssssssssss.",
    ".ssssssssssssss.",
    ".ssssssssssssss.",
    ".ssssssssssssss.",
    "..ssssssssssss..",
    "...dddddddddd...",
]
SOLE_PIVOT = (8, 21)
SOLE_NAIL = (8, 17)

# The bronze nail stopping the vein, large (exposed heel) and small (ankle).
NAIL = [
    "..rrr..",
    ".rgfgr.",
    "rgfFfgr",
    "rfFYFfr",
    "rgfFfgr",
    ".rgfgr.",
    "..rrr..",
]
NAIL_SMALL = [
    ".r.",
    "rFr",
    ".r.",
]

# A gobbet of molten bronze, lit from the top left.
GOBBET = [
    "...rRRRr...",
    ".rRgffggRr.",
    "rRgfFFffgRr",
    "RgfFyYyFfgR",
    "RgfyYYYyFgR",
    "RgfFyYyFfgR",
    "rRgfFFffgRr",
    ".rRggfggRr.",
    "..rRRgRRr..",
    "....rRr....",
    ".....r.....",
]

DROP = [
    ".R.",
    "RfR",
    ".R.",
]

STAR = [
    "..f..",
    "..y..",
    "fyYyf",
    "..y..",
    "..f..",
]
SPARK = [
    ".f.",
    "fYf",
    ".f.",
]


# Head rows for a face variant.
def head(face="calm"):
    rows = list(HEAD)
    for i, r in FACES[face].items():
        rows[i] = r
    return rows
