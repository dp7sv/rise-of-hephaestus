# Corinthian helmet in profile facing right: eye slot, nose guard, cheek guard, beard showing below.
HELMET = [
    ".......kkkkkkk........",
    ".....kkCCCCCCCkk......",
    "....kCCCCCCCCCCCkk....",
    "...kCCCCCCCCCCCCCCk...",
    "..kCCCCCCCCCCCCCCCCk..",
    "..kCCCCCCCCCCCCCCCCCk.",
    ".kCCCCCCCCCCCCCCCCCCk.",
    ".kCCCCCCCCCCCCCCCCCCCk",
    ".kCCkkCCCCCCCCCCCCCCCk",
    ".kCCCCkkkkkCCCCCCCCCCk",
    ".kCCCCCCCCCkkkkkkkCCCk",
    ".kCCCCCCCCCCCkkkkkkCk.",
    ".kCCCCCCCCCCkkwwkkkCk.",
    ".kCCCCCCCCCCCkkkkkkCk.",
    ".kCCkCCCCCCCCCCkkkkCk.",
    "kCCCkCCCCCCCCCCCkkkCk.",
    "kCCCkCCCCCCCCCCCCkHkCk",
    "kCCCCkCCCCCCCCCCCkHkkk",
    "kCCCCkCCCCCCCCCCkHHk..",
    "kCCCCCkCCCCCCCCkHHk...",
    ".kCCCk.kCCCCCCkHHHk...",
    "..kkk...kkkkkkHHHk....",
    "............HHHH......",
    "............HHH.......",
    ".............H........",
]
HELMET_SIZE = (22, 25)

# Left half (with the centre column) of the gorgoneion blazon, mirrored to full width.
GORGON_HALF = [
    "..k...k...",
    ".kk..kk..k",
    "k.kkkkkkkk",
    "..kkcccccc",
    ".kkccccccc",
    "kkckkkkccc",
    "kccwwwwccc",
    "kccwkkwccc",
    "kccwwwwcck",
    "kcccccccck",
    "kccccccckk",
    "kckkkkkkkk",
    "kckwkwkRRR",
    ".kckkkkRRR",
    ".kkcccckRR",
    "..kkcccckR",
    "...kkkkkkR",
    "........kR",
    ".........k",
]


# Full rows of a left-half grid mirrored about its last column.
def sym(half):
    return [r + r[:-1][::-1] for r in half]


GORGON = sym(GORGON_HALF)
