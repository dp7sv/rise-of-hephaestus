from hhart.grid import blank, compose, grid, outline, recolor

from .palette import PAL

EXTRA = {
    "SG0": (86, 108, 82), "SG1": (134, 158, 116), "SG2": (186, 204, 164),
}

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


# RGB of a palette key or an EXTRA key.
def rgb(key):
    return EXTRA[key] if key in EXTRA else PAL[key]


# A w x h frame with each (image, x, y) composited in order.
def frame(w, h, *parts):
    return compose(blank(w, h), *parts)


# Copy of an image with palette keys swapped by a key -> key mapping.
def swap(image, mapping):
    return recolor(image, {rgb(k): rgb(v) for k, v in mapping.items()})


# Raise if any frame of a sprite uses colours outside the palette and EXTRA.
def check(name, frames):
    allowed = set(EXTRA.values())
    for i, f in enumerate(frames):
        bad = {c: n for c, n in PAL.stray(f).items() if c not in allowed}
        if bad:
            raise ValueError(f"{name}[{i}]: off-palette colours {sorted(bad.items())[:6]}")


# Copy of an image with the outer K0 outline (K0 pixels touching transparency) removed.
def strip_outline(image):
    out = image.convert("RGBA").copy()
    src = image.convert("RGBA").load()
    px = out.load()
    w, h = out.size
    k0 = PAL["K0"]
    for y in range(h):
        for x in range(w):
            if src[x, y][3] and src[x, y][:3] == k0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    u, v = x + dx, y + dy
                    if not (0 <= u < w and 0 <= v < h) or not src[u, v][3]:
                        px[x, y] = (0, 0, 0, 0)
                        break
    return out


# Copy of an image with a fresh 1 px K0 outline around its opaque pixels.
def reoutline(image):
    return outline(image, PAL["K0"])


# Re-cut an image into horizontal bands (y0, y1, dx, dy) moved by their offsets, outline redrawn; margin px are added on every side.
def bands(image, specs, margin=4):
    src = strip_outline(image)
    out = blank(src.width + 2 * margin, src.height + 2 * margin)
    for y0, y1, dx, dy in specs:
        part = src.crop((0, y0, src.width, y1))
        out.alpha_composite(part, (margin + dx, margin + y0 + dy))
    return reoutline(out)
