#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from hhart import FONT_PATH, MISSING, THEMES, atlas, spritelist  # noqa: E402

SCALE = 3
MAX_W = 1800
MARGIN = 12
FRAME_GAP = 4
BLOCK_GAP = 16
LABEL_H = 22
BG = (54, 54, 60)
CELL = (40, 40, 46)
CELL_EDGE = (70, 70, 78)
TEXT = (230, 226, 214)
DIM = (150, 146, 140)
PH_TEXT = (240, 150, 90)
DOT = (255, 40, 200)


# Render one sprite's block: its frames in a row at SCALE, anchor dot on frame 0, label beneath.
def block(e, frames, font, placeholder):
    fw, fh = e.w * SCALE, e.h * SCALE
    run_w = len(frames) * fw + (len(frames) - 1) * FRAME_GAP
    label = e.name
    sub = f"{e.frames}f {e.w}x{e.h}" + (f" {e.fps}fps" if e.fps else "") + (" PLACEHOLDER" if placeholder else "")
    text_w = max(font.getlength(label), font.getlength(sub))
    w = int(max(run_w, text_w)) + 2
    img = Image.new("RGB", (w, fh + 2 + LABEL_H), BG)
    dr = ImageDraw.Draw(img)
    dr.fontmode = "1"
    for i, f in enumerate(frames):
        x = i * (fw + FRAME_GAP) + 1
        dr.rectangle((x - 1, 0, x + fw, fh + 1), fill=CELL, outline=CELL_EDGE)
        big = f.resize((fw, fh), Image.Resampling.NEAREST)
        img.paste(big, (x, 1), big)
    ax, ay = e.ax * SCALE + SCALE // 2 + 1, e.ay * SCALE + SCALE // 2 + 1
    dr.rectangle((ax - 3, ay - 3, ax + 3, ay + 3), fill=(0, 0, 0))
    dr.rectangle((ax - 2, ay - 2, ax + 2, ay + 2), fill=DOT)
    dr.text((0, fh + 5), label, font=font, fill=PH_TEXT if placeholder else TEXT)
    dr.text((0, fh + 15), sub, font=font, fill=DIM)
    return img


# Lay blocks out left to right, wrapping rows at MAX_W.
def layout(blocks):
    rows, cur, cw = [], [], MARGIN
    for b in blocks:
        if cur and cw + b.width > MAX_W - MARGIN:
            rows.append(cur)
            cur, cw = [], MARGIN
        cur.append(b)
        cw += b.width + BLOCK_GAP
    if cur:
        rows.append(cur)
    width = max(MARGIN + sum(b.width + BLOCK_GAP for b in r) - BLOCK_GAP + MARGIN for r in rows)
    height = MARGIN + sum(max(b.height for b in r) + BLOCK_GAP for r in rows) - BLOCK_GAP + MARGIN
    out = Image.new("RGB", (width, height), BG)
    y = MARGIN
    for r in rows:
        x = MARGIN
        for b in r:
            out.paste(b, (x, y))
            x += b.width + BLOCK_GAP
        y += max(b.height for b in r) + BLOCK_GAP
    return out


# Write a labelled 3x contact sheet of a theme's sprites (optionally only names starting with prefix).
def main():
    ap = argparse.ArgumentParser(description="Labelled contact sheet of a theme at 3x.")
    ap.add_argument("theme")
    ap.add_argument("out")
    ap.add_argument("prefix", nargs="?", default="")
    args = ap.parse_args()
    theme_dir = THEMES / args.theme
    entries = [e for e in atlas.read_theme(theme_dir) if e.name.startswith(args.prefix)]
    if not entries:
        sys.exit(f"no sprites in {theme_dir} matching '{args.prefix}'")
    order = {s.name: i for i, s in enumerate(spritelist.sprites())}
    entries.sort(key=lambda e: (order.get(e.name, len(order)), e.name, e.atlas))
    font = ImageFont.truetype(str(FONT_PATH), 8)
    sheets, blocks = {}, []
    for e in entries:
        if e.image not in sheets:
            sheets[e.image] = Image.open(theme_dir / e.image).convert("RGBA")
        blocks.append(block(e, atlas.cut(e, sheets[e.image]), font, e.atlas == f"{MISSING}.atlas"))
    img = layout(blocks)
    img.save(args.out)
    print(f"{args.out}: {len(entries)} sprites, {img.width}x{img.height}")


if __name__ == "__main__":
    main()
