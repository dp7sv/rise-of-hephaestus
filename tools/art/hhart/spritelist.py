import re
from dataclasses import dataclass
from functools import lru_cache

from . import SPRITES_DEF

LINE = re.compile(
    r'^\s*HH_SPRITE\(\s*(\w+)\s*,\s*"([^"]+)"\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*\)')


@dataclass(frozen=True)
class SpriteDef:
    ident: str
    name: str
    frames: int
    w: int
    h: int
    ax: int
    ay: int


# All sprites in sprites.def, in file order.
@lru_cache(maxsize=None)
def sprites():
    out = []
    for n, line in enumerate(SPRITES_DEF.read_text().splitlines(), 1):
        if "HH_SPRITE(" not in line or line.lstrip().startswith("//"):
            continue
        m = LINE.match(line)
        if not m:
            raise ValueError(f"{SPRITES_DEF}:{n}: cannot parse: {line.strip()}")
        ident, name, *nums = m.groups()
        out.append(SpriteDef(ident, name, *map(int, nums)))
    return tuple(out)


# Sprite definitions keyed by name.
@lru_cache(maxsize=None)
def by_name():
    return {s.name: s for s in sprites()}


# Look up one sprite definition, raising KeyError with a hint if unknown.
def get(name):
    try:
        return by_name()[name]
    except KeyError:
        raise KeyError(f"'{name}' is not in {SPRITES_DEF.name}") from None


# Category of a sprite name: its first dotted part ("hades.floor" -> "hades").
def category(name):
    return name.split(".", 1)[0]
