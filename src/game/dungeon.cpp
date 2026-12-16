#include "game/dungeon.h"

#include <algorithm>
#include <array>
#include <optional>
#include <queue>

namespace hh {

namespace {

constexpr int kFirstFloorBaseCombat = 5;
constexpr int kSecondFloorBaseCombat = 6;
constexpr int kGrowAttempts = 4000;
constexpr float kCrowdedGrowChance = 0.08f;
constexpr float kLoopChance = 0.12f;
constexpr int kBossSpan = 2;
constexpr int kStartLow = kGridSize / 2 - 1;
constexpr int kStartHigh = kGridSize / 2;
constexpr std::array kAllDirs = {Dir::North, Dir::East, Dir::South, Dir::West};

using Grid = std::array<std::array<int, kGridSize>, kGridSize>;

// Grid of room indices (-1 for empty) for a plan.
Grid occupancy(const FloorPlan& plan) {
    Grid grid;
    for (auto& row : grid) row.fill(-1);
    for (size_t i = 0; i < plan.rooms.size(); ++i) {
        const RoomNode& r = plan.rooms[i];
        for (int dy = 0; dy < r.span; ++dy)
            for (int dx = 0; dx < r.span; ++dx) grid[r.cell.y + dy][r.cell.x + dx] = static_cast<int>(i);
    }
    return grid;
}

// Adds a symmetric link between two rooms across the edge `side` of cell `from` of room a.
void connect(FloorPlan& plan, int a, Cell from, Dir side, int b) {
    plan.rooms[a].links.push_back({side, from, b});
    plan.rooms[b].links.push_back({opposite(side), from + step(side), a});
}

bool linked(const RoomNode& r, int target) {
    return std::ranges::any_of(r.links, [&](const RoomLink& l) { return l.target == target; });
}

// BFS distances over links from one room; unreachable rooms get -1.
std::vector<int> distances(const FloorPlan& plan, int from) {
    std::vector<int> dist(plan.rooms.size(), -1);
    std::queue<int> open;
    dist[from] = 0;
    open.push(from);
    while (!open.empty()) {
        int i = open.front();
        open.pop();
        for (const RoomLink& l : plan.rooms[i].links) {
            if (dist[l.target] >= 0) continue;
            dist[l.target] = dist[i] + 1;
            open.push(l.target);
        }
    }
    return dist;
}

// Index of the single-cell room farthest from `from`, lowest index on ties.
int farthest(const FloorPlan& plan, const std::vector<int>& dist) {
    int best = -1;
    for (size_t i = 0; i < plan.rooms.size(); ++i) {
        if (plan.rooms[i].span != 1) continue;
        if (best < 0 || dist[i] > dist[best]) best = static_cast<int>(i);
    }
    return best;
}

// Places the boss block and its anteroom; returns the anteroom index.
int placeBoss(FloorPlan& plan, Rng& rng) {
    Cell origin{rng.range(0, kGridSize - kBossSpan), rng.range(0, kGridSize - kBossSpan)};
    plan.rooms.push_back({RoomKind::Boss, origin, kBossSpan, 0, {}});

    struct Option {
        Cell inner;
        Dir side;
    };
    std::vector<Option> options;
    for (int dy = 0; dy < kBossSpan; ++dy) {
        for (int dx = 0; dx < kBossSpan; ++dx) {
            Cell inner = origin + Cell{dx, dy};
            for (Dir d : kAllDirs) {
                Cell out = inner + step(d);
                bool outside = out.x < origin.x || out.y < origin.y || out.x >= origin.x + kBossSpan ||
                               out.y >= origin.y + kBossSpan;
                if (outside && inGrid(out)) options.push_back({inner, d});
            }
        }
    }
    const Option& o = options[rng.range(0, static_cast<int>(options.size()) - 1)];
    plan.rooms.push_back({RoomKind::Combat, o.inner + step(o.side), 1, 0, {}});
    connect(plan, 0, o.inner, o.side, 1);
    return 1;
}

// Grows single-cell rooms off existing ones until `target` exist; false if growth stalls.
bool grow(FloorPlan& plan, int target, Rng& rng) {
    Grid grid = occupancy(plan);
    std::vector<int> singles;
    for (size_t i = 0; i < plan.rooms.size(); ++i)
        if (plan.rooms[i].span == 1) singles.push_back(static_cast<int>(i));

    for (int attempt = 0; static_cast<int>(singles.size()) < target; ++attempt) {
        if (attempt >= kGrowAttempts) return false;
        int from = singles[rng.range(0, static_cast<int>(singles.size()) - 1)];
        Dir d = kAllDirs[rng.range(0, 3)];
        Cell c = plan.rooms[from].cell + step(d);
        if (!inGrid(c) || grid[c.y][c.x] >= 0) continue;

        int neighbours = 0;
        for (Dir n : kAllDirs) {
            Cell nc = c + step(n);
            if (inGrid(nc) && grid[nc.y][nc.x] >= 0) ++neighbours;
        }
        if (neighbours > 2 || (neighbours == 2 && !rng.chance(kCrowdedGrowChance))) continue;

        int index = static_cast<int>(plan.rooms.size());
        plan.rooms.push_back({RoomKind::Combat, c, 1, 0, {}});
        grid[c.y][c.x] = index;
        singles.push_back(index);
        connect(plan, from, plan.rooms[from].cell, d, index);
    }
    return true;
}

// Links some adjacent, unlinked single-cell rooms to form loops.
void addLoops(FloorPlan& plan, Rng& rng) {
    Grid grid = occupancy(plan);
    for (size_t i = 0; i < plan.rooms.size(); ++i) {
        if (plan.rooms[i].span != 1) continue;
        for (Dir d : {Dir::East, Dir::South}) {
            Cell c = plan.rooms[i].cell + step(d);
            if (!inGrid(c)) continue;
            int j = grid[c.y][c.x];
            if (j < 0 || plan.rooms[j].span != 1 || linked(plan.rooms[i], j)) continue;
            if (rng.chance(kLoopChance)) connect(plan, static_cast<int>(i), plan.rooms[i].cell, d, j);
        }
    }
}

// Puts treasure and shop rooms on the deepest free dead ends, then on the least linked combat rooms.
void assignSpecials(FloorPlan& plan, const FloorSpec& spec, const std::vector<bool>& fixed) {
    std::vector<int> pool;
    for (size_t i = 0; i < plan.rooms.size(); ++i)
        if (!fixed[i]) pool.push_back(static_cast<int>(i));
    std::ranges::stable_sort(pool, [&](int a, int b) {
        const RoomNode& ra = plan.rooms[a];
        const RoomNode& rb = plan.rooms[b];
        if (ra.links.size() != rb.links.size()) return ra.links.size() < rb.links.size();
        return ra.depth > rb.depth;
    });

    std::vector<RoomKind> wanted(spec.treasures, RoomKind::Treasure);
    if (spec.shop) wanted.push_back(RoomKind::Shop);
    for (size_t k = 0; k < wanted.size() && k < pool.size(); ++k) plan.rooms[pool[k]].kind = wanted[k];
}

// Builds one attempt at a floor; empty when growth stalled.
std::optional<FloorPlan> tryGenerate(const FloorSpec& spec, Rng& rng) {
    FloorPlan plan;
    int anteroom = -1;
    if (spec.boss) {
        anteroom = placeBoss(plan, rng);
    } else {
        plan.rooms.push_back(
            {RoomKind::Combat, {rng.range(kStartLow, kStartHigh), rng.range(kStartLow, kStartHigh)}, 1, 0, {}});
    }

    int singles = spec.combatRooms + spec.treasures + (spec.shop ? 1 : 0) + 1 + (spec.boss ? 0 : 1);
    if (!grow(plan, singles, rng)) return std::nullopt;
    addLoops(plan, rng);

    std::vector<bool> fixed(plan.rooms.size(), false);
    if (spec.boss) {
        plan.start = farthest(plan, distances(plan, anteroom));
        fixed[0] = fixed[anteroom] = true;
    } else {
        int end = farthest(plan, distances(plan, 0));
        int portal = farthest(plan, distances(plan, end));
        plan.start = end;
        plan.rooms[portal].kind = RoomKind::Portal;
        fixed[portal] = true;
    }
    plan.rooms[plan.start].kind = RoomKind::Start;
    fixed[plan.start] = true;

    std::vector<int> depth = distances(plan, plan.start);
    for (size_t i = 0; i < plan.rooms.size(); ++i) plan.rooms[i].depth = depth[i];
    assignSpecials(plan, spec, fixed);
    return plan;
}

}  // namespace

int FloorPlan::roomAt(Cell c) const {
    for (size_t i = 0; i < rooms.size(); ++i) {
        const RoomNode& r = rooms[i];
        if (c.x >= r.cell.x && c.y >= r.cell.y && c.x < r.cell.x + r.span && c.y < r.cell.y + r.span)
            return static_cast<int>(i);
    }
    return -1;
}

FloorSpec floorSpecFor(int area, int floor) {
    if (floor == 0) return {kFirstFloorBaseCombat + area, 1, area != 0, false};
    return {kSecondFloorBaseCombat + area, 1, true, true};
}

FloorPlan generateFloor(const FloorSpec& spec, Rng& rng) {
    while (true) {
        if (auto plan = tryGenerate(spec, rng)) return *std::move(plan);
    }
}

}  // namespace hh
