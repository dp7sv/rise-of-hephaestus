from hhart.atlas import Sheet

from . import props_floor as floor
from . import props_nature as nature
from . import props_stand as stand
from .style import dark_glaze

BRAZIER_FPS = 10
POOL_FPS = 4
FURY_BODY = "C0"


# Add every room prop (standing and floor) to the props sheet and save it.
def build(out_dir):
    sheet = Sheet()
    fury, *others = stand.statues()
    sheet.add("prop.statue", [dark_glaze(fury, FURY_BODY), *others])
    sheet.add("prop.chest", stand.chests_big())
    sheet.add("prop.chest.small", stand.chests_small())
    sheet.add("prop.bush", nature.bush())
    sheet.add("prop.pine", [dark_glaze(f) for f in nature.pine()])
    sheet.add("prop.rock", nature.rocks())
    sheet.add("prop.trunk", [dark_glaze(f) for f in nature.trunk()])
    sheet.add("prop.brazier", stand.braziers(), fps=BRAZIER_FPS)
    for name in floor.LAVA:
        sheet.add(name, floor.lava(name), fps=POOL_FPS)
    sheet.add("prop.water", floor.water(), fps=POOL_FPS)
    sheet.add("prop.pit", floor.pit())
    sheet.save(out_dir, "props")
