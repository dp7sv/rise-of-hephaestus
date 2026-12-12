from hhart.atlas import Sheet

from . import props_floor as floor
from . import props_nature as nature
from . import props_stand as stand
from .props_kit import finish

BRAZIER_FPS = 10
LAVA_FPS = 4
WATER_FPS = 4


# Add every room prop (standing and floor) to the props sheet and save it.
def build(out_dir):
    sheet = Sheet()
    sheet.add("prop.statue", stand.statues())
    sheet.add("prop.chest", stand.chests_big())
    sheet.add("prop.chest.small", stand.chests_small())
    sheet.add("prop.bush", finish(nature.bush(), "prop.bush"))
    sheet.add("prop.pine", finish(nature.pine(), "prop.pine"))
    sheet.add("prop.rock", nature.rocks())
    sheet.add("prop.trunk", finish(nature.trunk(), "prop.trunk"))
    sheet.add("prop.brazier", stand.braziers(), fps=BRAZIER_FPS)
    for name in floor.LAVA:
        sheet.add(name, floor.lava(name), fps=LAVA_FPS)
    sheet.add("prop.water", floor.water(), fps=WATER_FPS)
    sheet.add("prop.pit", floor.pit())
    sheet.save(out_dir, "props")
