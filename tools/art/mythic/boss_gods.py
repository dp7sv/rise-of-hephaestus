from hhart.atlas import Sheet

from . import boss_gods_hera as hera
from . import boss_gods_typhon as typhon
from .palette import PAL
from .style import image_of

IDLE_FPS = 3
RATES = {"hera.idle": IDLE_FPS, "hera.cast": 0, "hera.storm": 0}


# Typhon and Hera sprites into the boss_gods sheet.
def build(out_dir):
    sheet = Sheet()
    sprites = {
        "typhon.body": ([image_of(typhon.body(f)) for f in (0, 1)], typhon.BODY_ANCHOR, IDLE_FPS),
        "typhon.head": ([image_of(typhon.head(f)) for f in (0, 1, 2)], typhon.HEAD_ANCHOR, 0),
    }
    for name, frames in hera.sprites().items():
        sprites[name] = ([image_of(f) for f in frames], hera.ANCHOR, RATES[name])
    for name, (frames, anchor, rate) in sprites.items():
        for i, f in enumerate(frames):
            PAL.check(f, f"{name}[{i}]")
        sheet.add(name, frames, anchor, rate)
    sheet.save(out_dir, "boss_gods")
