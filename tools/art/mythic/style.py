import math
import random
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

from hhart import FONT_PATH
from hhart.color import bayer

from .palette import LIGHT_DOWN, LIGHT_UP, PAL, RIM
from . import seed

TILE = 16
GHOST_SET = ["K1", "K2", "K3", "K4", "K5", "K6", "K7", "V0", "V1", "W1", "W2", "R0"]
SHEET_BG = "K4"


# Shift a key by n light levels using the mock-up's light tables (positive warmer, negative darker),
# falling back to the key's ramp for colours the tables do not cover.
def shift(key, n):
    for _ in range(abs(n)):
        table = LIGHT_UP if n > 0 else LIGHT_DOWN
        key = table[key] if key in table else PAL.step(key, 1 if n > 0 else -1)
    return key


class Canvas:
    # Palette-key pixel canvas (None = transparent) with a per-pixel "unlit" mask for emissive pixels.
    def __init__(self, w, h, fill="K0"):
        self.w, self.h = w, h
        self.px = [[fill] * w for _ in range(h)]
        self.nolight = [[False] * w for _ in range(h)]

    # Set a pixel if inside bounds; nolight marks it emissive so lighting skips it.
    def set(self, x, y, k, nolight=False):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = k
            if nolight:
                self.nolight[y][x] = True

    # Read a pixel key, clamped to the edges.
    def get(self, x, y):
        return self.px[min(max(y, 0), self.h - 1)][min(max(x, 0), self.w - 1)]

    # Fill the rectangle x0..x1, y0..y1 (exclusive ends).
    def rect(self, x0, y0, x1, y1, k, nolight=False):
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.set(x, y, k, nolight)

    # Draw a key grid (from seed.keys or crop) at (x0, y0); ("ghost", key) pixels blend 55% over what is below.
    def blit(self, spr, x0, y0):
        for j, row in enumerate(spr):
            for i, k in enumerate(row):
                if k is None:
                    continue
                x, y = x0 + i, y0 + j
                if not (0 <= x < self.w and 0 <= y < self.h):
                    continue
                if isinstance(k, tuple):
                    below = self.px[y][x]
                    top = PAL[k[1]]
                    if below is None:
                        k = k[1]
                    else:
                        under = PAL[below]
                        k = PAL.nearest(tuple(int(under[c] * 0.45 + top[c] * 0.55) for c in range(3)), GHOST_SET)
                self.px[y][x] = k

    # Draw an RGBA image at (x0, y0); opaque pixels snap to the nearest palette key.
    def paste(self, img, x0, y0):
        self.blit(keys_of(img), x0, y0)

    # Key grid of the region x0..x1, y0..y1.
    def crop(self, x0, y0, x1, y1):
        return [self.px[y][x0:x1] for y in range(y0, y1)]

    # RGBA image of the canvas (None pixels transparent).
    def image(self):
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata([PAL.rgba(k) if k else (0, 0, 0, 0) for row in self.px for k in row])
        return img


# Key grid from an RGBA image (alpha < 128 -> None, off-palette colours -> nearest key).
def keys_of(img):
    img = img.convert("RGBA")
    px = img.load()
    out = []
    for y in range(img.height):
        row = []
        for x in range(img.width):
            r, g, b, a = px[x, y]
            row.append(None if a < 128 else (PAL.key_of((r, g, b)) or PAL.nearest((r, g, b))))
        out.append(row)
    return out


# RGBA image from a key grid.
def image_of(spr):
    c = Canvas(len(spr[0]), len(spr), None)
    c.blit(spr, 0, 0)
    return c.image()


# Mirror a key grid horizontally.
def flip(spr):
    return [list(reversed(r)) for r in spr]


