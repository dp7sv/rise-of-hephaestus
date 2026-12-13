from hhart.atlas import Sheet

from . import boss_gods_hera as hera
from . import boss_gods_kit as kit
from . import boss_gods_typhon as typhon

IDLE_FPS = 3
STEM = "boss_gods"


# Typhon and Hera sprites into the boss_gods sheet.
def build(out_dir):
    sheet = Sheet()
    sprites = {
        "typhon.body": ([typhon.body(f) for f in (0, 1)], typhon.BODY_ANCHOR, IDLE_FPS),
        "typhon.head": ([typhon.head(f) for f in (0, 1, 2)], typhon.HEAD_ANCHOR, 0),
    }
    rates = {"hera.idle": IDLE_FPS, "hera.cast": 0, "hera.storm": 0}
    for name, frames in hera.sprites().items():
        sprites[name] = (frames, hera.ANCHOR, rates[name])
    for name, (frames, anchor, fps) in sprites.items():
        frames = [kit.checked(f, f"{name}[{i}]") for i, f in enumerate(frames)]
        sheet.add(name, frames, anchor, fps)
    sheet.save(out_dir, STEM)
