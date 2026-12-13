#!/usr/bin/env python3
import argparse
import importlib
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hhart import ART, MISSING, THEMES, atlas, placeholder, spritelist  # noqa: E402


# Whether the theme package has a module of this name that defines build(out_dir).
def has_build(theme, name):
    if not (ART / theme / f"{name}.py").exists():
        return False
    return callable(getattr(importlib.import_module(f"{theme}.{name}"), "build", None))


# Names of the theme package's modules that define build(out_dir), alphabetically.
def art_modules(theme):
    stems = sorted(p.stem for p in (ART / theme).glob("*.py") if not p.stem.startswith("_"))
    return [s for s in stems if has_build(theme, s)]


# Rewrite _missing.png/.atlas with placeholders for every sprite no other atlas provides; returns their count.
def write_missing(out):
    for ext in (".png", ".atlas"):
        (out / f"{MISSING}{ext}").unlink(missing_ok=True)
    provided = {e.name for e in atlas.read_theme(out)}
    missing = [s.name for s in spritelist.sprites() if s.name not in provided]
    if missing:
        sheet = atlas.Sheet()
        for name in missing:
            sheet.add(name, placeholder.frames(name))
        sheet.save(out, MISSING)
    return len(missing)


# Build a whole theme, or one module of it, into resources/themes/<theme>/.
def main():
    ap = argparse.ArgumentParser(description="Generate a theme's sprite sheets.")
    ap.add_argument("theme")
    ap.add_argument("module", nargs="?", help="rebuild only this module of the theme package")
    args = ap.parse_args()
    if not (ART / args.theme / "__init__.py").exists():
        sys.exit(f"no theme package tools/art/{args.theme}/")
    out = THEMES / args.theme
    out.mkdir(parents=True, exist_ok=True)
    if args.module:
        if not has_build(args.theme, args.module):
            sys.exit(f"{args.theme}.{args.module} is not an art module with build(out_dir)")
        mods = [args.module]
    else:
        mods = art_modules(args.theme)
        for p in list(out.glob("*.png")) + list(out.glob("*.atlas")):
            p.unlink()
    for m in mods:
        importlib.import_module(f"{args.theme}.{m}").build(out)
    cfg = ART / args.theme / "theme.cfg"
    if cfg.exists():
        shutil.copyfile(cfg, out / "theme.cfg")
    seen = {}
    for e in atlas.read_theme(out):
        if e.atlas != f"{MISSING}.atlas":
            seen.setdefault(e.name, []).append(e.atlas)
    for name, where in sorted(seen.items()):
        if len(where) > 1:
            atlas.warn(f"{name} provided by {', '.join(where)}")
    missing = write_missing(out)
    total = len(spritelist.sprites())
    print(f"{args.theme}: ran {len(mods)} module(s) [{', '.join(mods)}]; "
          f"{total - missing}/{total} sprites provided, {missing} placeholders"
          f"{', theme.cfg copied' if cfg.exists() else ', no theme.cfg'} -> {out}")


if __name__ == "__main__":
    main()
