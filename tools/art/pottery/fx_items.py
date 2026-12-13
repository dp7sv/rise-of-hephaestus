from hhart.atlas import Sheet

from .palette import PAL
from . import fx_items_fx as fx
from . import fx_items_icons as icons
from . import fx_items_shots as shots

STEM = "fx_items"

# EXTRA: pure white and neutral greys, used only by shot.orb (tinted by the engine) and fx.light.
EXTRA = {"Q0": (255, 255, 255), "Q1": (196, 196, 196), "Q2": (96, 96, 96)}
NEUTRAL = ("shot.orb", "fx.light")
FLAMES = ("phlegethon", "lethe", "acheron")
SHOT_FPS = 12
ORB_FPS = 6
PORTAL_FPS = 10
HEART_FPS = 3
COIN_FPS = 8
# Sprite key of each drawn flame bolt, in FireType order.
SHOT_NAMES = {"phlegethon": "forge", "lethe": "quench", "acheron": "temper"}


# Raise if a frame uses colours outside the palette (EXTRA allowed for the neutral sprites); returns the frames.
def checked(name, frames):
    frames = frames if isinstance(frames, list) else [frames]
    for i, f in enumerate(frames):
        if name in NEUTRAL:
            bad = {c for c in PAL.stray(f) if c not in EXTRA.values()}
            if bad:
                raise ValueError(f"{name}[{i}]: off-palette colours {sorted(bad)[:6]}")
        else:
            PAL.check(f, f"{name}[{i}]")
            if any(a not in (0, 255) for a in f.getchannel("A").getdata()):
                raise ValueError(f"{name}[{i}]: partial alpha")
    return frames


# Add every fx_items sprite to a sheet and save it.
def build(out_dir):
    sheet = Sheet()

    def add(name, frames, fps=0):
        sheet.add(name, checked(name, frames), fps=fps)

    for kind in FLAMES:
        add(f"shot.{SHOT_NAMES[kind]}", [shots.bolt(kind, f) for f in range(shots.SHOT_FRAMES)], SHOT_FPS)
    greys = (EXTRA["Q0"], EXTRA["Q1"], EXTRA["Q2"])
    add("shot.orb", [fx.orb(b, greys) for b in (0, 1)], ORB_FPS)
    add("shot.spike", shots.spike())
    add("shot.feather", shots.feather())
    sheet.add("fx.shadow", checked("fx.shadow", fx.shadow()), anchor=(fx.SHADOW_W // 2, fx.SHADOW_H // 2))
    add("fx.portal", [fx.portal(f) for f in range(fx.PORTAL_FRAMES)], PORTAL_FPS)
    add("fx.light", fx.light(EXTRA["Q0"]))
    add("fx.slash", [fx.slash(f) for f in range(3)])
    add("pickup.heart", icons.hearts(), HEART_FPS)
    add("pickup.coin", icons.coins(), COIN_FPS)
    add("pickup.base", icons.base())
    add("items", icons.items())
    sheet.save(out_dir, STEM)
