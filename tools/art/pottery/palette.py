from hhart.color import Palette

COLORS = {
    "K0": (26, 18, 16), "K1": (66, 36, 26),
    "C0": (146, 66, 36), "C1": (204, 104, 54), "C2": (234, 152, 94),
    "W0": (240, 226, 192), "W1": (204, 182, 142), "W2": (178, 154, 116),
    "R0": (112, 26, 24), "R1": (198, 46, 38),
    "F0": (246, 160, 32), "F1": (255, 226, 120),
    "L0": (56, 124, 220), "L1": (176, 220, 255),
    "M0": (196, 40, 160), "M1": (250, 150, 228),
    "S0": (20, 40, 54), "S1": (36, 84, 104), "S2": (110, 170, 172),
    "V0": (30, 38, 24), "V1": (74, 92, 44), "V2": (140, 156, 72),
}

RAMPS = {
    "glaze": ["K0", "K1"],
    "clay": ["C0", "C1", "C2"],
    "slip": ["W2", "W1", "W0"],
    "red": ["R0", "R1"],
    "fire": ["F0", "F1"],
    "frost": ["L0", "L1"],
    "soul": ["M0", "M1"],
    "sea": ["S0", "S1", "S2"],
    "olive": ["V0", "V1", "V2"],
}

PAL = Palette(COLORS, RAMPS)

FLAME_KEYS = {"phlegethon": ("F0", "F1"), "lethe": ("L0", "L1"), "acheron": ("M0", "M1")}

GROUND = {
    "hades": {"ground": "K0", "line": "K1", "accent": "R1"},
    "ocean": {"ground": "S0", "line": "S1", "accent": "S2"},
    "forest": {"ground": "V0", "line": "V1", "accent": "V2"},
    "olympus": {"ground": "W1", "line": "W2", "accent": "F0"},
    "etna": {"ground": "K1", "line": "K0", "accent": "R1"},
}


# RGB of a palette key.
def rgb(key):
    return PAL[key]


# RGBA of a palette key.
def rgba(key, a=255):
    return PAL.rgba(key, a)