# Rim light: lift pixels just inside the outer K0 outline on the lit sides (dirs, e.g. [(-1, 0), (0, -1)]) one step.
def rim(spr, dirs):
    h, w = len(spr), len(spr[0])

    def empty(x, y):
        return not (0 <= x < w and 0 <= y < h) or spr[y][x] is None

    def outer(x, y):
        if empty(x, y):
            return True
        if spr[y][x] != "K0":
            return False
        return any(empty(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    out = [r[:] for r in spr]
    for y in range(h):
        for x in range(w):
            k = spr[y][x]
            if k is None or k == "K0" or isinstance(k, tuple):
                continue
            if any(outer(x + dx, y + dy) for dx, dy in dirs):
                out[y][x] = RIM.get(k, k)
    return out


# Rim light applied to an RGBA image; light from the top left by default.
def rim_image(img, dirs=((-1, 0), (0, -1))):
    return image_of(rim(keys_of(img), list(dirs)))


# The mock-up's lit character grids as key grids: hero_cast, hero_idle, skeleton, urchin.
def lit(name):
    return rim(seed.keys(getattr(seed, name)), seed.RIM_DIRS[name])


# One floor slab: bevel (light top/left, dark bottom/right), mortar line, random wear, crack and pebble.
def slab(cv, x0, y0, w, h, rng):
    base = rng.choice(["K3", "K3", "K3", "K4"])
    hi = "K4" if base == "K3" else "K5"
    lo = "K2" if base == "K3" else "K3"
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            lx, ly = x - x0, y - y0
            if lx == w - 1 or ly == h - 1:
                k = "K1"
            elif ly == 0 or lx == 0:
                k = hi
            elif lx == w - 2 or ly == h - 2:
                k = lo
            else:
                k = base
            cv.set(x, y, k)
    if w >= 32 and rng.random() < 0.3:
        wx, wy = x0 + rng.randint(4, w - 12), y0 + rng.randint(4, h - 8)
        for j, r in enumerate([".xxxx.", "xxxxxxx", ".xxxxx."]):
            for i, c in enumerate(r):
                if c == "x":
                    cv.set(wx + i, wy + j, lo)
    if rng.random() < 0.22:
        x, y = x0 + rng.randint(3, w - 4), y0 + rng.randint(2, h - 4)
        dx = rng.choice([-1, 1])
        for _ in range(rng.randint(6, 12)):
            if not (x0 + 1 < x < x0 + w - 2 and y0 + 1 < y < y0 + h - 2):
                break
            cv.set(x, y, "K1")
            cv.set(x + 1, y, hi if cv.get(x + 1, y) == base else cv.get(x + 1, y))
            if rng.random() < 0.55:
                y += 1
            else:
                x += dx
    if rng.random() < 0.2:
        px, py = x0 + rng.randint(3, w - 5), y0 + rng.randint(3, h - 4)
        cv.set(px, py, "K5")
        cv.set(px + 1, py, "K4")
        cv.set(px, py + 1, "K1")
        cv.set(px + 1, py + 1, "K1")


# Fill rect (x0, y0, x1, y1) with slabs in 32 px cells, randomly whole, halved or quartered.
def floor(cv, rng, rect):
    x0, y0, x1, y1 = rect
    for cy in range(y0, y1, 32):
        for cx in range(x0, x1, 32):
            mode = rng.random()
            if mode < 0.45:
                slab(cv, cx, cy, 32, 32, rng)
            elif mode < 0.75:
                slab(cv, cx, cy, 32, 16, rng)
                slab(cv, cx, cy + 16, 32, 16, rng)
            elif mode < 0.92:
                slab(cv, cx, cy, 16, 32, rng)
                slab(cv, cx + 16, cy, 16, 32, rng)
            else:
                for oy in (0, 16):
                    for ox in (0, 16):
                        slab(cv, cx + ox, cy + oy, 16, 16, rng)


# Wall tops seen from above: dark 16 px blocks in running bond, everywhere outside the room rect.
def wall_tops(cv, rect):
    x0, y0, x1, y1 = rect
    for y in range(cv.h):
        for x in range(cv.w):
            if x0 <= x < x1 and y0 <= y < y1:
                continue
            bx, by = x // 16, y // 16
            lx, ly = x % 16, y % 16
            if (by % 2) == 1:
                lx = (x + 8) % 16
            k = "K2" if (bx * 7 + by * 3) % 4 else "K1"
            if lx == 15 or ly == 15:
                k = "K0"
            elif ly == 0:
                k = shift(k, 1) if k == "K1" else "K3"
            cv.set(x, y, k)


# North wall front face from x0 to x1 between rows top and bottom: cap, Greek-key frieze, brick courses.
def wall_face(cv, x0, x1, top=8, bottom=32):
    for x in range(x0, x1):
        for y in range(top, bottom):
            r = y - top
            if r < 2:
                k = "K4" if r == 0 else "K1"
            elif r < 8:
                k = seed.GREEK_KEY_CHARS[seed.GREEK_KEY[r - 2][(x - 4) % 8]]
            elif r == 8:
                k = "K1"
            else:
                row, ly = (r - 9) // 5, (r - 9) % 5
                lx = (x + (0 if row % 2 == 0 else 8)) % 16
                if ly == 4 or lx == 15:
                    k = "K1"
                elif ly == 0 or lx == 0:
                    k = "K5"
                elif ly == 3:
                    k = "K3"
                else:
                    k = "K4"
                if y >= bottom - 3:
                    k = shift(k, -1)
            cv.set(x, y, k)


# Two-pixel lips where the side and bottom walls meet the floor of rect.
def wall_lips(cv, rect):
    x0, y0, x1, y1 = rect
    for y in range(y0, y1 + 2):
        cv.set(x0 - 1, y, "K4")
        cv.set(x0 - 2, y, "K3")
        cv.set(x1, y, "K3")
        cv.set(x1 + 1, y, "K2")
    for x in range(x0 - 2, x1 + 2):
        cv.set(x, y1, "K5")
        cv.set(x, y1 + 1, "K4")


# The full wall ring around room rect with a north face of the given thickness.
def walls(cv, rect, wall=32):
    wall_tops(cv, rect)
    wall_face(cv, rect[0] - 4, rect[2] + 4, 8, wall)
    wall_lips(cv, rect)


# Fiery open doorway: dithered blood-to-flame gradient top to bottom with darker bands and embers (emissive).
def door_glow(cv, x0, x1, y0, y1, embers=((12, 20), (40, 14), (27, 24), (50, 26), (20, 9))):
    steps = ["R0", "R0", "R1", "R1", "R2", "R3", "F0", "F1"]
    span = y1 - y0
    for y in range(y0, y1):
        for x in range(x0, x1):
            t = (y - y0) / (span - 1) * (len(steps) - 1)
            i = int(t)
            if t - i > bayer(x, y) and i + 1 < len(steps):
                i += 1
            k = steps[i]
            if (y - y0) % 6 == 5 and y - y0 > 6:
                k = shift(k, -1)
            cv.set(x, y, k, nolight=True)
    for ex, ey in embers:
        cv.set(x0 + ex, y0 + ey, "F2", True)
        cv.set(x0 + ex, y0 + ey - 1, "F1", True)


# Dark doorway fading from black at the far side; side is "w", "e", "n" or "s" (the wall it sits in).
def door_dark(cv, x0, x1, y0, y1, side):
    for y in range(y0, y1):
        for x in range(x0, x1):
            if side in "we":
                d = x - x0 if side == "w" else x1 - 1 - x
                n = x1 - x0
            else:
                d = y - y0 if side == "n" else y1 - 1 - y
                n = y1 - y0
            t = d / n
            k = "K0" if t < 0.55 else ("K1" if t < 0.8 else "K2")
            if (side in "we" and x % 6 == 5) or (side in "ns" and (y1 - y) % 6 == 0):
                k = "K0"
            cv.set(x, y, k)


# Locked door with iron bars across x0..x1, y0..y1 (bars vertical) and a bronze lock plate (emissive black).
def door_bars(cv, x0, x1, y0, y1):
    for x in range(x0, x1):
        for y in range(y0, y1):
            cv.set(x, y, "K0", True)
    for y in (y0 + 6, y1 - 9):
        for x in range(x0, x1):
            cv.set(x, y - 1, "K0", True)
            cv.set(x, y, "K6", True)
            cv.set(x, y + 1, "K5", True)
            cv.set(x, y + 2, "K4", True)
            cv.set(x, y + 3, "K0", True)
    for x in range(x0 + 2, x1 - 2, 6):
        for y in range(y0, y1):
            cv.set(x - 1, y, "K0", True)
            cv.set(x, y, "K7", True)
            cv.set(x + 1, y, "K5", True)
            cv.set(x + 2, y, "K0", True)
        for yy in (y0 + 4, y1 - 11):
            cv.set(x, yy, "K8", True)
    lx, ly = x0 + 2, (y0 + y1) // 2 - 5
    cv.rect(lx, ly, lx + 9, ly + 10, "K0", True)
    cv.rect(lx + 1, ly + 1, lx + 8, ly + 9, "B1", True)
    cv.rect(lx + 1, ly + 1, lx + 7, ly + 2, "B2", True)
    cv.set(lx + 4, ly + 4, "K0", True)
    cv.set(lx + 4, ly + 5, "K0", True)


# 6 px stone door jamb; vertical from (x, y0) to y1, or horizontal from (x0=y0 arg) when horizontal is set.
def pillar(cv, x, y0, y1, horizontal=False, cap=None):
    for t in range(y0, y1):
        for i in range(6):
            k = "K6" if i == 1 else ("K5" if i < 4 else "K3")
            if i in (0, 5) or t == cap:
                k = "K0"
            if horizontal:
                cv.set(t, x + i, k)
            else:
                cv.set(x + i, t, k)


# Signed lava field for a union of circles (cx, cy, r): positive inside, roughly px from the edge, wobbly.
def lava_field(circles, x, y):
    f = max(r - math.hypot(x - cx, y - cy) for cx, cy, r in circles)
    f += 1.6 * math.sin(x * 0.37 + 1.3) * math.cos(y * 0.29) + 1.0 * math.sin(x * 0.71 + y * 0.53)
    return f


# Lava key for a pixel f px inside the pool edge: black rim, crust, hot lip, molten core with veins and plates.
def lava_at(f, x, y, seed_=0.0):
    if f < 1.2:
        return "K0"
    if f < 3.6:
        return "R0" if (math.sin(x * 0.9 + seed_) + math.sin(y * 1.1)) > 1.1 else "K1"
    if f < 4.8:
        return "R1"
    if f < 6.0:
        return "R2"
    s = seed_
    wx = x + 4 * math.sin(y * 0.21 + s) + 2 * math.sin(y * 0.53 + x * 0.2)
    wy = y + 4 * math.sin(x * 0.17 - s) + 2 * math.cos(x * 0.47 - y * 0.15)
    a = math.sin(wx * 0.19 + s) + math.sin(wy * 0.23 + 0.5 * s) + 0.7 * math.sin((wx + wy) * 0.11)
    plate = math.sin(wx * 0.27 + s * 2) * math.sin(wy * 0.25 + s) + 0.25 * math.sin(x * 0.6 + y * 0.4)
    k = "F0" if f < 11 else "F1"
    if abs(a) < 0.12:
        k = "F3" if f > 10 else "F2"
    elif abs(a) < 0.32:
        k = "F2" if f > 10 else "F1"
    elif plate > 0.7 and f > 8:
        k = "R2" if plate < 0.8 else "R1"
        if plate > 0.95:
            k = "R0"
    return k


# Paint a lava pool from circles onto the canvas (emissive).
def lava(cv, circles, seed_):
    xs = [c[0] for c in circles]
    ys = [c[1] for c in circles]
    rmax = max(c[2] for c in circles)
    for y in range(min(ys) - rmax - 6, max(ys) + rmax + 6):
        for x in range(min(xs) - rmax - 6, max(xs) + rmax + 6):
            f = lava_field(circles, x, y)
            if f >= 0:
                cv.set(x, y, lava_at(f, x, y, seed_), nolight=True)


# Paint lava from an inner-distance field (hhart.noise.pool/blob) at offset (ox, oy); time shifts the flow.
def lava_from_field(cv, field, seed_=0.0, ox=0, oy=0):
    for y, row in enumerate(field):
        for x, f in enumerate(row):
            if f > 0:
                cv.set(ox + x, oy + y, lava_at(f, x, y, seed_), nolight=True)


# Light intensity at (x, y): lights are ("pt", x, y, rx, ry, power) or ("pool", circles, radius, power).
def light_at(lights, x, y):
    s = 0.0
    for L in lights:
        if L[0] == "pool":
            _, circles, rad, power = L
            d = max(0.0, -lava_field(circles, x, y))
            s += power * max(0.0, 1 - d / rad) ** 1.6
        else:
            _, lx, ly, rx, ry, power = L
            d = math.hypot((x - lx) / rx, (y - ly) / ry)
            s += power * max(0.0, 1 - d) ** 1.6
    return s


# Warm light from lights plus a vignette toward the edges of rect, stepped through the light tables with dithering.
def apply_lighting(cv, lights, rect=None, vignette=(0.4, 2.0)):
    w, h = cv.w, cv.h
    cx, cy = w / 2, h / 2 + 10
    for y in range(h):
        for x in range(w):
            if cv.nolight[y][x] or cv.px[y][x] is None:
                continue
            n = min(light_at(lights, x, y), 1.0) * 3.0
            if rect and vignette:
                vx = min(max(x, rect[0] + 8), rect[2] - 8)
                vy = min(max(y, rect[1] + 8), rect[3] - 8)
                v = max(abs(vx - cx) / (w / 2), abs(vy - cy) / (h / 2))
                n -= max(0.0, (v - vignette[0]) / (1 - vignette[0])) * vignette[1]
            lvl = math.floor(n)
            frac = n - lvl
            if frac > 0.66 or (frac > 0.33 and (x + y) % 2 == 0):
                lvl += 1
            if lvl:
                cv.px[y][x] = shift(cv.px[y][x], lvl)


# Glow: brighten an elliptical area around (cx, cy) by up to power*3 light steps, dithered.
def glow(cv, cx, cy, rx, ry, power=1.0):
    apply_lighting(cv, [("pt", cx, cy, rx, ry, power)], None)


# Soft elliptical ground shadow: darken two steps in the core, one step dithered at the edge.
def drop_shadow(cv, cx, cy, rx, ry):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            d = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
            if d < 0.7:
                n = 2
            elif d < 1.0:
                n = 2 if bayer(x, y) < (1.0 - d) / 0.3 * 0.5 else 1
            elif d < 1.25:
                n = 1 if bayer(x, y) < 0.5 else 0
            else:
                n = 0
            if n and 0 <= x < cv.w and 0 <= y < cv.h and cv.px[y][x]:
                cv.px[y][x] = shift(cv.px[y][x], -n)


# Contact shadow: dithered dark band under the north wall and beside the west wall of rect.
def wall_shadows(cv, rect):
    x0, y0, x1, y1 = rect
    for x in range(x0, x1):
        for d in range(6):
            y = y0 + d
            if d < 3 or bayer(x, y) < (6 - d) / 6:
                cv.px[y][x] = shift(cv.px[y][x], -1)
    for y in range(y0, y1):
        for d in range(3):
            x = x0 + d
            if d < 1 or bayer(x, y) < 0.5:
                cv.px[y][x] = shift(cv.px[y][x], -1)


# 1 px line; k is a key or f(i) -> key or None for patterns.
def line(cv, x0, y0, x1, y1, k):
    n = int(max(abs(x1 - x0), abs(y1 - y0)))
    for i in range(n + 1):
        t = i / max(n, 1)
        x, y = round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)
        kk = k(i) if callable(k) else k
        if kk:
            cv.set(x, y, kk)


# Enemy attack telegraph from a to b: dark-backed red dashed beam stopping gap px short.
def telegraph(cv, a, b, gap=8):
    ax, ay = a
    bx, by = b
    n = int(max(abs(bx - ax), abs(by - ay)))
    for i in range(n - gap):
        t = i / n
        x, y = round(ax + (bx - ax) * t), round(ay + (by - ay) * t)
        if cv.get(x + 1, y) not in ("R3", "F1"):
            cv.set(x + 1, y, "R0")
        cv.set(x, y, "F1" if (i // 3) % 3 == 0 else "R3")


# Small enemy health bar at (x, y), w px wide, frac full.
def health_bar(cv, x, y, w, frac):
    cv.rect(x - 1, y - 1, x + w + 1, y + 4, "K0")
    cv.rect(x, y, x + w, y + 3, "R0")
    fw = round(w * frac)
    cv.rect(x, y, x + fw, y + 3, "R3")
    cv.rect(x, y, x + fw, y + 1, "F1")


# The Press Start 2P font at a pixel size.
@lru_cache(maxsize=None)
def font(size=8):
    return ImageFont.truetype(str(FONT_PATH), size)


# Pixel text (no antialiasing) in key k with a 1 px drop shadow in key shadow (None for none).
def text(cv, x, y, s, k, shadow="K0", size=8):
    img = Image.new("1", (len(s) * size + 2, size + 2), 0)
    ImageDraw.Draw(img).text((0, 0), s, font=font(size), fill=1)
    pix = img.load()
    for col, off in ((shadow, 1), (k, 0)):
        if col is None:
            continue
        for j in range(img.height):
            for i in range(img.width):
                if pix[i, j]:
                    cv.set(x + i + off, y + j + off, col)


# Bronze-framed dark HUD panel with riveted corners.
def panel(cv, x, y, w, h):
    cv.rect(x, y, x + w, y + h, "K0")
    cv.rect(x + 1, y + 1, x + w - 1, y + h - 1, "B0")
    cv.rect(x + 1, y + 1, x + w - 1, y + 2, "B2")
    cv.rect(x + 1, y + 1, x + 2, y + h - 1, "B1")
    cv.rect(x + 2, y + 2, x + w - 2, y + h - 2, "K0")
    cv.rect(x + 3, y + 3, x + w - 3, y + h - 3, "K1")
    for cx, cy in ((x + 1, y + 1), (x + w - 4, y + 1), (x + 1, y + h - 4), (x + w - 4, y + h - 4)):
        cv.rect(cx, cy, cx + 3, cy + 3, "B2")
        cv.set(cx + 1, cy + 1, "F3")


# HUD stat bar: black frame, empty colour, fill with a one-row highlight.
def bar(cv, x, y, w, h, frac, fill, hi, empty="K2"):
    cv.rect(x - 1, y - 1, x + w + 1, y + h + 1, "K0")
    cv.rect(x, y, x + w, y + h, empty)
    fw = round(w * frac)
    cv.rect(x, y, x + fw, y + h, fill)
    cv.rect(x, y, x + fw, y + 1, hi)


# Flame selector slot at (sx, sy): 22x22 frame, gold when selected, with a flame icon of the given colour.
def flame_slot(cv, sx, sy, flame, selected):
    cv.rect(sx - 2, sy - 2, sx + 20, sy + 20, "F2" if selected else "K0")
    cv.rect(sx - 1, sy - 1, sx + 19, sy + 19, "F0" if selected else "K3")
    cv.rect(sx, sy, sx + 18, sy + 18, "R0" if selected else "K1")
    cv.blit(seed.keys(seed.FLAME_ICON, seed.FLAMES[flame]), sx + 5, sy + 3)


# The mock-up's HUD: health/level/coin panel, minimap, flame selector.
def mock_hud(cv):
    panel(cv, 4, 4, 132, 46)
    cv.blit(seed.keys(seed.HEART), 10, 10)
    bar(cv, 24, 11, 56, 7, 1.0, "R2", "R3")
    text(cv, 86, 11, "13/13", "F3")
    text(cv, 10, 24, "LV 4", "F2")
    bar(cv, 46, 25, 82, 5, 0.6, "M1", "M2")
    cv.blit(seed.keys(seed.COIN), 11, 36)
    text(cv, 22, 36, "7", "F2")
    mx, my, mw, mh = 430, 4, 78, 60
    panel(cv, mx, my, mw, mh)
    rooms = {(0, 1): "K5", (1, 1): "K5", (2, 1): "cur", (2, 0): "K5", (1, 2): "K5", (3, 1): "boss", (2, 2): "K4"}
    links = [((0, 1), (1, 1)), ((1, 1), (2, 1)), ((2, 1), (2, 0)), ((1, 1), (1, 2)), ((2, 1), (3, 1)), ((1, 2), (2, 2))]
    cw, ch, gap = 13, 10, 4
    ox, oy = mx + 6, my + 8

    def rc(c):
        return ox + c[0] * (cw + gap), oy + c[1] * (ch + gap)
    for a, b in links:
        ax, ay = rc(a)
        bx, by = rc(b)
        cv.rect(min(ax, bx) + cw // 2 - 1, min(ay, by) + ch // 2 - 1,
                max(ax, bx) + cw // 2 + 1, max(ay, by) + ch // 2 + 1, "K4")
    for c, kind in rooms.items():
        x, y = rc(c)
        cv.rect(x, y, x + cw, y + ch, "K0")
        if kind == "cur":
            cv.rect(x + 1, y + 1, x + cw - 1, y + ch - 1, "F1")
            cv.rect(x + 1, y + 1, x + cw - 1, y + 2, "F3")
        elif kind == "boss":
            cv.rect(x + 1, y + 1, x + cw - 1, y + ch - 1, "R1")
            cv.rect(x + 5, y + 3, x + 8, y + 7, "R3")
        else:
            cv.rect(x + 1, y + 1, x + cw - 1, y + ch - 1, kind)
            cv.rect(x + 1, y + 1, x + cw - 1, y + 2, shift(kind, 1) if kind == "K4" else "K6")
    fx, fy = 4, 330
    panel(cv, fx, fy, 98, 50)
    for i, name in enumerate(["orange", "blue", "magenta"]):
        flame_slot(cv, fx + 10 + i * 26, fy + 7, name, i == 0)
    text(cv, fx + 8, fy + 34, "Phlegethon", "F1")


# Rebuild the mock-up room at 512x384; returns (unlit background canvas, finished scene canvas).
def mock_room():
    W, H, WALL = 512, 384, 32
    rect = (WALL, WALL, W - WALL, H - WALL)
    dt = (W // 2 - 32, W // 2 + 32)
    ds = (H // 2 - 32, H // 2 + 32)
    rng = random.Random(7)
    cv = Canvas(W, H, "K1")
    walls(cv, rect, WALL)
    floor(cv, rng, rect)
    x0, x1 = dt
    y0, y1 = ds
    door_glow(cv, x0, x1, 0, WALL)
    for side in (x0 - 6, x1):
        pillar(cv, side, 0, WALL + 2, cap=WALL + 1)
    door_dark(cv, 0, WALL, y0, y1, "w")
    door_dark(cv, x0, x1, rect[3], H, "s")
    door_bars(cv, rect[2], W, y0, y1)
    for side in (y0 - 6, y1):
        for x in range(0, WALL + 2):
            for i in range(6):
                k = "K6" if i == 1 else ("K5" if i < 4 else "K3")
                if i in (0, 5) or x == WALL + 1:
                    k = "K0"
                cv.set(x, side + i, k)
                cv.set(W - 1 - x, side + i, k)
    for side in (x0 - 6, x1):
        pillar(cv, side, rect[3], H)
    big = [(118, 108, 30), (98, 92, 20), (138, 124, 22), (102, 128, 18), (136, 90, 16)]
    small = [(372, 300, 18), (356, 296, 12), (388, 306, 13), (366, 312, 10)]
    lava(cv, big, 0.0)
    lava(cv, small, 2.0)
    raw = Canvas(W, H)
    raw.px = [r[:] for r in cv.px]
    hx, hy = 244, 168
    fx, fy = 284, 177
    sk, sh, ur, ch, ht = (134, 174), (300, 54), (232, 270), (62, 292), (186, 252)
    coins = [(330, 232), (343, 240), (104, 230)]
    statues = [(420, 82), (420, 212)]
    lights = [("pool", big, 58, 1.0), ("pool", small, 42, 0.9), ("pt", W / 2, 26, 90, 120, 1.3),
              ("pt", fx + 10, fy + 5, 40, 30, 0.9), ("pt", hx + 19, hy + 13, 22, 18, 0.5)]
    apply_lighting(cv, lights, rect)
    wall_shadows(cv, rect)
    drop_shadow(cv, hx + 10, hy + 31, 9, 3)
    drop_shadow(cv, sk[0] + 11, sk[1] + 29, 8, 3)
    drop_shadow(cv, sh[0] + 12, sh[1] + 36, 8, 2.5)
    drop_shadow(cv, ur[0] + 14, ur[1] + 26, 11, 3.5)
    drop_shadow(cv, ch[0] + 12, ch[1] + 19, 12, 3)
    drop_shadow(cv, ht[0] + 5, ht[1] + 9, 4, 1.5)
    for cx, cy in coins:
        drop_shadow(cv, cx + 3.5, cy + 7, 3, 1.2)
    for stx, sty in statues:
        drop_shadow(cv, stx + 17, sty + 47, 15, 3)
    for p in statues:
        cv.blit(seed.keys(seed.STATUE), *p)
    cv.blit(seed.keys(seed.CHEST), *ch)
    cv.blit(seed.keys(seed.HEART), *ht)
    for p in coins:
        cv.blit(seed.keys(seed.COIN), *p)
    cv.blit(lit("SKELETON"), *sk)
    health_bar(cv, sk[0] + 2, sk[1] - 6, 20, 2 / 3)
    cv.blit(lit("URCHIN"), *ur)
    cv.blit(lit("HERO_CAST"), hx, hy)
    cv.blit(seed.keys(seed.HAND_FLAME, seed.FLAMES["orange"]), hx + 17, hy + 10)
    cv.blit(seed.keys(seed.SHADE, ghost=True), *sh)
    cv.blit(seed.keys(seed.FIREBALL, seed.FLAMES["orange"]), fx, fy)
    telegraph(cv, (sh[0] + 10, sh[1] + 12), (hx + 12, hy + 6))
    mock_hud(cv)
    return raw, cv
