#pragma once

#include <array>

#include "core/gfx.h"
#include "core/music.h"
#include "game/defs.h"
#include "game/items.h"
#include "game/roomdata.h"
#include "game/theme.h"

namespace hh {

enum class PropType { Obstacle, Lava, Water, Pit, Chest, SmallChest, Bush };

// Sprite, layout box and footprint of a room prop. Room files place a prop by the
// top-left of its layout box. Footprints are fractions of that box; lava, water
// and pits lie flat on the floor and are drawn stretched over the whole box.
struct PropDef {
    SpriteId sprite;
    PropType type;
    Vec2 size;
    std::array<Rect, 4> feet;
    int footCount;
};

const PropDef& propDef(PropKind kind);
constexpr bool isFloorProp(PropType t) {
    return t == PropType::Lava || t == PropType::Water || t == PropType::Pit;
}

struct AreaDef {
    const char* name;
    Track music;
    const char* bossName;
    const char* arrival;
    Color accent;
};

const AreaDef& areaDef(Area area);

Color fireColor(FireType type);
const char* fireName(FireType type);

}  // namespace hh
