from hhart.atlas import Sheet

from . import tiles_ho_decor as decor
from . import tiles_ho_walls as walls
from .palette import PAL

AREAS = ("hades", "ocean")
TORCH_FPS = 10


# Every Hades and Ocean room tile, door, decal and emblem, checked against the palette.
def sprites():
    out = []
    for area in AREAS:
        spec = walls.SPECS[area]
        out += [
            (f"{area}.floor", walls.floor_frames(spec, area), 0),
            (f"{area}.wall.north", walls.wall_north_frames(spec), 0),
            (f"{area}.wall.south", walls.wall_south_frames(spec), 0),
            (f"{area}.wall.west", walls.wall_west_frames(spec), 0),
            (f"{area}.wall.corner", walls.wall_corner_frames(spec), 0),
            (f"{area}.wall.torch", walls.torch_frames(spec, area), TORCH_FPS),
            (f"{area}.door.north", walls.door_north_frames(spec), 0),
            (f"{area}.door.south", walls.door_south_frames(spec), 0),
            (f"{area}.door.west", walls.door_west_frames(spec), 0),
            (f"{area}.decal", decor.decal_frames(spec, area), 0),
            (f"{area}.emblem", [decor.emblem(area)], 0),
        ]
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
