from . import seed

MAID = [
    ".......kkkk.........",
    "......kokokk........",
    ".....kokokokk.......",
    "....kkkOOOOOOk......",
    "...kokkoooooook.....",
    "...kokkooookkok.....",
    "...kokkooooooook....",
    "....kokoooooook.....",
    "....kkkkoooookk.....",
    ".....kkkkoook.......",
    "......kkkook........",
    ".....kkoooook.......",
    "....kkoooooook.kkkkk",
    "....kookoOooookkOOOk",
    "....kookookooookkok.",
    "....kookookoooooook.",
    ".....koookkkkkkkkk..",
    ".....kOOOOOOOk......",
    ".....kookookok......",
    ".....kookookook.....",
    "....kookookoook.....",
    "....kookookooook....",
    "....kookookooook....",
    "...kookookoooook....",
    "...kookookooooook...",
    "...kookookooookok...",
    "..kookookoooookook..",
    "..kookookoooookook..",
    "..kOOkOOkOOkOOkOOk..",
    "..kkkkkkkkkkkkkkkkk.",
    "......kook.kooook...",
    ".....kkkkk.kkkkkkk..",
]

CYCLOPS = [
    ".........kkkkkkk...........",
    ".......kkcccccccckk........",
    "......kcccccccccccck.......",
    "......kcbcccccccccck.......",
    ".....kcckkkkkkkkkcck.......",
    ".....kccckOOOOOkccck.......",
    ".....kcbckOOkOOkccck.......",
    ".....kcbcckkkkkcccck.......",
    "......kcccccckcccck........",
    "......kkcckkkkkcckk........",
    "...kkkckkkkkkkkkkkckkk.....",
    ".kkccckckkckkkckkckccckk...",
    "kccccccckkkckckkkcccccccck.",
    "kcbccccccckkkkkkccccccccck.",
    "kcbcckccccckkkcccccckcccck.",
    "kcbcckcccccccccccccckccccck",
    "kcbcckccckcccccckccckccccck",
    "kcbcckcccckccccckccckkkkkkk",
    "kcbbccckccckcccckcccckccccck",
    "kcbbccckcccccccccccckcccccck",
    "kccbccckkkkkkkkkkkkkkkkCkkk.",
    ".kcckcckRRRRRRRRRRRRk.kCk...",
    ".kccckkRkRRkRRkRRkRRk.kCk...",
    "..kckkkRkRRkRRkRRkRRk.kCk...",
    "...kk.kkkkkkkkkkkkkkk.kCk...",
    "......kcccckkkcccck...kCk...",
    "......kbcccckkbcccck..kCk...",
    "......kbccck.kbccccck.kCk...",
    "......kbccck..kbccck.kkkkkkk",
    "......kbccck..kbccckkCCkCCCk",
    "......kbccck..kbccckkCCkCCCk",
    ".....kbcccck..kbccckkCCkCCCk",
    "....kcccccck.kbcccccckkkkkkk",
    "....kkkkkkkk.kkkkkkkk.......",
]


# Lemnos: one of Hephaestus' golden handmaidens, a mechanical woman in a gold peplos offering a phiale.
def handmaiden():
    return seed.sprite(MAID)


# Etna: a rough-hewn Cyclops forge hand, one-eyed, leaning on his sledge.
def cyclops():
    return seed.sprite(CYCLOPS)
