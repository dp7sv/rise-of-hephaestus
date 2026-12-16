from hhart.atlas import Sheet

from . import enemies_b_bird as bird
from . import enemies_b_bull as bull
from . import enemies_b_kit as kit
from . import enemies_b_nymph as nymph
from . import enemies_b_sea as sea
from . import enemies_b_tripod as tri
from .style import dark_glaze

STEM = "enemies_b"
BIRD_BODY = "C0"


# Palette-checked frames.
def _imgs(name, frames):
    return [kit.checked(f, f"{name}[{i}]") for i, f in enumerate(frames)]


# Add every enemies_b sprite to a sheet and save it.
def build(out_dir):
    sheet = Sheet()
    sheet.add("urchin.roll", _imgs("urchin.roll", [sea.urchin("roll", i) for i in range(4)]), fps=10)
    sheet.add("urchin.plant", _imgs("urchin.plant", [sea.urchin("plant", i) for i in range(2)]), fps=6)
    sheet.add("urchin.exposed", _imgs("urchin.exposed", [sea.urchin("exposed")]), fps=0)
    sheet.add("tripod.roll", _imgs("tripod.roll", [tri.tripod("roll", i) for i in range(4)]), fps=8)
    sheet.add("tripod.plant", _imgs("tripod.plant", [tri.tripod("plant", i) for i in range(2)]), fps=6)
    sheet.add("tripod.exposed", _imgs("tripod.exposed", [tri.tripod("exposed")]), fps=0)
    sheet.add("bull.walk", _imgs("bull.walk", [bull.walk(i) for i in range(4)]), fps=8)
    sheet.add("bull.charge", _imgs("bull.charge", [bull.charge(i) for i in range(2)]), fps=10)
    sheet.add("bull.breath", _imgs("bull.breath", [bull.breath(i) for i in range(2)]), fps=6)
    sheet.add("jelly.pulse", _imgs("jelly.pulse", [sea.jelly(i) for i in range(4)]), fps=6)
    sheet.add("crab.walk", _imgs("crab.walk", [sea.crab_walk(i) for i in range(4)]), fps=8)
    sheet.add("crab.snap", _imgs("crab.snap", [sea.crab_snap(i) for i in range(2)]), fps=0)
    sheet.add("bird.fly", _imgs("bird.fly", [dark_glaze(bird.fly(i), BIRD_BODY) for i in range(4)]), fps=10)
    sheet.add("bird.dive", _imgs("bird.dive", [dark_glaze(bird.dive(), BIRD_BODY)]), fps=0)
    sheet.add("nephele.idle", _imgs("nephele.idle", [nymph.idle(i) for i in range(2)]), fps=3)
    sheet.add("nephele.cast", _imgs("nephele.cast", [nymph.cast(i) for i in range(2)]),
              anchor=(16, 26 + nymph.CAST_PAD), fps=0)
    sheet.save(out_dir, STEM)
