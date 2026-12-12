from hhart.atlas import Sheet

from . import enemies_a_ker as ker
from . import enemies_a_shade as shade
from . import enemies_a_spartos as spartos
from .enemies_a_kit import check
from .style import dark_glaze

FLOAT_FPS = 6
SWOOP_FPS = 8
KER_FLY_FPS = 10
KER_LUNGE_FPS = 8
SPARTOS_WALK_FPS = 8
BODY = "C0"


# Shade, Ker and Spartos sprites onto the enemies_a sheet.
def build(out_dir):
    sheet = Sheet()
    sprites = [
        ("shade.float", shade.float_frames(), shade.ANCHOR, FLOAT_FPS),
        ("shade.swoop", shade.swoop_frames(), shade.ANCHOR, SWOOP_FPS),
        ("shade.forest.float", shade.forest_float_frames(), shade.ANCHOR, FLOAT_FPS),
        ("shade.forest.swoop", shade.forest_swoop_frames(), shade.ANCHOR, SWOOP_FPS),
        ("ker.fly", [dark_glaze(f, BODY) for f in ker.fly_frames()], ker.ANCHOR, KER_FLY_FPS),
        ("ker.lunge", [dark_glaze(f, BODY) for f in ker.lunge_frames()], ker.ANCHOR, KER_LUNGE_FPS),
        ("spartos.pile", spartos.pile_frames(), spartos.PILE_ANCHOR, 0),
        ("spartos.rise", spartos.rise_frames(), spartos.ANCHOR, 0),
        ("spartos.walk", spartos.walk_frames(), spartos.ANCHOR, SPARTOS_WALK_FPS),
        ("spartos.lunge", spartos.lunge_frames(), spartos.ANCHOR, 0),
    ]
    for name, frames, anchor, fps in sprites:
        check(name, frames)
        sheet.add(name, frames, anchor, fps)
    sheet.save(out_dir, "enemies_a")
