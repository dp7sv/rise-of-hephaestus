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
constexpr int kAmbrosiaHp = 3;
constexpr int kHarmoniaHpShare = 4;

constexpr double kXpGrowth = 1.35;
constexpr int kXpStep = 2;
constexpr int kLevelMaxHp = 1;
constexpr int kLevelHeal = 2;
constexpr float kLevelDamage = 1.2f;
constexpr float kLevelFireRate = 0.08f;

using enum ItemId;
using enum ItemClass;

constexpr std::array<ItemDef, kItemCount> kItems = {{
    {MinorPotion, "Minor Health Potion", "Restores 4 health", "Bitter, but it does the job. Like me.", Potion, 20,
     4},
    {MajorPotion, "Major Health Potion", "Restores 8 health",
     "A proper dose. The leg still aches; the rest of me does not.", Potion, 9, 7},
    {FatesDraught, "Draught of the Fates", "Restores all health",
     "The Fates brewed this. I would have made them a better flask.", Potion, 2, 12},
    {MinorConstitution, "Minor Constitution", "+2 max health", "A little sturdier. Bronze before the hammer.", Boon,
     10, 8},
    {Constitution, "Constitution", "+4 max health", "Sturdier. Iron, folded well.", Boon, 5, 13},
    {MajorConstitution, "Major Constitution", "+8 max health", "I feel like an anvil. Good.", Boon, 2, 20},
    {HermesSandals, "Sandals of Hermes", "+12% speed", "My brother's sandals. Fine work. I could do better.", Boon,
     10, 9},
    {Power, "Ember of Power", "+2 damage", "Another coal on the fire. My blows land heavier.", Boon, 18, 8},
    {GreatPower, "Blaze of Power", "+5 damage", "The bellows roar. Whatever I strike, I shape.", Boon, 4, 16},
    {Trinket, "Kindling Trinket", "+0.3 attack speed", "A trinket to call the fire faster. Crude, but it works.",
     Boon, 14, 8},
    {Charm, "Kindling Charm", "+0.7 attack speed", "The fire comes when I call it, and it comes quickly.", Boon, 5,
     15},
    {TwinFlames, "Twin Flames", "Fire two flames at once", "Two fires from one hand. A smith learns to use both.",
     Relic, 4, 22},
    {PiercingEmbers, "Piercing Embers", "Flames pass through one foe",
     "My fire no longer stops at the first thing it burns.", Relic, 4, 22},
    {Aegis, "Aegis", "Blocks the first hit in each room", "Athena's shield. I made it, so I know it holds.", Relic, 4,
     22},
    {Ichor, "Ichor", "Temper kills heal twice as much", "Her blood runs in me too, whether she likes it or not.", Relic,
     4, 22},
    {IcarusWings, "Wings of Icarus", "Dash recovers twice as fast", "Daedalus' work. Good joints, poor choice of wax.",
     Relic, 4, 22},
    {MidasTouch, "Touch of Midas", "Foes drop coin more often", "Gold is a soft metal. Still, it buys iron.", Relic,
     4, 22},
    {CyclopsMaul, "Maul of Brontes", "Hammer hits harder and wider",
     "The Cyclops' own maul, heavier than mine. I can lift it. Just.", Relic, 4, 22},
    {BoreasBreath, "Breath of Boreas", "Quench freezes solid", "The north wind in my quench. Nothing sets harder.",
     Relic, 4, 22},
    {GreatBellows, "Great Bellows", "Larger, faster flames", "Bellows the size of a ship. The fire answers.", Relic,
     4, 22},
    {StyxWater, "Water of the Styx", "Longer safety after being hit",
     "I quench my best blades in Styx water. Now I quench myself.", Relic, 4, 22},
    {SmithTongs, "Smith's Tongs", "Forge builds heat twice as fast",
     "Good tongs hold the iron in the fire. Bad tongs hold the smith there.", Relic, 4, 22},
    {BrineTrough, "Brine Trough", "Thermal shock strikes nearby foes too",
     "Brine quenches harder than water. Ask the iron; it screams louder.", Relic, 4, 22},
    {GoldenNet, "Golden Net", "Brittle foes cannot move",
     "I wove this to catch Ares in my wife's bed. The gods laughed. The net held.", Relic, 4, 22},
    {PolishedBronze, "Polished Bronze", "The hammer sends shots back",
     "Polished bronze returns whatever is thrown at it. A mirror with manners.", Relic, 4, 22},
    {AdamantAnvil, "Adamant Anvil", "Shattering a foe sends out a shockwave",
     "An anvil that does not dent. Whatever breaks on it breaks loudly.", Relic, 4, 22},
    {Lodestone, "Lodestone", "Coins and hearts fly to you",
     "A stone that pulls metal. Saves bending down, which my knee appreciates.", Relic, 4, 22},
    {AriadneThread, "Thread of Ariadne", "Shows every room on the map",
     "Daedalus built the maze and a girl solved it with string. He never got over it.", Relic, 4, 22},
    {StolenFire, "Stolen Fire", "Rekindles you once when you fall",
     "Prometheus took this from my forge in a fennel stalk. I want it back. This will do.", Relic, 4, 22},
    {HarmoniaNecklace, "Necklace of Harmonia", "+50% damage, but costs a quarter of max health",
     "I made it for her wedding, with a curse in the clasp. It works both ways, as curses do.", Relic, 4, 22},
    {Whetstone, "Whetstone", "+20% hammer damage", "A hammer needs no edge. The face still wants dressing.", Boon,
     10, 9},
    {Ambrosia, "Ambrosia", "+3 max health, restores all health",
     "Food of the gods. Too sweet, but it mends what the fall broke.", Boon, 2, 18},
    {CharonObol, "Charon's Obol", "Hermes charges a quarter less",
     "The ferryman's fee. Hermes knows what it means and haggles less.", Relic, 4, 22},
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

// An item's weight for this hero: each copy of a boon already held halves it.
int weightFor(ItemId id, const PlayerStats& stats) {
    const ItemDef& d = itemDef(id);
    return d.cls == Boon ? std::max(1, d.weight >> std::min(stats.count(id), 8)) : d.weight;
}

// Weighted pick from a pool of items; the pool must not be empty.
ItemId weightedPick(Rng& rng, const std::vector<ItemId>& pool, const PlayerStats& stats) {
    int total = 0;
    for (ItemId id : pool) total += weightFor(id, stats);
    int roll = rng.range(0, total - 1);
    for (ItemId id : pool) {
        roll -= weightFor(id, stats);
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
    case Ambrosia:
        stats.maxHp += kAmbrosiaHp;
        stats.hp = stats.maxHp;
        break;
    case HarmoniaNecklace:
        stats.maxHp = std::max(1, stats.maxHp - stats.maxHp / kHarmoniaHpShare);
        stats.hp = std::min(stats.hp, stats.maxHp);
        break;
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

ItemId rollItem(Rng& rng, const PlayerStats& stats, ItemPool from, const std::vector<ItemId>& exclude) {
    auto offerable = [&](const ItemDef& d) {
        return std::ranges::find(exclude, d.id) == exclude.end() && !(d.cls == Relic && stats.has(d.id));
    };
    auto poolOf = [&](auto keep) {
        std::vector<ItemId> pool;
        for (const ItemDef& d : kItems)
            if (offerable(d) && keep(d)) pool.push_back(d.id);
        return pool;
    };
    auto ofClass = [&](ItemClass cls) { return poolOf([cls](const ItemDef& d) { return d.cls == cls; }); };

    std::vector<ItemId> pool = from == ItemPool::Relics    ? ofClass(Relic)
                               : from == ItemPool::Potions ? ofClass(Potion)
                                                           : poolOf([](const ItemDef& d) { return d.cls != Potion; });
    if (pool.empty() && from == ItemPool::Relics) pool = ofClass(Boon);
    if (pool.empty()) return MinorPotion;
    return weightedPick(rng, pool, stats);
}

}  // namespace hh
