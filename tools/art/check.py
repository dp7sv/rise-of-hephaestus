#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PIL import Image  # noqa: E402

from hhart import AREAS, MISSING, THEMES, atlas, spritelist  # noqa: E402

COLOR_NAMES = ("text", "textDim", "title", "accent", "panelFill", "health", "healthBack", "xp", "boss",
               "bossTrail", "coin", "mapRoom", "mapCurrent", "mapUnseen", "mapLink", "dim")
ANCHOR_SLACK = 4


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)


# Verify theme.cfg: title, lighting, four ambients, all sixteen known colours.
def check_cfg(path, rep):
    if not path.exists():
        rep.error("theme.cfg missing")
        return
    title, ambients, colors = None, {}, {}
    for n, raw in enumerate(path.read_text().splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        key, _, rest = line.partition(" ")
        rest = rest.strip()
        where = f"theme.cfg:{n}"
        if key == "title":
            title = rest
        elif key == "lighting":
            if rest not in ("0", "1"):
                rep.error(f"{where}: lighting must be 0 or 1")
        elif key == "backing":
            if not (len(rest.split()) in (3, 4) and all(v.isdigit() and int(v) <= 255 for v in rest.split())):
                rep.error(f"{where}: expected 'backing r g b [a]' with values 0..255")
        elif key in ("ambient", "color"):
            parts = rest.split()
            name, nums = (parts[0], parts[1:]) if parts else ("", [])
            ok = len(nums) in (3, 4) and all(v.isdigit() and int(v) <= 255 for v in nums)
            if not ok:
                rep.error(f"{where}: expected '{key} <name> r g b [a]' with values 0..255")
            if key == "ambient":
                if name not in AREAS:
                    rep.error(f"{where}: unknown area '{name}'")
                elif name in ambients:
                    rep.error(f"{where}: ambient {name} given twice")
                ambients[name] = nums
            else:
                if name not in COLOR_NAMES:
                    rep.error(f"{where}: unknown colour name '{name}'")
                elif name in colors:
                    rep.error(f"{where}: colour {name} given twice")
                colors[name] = nums
        else:
            rep.error(f"{where}: unknown key '{key}'")
    if not title:
        rep.error("theme.cfg: no title")
    for a in AREAS:
        if a not in ambients:
            rep.error(f"theme.cfg: no ambient for {a}")
    for c in COLOR_NAMES:
        if c not in colors:
            rep.error(f"theme.cfg: colour {c} missing")


# Verify one atlas entry's image, rectangle, frames and anchor.
def check_entry(e, d, theme_dir, images, rep):
    where = f"{e.atlas}:{e.line} {e.name}"
    if e.frames < d.frames:
        rep.error(f"{where}: {e.frames} frames, needs at least {d.frames}")
    if e.w <= 0 or e.h <= 0 or e.frames <= 0:
        rep.error(f"{where}: empty size or frame count")
        return
    if not (d.w / 2 <= e.w <= d.w * 2 and d.h / 2 <= e.h <= d.h * 2):
        rep.warn(f"{where}: {e.w}x{e.h} is far from nominal {d.w}x{d.h}")
    if e.fps < 0:
        rep.error(f"{where}: negative fps")
    s = ANCHOR_SLACK
    if not (-s <= e.ax <= e.w + s and -s <= e.ay <= e.h + s):
        rep.error(f"{where}: anchor ({e.ax}, {e.ay}) outside {e.w}x{e.h} frame")
    if e.image not in images:
        p = theme_dir / e.image
        images[e.image] = Image.open(p).convert("RGBA") if p.exists() else None
    img = images[e.image]
    if img is None:
        rep.error(f"{where}: image {e.image} not found")
        return
    if e.x < 0 or e.y < 0 or e.x + e.w * e.frames > img.width or e.y + e.h > img.height:
        rep.error(f"{where}: frames ({e.x},{e.y}) {e.frames}x{e.w}x{e.h} run outside {e.image} {img.size}")
        return
    for i, f in enumerate(atlas.cut(e, img)):
        if f.getbbox() is None:
            rep.error(f"{where}: frame {i} is fully transparent")


# Check a theme folder against sprites.def; returns (report, placeholder names).
def check(theme_dir):
    rep = Report()
    defs = spritelist.by_name()
    try:
        entries = atlas.read_theme(theme_dir)
    except ValueError as ex:
        rep.error(str(ex))
        entries = []
    if not list(theme_dir.glob("*.atlas")):
        rep.error("no .atlas files")
    seen, placeholders, images = {}, [], {}
    for e in entries:
        if e.name not in defs:
            rep.warn(f"{e.atlas}:{e.line}: '{e.name}' is not in sprites.def")
            continue
        seen.setdefault(e.name, []).append(e)
        check_entry(e, defs[e.name], theme_dir, images, rep)
    for name, es in seen.items():
        if len(es) > 1:
            rep.error(f"{name}: provided {len(es)} times ({', '.join(f'{e.atlas}:{e.line}' for e in es)})")
        elif es[0].atlas == f"{MISSING}.atlas":
            placeholders.append(name)
    for name in defs:
        if name not in seen:
            rep.error(f"{name}: missing")
    check_cfg(theme_dir / "theme.cfg", rep)
    return rep, placeholders


# Print a readable report; exit 1 on errors (and on placeholders with --strict).
def main():
    ap = argparse.ArgumentParser(description="Verify a theme against src/game/sprites.def.")
    ap.add_argument("theme")
    ap.add_argument("--strict", action="store_true", help="treat placeholders as errors")
    args = ap.parse_args()
    theme_dir = THEMES / args.theme
    if not theme_dir.is_dir():
        sys.exit(f"no theme folder {theme_dir}")
    rep, ph = check(theme_dir)
    if args.strict:
        for name in ph:
            rep.error(f"{name}: placeholder")
    print(f"theme {args.theme} ({theme_dir})")
    for m in rep.errors:
        print(f"  ERROR   {m}")
    for m in rep.warnings:
        print(f"  warning {m}")
    total = len(spritelist.sprites())
    if ph and not args.strict:
        cats = {}
        for n in ph:
            cats.setdefault(spritelist.category(n), []).append(n)
        print(f"  placeholder {len(ph)}: " + ", ".join(f"{c} {len(v)}" for c, v in cats.items()))
    print(f"{'FAIL' if rep.errors else 'OK'}: {total - len(ph)}/{total} drawn, {len(ph)} placeholder, "
          f"{len(rep.errors)} error(s), {len(rep.warnings)} warning(s)")
    sys.exit(1 if rep.errors else 0)


if __name__ == "__main__":
    main()
