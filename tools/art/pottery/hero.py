from hhart.atlas import Sheet

from . import hero_back as B
from . import hero_front as F
from . import hero_hermes
from . import hero_kit as K
from . import hero_side as S

IDLE_FPS = 3
WALK_FPS = 9


# All hero sprites as name -> (frame grids, fps).
def sprites():
    out = {}
    views = (("side", S.frames()), ("down", F.frames()), ("up", B.frames()))
    for facing, fr in views:
        out[f"hero.idle.{facing}"] = (fr["idle"], IDLE_FPS)
        out[f"hero.walk.{facing}"] = (fr["walk"], WALK_FPS)
        out[f"hero.cast.{facing}"] = (fr["cast"], 0)
        out[f"hero.slash.{facing}"] = (fr["slash"], 0)
        out[f"hero.dash.{facing}"] = (fr["dash"], 0)
    out["hero.kneel"] = ([S.kneel()], 0)
    out["hero.dead"] = ([S.dead()], 0)
    out["hero.itemget"] = ([F.itemget()], 0)
    return out


# Draw the hero and Hermes into the "hero" sheet.
def build(out_dir):
    sheet = Sheet()
    for name, (frames, fps) in sprites().items():
        sheet.add(name, [K.hero_image(f, name) for f in frames], fps=fps)
    sheet.add("npc.hermes", [K.image(f, "npc.hermes") for f in hero_hermes.frames()],
              anchor=hero_hermes.ANCHOR, fps=hero_hermes.FPS)
    sheet.save(out_dir, "hero")
