from hhart.atlas import Sheet

from . import tiles_ho_decor as decor
from . import tiles_ho_walls as walls
from .palette import PAL

AREAS = ("sea", "lemnos", "etna")


# Every Sea Cave, Lemnos and Etna room tile, door, decal and emblem, checked against the palette.
def sprites():
    out = []
    for area in AREAS:
        frames = walls.AREA_FRAMES[area]()
        frames["decal"] = (decor.decal_frames(area), 0)
        frames["emblem"] = ([decor.emblem(area)], 0)
        out += [(f"{area}.{suffix}", fr, fps) for suffix, (fr, fps) in frames.items()]
    for name, frames, _ in out:
        for i, f in enumerate(frames):
            PAL.check(f, f"{name}[{i}]")
    return out


# Add the sprites to a sheet and save it as tiles_ho.
def build(out_dir):
    sheet = Sheet()
    for name, frames, fps in sprites():
        sheet.add(name, frames, fps=fps)
    sheet.save(out_dir, "tiles_ho")
