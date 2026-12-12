#include "game/items.h"

#include <algorithm>
#include <cmath>

namespace hh {

namespace {

constexpr int kMinorPotionHeal = 4;
constexpr int kMajorPotionHeal = 8;
constexpr int kMinorConstitutionHp = 2;
constexpr int kConstitutionHp = 4;
constexpr int kMajorConstitutionHp = 8;
constexpr float kSandalsSpeedFactor = 1.12f;
constexpr float kPowerDamage = 2;
constexpr float kGreatPowerDamage = 5;
constexpr float kTrinketFireRate = 0.3f;
constexpr float kCharmFireRate = 0.7f;

constexpr double kXpGrowth = 1.35;
constexpr int kXpStep = 2;
constexpr int kLevelMaxHp = 1;
constexpr int kLevelHeal = 2;
constexpr float kLevelDamage = 1.2f;
constexpr float kLevelFireRate = 0.08f;

using enum ItemId;
using enum ItemClass;

constexpr std::array<ItemDef, kItemCount> kItems = {{
    {MinorPotion, "Minor Health Potion", "Restores 4 health", "Looks like a minor health potion.", Potion,
     20, 4},
    {MajorPotion, "Major Health Potion", "Restores 8 health", "Looks like a major health potion.", Potion, 9, 7},
    {FatesDraught, "Draught of the Fates", "Restores all health",
     "A gift from the Fates, an ancient restorative potion.", Potion, 2, 12},
    {MinorConstitution, "Minor Constitution", "+2 max health",
     "My vitality has slightly increased, a minor constitution potion.", Boon, 10, 8},
    {Constitution, "Constitution", "+4 max health", "My vitality has increased, a constitution potion.", Boon, 5,
     13},
    {MajorConstitution, "Major Constitution", "+8 max health",
     "My vitality has greatly increased, a major constitution potion.", Boon, 2, 20},
    {HermesSandals, "Sandals of Hermes", "+12% speed", "By the grace of Hermes, I feel fleeter of foot.", Boon, 10,
     9},
    {Power, "Ember of Power", "+2 damage", "A little more power with which to exact my revenge.", Boon, 18, 8},
    {GreatPower, "Blaze of Power", "+5 damage", "A much greater power with which to exact my revenge.", Boon, 4,
     16},
    {Trinket, "Kindling Trinket", "+0.3 attack speed", "A trinket to summon the flames even swifter.", Boon, 14,
     8},
    {Charm, "Kindling Charm", "+0.7 attack speed", "A charm to summon the flames even swifter.", Boon, 5, 15},
    {TwinFlames, "Twin Flames", "Fire two flames at once", "Two tongues of flame leap where one did before.",
     Relic, 4, 22},
    {PiercingEmbers, "Piercing Embers", "Flames pass through one foe",
     "My fire no longer stops at the first thing it burns.", Relic, 4, 22},
    {Aegis, "Aegis", "Blocks the first hit in each room", "Athena's shield. Even gods flinch from it.", Relic, 4,
     22},
    {Ichor, "Ichor", "Acheron's flame heals twice as fast", "The blood of the gods, warm in my veins.", Relic, 4,
     22},
    {IcarusWings, "Wings of Icarus", "Dodge recovers twice as fast",
     "Wax and feathers. I will not fly so high as he did.", Relic, 4, 22},
    {MidasTouch, "Touch of Midas", "Foes drop twice the coin", "Everything I strike down turns to gold.", Relic,
     4, 22},
    {AresEdge, "Edge of Ares", "Sword hits harder and wider", "A blade that remembers every war.", Relic, 4, 22},
    {BoreasBreath, "Breath of Boreas", "Lethe's frost freezes solid", "The north wind rides on my frost now.",
     Relic, 4, 22},
    {HephaestusForge, "Forge of Hephaestus", "Larger, faster flames", "Flames from the smith god's own forge.",
     Relic, 4, 22},
    {StyxWater, "Water of the Styx", "Longer safety after being hit",
     "Dipped in the Styx, like Achilles. I will mind my heel.", Relic, 4, 22},
}};

// True when the table lists every item exactly at its ItemId index.
constexpr bool tableInOrder() {
    for (size_t i = 0; i < kItemCount; ++i)
        if (static_cast<size_t>(kItems[i].id) != i) return false;
    return true;
}
static_assert(tableInOrder(), "kItems must be in ItemId order");

void heal(PlayerStats& stats, int amount) { stats.hp = std::min(stats.maxHp, stats.hp + amount); }

void raiseMaxHp(PlayerStats& stats, int amount) {
    stats.maxHp += amount;
    stats.hp += amount;
}

// Weighted pick from a pool of items; the pool must not be empty.
ItemId weightedPick(Rng& rng, const std::vector<ItemId>& pool) {
    int total = 0;
    for (ItemId id : pool) total += itemDef(id).weight;
    int roll = rng.range(0, total - 1);
    for (ItemId id : pool) {
        roll -= itemDef(id).weight;
        if (roll < 0) return id;
    }
    return pool.back();
}

}  // namespace

const ItemDef& itemDef(ItemId id) { return kItems[static_cast<size_t>(id)]; }

void applyItem(PlayerStats& stats, ItemId id) {
    switch (id) {
    case MinorPotion: heal(stats, kMinorPotionHeal); break;
    case MajorPotion: heal(stats, kMajorPotionHeal); break;
    case FatesDraught: stats.hp = stats.maxHp; break;
    case MinorConstitution: raiseMaxHp(stats, kMinorConstitutionHp); break;
    case Constitution: raiseMaxHp(stats, kConstitutionHp); break;
    case MajorConstitution: raiseMaxHp(stats, kMajorConstitutionHp); break;
    case HermesSandals: stats.moveSpeed *= kSandalsSpeedFactor; break;
    case Power: stats.damage += kPowerDamage; break;
    case GreatPower: stats.damage += kGreatPowerDamage; break;
    case Trinket: stats.fireRate += kTrinketFireRate; break;
    case Charm: stats.fireRate += kCharmFireRate; break;
    default: break;
    }
    ++stats.items[static_cast<size_t>(id)];
}

int addXp(PlayerStats& stats, int amount) {
    stats.xp += amount;
    int levels = 0;
    while (stats.xp >= stats.xpNeeded) {
        stats.xp -= stats.xpNeeded;
        ++stats.level;
        ++levels;
        stats.xpNeeded = static_cast<int>(std::lround(stats.xpNeeded * kXpGrowth)) + kXpStep;
        stats.maxHp += kLevelMaxHp;
        heal(stats, kLevelHeal);
        stats.damage += kLevelDamage;
        stats.fireRate += kLevelFireRate;
    }
    return levels;
}

ItemId rollItem(Rng& rng, const PlayerStats& stats, bool relicsOnly, const std::vector<ItemId>& exclude) {
    auto offerable = [&](const ItemDef& d) {
        return std::ranges::find(exclude, d.id) == exclude.end() && !(d.cls == Relic && stats.has(d.id));
    };
    auto poolOf = [&](auto keep) {
        std::vector<ItemId> pool;
        for (const ItemDef& d : kItems)
            if (offerable(d) && keep(d)) pool.push_back(d.id);
        return pool;
    };

    std::vector<ItemId> pool = relicsOnly ? poolOf([](const ItemDef& d) { return d.cls == Relic; })
                                          : poolOf([](const ItemDef&) { return true; });
    if (pool.empty() && relicsOnly) pool = poolOf([](const ItemDef& d) { return d.cls == Boon; });
    if (pool.empty()) return MinorPotion;
    return weightedPick(rng, pool);
}

}  // namespace hh
