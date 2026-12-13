from hhart.atlas import Sheet

from . import props_floor as floor
from . import props_forge as forge
from . import props_nature as nature
from . import props_stand as stand
from .props_kit import finish

BRAZIER_FPS = 10
LAVA_FPS = 4
WATER_FPS = 4


# Statue and rock frames in the game's area order (Sea Cave, Lemnos, Etna, Road, Olympus).
STATUES = (stand.statue_ocean, forge.statue_lemnos, forge.statue_etna, stand.statue_forest, stand.statue_olympus)
ROCKS = (nature.rock_ocean, nature.rock_lemnos, forge.rock_etna, nature.rock_forest, nature.rock_olympus)


# Palette-checked images of one frame per area.
def by_area(name, makers):
    return [finish(f(), name) for f in makers]


# Add every room prop (standing and floor) to the props sheet and save it.
def build(out_dir):
    sheet = Sheet()
    sheet.add("prop.statue", by_area("prop.statue", STATUES))
    sheet.add("prop.chest", stand.chests_big())
    sheet.add("prop.chest.small", stand.chests_small())
    sheet.add("prop.bush", finish(nature.bush(), "prop.bush"))
    sheet.add("prop.pine", finish(nature.pine(), "prop.pine"))
    sheet.add("prop.rock", by_area("prop.rock", ROCKS))
    sheet.add("prop.trunk", finish(nature.trunk(), "prop.trunk"))
    sheet.add("prop.brazier", stand.braziers(), fps=BRAZIER_FPS)
    for name in floor.LAVA:
        sheet.add(name, floor.lava(name), fps=LAVA_FPS)
    sheet.add("prop.water", floor.water(), fps=WATER_FPS)
    sheet.add("prop.pit", floor.pit())
    sheet.save(out_dir, "props")
