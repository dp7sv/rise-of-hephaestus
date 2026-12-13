#include "game/assets.h"

namespace hh {

namespace {

constexpr PropDef kProps[] = {
    {SpriteId::PropStatue, PropType::Obstacle, {64, 96}, {{{.2f, .72f, .6f, .25f}}}, 1},
    {SpriteId::PropChest, PropType::Chest, {64, 64}, {{{.05f, .45f, .9f, .5f}}}, 1},
    {SpriteId::PropChestSmall, PropType::SmallChest, {32, 32}, {{{.05f, .4f, .9f, .55f}}}, 1},
    {SpriteId::PropLavaTiny, PropType::Lava, {64, 64}, {{{.2f, .2f, .6f, .55f}}}, 1},
    {SpriteId::PropLavaSmall, PropType::Lava, {96, 96}, {{{.16f, .14f, .68f, .66f}}}, 1},
    {SpriteId::PropLavaMedium, PropType::Lava, {128, 128}, {{{.13f, .11f, .74f, .74f}}}, 1},
    {SpriteId::PropLavaLarge, PropType::Lava, {160, 160},
     {{{.1f, .08f, .8f, .2f}, {.1f, .64f, .8f, .2f}, {.1f, .28f, .22f, .36f}, {.68f, .28f, .22f, .36f}}}, 4},
    {SpriteId::PropWater, PropType::Water, {96, 96}, {{{.16f, .14f, .68f, .66f}}}, 1},
    {SpriteId::PropPit, PropType::Pit, {83, 81}, {{{.14f, .2f, .72f, .62f}}}, 1},
    {SpriteId::PropBush, PropType::Bush, {91, 80}, {{{.12f, .4f, .76f, .5f}}}, 1},
    {SpriteId::PropPine, PropType::Obstacle, {83, 90}, {{{.3f, .72f, .4f, .24f}}}, 1},
    {SpriteId::PropRock, PropType::Obstacle, {64, 32}, {{{.02f, .25f, .5f, .7f}}}, 1},
    {SpriteId::PropTrunk, PropType::Obstacle, {64, 72}, {{{.38f, .7f, .3f, .26f}}}, 1},
    {SpriteId::PropBrazier, PropType::Obstacle, {37, 125}, {{{.2f, .78f, .6f, .12f}}}, 1},
};
static_assert(std::size(kProps) == static_cast<size_t>(PropKind::Count));

constexpr AreaDef kAreas[] = {
    {"The Sea Cave", Track::Sea, "Ketos and the Whirlpool", "Salt and dark water. Thetis kept a fire burning in here.",
     {70, 160, 220, 255}},
    {"Lemnos", Track::Lemnos, "Talos", "Lemnos. Good ore, honest fire, and something bronze stamping about.",
     {214, 92, 60, 255}},
    {"Etna", Track::Lemnos, "Typhon", "Etna. The forge sits on Typhon's chest; every blow I strike, he feels.",
     {255, 120, 40, 255}},
    {"The Vineyard Road", Track::Road, "Ares",
     "The road home. Dionysus brought the wine. My brother Ares brought his spear.", {150, 190, 80, 255}},
    {"Olympus", Track::Olympus, "Hera", "Olympus. She is still sitting on my throne. Of course she is.",
     {250, 205, 90, 255}},
};
static_assert(std::size(kAreas) == kAreaCount);

}  // namespace

const PropDef& propDef(PropKind kind) { return kProps[static_cast<size_t>(kind)]; }
const AreaDef& areaDef(Area area) { return kAreas[static_cast<size_t>(area)]; }

Color fireColor(FireType type) {
    switch (type) {
        case FireType::Quench: return {90, 150, 255, 255};
        case FireType::Temper: return {255, 90, 220, 255};
        default: return {255, 150, 50, 255};
    }
}

const char* fireName(FireType type) {
    switch (type) {
        case FireType::Quench: return "Quench";
        case FireType::Temper: return "Temper";
        default: return "Forge";
    }
}

}  // namespace hh
