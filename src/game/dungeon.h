#pragma once

#include <vector>

#include "game/defs.h"

namespace hh {

// A door from one room to another. `cell` is the grid cell of the owning
// room that the door sits on, which matters for the 2x2 boss room.
struct RoomLink {
    Dir side;
    Cell cell;
    int target;
};

struct RoomNode {
    RoomKind kind = RoomKind::Combat;
    Cell cell;
    int span = 1;
    int depth = 0;
    std::vector<RoomLink> links;
};

struct FloorPlan {
    std::vector<RoomNode> rooms;
    int start = 0;

    // Index of the room covering a grid cell, or -1.
    int roomAt(Cell c) const;
};

struct FloorSpec {
    int combatRooms = 6;
    int treasures = 1;
    bool shop = true;
    bool boss = false;
};

// Room counts for a floor of the run. The second floor of each area ends in a boss; the very first floor has
// no shop.
FloorSpec floorSpecFor(int area, int floor);

// Builds a connected floor on the 8x8 grid: one start room, combat rooms,
// treasure and shop rooms on dead ends where possible, and either a portal
// room or a 2x2 boss room reached through a single door.
FloorPlan generateFloor(const FloorSpec& spec, Rng& rng);

}  // namespace hh
