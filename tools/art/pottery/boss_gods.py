from hhart.atlas import Sheet

from . import boss_gods_hydra as hydra
from . import boss_gods_kit as kit
from . import boss_gods_poseidon as poseidon

IDLE_FPS = 3
STEM = "boss_gods"


# Hydra (Forest boss) and Poseidon (final boss) sprites into the boss_gods sheet.
def build(out_dir):
    sheet = Sheet()
    sprites = {
        "hydra.body": ([hydra.body(f) for f in (0, 1)], hydra.BODY_ANCHOR, IDLE_FPS),
        "hydra.head": ([hydra.head(f) for f in (0, 1, 2)], hydra.HEAD_ANCHOR, 0),
    }
    fps = {"poseidon.idle": IDLE_FPS, "poseidon.cast": 0, "poseidon.storm": 0}
    for name, frames in poseidon.sprites().items():
        sprites[name] = (frames, poseidon.ANCHOR, fps[name])
    for name, (frames, anchor, fps) in sprites.items():
        frames = [kit.checked(f, f"{name}[{i}]") for i, f in enumerate(frames)]
        sheet.add(name, frames, anchor, fps)
    sheet.save(out_dir, STEM)
