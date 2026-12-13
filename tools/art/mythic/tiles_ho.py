from hhart.atlas import Sheet

from .palette import PAL
from . import tiles_ho_decor as decor
from . import tiles_ho_parts as parts

AREAS = ("sea", "lemnos", "etna")
TORCH_FPS = 10


# Every Sea Cave, Lemnos and Etna room tile, door, decal and emblem, checked against the palette.
def sprites():
    out = []
    for area in AREAS:
        spec = parts.SPECS[area]
        out += [
            (f"{area}.floor", parts.floor_frames(spec), 0),
            (f"{area}.wall.north", parts.wall_north_frames(spec), 0),
            (f"{area}.wall.south", parts.wall_south_frames(spec), 0),
            (f"{area}.wall.west", parts.wall_west_frames(spec), 0),
            (f"{area}.wall.corner", parts.wall_corner_frames(spec), 0),
            (f"{area}.wall.torch", decor.torch_frames(spec), TORCH_FPS),
            (f"{area}.door.north", parts.door_north_frames(spec), 0),
            (f"{area}.door.south", parts.door_south_frames(spec), 0),
            (f"{area}.door.west", parts.door_west_frames(spec), 0),
            (f"{area}.decal", decor.decal_frames(spec), 0),
            (f"{area}.emblem", [decor.emblem(spec)], 0),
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
