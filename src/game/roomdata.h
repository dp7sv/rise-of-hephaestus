#pragma once

#include <array>
#include <expected>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

#include "game/defs.h"

namespace hh {

enum class PropKind {
    Statue, Chest, SmallChest, LavaTiny, LavaSmall, LavaMedium, LavaLarge, Water, Pit, Bush, Pine,
    Rock, Trunk, Torch, Count
};

enum class EnemyKind { Wisp, Jelly, Bird, Nephele, Tripod, Gadfly, Spartos, Automaton, Bull, Crab, Count };

// Names used in room files, e.g. "lava_small" or "spartos".
std::string_view propName(PropKind kind);
std::string_view enemyName(EnemyKind kind);
std::optional<PropKind> propFromName(std::string_view name);
std::optional<EnemyKind> enemyFromName(std::string_view name);

// Props are placed by the top-left of their sprite, enemies by their centre,
// both in room pixels (512x384).
struct PropSpawn {
    PropKind kind;
    Vec2 pos;
};

struct EnemySpawn {
    EnemyKind kind;
    Vec2 pos;
};

struct RoomTemplate {
    std::string name;
    RoomKind kind = RoomKind::Combat;
    std::vector<PropSpawn> props;
    std::vector<EnemySpawn> enemies;
    std::optional<Vec2> portal;
    bool storm = false;
};

// Parses a .rooms file. On failure the error names the offending line.
std::expected<std::vector<RoomTemplate>, std::string> parseRooms(std::string_view text);

// Every area's room templates, loaded from resources/rooms/<area>.rooms.
class RoomLibrary {
public:
    std::expected<void, std::string> load(const std::string& resourceDir);
    // Picks a random template of a kind, or nullptr when the area has none.
    const RoomTemplate* pick(Area area, RoomKind kind, Rng& rng) const;
    const std::vector<RoomTemplate>& rooms(Area area) const { return areas_[static_cast<size_t>(area)]; }

private:
    std::array<std::vector<RoomTemplate>, kAreaCount> areas_;
};

// File stem of an area's room file: sea, lemnos, etna, road, olympus.
std::string_view areaFileName(Area area);

}  // namespace hh
