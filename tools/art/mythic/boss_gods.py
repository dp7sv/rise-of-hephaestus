from hhart.atlas import Sheet

from . import boss_gods_hydra as hydra
from . import boss_gods_poseidon as poseidon
from .palette import PAL
from .style import image_of

IDLE_FPS = 3


# Hydra (Forest boss) and Poseidon (final boss) sprites into the boss_gods sheet.
def build(out_dir):
    sheet = Sheet()
    sprites = {
        "hydra.body": ([image_of(hydra.body(f)) for f in (0, 1)], hydra.BODY_ANCHOR, IDLE_FPS),
        "hydra.head": ([image_of(hydra.head(f)) for f in (0, 1, 2)], hydra.HEAD_ANCHOR, 0),
    }
    fps = {"poseidon.idle": IDLE_FPS, "poseidon.cast": 0, "poseidon.storm": 0}
    for name, frames in poseidon.sprites().items():
        sprites[name] = ([image_of(f) for f in frames], poseidon.ANCHOR, fps[name])
    for name, (frames, anchor, rate) in sprites.items():
        for i, f in enumerate(frames):
            PAL.check(f, f"{name}[{i}]")
        sheet.add(name, frames, anchor, rate)
    sheet.save(out_dir, "boss_gods")
