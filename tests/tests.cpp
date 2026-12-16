#include <algorithm>
#include <cmath>
#include <cstdio>
#include <format>
#include <string>

#include "game/dungeon.h"
#include "game/items.h"
#include "game/roomdata.h"
#include "game/smith.h"

using namespace hh;

namespace {

constexpr int kSeedsPerSpec = 300;

// Number of failed checks so far.
int& failures() {
    static int count = 0;
    return count;
}

#define CHECK(cond)                                                                \
    do {                                                                           \
        if (!(cond)) {                                                             \
            ++failures();                                                          \
            std::printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #cond);            \
        }                                                                          \
    } while (0)

// Describes the first broken invariant of a floor plan, or returns an empty string.
std::string planError(const FloorPlan& plan, const FloorSpec& spec) {
    int n = static_cast<int>(plan.rooms.size());
    int singles = spec.combatRooms + spec.treasures + (spec.shop ? 1 : 0) + 1 + (spec.boss ? 0 : 1);
    if (n != singles + (spec.boss ? 1 : 0)) return std::format("{} rooms, expected {}", n, singles);

    std::vector<int> owner(kGridSize * kGridSize, -1);
    int starts = 0, portals = 0, bosses = 0, treasures = 0, shops = 0;
    for (int i = 0; i < n; ++i) {
        const RoomNode& r = plan.rooms[i];
        if (r.span != (r.kind == RoomKind::Boss ? 2 : 1)) return std::format("room {} has span {}", i, r.span);
        for (int dy = 0; dy < r.span; ++dy) {
            for (int dx = 0; dx < r.span; ++dx) {
                Cell c = r.cell + Cell{dx, dy};
                if (!inGrid(c)) return std::format("room {} leaves the grid", i);
                int& o = owner[c.y * kGridSize + c.x];
                if (o >= 0) return std::format("rooms {} and {} share a cell", o, i);
                o = i;
            }
        }
        starts += r.kind == RoomKind::Start;
        portals += r.kind == RoomKind::Portal;
        bosses += r.kind == RoomKind::Boss;
        treasures += r.kind == RoomKind::Treasure;
        shops += r.kind == RoomKind::Shop;
        if (r.kind == RoomKind::Boss && r.links.size() != 1) return "boss room needs exactly one link";
    }
    if (starts != 1 || plan.rooms[plan.start].kind != RoomKind::Start) return "bad start room";
    if (spec.boss ? (bosses != 1 || portals != 0) : (portals != 1 || bosses != 0)) return "bad portal/boss";
    if (treasures != spec.treasures || shops != (spec.shop ? 1 : 0)) return "bad treasure/shop count";

    for (int i = 0; i < n; ++i) {
        for (const RoomLink& l : plan.rooms[i].links) {
            if (l.target < 0 || l.target >= n) return std::format("room {} links out of range", i);
            if (plan.roomAt(l.cell) != i) return std::format("room {} link cell is not its own", i);
            if (plan.roomAt(l.cell + step(l.side)) != l.target) return std::format("room {} link not adjacent", i);
            int mirrors = 0;
            for (const RoomLink& m : plan.rooms[l.target].links)
                mirrors += m.target == i && m.side == opposite(l.side) && m.cell == l.cell + step(l.side);
            if (mirrors != 1) return std::format("room {} link has no mirror", i);
        }
    }

    std::vector<bool> seen(n, false);
    std::vector<int> open{plan.start};
    seen[plan.start] = true;
    while (!open.empty()) {
        int i = open.back();
        open.pop_back();
        for (const RoomLink& l : plan.rooms[i].links) {
            if (seen[l.target]) continue;
            seen[l.target] = true;
            open.push_back(l.target);
        }
    }
    if (std::ranges::find(seen, false) != seen.end()) return "unreachable room";
    if (plan.rooms[plan.start].depth != 0) return "start depth is not 0";
    return {};
}

bool samePlan(const FloorPlan& a, const FloorPlan& b) {
    if (a.start != b.start || a.rooms.size() != b.rooms.size()) return false;
    for (size_t i = 0; i < a.rooms.size(); ++i) {
        const RoomNode& x = a.rooms[i];
        const RoomNode& y = b.rooms[i];
        if (x.kind != y.kind || x.cell != y.cell || x.links.size() != y.links.size()) return false;
    }
    return true;
}

// Every floor spec of the run, over many seeds, satisfies the plan invariants and is reproducible.
void testGenerator() {
    for (int area = 0; area < kAreaCount; ++area) {
        for (int floor = 0; floor < kFloorsPerArea; ++floor) {
            FloorSpec spec = floorSpecFor(area, floor);
            int bad = 0;
            for (int seed = 0; seed < kSeedsPerSpec; ++seed) {
                Rng rng(seed);
                FloorPlan plan = generateFloor(spec, rng);
                if (std::string err = planError(plan, spec); !err.empty()) {
                    if (bad++ == 0) std::printf("area %d floor %d seed %d: %s\n", area, floor, seed, err.c_str());
                }
                Rng again(seed);
                if (!samePlan(plan, generateFloor(spec, again))) ++bad;
            }
            CHECK(bad == 0);
        }
    }
}

// parseRooms accepts a well formed file and names the line of each kind of mistake.
void testParser() {
    auto good = parseRooms("# comment\n"
                           "room a combat\n"
                           "  lava_small 10 20.5   # trailing\n"
                           "spartos 100 200\n"
                           "storm\n"
                           "\r\n"
                           "room b portal\r\n"
                           "portal 256 176\r\n");
    CHECK(good.has_value());
    if (good) {
        CHECK(good->size() == 2);
        const RoomTemplate& a = (*good)[0];
        CHECK(a.name == "a" && a.kind == RoomKind::Combat && a.storm);
        CHECK(a.props.size() == 1 && a.props[0].kind == PropKind::LavaSmall);
        CHECK((a.props[0].pos == Vec2{10, 20.5f}));
        CHECK(a.enemies.size() == 1 && a.enemies[0].kind == EnemyKind::Spartos);
        CHECK((*good)[1].portal && (*(*good)[1].portal == Vec2{256, 176}) && !(*good)[1].storm);
    }

    auto errorAt = [](std::string_view text, int line) {
        auto r = parseRooms(text);
        bool ok = !r && r.error().starts_with(std::format("line {}:", line));
        if (!ok) std::printf("expected an error on line %d, got: %s\n", line, r ? "success" : r.error().c_str());
        return ok;
    };
    CHECK(errorAt("\nstatue 1 2\n", 2));
    CHECK(errorAt("room a combat\nstatue 1 2\ndragon 3 4\n", 3));
    CHECK(errorAt("room a combat\nstatue 1 x\n", 2));
    CHECK(errorAt("room a combat\nwisp 1\n", 2));
    CHECK(errorAt("room a combat\nroom b lair\n", 2));
    CHECK(errorAt("room a combat\n\nroom a shop\n", 3));
}

// The shipped room files load and every area offers all five room kinds.
void testLibrary() {
    RoomLibrary library;
    auto loaded = library.load(HH_SOURCE_RESOURCE_DIR);
    if (!loaded) std::printf("room library: %s\n", loaded.error().c_str());
    CHECK(loaded.has_value());
    if (!loaded) return;

    Rng rng(7);
    for (int a = 0; a < kAreaCount; ++a) {
        Area area = static_cast<Area>(a);
        for (RoomKind kind : {RoomKind::Start, RoomKind::Combat, RoomKind::Treasure, RoomKind::Shop,
                              RoomKind::Portal}) {
            const RoomTemplate* t = library.pick(area, kind, rng);
            CHECK(t && t->kind == kind);
        }
        CHECK(library.pick(area, RoomKind::Boss, rng) == nullptr);
    }
}

// Item effects, levelling and the relic rules of rollItem.
void testItems() {
    CHECK(std::string(itemDef(ItemId::StyxWater).line) ==
          "I quench my best blades in Styx water. Now I quench myself.");

    PlayerStats s;
    s.hp = 3;
    applyItem(s, ItemId::MajorPotion);
    CHECK(s.hp == 10);
    applyItem(s, ItemId::Constitution);
    CHECK(s.maxHp == 14 && s.hp == 14);
    applyItem(s, ItemId::Power);
    applyItem(s, ItemId::Aegis);
    CHECK(s.damage == 12 && s.has(ItemId::Aegis) && s.count(ItemId::Power) == 1);

    PlayerStats lv;
    lv.hp = 5;
    CHECK(addXp(lv, 12 + 18 + 1) == 2);
    CHECK(lv.level == 3 && lv.xp == 1 && lv.xpNeeded == 26 && lv.maxHp == 12 && lv.hp == 9);

    PlayerStats owner;
    for (size_t i = 0; i < kItemCount; ++i)
        if (itemDef(static_cast<ItemId>(i)).cls == ItemClass::Relic) applyItem(owner, static_cast<ItemId>(i));
    Rng rng(3);
    for (int i = 0; i < 200; ++i) {
        CHECK(itemDef(rollItem(rng, owner)).cls == ItemClass::Boon);
        CHECK(itemDef(rollItem(rng, owner, ItemPool::Relics)).cls == ItemClass::Boon);
        ItemId relic = rollItem(rng, PlayerStats{}, ItemPool::Relics, {ItemId::Aegis});
        CHECK(itemDef(relic).cls == ItemClass::Relic && relic != ItemId::Aegis);
    }
}

// Heat builds and caps, a shock pays out per heat and leaves 3+ heat brittle, a shatter doubles the blow.
void testSmithCycle() {
    int heat = 0;
    for (int i = 0; i < 7; ++i) heat = heatAfterForge(heat, false);
    CHECK(heat == kHeatMax);
    CHECK(heatAfterForge(0, true) == 2 && heatAfterForge(4, true) == kHeatMax);
    CHECK(std::abs(shockDamage(3, 10) - 18) < 1e-3f);
    CHECK(!shockMakesBrittle(2) && shockMakesBrittle(3));
    CHECK(hammerDamage(22, true) == 44 && hammerDamage(22, false) == 22);
}

}  // namespace

int main() {
    testGenerator();
    testParser();
    testLibrary();
    testItems();
    testSmithCycle();
    if (failures()) std::printf("%d check(s) failed\n", failures());
    else std::printf("all tests passed\n");
    return failures() ? 1 : 0;
}
