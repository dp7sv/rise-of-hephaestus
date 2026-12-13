from hhart.grid import blank, compose, grid

from .palette import PAL

CHARS = {
    "0": "K0", "1": "K1", "2": "K2", "3": "K3", "4": "K4", "5": "K5", "6": "K6", "7": "K7", "8": "K8",
    "r": "R0", "R": "R1", "e": "R2", "E": "R3",
    "f": "F0", "F": "F1", "y": "F2", "Y": "F3",
    "b": "B0", "B": "B1", "n": "B2", "N": "N1",
    "v": "V0", "V": "V1", "u": "U0", "o": "O3",
    "p": "P0", "P": "P1", "a": "A0", "h": "H0", "H": "H1",
    "w": "W1", "W": "W2",
    "d": "E0", "D": "E1", "c": "E2",
    "g": "G0", "G": "G1", "j": "G2", "J": "G3", "x": "X0",
}


# RGBA image of a char grid (rows as a list or a block string); "." is transparent; even pads ragged rows.
def img(rows, name="enemies_a", extra=None, even=False):
    if isinstance(rows, str):
        rows = rows.strip("\n").splitlines()
    if even:
        w = max(len(r) for r in rows)
        rows = [r.ljust(w, ".") for r in rows]
    m = dict(CHARS)
    if extra:
        m.update(extra)
    return grid(rows, {c: rgb(k) for c, k in m.items()}, name)


# RGB of a palette key.
def rgb(key):
    return PAL[key]


# A w x h frame with each (image, x, y) composited in order.
def frame(w, h, *parts):
    return compose(blank(w, h), *parts)


# Raise if any frame of a sprite uses colours outside the palette.
def check(name, frames):
    for i, f in enumerate(frames):
        bad = PAL.stray(f)
        if bad:
            raise ValueError(f"{name}[{i}]: off-palette colours {sorted(bad.items())[:6]}")
