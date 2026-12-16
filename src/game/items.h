#pragma once

#include <array>
#include <vector>

#include "core/color.h"
#include "game/defs.h"

namespace hh {

enum class ItemId {
    MinorPotion, MajorPotion, FatesDraught, MinorConstitution, Constitution, MajorConstitution,
    HermesSandals, Power, GreatPower, Trinket, Charm,
    TwinFlames, PiercingEmbers, Aegis, Ichor, IcarusWings, MidasTouch, CyclopsMaul, BoreasBreath,
    GreatBellows, StyxWater,
    SmithTongs, BrineTrough, GoldenNet, PolishedBronze, AdamantAnvil, Lodestone, AriadneThread, StolenFire,
    HarmoniaNecklace, Whetstone, Ambrosia, CharonObol,
    Count
};
inline constexpr size_t kItemCount = static_cast<size_t>(ItemId::Count);

// Potions act once, boons raise a stat and stack, relics change a rule and are unique.
enum class ItemClass { Potion, Boon, Relic };

// Colour an item's name is shown in, by class.
constexpr Color itemClassColor(ItemClass cls) {
    constexpr Color kPotion{235, 90, 85, 255};
    constexpr Color kBoon{110, 210, 120, 255};
    constexpr Color kRelic{250, 205, 90, 255};
    return cls == ItemClass::Potion ? kPotion : cls == ItemClass::Boon ? kBoon : kRelic;
}

// An item's text and shop data. Its icon is frame `id` of the theme's `items` sprite.
struct ItemDef {
    ItemId id;
    const char* name;
    const char* effect;
    const char* line;
    ItemClass cls;
    int weight;
    int price;
};

const ItemDef& itemDef(ItemId id);

// Everything about the hero that persists between rooms and floors.
struct PlayerStats {
    int maxHp = 10;
    int hp = 10;
    float damage = 10;
    float fireRate = 2.2f;
    float moveSpeed = 150;
    int level = 1;
    int xp = 0;
    int xpNeeded = 12;
    int coins = 0;
    int essence = 0;
    int kills = 0;
    int roomsCleared = 0;
    float time = 0;
    // Set once Stolen Fire has rekindled the hero.
    bool fireSpent = false;
    std::array<int, kItemCount> items{};

    int count(ItemId id) const { return items[static_cast<size_t>(id)]; }
    bool has(ItemId id) const { return count(id) > 0; }
};

inline constexpr int kEssencePerHeal = 3;

// Applies an item's effect and records it in the stats.
void applyItem(PlayerStats& stats, ItemId id);

// Adds experience and returns how many levels were gained.
int addXp(PlayerStats& stats, int amount);

// What a roll draws from: boons and relics, relics alone, or potions alone.
enum class ItemPool { Upgrades, Relics, Potions };

// Picks a random item by weight. Relics the player already owns are never offered again, each copy of a
// boon already held halves its weight, and `exclude` keeps a choice from offering duplicates.
ItemId rollItem(Rng& rng, const PlayerStats& stats, ItemPool from = ItemPool::Upgrades,
                const std::vector<ItemId>& exclude = {});

}  // namespace hh
