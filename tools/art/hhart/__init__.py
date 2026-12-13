import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
ART = REPO / "tools" / "art"
THEMES = Path(os.environ.get("HH_THEMES_DIR") or REPO / "resources" / "themes")
SPRITES_DEF = REPO / "src" / "game" / "sprites.def"
FONT_PATH = REPO / "resources" / "fonts" / "start2p.ttf"
AREAS = ("sea", "lemnos", "etna", "road", "olympus")
MISSING = "_missing"
