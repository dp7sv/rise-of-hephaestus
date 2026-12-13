from PIL import Image

from hhart.atlas import Sheet

from .palette import PAL
from . import fx_items_fx as fx
from . import fx_items_icons as icons
from . import fx_items_shots as shots

STEM = "fx_items"

# EXTRA: neutral white and greys for the tinted orb and the light map, which must carry no hue of their own.
EXTRA = {"Q0": (255, 255, 255), "Q1": (214, 214, 214), "Q2": (172, 172, 172), "Q3": (128, 128, 128)}

SHOT_KEYS = {
    "phlegethon": {shots.EDGE: "R1", 1: "R2", 2: "F0", 3: "F1", 4: "F2", 5: "F3"},
    "lethe": {shots.EDGE: "L0", 1: "S0", 2: "L1", 3: "L2", 4: "L3", 5: "Q0", 6: "S1", 7: "U0"},
    "acheron": {shots.EDGE: "M0", 1: "M0", 2: "M1", 3: "M2", 4: "M3", 5: "Q0"},
}
SHOT_FPS = 12
ORB_FPS = 6
PORTAL_FPS = 12
SLASH_FPS = 0
HEART_FPS = 3
COIN_FPS = 8
# Sprite key of each drawn flame bolt, in FireType order.
SHOT_NAMES = {"phlegethon": "forge", "lethe": "quench", "acheron": "temper"}


# RGBA of a palette or EXTRA key.
def color(key, a=255):
    rgb = EXTRA[key] if key in EXTRA else PAL[key]
    return tuple(rgb) + (a,)


# Raise if img uses colours outside the palette and EXTRA; returns img.
def check(img, name):
    bad = {c for c in PAL.stray(img) if c not in EXTRA.values()}
    if bad:
        raise ValueError(f"{name}: off-palette colours {sorted(bad)[:6]}")
    return img


# RGBA image of a key grid (None transparent).
def keys_image(g, name):
    img = Image.new("RGBA", (len(g[0]), len(g)), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(g):
        for x, k in enumerate(row):
            if k:
                px[x, y] = color(k)
    return check(img, name)


# RGBA image of a level grid through a level -> key map (level 0 transparent).
def levels_image(g, keys, name):
    return keys_image([[keys[v] if v else None for v in row] for row in g], name)


# Frames of one flame shot.
def shot_frames(kind):
    fn = getattr(shots, kind)
    return [levels_image(fn(i), SHOT_KEYS[kind], f"shot.{kind}[{i}]") for i in range(shots.SHOT_FRAMES)]


# Images of a list of icon grids, palette-checked.
def icon_frames(name, grids):
    return [check(icons.image(g, f"{name}[{i}]"), f"{name}[{i}]") for i, g in enumerate(grids)]


# Add every fx_items sprite to a sheet and save it.
def build(out_dir):
    sheet = Sheet()
    for kind in SHOT_KEYS:
        sheet.add(f"shot.{SHOT_NAMES[kind]}", shot_frames(kind), fps=SHOT_FPS)
    sheet.add("shot.orb", [keys_image(fx.orb(b), "shot.orb") for b in (False, True)], fps=ORB_FPS)
    sheet.add("shot.spike", icon_frames("shot.spike", [icons.SPIKE]))
    sheet.add("shot.feather", icon_frames("shot.feather", [icons.FEATHER]))
    sheet.add("fx.shadow", check(fx.shadow(), "fx.shadow"))
    sheet.add("fx.portal", [keys_image(fx.portal(i), f"fx.portal[{i}]") for i in range(fx.PORTAL_FRAMES)],
              fps=PORTAL_FPS)
    sheet.add("fx.light", check(fx.light(EXTRA["Q0"]), "fx.light"))
    sheet.add("fx.slash", [keys_image(fx.slash(i), f"fx.slash[{i}]") for i in range(3)], fps=SLASH_FPS)
    sheet.add("pickup.heart", icon_frames("pickup.heart", [icons.HEART, icons.HEART_BIG]), fps=HEART_FPS)
    sheet.add("pickup.coin", icon_frames("pickup.coin", icons.COIN), fps=COIN_FPS)
    sheet.add("pickup.base", icon_frames("pickup.base", [icons.BASE]))
    sheet.add("items", icon_frames("items", icons.ITEMS))
    sheet.save(out_dir, STEM)
