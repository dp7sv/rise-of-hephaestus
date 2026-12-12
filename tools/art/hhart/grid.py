from PIL import Image

CLEAR = (0, 0, 0, 0)


# RGBA tuple from an RGB or RGBA tuple.
def rgba(c):
    return tuple(c) if len(c) == 4 else (c[0], c[1], c[2], 255)


# Build an RGBA image from rows of characters; palette maps char -> colour, "." is transparent.
def grid(rows, palette, name="sprite"):
    if isinstance(rows, str):
        rows = [r for r in rows.strip("\n").splitlines()]
    if not rows:
        raise ValueError(f"{name}: empty grid")
    w = len(rows[0])
    img = Image.new("RGBA", (w, len(rows)), CLEAR)
    px = img.load()
    cols = {k: rgba(v) for k, v in palette.items()}
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"{name}: row {y} is {len(row)} wide, expected {w}: {row!r}")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in cols:
                raise ValueError(f"{name}: row {y} col {x}: unknown character {ch!r} in {row!r}")
            px[x, y] = cols[ch]
    return img


# Blank transparent image.
def blank(w, h):
    return Image.new("RGBA", (w, h), CLEAR)


# Horizontal mirror.
def mirror(img):
    return img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


# Vertical flip.
def flip(img):
    return img.transpose(Image.Transpose.FLIP_TOP_BOTTOM)


# New image with part alpha-composited over base at (x, y); parts may hang off the edges.
def paste(base, part, x=0, y=0):
    layer = blank(*base.size)
    layer.paste(part.convert("RGBA"), (x, y))
    return Image.alpha_composite(base.convert("RGBA"), layer)


# New image with each (part, x, y) pasted over base in order.
def compose(base, *parts):
    out = base.convert("RGBA")
    for part, x, y in parts:
        out = paste(out, part, x, y)
    return out


# Animation frames from a base: one frame per list of (part, x, y) overlays.
def frames_from(base, overlays):
    return [compose(base, *parts) for parts in overlays]


# Replace exact colours: mapping of RGB or RGBA -> RGB or RGBA (alpha kept when RGB given).
def recolor(img, mapping):
    out = img.convert("RGBA").copy()
    px = out.load()
    m3 = {tuple(k[:3]): v for k, v in mapping.items()}
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a and (r, g, b) in m3:
                v = m3[(r, g, b)]
                px[x, y] = tuple(v) if len(v) == 4 else (v[0], v[1], v[2], a)
    return out


# Copy of a char palette with some characters remapped (for palette-swapped variants).
def swap(palette, **changes):
    out = dict(palette)
    out.update(changes)
    return out


# Add a 1 px outline in colour around opaque pixels, within the image bounds.
# outer_only skips enclosed holes; corners also outlines diagonal neighbours.
def outline(img, color, outer_only=False, corners=False):
    out = img.convert("RGBA").copy()
    w, h = out.size
    src = img.convert("RGBA").load()
    px = out.load()
    col = rgba(color)
    solid = [[src[x, y][3] > 0 for x in range(w)] for y in range(h)]
    outside = _outside(solid, w, h) if outer_only else None
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    if corners:
        nb += [(1, 1), (-1, 1), (1, -1), (-1, -1)]
    for y in range(h):
        for x in range(w):
            if solid[y][x] or (outside and not outside[y][x]):
                continue
            for dx, dy in nb:
                u, v = x + dx, y + dy
                if 0 <= u < w and 0 <= v < h and solid[v][u]:
                    px[x, y] = col
                    break
    return out


# Transparent pixels reachable from the image border (4-connected).
def _outside(solid, w, h):
    seen = [[False] * w for _ in range(h)]
    stack = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    while stack:
        x, y = stack.pop()
        if not (0 <= x < w and 0 <= y < h) or seen[y][x] or solid[y][x]:
            continue
        seen[y][x] = True
        stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return seen


# Move the content by (dx, dy); pixels pushed off are lost unless wrap is set.
def shift(img, dx, dy, wrap=False):
    img = img.convert("RGBA")
    if not wrap:
        return paste(blank(*img.size), img, dx, dy)
    w, h = img.size
    out = blank(w, h)
    for ox in (-w, 0, w):
        for oy in (-h, 0, h):
            out.paste(img, (dx % w + ox, dy % h + oy))
    return out


# Grow the canvas by n px of transparency on every side (or left, top, right, bottom).
def pad(img, n=1, top=None, right=None, bottom=None):
    left = n
    top = n if top is None else top
    right = n if right is None else right
    bottom = n if bottom is None else bottom
    return paste(blank(img.width + left + right, img.height + top + bottom), img, left, top)


# Crop to the opaque bounding box; returns (image, (x, y) offset of the crop in the source).
def trim(img):
    img = img.convert("RGBA")
    box = img.getbbox()
    if not box:
        return blank(1, 1), (0, 0)
    return img.crop(box), box[:2]


# Place img in a w x h cell so that its pivot point lands on the cell's anchor; pivot defaults to bottom centre.
def cell(img, w, h, anchor, pivot=None):
    img = img.convert("RGBA")
    px, py = pivot if pivot is not None else (img.width // 2, img.height)
    return paste(blank(w, h), img, anchor[0] - px, anchor[1] - py)


# Nearest-neighbour upscale by an integer factor.
def scale(img, n):
    return img.resize((img.width * n, img.height * n), Image.Resampling.NEAREST)


# True if every pixel is fully transparent.
def is_empty(img):
    return img.convert("RGBA").getbbox() is None
