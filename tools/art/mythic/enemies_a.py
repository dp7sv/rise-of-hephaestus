from hhart.atlas import Sheet

from . import enemies_a_automaton as automaton
from . import enemies_a_gadfly as gadfly
from . import enemies_a_spartos as spartos
from . import enemies_a_wisp as wisp
from . import enemies_b_kit as bkit
from .enemies_a_kit import check

FLOAT_FPS = 6
SWOOP_FPS = 8
GADFLY_FLY_FPS = 12
GADFLY_LUNGE_FPS = 8
WALK_FPS = 8


# Palette-checked images of a list of key canvases.
def _imgs(name, canvases):
    return [bkit.image(cv, f"{name}[{i}]") for i, cv in enumerate(canvases)]


# Wisp, gadfly, spartos and automaton sprites onto the enemies_a sheet.
def build(out_dir):
    sheet = Sheet()
    sprites = [
        ("wisp.float", _imgs("wisp.float", wisp.float_frames()), wisp.ANCHOR, FLOAT_FPS),
        ("wisp.swoop", _imgs("wisp.swoop", wisp.swoop_frames()), wisp.ANCHOR, SWOOP_FPS),
        ("gadfly.fly", _imgs("gadfly.fly", gadfly.fly_frames()), gadfly.ANCHOR, GADFLY_FLY_FPS),
        ("gadfly.lunge", _imgs("gadfly.lunge", gadfly.lunge_frames()), gadfly.ANCHOR, GADFLY_LUNGE_FPS),
        ("spartos.pile", spartos.pile_frames(), spartos.PILE_ANCHOR, 0),
        ("spartos.rise", spartos.rise_frames(), spartos.ANCHOR, 0),
        ("spartos.walk", spartos.walk_frames(), spartos.ANCHOR, WALK_FPS),
        ("spartos.lunge", spartos.lunge_frames(), spartos.ANCHOR, 0),
        ("automaton.pile", _imgs("automaton.pile", automaton.pile_frames()), automaton.PILE_ANCHOR, 0),
        ("automaton.rise", _imgs("automaton.rise", automaton.rise_frames()), automaton.ANCHOR, 0),
        ("automaton.walk", _imgs("automaton.walk", automaton.walk_frames()), automaton.ANCHOR, WALK_FPS),
        ("automaton.lunge", _imgs("automaton.lunge", automaton.lunge_frames()), automaton.ANCHOR, 0),
    ]
    for name, frames, anchor, fps in sprites:
        check(name, frames)
        sheet.add(name, frames, anchor, fps)
    sheet.save(out_dir, "enemies_a")
