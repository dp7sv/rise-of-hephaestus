#pragma once

#include "core/math.h"

namespace hh {

inline constexpr float kRoomW = 512;
inline constexpr float kRoomH = 384;
inline constexpr float kWall = 16;
inline constexpr float kDoorHalfWidth = 36;
inline constexpr float kTick = 1.f / 60;
inline constexpr int kGridSize = 8;
inline constexpr int kAreaCount = 5;
inline constexpr int kFloorsPerArea = 2;

enum class Area { Sea, Lemnos, Etna, Road, Olympus };
enum class RoomKind { Start, Combat, Treasure, Shop, Portal, Boss };
enum class FireType { Forge, Quench, Temper };

// What dealt a hit to an enemy.
enum class Hit { Fire, Frost, Drain, Hammer, Shock, Shatter };

enum class Dir { North, East, South, West };

constexpr Dir opposite(Dir d) { return static_cast<Dir>((static_cast<int>(d) + 2) % 4); }

constexpr Vec2 toVec(Dir d) {
    constexpr Vec2 table[] = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
    return table[static_cast<int>(d)];
}

struct Cell {
    int x = 0, y = 0;

    constexpr bool operator==(const Cell&) const = default;
    constexpr Cell operator+(Cell o) const { return {x + o.x, y + o.y}; }
};

constexpr Cell step(Dir d) {
    constexpr Cell table[] = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
    return table[static_cast<int>(d)];
}

constexpr bool inGrid(Cell c) { return c.x >= 0 && c.y >= 0 && c.x < kGridSize && c.y < kGridSize; }

}  // namespace hh
