from PIL import Image

BAYER4 = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


# Ordered-dither threshold in [0, 1) for a pixel.
def bayer(x, y):
    return (BAYER4[y & 3][x & 3] + 0.5) / 16.0


# Perceptual-ish squared distance between two RGB colours.
def distance(a, b):
    return 2 * (a[0] - b[0]) ** 2 + 4 * (a[1] - b[1]) ** 2 + 3 * (a[2] - b[2]) ** 2


class Palette:
    # Named colours (key -> RGB) grouped into ramps (name -> keys, dark to light); every colour must be in a ramp.
    def __init__(self, colors, ramps):
        self.colors = {k: tuple(v) for k, v in colors.items()}
        self.ramps = {n: list(keys) for n, keys in ramps.items()}
        self.home = {}
        for name, keys in self.ramps.items():
            for k in keys:
                if k not in self.colors:
                    raise ValueError(f"ramp {name}: unknown colour {k}")
                self.home.setdefault(k, name)
        loose = [k for k in self.colors if k not in self.home]
        if loose:
            raise ValueError(f"colours in no ramp: {loose}")
        self.by_rgb = {v: k for k, v in self.colors.items()}

    # RGB of a key.
    def __getitem__(self, key):
        return self.colors[key]

    def __contains__(self, key):
        return key in self.colors

    def __len__(self):
        return len(self.colors)

    # RGBA of a key with the given alpha.
    def rgba(self, key, a=255):
        return self.colors[key] + (a,)

    # Keys of a ramp, dark to light.
    def ramp(self, name):
        return list(self.ramps[name])

    # Key n steps lighter (n > 0) or darker (n < 0) along its home ramp or a given ramp, clamped at the ends.
    def step(self, key, n, ramp=None):
        keys = self.ramps[ramp or self.home[key]]
        i = keys.index(key) if key in keys else min(range(len(keys)), key=lambda j: distance(self[keys[j]], self[key]))
        return keys[max(0, min(len(keys) - 1, i + n))]

    # Char palette for hhart.grid.grid from a char -> key mapping.
    def chars(self, mapping):
        return {c: self.colors[k] for c, k in mapping.items()}

    # Key whose RGB is exactly rgb, or None.
    def key_of(self, rgb):
        return self.by_rgb.get(tuple(rgb[:3]))

    # Nearest key to an RGB colour, optionally among a subset of keys.
    def nearest(self, rgb, keys=None):
        return min(keys or self.colors, key=lambda k: distance(self.colors[k], rgb))

    # Copy of img with every opaque pixel snapped to the nearest palette colour and alpha snapped to 0 or 255.
    def quantize(self, img, keys=None):
        out = img.convert("RGBA").copy()
        px = out.load()
        cache = {}
        for y in range(out.height):
            for x in range(out.width):
                r, g, b, a = px[x, y]
                if a < 128:
                    px[x, y] = (0, 0, 0, 0)
                    continue
                if (r, g, b) not in cache:
                    cache[(r, g, b)] = self.colors[self.nearest((r, g, b), keys)]
                px[x, y] = cache[(r, g, b)] + (255,)
        return out

    # Off-palette RGB colours used by opaque pixels, mapped to their pixel counts (empty if clean).
    def stray(self, img):
        bad = {}
        for count, (r, g, b, a) in img.convert("RGBA").getcolors(1 << 24) or []:
            if a and (r, g, b) not in self.by_rgb:
                bad[(r, g, b)] = bad.get((r, g, b), 0) + count
        return bad

    # Raise ValueError if img uses colours outside the palette.
    def check(self, img, name="image"):
        bad = self.stray(img)
        if bad:
            top = sorted(bad.items(), key=lambda kv: -kv[1])[:6]
            raise ValueError(f"{name}: {len(bad)} off-palette colours, e.g. {top}")


# Pick from a list of colours at fractional position t in [0, 1], dithered with the Bayer matrix at (x, y).
def ramp_pick(colors, t, x, y):
    t = max(0.0, min(1.0, t)) * (len(colors) - 1)
    i = int(t)
    if i + 1 < len(colors) and t - i > bayer(x, y):
        i += 1
    return colors[i]


# RGBA image dithered between colours a and b: t is a float, an "L" image or f(x, y) -> [0, 1]
# giving the share of b; pixels where mask (an "L"/"1" image) is 0 stay transparent.
def dither(size, a, b, t, mask=None):
    w, h = size
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    px = out.load()
    tp = t.convert("L").load() if isinstance(t, Image.Image) else None
    mp = mask.convert("L").load() if mask is not None else None
    ca, cb = tuple(a[:3]) + (255,), tuple(b[:3]) + (255,)
    for y in range(h):
        for x in range(w):
            if mp is not None and not mp[x, y]:
                continue
            v = tp[x, y] / 255 if tp else (t(x, y) if callable(t) else t)
            px[x, y] = cb if v > bayer(x, y) else ca
    return out


# Linear 0..1 gradient function across a box, for dither(); direction "x", "y", "-x" or "-y".
def gradient(w, h, direction="y"):
    sign = -1 if direction.startswith("-") else 1
    axis = direction[-1]

    def f(x, y):
        v = x / max(w - 1, 1) if axis == "x" else y / max(h - 1, 1)
        return v if sign > 0 else 1 - v
    return f
