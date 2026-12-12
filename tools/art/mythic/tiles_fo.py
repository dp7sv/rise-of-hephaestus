from hhart import atlas

from .palette import PAL
from . import tiles_fo_forest, tiles_fo_olympus

AREAS = (("forest", tiles_fo_forest), ("olympus", tiles_fo_olympus))


# Room tiles, doors, decals and emblems of the Forest and Olympus into the tiles_fo sheet.
def build(out_dir):
    sheet = atlas.Sheet()
    for area, mod in AREAS:
        for name, frames, fps in mod.sprites():
            full = f"{area}.{name}"
            for i, f in enumerate(frames):
                PAL.check(f, f"{full}[{i}]")
            sheet.add(full, frames, fps=fps)
    sheet.save(out_dir, "tiles_fo")
