#include "game/world.h"

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <string>

#include "game/hud.h"
#include "game/player.h"
#include "game/smith.h"

namespace hh {

namespace {

constexpr float kDoorTriggerDepth = 8;
constexpr float kDoorPushDot = 0.3f;
constexpr float kArrivalInset = 34;
constexpr float kTransitionTime = 0.45f;
constexpr int kTemplateRetries = 6;

constexpr float kCameraFollow = 8;
constexpr Vec2 kBossViewMargin{96, 80};
constexpr float kShakeCap = 6;
constexpr float kShakeDecay = 12;
constexpr float kBossShake = 6;
constexpr float kHurtShake = 4;
constexpr float kHurtHitStop = 0.05f;
constexpr float kMeleeShake = 2;
constexpr float kMeleeHitStop = 0.04f;
constexpr float kThunderShake = 4;

constexpr float kStormMin = 1.8f;
constexpr float kStormMax = 3.2f;
constexpr float kStormTierSpeedup = 0.03f;
constexpr float kStormScatter = 24;
constexpr float kStormRadius = 22;
constexpr float kStormDelay = 0.9f;
constexpr float kStormDuration = 0.25f;

constexpr float kShotWallMargin = 4;
constexpr float kShotKnockback = 60;
constexpr float kEnemyHitGain = 0.35f;
constexpr float kArmourGain = 0.25f;
constexpr int kArmourSparks = 4;
constexpr float kArmourSparkSpeed = 60;
constexpr Color kArmourGrey{205, 205, 215, 255};
constexpr float kDamageTextSize = 8;
constexpr float kArmouredTextSize = 7;

constexpr float kBrineRadius = 44;
constexpr float kBrineKnockback = 80;
constexpr int kShockBurst = 16;
constexpr float kShockBurstSpeed = 100;
constexpr float kShockGain = 0.6f;
constexpr int kShatterBurst = 26;
constexpr float kShatterBurstSpeed = 130;
constexpr float kShatterShake = 4;
constexpr float kAnvilRadius = 60;
constexpr float kAnvilDamageScale = 1.5f;
constexpr float kAnvilKnockback = 260;
constexpr float kReflectLife = 1.4f;
constexpr float kReflectMinSpeed = 200;
constexpr float kBossContactKnockback = 320;
constexpr float kMarkTextRise = 10;

constexpr float kPickupAttractDelay = 0.4f;
constexpr float kPickupAttractRange = 48;
constexpr float kLodestoneRange = 1000;
constexpr float kPickupAttractSpeed = 190;
constexpr float kPickupCollectRange = 12;
constexpr float kPickupDamping = 5;
constexpr float kPickupWallMargin = 6;
constexpr float kFocusRange = 26;
constexpr int kHeartHeal = 2;
constexpr int kHeartPrice = 3;

constexpr Vec2 kShopSlots[] = {{176, 176}, {256, 176}, {336, 176}};
constexpr Vec2 kShopHeart{256, 236};
constexpr float kChestItemSide = 34;
constexpr float kChestItemDrop = 26;
constexpr float kChestTouchMargin = 3;
constexpr int kSmallChestCoinsMin = 3;

constexpr float kPortalArmMargin = 6;
constexpr float kFootSlack = 0.01f;

constexpr float kDoorPulseRate = 3;
constexpr int kSmallChestCoinsMax = 5;
constexpr float kSmallChestHeartChance = 0.4f;
constexpr float kSmallChestPotionChance = 0.35f;
constexpr float kScatterSpeedMin = 40;
constexpr float kScatterSpeedMax = 95;

constexpr float kCoinChance = 0.25f;
constexpr float kMidasCoinChance = 0.4f;
constexpr int kClearCoins = 2;
constexpr float kClearCoinSpeed = 30;
constexpr Vec2 kCoinBox{12, 12};
constexpr float kObolPriceScale = 0.75f;
constexpr float kHeartChance = 0.06f;
constexpr float kHeartChanceLow = 0.12f;
constexpr float kLowHealth = 0.4f;
constexpr int kBossCoins = 10;
constexpr int kBushHp = 3;
constexpr float kBushCoinChance = 0.3f;

constexpr Vec2 kBossRewardItems[] = {{-34, 56}, {34, 56}};
constexpr Vec2 kBossRewardHearts[] = {{-24, -56}, {24, -56}};

constexpr float kSpikeSpin = 540;
constexpr float kPortalRadius = 14;
constexpr float kClosedPortalAlpha = 0.25f;

constexpr float kFireShotRadius = 5;
constexpr float kOrbShotRadius = 4;
constexpr float kSpikeShotRadius = 4.5f;
constexpr float kFeatherShotRadius = 4;
constexpr float kOrbGlowScale = 1.7f;
constexpr float kOrbGlowAlpha = 0.45f;

constexpr float kTile = 16;
constexpr float kFloorDetailChance = 0.2f;
constexpr float kWallDetailChance = 0.15f;
constexpr int kDecalsMin = 3;
constexpr int kDecalsMax = 6;
constexpr int kTorchesMin = 2;
constexpr int kTorchesMax = 4;
constexpr int kBossDecorScale = 3;
constexpr int kDecorTries = 12;
constexpr float kDecalSize = 32;
constexpr float kDecalMargin = 6;
constexpr Vec2 kDoorClearance{112, 72};
constexpr Vec2 kPortalClearance{64, 64};
constexpr Vec2 kEmblemClearance{176, 176};
constexpr Rect kShopClearance{140, 96, 232, 160};
constexpr float kTorchSpacing = 5 * kTile;
constexpr float kTorchDoorClear = 56;
constexpr int kTorchEdgeTiles = 2;

constexpr Vec2 kHermesSpot{256, 146};
constexpr float kHermesShadow = 22;
constexpr std::array<const char*, 4> kHermesLines = {
    "Hermes: Brother! Still limping, still scowling. Coin first, family business after.",
    "Hermes: I run Hera's errands too, you know. I will tell her you bought nothing. Prove me wrong.",
    "Hermes: A smith buying someone else's work? Your secret is safe with me. Well. With everyone.",
    "Hermes: Fair prices, fast feet. You bring the obols, I bring the miracles.",
};

constexpr float kPickupLift = 6;
constexpr float kItemLift = 13;
constexpr float kHeartShadow = 10;
constexpr float kCoinShadow = 8;
constexpr float kBaseShadow = 24;

constexpr float kWarmPass = 0.2f;
constexpr float kHeroLight = 70;
constexpr Color kHeroLightColor{235, 230, 220, 255};
constexpr Vec2 kHeroLightOffset{0, -12};
constexpr Color kLavaLight{255, 120, 40, 255};
constexpr float kLavaLightScale = 0.8f;
constexpr Color kWaterLight{90, 150, 230, 140};
constexpr float kWaterLightScale = 0.6f;
constexpr Color kFlameLight{255, 160, 70, 255};
constexpr float kBrazierLight = 72;
constexpr float kBrazierFlameDrop = 10;
constexpr float kTorchLight = 56;
constexpr Vec2 kTorchFlame{8, 6};
constexpr float kFlickerRate = 9;
constexpr float kFlickerRate2 = 23;
constexpr float kFlickerAmount = 3;
constexpr float kDoorLight = 44;
constexpr float kDoorLightPulse = 6;
constexpr float kDoorLightStrength = 0.7f;
constexpr float kDoorLightInset = 6;
constexpr Color kPortalLight{170, 140, 255, 255};
constexpr float kPortalLightRadius = 64;
constexpr float kPlayerShotLight = 30;
constexpr float kEnemyShotLight = 18;
constexpr float kItemLight = 24;
constexpr Color kItemLightColor{230, 225, 210, 170};
constexpr float kLightningLight = 3;

constexpr int kMaxParticles = 900;
constexpr float kParticleDamping = 3;
constexpr float kTextRise = 24;
constexpr float kTextFade = 0.3f;
constexpr float kDamageJitter = 6;

constexpr int kOpenPointTries = 80;
constexpr float kOpenPointMargin = 8;

constexpr Color kSparkGrey{170, 170, 170, 255};
constexpr Color kLeafGreen{90, 170, 70, 255};
constexpr Color kDamageColor{255, 255, 255, 255};
constexpr Color kDenyColor{230, 90, 90, 255};
constexpr Color kPriceColor{255, 215, 90, 255};
constexpr Color kPriceTooHigh{200, 110, 100, 255};
constexpr Color kDeathColor{200, 200, 210, 255};
constexpr Color kFocusColor{255, 240, 200, 140};
constexpr float kWallRingGap = 3;
constexpr Color kWallRingColor{255, 255, 255, 200};
constexpr Color kLightningWarn{255, 240, 150, 255};
constexpr Color kLightningCore{230, 240, 255, 255};
constexpr Color kPoisonColor{90, 200, 70, 255};
constexpr Color kShockColor{150, 225, 255, 255};
constexpr Color kShatterColor{225, 240, 255, 255};

// Scrambles an integer; the basis of every draw-time hash.
std::uint32_t hash32(std::uint32_t n) {
    n = (n ^ 61u) ^ (n >> 16);
    n *= 9u;
    n ^= n >> 4;
    n *= 0x27d4eb2du;
    n ^= n >> 15;
    return n;
}

// Folds a value into a running hash.
std::uint32_t mixHash(std::uint32_t h, std::uint32_t v) { return hash32(h ^ (v + 0x9e3779b9u + (h << 6) + (h >> 2))); }

// Maps a hash into [0, 1).
float unit(std::uint32_t h) { return static_cast<float>(h & 0xffffu) / 65536.f; }

// Hashes an integer into [0, 1) for draw-time jitter.
float noise(std::uint32_t n) { return unit(hash32(n)); }

// Flame flicker in -1..1 from two sine waves, offset per light by `phase`.
float flicker(float time, float phase) {
    return std::sin(time * kFlickerRate + phase * 2 * kPi) * 0.6f + std::sin(time * kFlickerRate2 + phase * 17) * 0.4f;
}

float smoothstep(float t) { return t * t * (3 - 2 * t); }

bool blocksWalkers(PropType t) {
    return t == PropType::Obstacle || t == PropType::Chest || t == PropType::SmallChest || t == PropType::Bush ||
           t == PropType::Pit;
}

bool stopsShots(PropType t) {
    return t == PropType::Obstacle || t == PropType::Chest || t == PropType::SmallChest || t == PropType::Bush;
}

Hit hitFor(FireType fire) {
    switch (fire) {
        case FireType::Quench: return Hit::Frost;
        case FireType::Temper: return Hit::Drain;
        default: return Hit::Fire;
    }
}

Vec2 cellOriginOf(Cell c) { return {c.x * kRoomW, c.y * kRoomH}; }

// Middle of a door on the inner face of its wall.
Vec2 doorMouth(Dir side, Vec2 cellOrigin) {
    Vec2 v = toVec(side);
    Vec2 center = cellOrigin + Vec2{kRoomW / 2, kRoomH / 2};
    return center + Vec2{v.x * (kRoomW / 2 - kWall), v.y * (kRoomH / 2 - kWall)};
}

Rect doorTrigger(Dir side, Vec2 cellOrigin) {
    Vec2 v = toVec(side);
    Vec2 mid = doorMouth(side, cellOrigin) - v * (kDoorTriggerDepth / 2);
    Vec2 size = v.x != 0 ? Vec2{kDoorTriggerDepth, kDoorHalfWidth * 2} : Vec2{kDoorHalfWidth * 2, kDoorTriggerDepth};
    return Rect::centered(mid, size);
}

Vec2 clampInto(Vec2 p, const Rect& r, float margin) {
    return {std::clamp(p.x, r.left() + margin, r.right() - margin),
            std::clamp(p.y, r.top() + margin, r.bottom() - margin)};
}

// True when a point lies inside a wedge of the given reach and half-angle.
bool inWedge(Vec2 origin, Vec2 dir, float reach, float halfAngle, Vec2 p) {
    Vec2 d = p - origin;
    float len = length(d);
    if (len > reach) return false;
    if (len < 1) return true;
    return std::abs(angleDelta(angleOf(dir), angleOf(d))) <= halfAngle;
}

// True when any part of a rectangle reaches into a wedge.
bool rectInWedge(Vec2 origin, Vec2 dir, float reach, float halfAngle, const Rect& r) {
    if (r.contains(origin)) return true;
    Vec2 nearest{std::clamp(origin.x, r.left(), r.right()), std::clamp(origin.y, r.top(), r.bottom())};
    const Vec2 samples[] = {r.center(), nearest, {r.left(), r.top()}, {r.right(), r.top()},
                            {r.left(), r.bottom()}, {r.right(), r.bottom()}};
    for (Vec2 s : samples)
        if (inWedge(origin, dir, reach, halfAngle, s)) return true;
    return false;
}

float degrees(float radians) { return radians * 180 / kPi; }

Pickup makePickup(Pickup::Kind kind, Vec2 pos, Vec2 vel = {}) {
    Pickup p;
    p.kind = kind;
    p.pos = pos;
    p.vel = vel;
    return p;
}

// A shop price after Charon's Obol, rounded up.
int obolPrice(int price) { return static_cast<int>(std::ceil(static_cast<float>(price) * kObolPriceScale)); }

Pickup makeItem(ItemId item, Vec2 pos, int group, int price = 0, Vec2 vel = {}) {
    Pickup p = makePickup(Pickup::Kind::Item, pos, vel);
    p.item = item;
    p.group = group;
    p.price = price;
    return p;
}

}  // namespace

Rect Prop::spriteRect(Gfx&) const {
    Vec2 size = propDef(kind).size;
    return {pos.x, pos.y, size.x, size.y};
}

std::vector<Rect> Prop::feet(Gfx& gfx) const {
    const PropDef& def = propDef(kind);
    Rect sr = spriteRect(gfx);
    std::vector<Rect> out;
    for (int i = 0; i < def.footCount; ++i) {
        const Rect& f = def.feet[i];
        out.push_back({sr.x + f.x * sr.w, sr.y + f.y * sr.h, f.w * sr.w, f.h * sr.h});
    }
    return out;
}

// Builds the floor and enters its start room.
World::World(Services& services, Player& player, const RoomLibrary& library, Area area, int floor)
    : sv_(services), player_(player), area_(area), floor_(floor) {
    build(library);
    planDecor();
    Room& start = rooms_[current_];
    start.cleared = true;
    player_.placeAt(start.bounds.center());
    enterRoom(current_);
    cameraBase_ = cameraTarget(room(), player_.pos);
    camera_ = cameraBase_;
}

World::~World() = default;

// Generates the floor plan and turns each node into a room with doors, template, props and portal.
void World::build(const RoomLibrary& library) {
    FloorPlan plan = generateFloor(floorSpecFor(static_cast<int>(area_), floor_), rng());
    rooms_.resize(plan.rooms.size());
    const RoomTemplate* lastCombat = nullptr;
    for (size_t i = 0; i < plan.rooms.size(); ++i) {
        const RoomNode& node = plan.rooms[i];
        Room& r = rooms_[i];
        r.index = static_cast<int>(i);
        r.kind = node.kind;
        r.cell = node.cell;
        r.span = node.span;
        Vec2 origin = cellOriginOf(node.cell);
        r.bounds = {origin.x, origin.y, node.span * kRoomW, node.span * kRoomH};
        r.walk = r.bounds.grown(-kWall);
        for (const RoomLink& link : node.links) {
            Vec2 cellOrigin = cellOriginOf(link.cell);
            r.doors.push_back({link.side, link.target, cellOrigin, doorTrigger(link.side, cellOrigin)});
        }
        if (node.kind == RoomKind::Boss) continue;

        const RoomTemplate* tmpl = library.pick(area_, node.kind, rng());
        if (node.kind == RoomKind::Combat) {
            for (int tries = 0; tries < kTemplateRetries && tmpl && tmpl == lastCombat; ++tries) {
                tmpl = library.pick(area_, node.kind, rng());
            }
            lastCombat = tmpl;
        }
        r.tmpl = tmpl;
        if (!tmpl) continue;
        for (const PropSpawn& spawn : tmpl->props) {
            Prop prop{spawn.kind, origin + spawn.pos};
            if (prop.type() == PropType::Bush) prop.hp = kBushHp;
            r.props.push_back(prop);
        }
        if (tmpl->portal) r.portal = origin + *tmpl->portal;
    }
    current_ = plan.start;
}

// Makes a room current and populates it on the first visit.
void World::enterRoom(int index) {
    current_ = index;
    Room& r = rooms_[index];
    bool firstVisit = !r.visited;
    r.visited = true;
    r.seen = true;
    for (const Door& door : r.doors) rooms_[door.target].seen = true;
    shots_.clear();
    newShots_.clear();
    pendingEnemies_.clear();
    r.zones.clear();

    if (firstVisit) populate(r);
    if (r.kind == RoomKind::Shop && !shopGreeted_) {
        shopGreeted_ = true;
        say(kHermesLines[mixHash(floorSeed_, static_cast<std::uint32_t>(index)) % kHermesLines.size()]);
    }
    if (!r.cleared && !hostile()) {
        r.cleared = true;
        if (r.portal) r.portalOpen = true;
    }
    player_.onRoomEntered(*this);
}

// Fills a room with its template enemies, shop stock or boss.
void World::populate(Room& r) {
    Vec2 origin{r.bounds.x, r.bounds.y};
    if (r.tmpl) {
        for (const EnemySpawn& spawn : r.tmpl->enemies) {
            if (auto enemy = makeEnemy(spawn.kind, origin + spawn.pos, *this)) r.enemies.push_back(std::move(enemy));
        }
    }
    if (r.kind == RoomKind::Shop) stockShop(r);
    if (r.kind == RoomKind::Boss) {
        bossStart_ = time_;
        spawnBoss(*this);
        banner(areaDef(area_).bossName);
        audio().play(Sfx::Roar);
        shake(kBossShake);
        audio().playMusic(area_ == Area::Olympus ? Track::FinalBoss : Track::Boss);
    }
    flushPendingEnemies();
}

// Puts two items, a relic and a heart up for sale.
void World::stockShop(Room& r) {
    Vec2 origin{r.bounds.x, r.bounds.y};
    std::vector<ItemId> offered;
    for (size_t i = 0; i < std::size(kShopSlots); ++i) {
        bool relic = i == std::size(kShopSlots) - 1;
        ItemId item = rollItem(rng(), player_.stats, relic ? ItemPool::Relics : ItemPool::Upgrades, offered);
        offered.push_back(item);
        r.pickups.push_back(makeItem(item, origin + kShopSlots[i], 0, shopPrice(itemDef(item).price + tier())));
    }
    Pickup heart = makePickup(Pickup::Kind::Heart, origin + kShopHeart);
    heart.price = shopPrice(kHeartPrice);
    r.pickups.push_back(heart);
}

// A price at Hermes' stall, lowered by Charon's Obol.
int World::shopPrice(int price) const { return player_.stats.has(ItemId::CharonObol) ? obolPrice(price) : price; }

// Advances the floor by one tick.
void World::update(const Input& raw, float dt) {
    time_ += dt;
    bool acting = hitStop_ <= 0 && !transition_.active;
    const Input input = latchPresses(raw, acting);
    if (hitStop_ > 0) {
        hitStop_ -= dt;
        updateEffects(dt);
        updateCamera(dt);
        return;
    }
    if (transition_.active) {
        updateTransition(dt);
        updateEffects(dt);
        updateCamera(dt);
        return;
    }
    player_.inWater = false;
    if (player_.dead()) {
        player_.update(*this, input, dt);
        updateEffects(dt);
        updateCamera(dt);
        return;
    }

    updateHazards(dt);
    player_.update(*this, input, dt);
    if (updateDoors(input)) {
        updateEffects(dt);
        updateCamera(dt);
        return;
    }
    updateEnemies(dt);
    updateShots(dt);
    updatePickups(input, dt);
    updateChests();
    updateZones(dt);
    updateEffects(dt);
    reapEnemies();

    if (!room().cleared && !hostile()) onRoomCleared();
    updatePortal();
    updateCamera(dt);
}

// Merges presses made while the player could not act into the next tick in which they can.
Input World::latchPresses(const Input& input, bool acting) {
    Input merged = input;
    merged.dodge = merged.dodge || held_.dodge;
    merged.interact = merged.interact || held_.interact;
    merged.cycleFire = merged.cycleFire || held_.cycleFire;
    if (merged.selectFire < 0) merged.selectFire = held_.selectFire;
    held_ = {};
    if (!acting) {
        held_.dodge = merged.dodge;
        held_.interact = merged.interact;
        held_.cycleFire = merged.cycleFire;
        held_.selectFire = merged.selectFire;
    }
    return merged;
}

// Ends the floor when the player steps into an open portal after having stood clear of it.
void World::updatePortal() {
    Room& r = room();
    if (!r.portal || !r.portalOpen || portalEntered_ || player_.dead()) return;
    float d = distance(player_.pos, *r.portal);
    if (d > kPortalRadius + kPortalArmMargin) r.portalArmed = true;
    if (r.portalArmed && d <= kPortalRadius) {
        portalEntered_ = true;
        audio().play(Sfx::Portal);
    }
}

// Starts a transition when the player pushes into an open door.
bool World::updateDoors(const Input& input) {
    if (!room().cleared || hostile() || length(input.move) < 1e-3f) return false;
    Vec2 move = normalized(input.move);
    Rect foot = player_.foot();
    for (const Door& door : room().doors) {
        if (foot.overlaps(door.trigger) && dot(move, toVec(door.side)) > kDoorPushDot) {
            startTransition(door);
            return true;
        }
    }
    return false;
}

// Begins sliding the player and camera into the room behind a door.
void World::startTransition(const Door& door) {
    const Room& target = rooms_[door.target];
    Vec2 arrival = target.bounds.center();
    for (const Door& back : target.doors) {
        if (back.side == opposite(door.side) && back.target == current_) {
            arrival = doorMouth(back.side, back.cellOrigin) - toVec(back.side) * kArrivalInset;
            break;
        }
    }
    transition_ = {.active = true,
                   .from = current_,
                   .to = door.target,
                   .side = door.side,
                   .t = 0,
                   .playerFrom = player_.pos,
                   .playerTo = arrival,
                   .cameraFrom = cameraBase_,
                   .cameraTo = cameraTarget(target, arrival)};
    rooms_[door.target].seen = true;
    shots_.clear();
    newShots_.clear();
    audio().setWalking(false);
}

// Slides player and camera, then enters the target room.
void World::updateTransition(float dt) {
    transition_.t = std::min(1.f, transition_.t + dt / kTransitionTime);
    float s = smoothstep(transition_.t);
    player_.pos = lerp(transition_.playerFrom, transition_.playerTo, s);
    cameraBase_ = lerp(transition_.cameraFrom, transition_.cameraTo, s);
    if (transition_.t < 1) return;

    int to = transition_.to;
    Vec2 arrival = transition_.playerTo;
    transition_.active = false;
    player_.pos = arrival;
    enterRoom(to);
    player_.placeAt(arrival);
    audio().play(Sfx::Door);
}

// Burns or soaks the player standing in floor hazards and calls down storm lightning.
void World::updateHazards(float dt) {
    Room& r = room();
    Rect foot = player_.foot();
    for (const Prop& prop : r.props) {
        if (!prop.alive) continue;
        PropType type = prop.type();
        if (type == PropType::Lava && !player_.dodging() && propOverlaps(prop, foot)) {
            damagePlayer(1, propRect(prop).center());
        } else if (type == PropType::Water && propOverlaps(prop, foot)) {
            player_.inWater = true;
        }
    }

    if (!r.tmpl || !r.tmpl->storm || !hostile()) return;
    r.stormTimer -= dt;
    if (r.stormTimer > 0) return;
    float speedup = 1 - kStormTierSpeedup * tier();
    r.stormTimer = rng().real(kStormMin, kStormMax) * speedup;
    Vec2 at = player_.pos + rng().direction() * rng().real(0, kStormScatter);
    spawnZone({.kind = Zone::Kind::Lightning,
               .pos = clampInto(at, r.walk, 0),
               .radius = kStormRadius,
               .delay = kStormDelay,
               .duration = kStormDuration});
}

// Updates every enemy, applies contact damage and adds enemies spawned meanwhile.
void World::updateEnemies(float dt) {
    auto& enemies = room().enemies;
    for (size_t i = 0; i < enemies.size(); ++i) {
        Enemy& e = *enemies[i];
        if (e.dead) continue;
        e.update(*this, dt);
        if (!e.dead && !e.spawning() && e.touchHurts && e.stagger <= 0 && e.contactDamage > 0 &&
            e.body().overlaps(player_.body())) {
            if (e.boss) bossBlow(e.contactDamage, e.pos);
            else damagePlayer(e.contactDamage, e.pos);
        }
    }
    flushPendingEnemies();
    separateFromBosses();
}

// Pushes the hero out of any solid boss body, unless dashing, trying the shortest way out first.
void World::separateFromBosses() {
    if (player_.dodging() || player_.dead()) return;
    for (const auto& e : room().enemies) {
        if (!e->boss || e->dead || e->spawning() || !e->touchHurts || e->flat) continue;
        Rect b = e->body();
        Rect p = player_.body();
        if (!b.overlaps(p)) continue;
        std::array<Vec2, 4> ways{Vec2{b.left() - p.right(), 0}, Vec2{b.right() - p.left(), 0},
                                 Vec2{0, b.top() - p.bottom()}, Vec2{0, b.bottom() - p.top()}};
        std::ranges::sort(ways, {}, [](Vec2 v) { return std::abs(v.x) + std::abs(v.y); });
        Vec2 start = player_.pos;
        for (Vec2 way : ways) {
            player_.pos = start;
            player_.slide(*this, way);
            if (!b.overlaps(player_.body())) break;
        }
        if (b.overlaps(player_.body())) {
            player_.pos = start;
            player_.slide(*this, ways[0]);
        }
    }
}

void World::flushPendingEnemies() {
    auto& enemies = room().enemies;
    for (auto& e : pendingEnemies_) enemies.push_back(std::move(e));
    pendingEnemies_.clear();
}

// Moves shots and resolves their hits against props, enemies and the player.
void World::updateShots(float dt) {
    for (auto& s : newShots_) shots_.push_back(s);
    newShots_.clear();

    Room& r = room();
    Rect arena = r.walk.grown(kShotWallMargin);
    for (Projectile& s : shots_) {
        if (s.dead) continue;
        s.age += dt;
        s.pos += s.vel * dt;
        if (s.age >= s.life || !arena.contains(s.pos)) {
            s.dead = true;
            continue;
        }
        for (Prop& prop : r.props) {
            if (!prop.alive || !stopsShots(prop.type())) continue;
            bool touched = false;
            for (int i = 0; i < propDef(prop.kind).footCount && !touched; ++i) {
                touched = circleOverlapsRect(s.pos, s.radius, footRect(prop, i));
            }
            if (!touched) continue;
            if (s.fromPlayer && s.fire == FireType::Forge && prop.type() == PropType::Bush) damageBush(prop);
            burst(s.pos, kSparkGrey, 4, 50);
            s.dead = true;
            break;
        }
        if (s.dead) continue;

        if (s.fromPlayer) {
            hitEnemies(s);
        } else if ((s.wall || !player_.dodging()) && circleOverlapsRect(s.pos, s.radius, player_.body())) {
            damagePlayer(std::max(1, static_cast<int>(std::lround(s.damage))), s.pos, s.wall);
            s.dead = true;
        }
    }
    std::erase_if(shots_, [](const Projectile& s) { return s.dead; });
    for (auto& s : newShots_) shots_.push_back(s);
    newShots_.clear();
}

// Applies a player shot to the first enemy it touches. Returns true when it touched one.
bool World::hitEnemies(Projectile& s) {
    auto& enemies = room().enemies;
    for (size_t i = 0; i < enemies.size(); ++i) {
        Enemy& e = *enemies[i];
        if (e.dead || e.spawning() || &e == s.lastHit) continue;
        if (!circleOverlapsRect(s.pos, s.radius, e.body())) continue;
        Hit hit = hitFor(s.fire);
        float scale = e.damageScale(hit);
        if (e.hurt(*this, s.damage, normalized(s.vel) * kShotKnockback, hit)) {
            showHit(e, s.damage, scale, kDamageColor);
            if (hit == Hit::Frost && e.heat > 0 && !e.dead) thermalShock(e);
            if (s.pierce > 0) {
                s.pierce--;
                s.lastHit = &e;
            } else {
                s.dead = true;
            }
        } else {
            burst(s.pos, kSparkGrey, 5, 50);
            s.dead = true;
        }
        return true;
    }
    return false;
}

// Spends a foe's heat in a thermal shock, with Brine Trough splashing the bonus onto foes nearby.
void World::thermalShock(Enemy& target) {
    float bonus = shockDamage(target.heat, player_.power());
    Vec2 center = target.pos;
    float scale = target.damageScale(Hit::Shock);
    if (!target.hurt(*this, bonus, {}, Hit::Shock)) return;
    Vec2 top = center - Vec2{0, target.size.y / 2 + kMarkTextRise};
    floatText(top, "Shock!", kShockColor);
    floatText(center - Vec2{rng().real(-kDamageJitter, kDamageJitter), target.size.y / 2},
              std::to_string(std::max(1L, std::lround(bonus * scale))), kShockColor);
    burst(center, kShockColor, kShockBurst, kShockBurstSpeed);
    audio().play(Sfx::Freeze, kShockGain);
    if (!player_.stats.has(ItemId::BrineTrough)) return;
    for (auto& other : room().enemies) {
        Enemy& o = *other;
        if (&o == &target || o.dead || o.spawning() || distance(o.pos, center) > kBrineRadius) continue;
        float splash = bonus * o.damageScale(Hit::Shock);
        if (!o.hurt(*this, bonus, normalized(o.pos - center) * kBrineKnockback, Hit::Shock)) continue;
        floatText(o.pos - Vec2{0, o.size.y / 2}, std::to_string(std::max(1L, std::lround(splash))), kShockColor);
        burst(o.pos, kShockColor, kShockBurst / 2, kShockBurstSpeed);
    }
}

// Moves, attracts and collects pickups, and handles buying the focused one.
void World::updatePickups(const Input& input, float dt) {
    auto& pickups = room().pickups;
    const Rect& walk = room().walk;
    for (size_t i = 0; i < pickups.size(); ++i) {
        Pickup& p = pickups[i];
        if (p.dead) continue;
        p.age += dt;
        p.pos = clampInto(p.pos + p.vel * dt, walk, kPickupWallMargin);
        p.vel *= std::exp(-kPickupDamping * dt);
        if (p.kind == Pickup::Kind::Item || p.price > 0) continue;

        const PlayerStats& st = player_.stats;
        bool wanted = p.kind == Pickup::Kind::Coin || st.hp < st.maxHp;
        float d = distance(p.pos, player_.pos);
        float range = st.has(ItemId::Lodestone) ? kLodestoneRange : kPickupAttractRange;
        if (wanted && p.age >= kPickupAttractDelay && d < range) {
            p.vel = normalized(player_.pos - p.pos) * kPickupAttractSpeed;
        }
        if (wanted && d < kPickupCollectRange) {
            p.dead = true;
            if (p.kind == Pickup::Kind::Heart) {
                player_.heal(*this, kHeartHeal);
            } else {
                player_.addCoins(*this, 1);
            }
        }
    }

    if (input.interact) {
        int focus = focusedIndex();
        if (focus >= 0) buyPickup(focus);
    }
    std::erase_if(room().pickups, [](const Pickup& p) { return p.dead; });
}

// Takes or buys an item or priced pickup, removing the rest of its group.
void World::buyPickup(int index) {
    auto& pickups = room().pickups;
    Pickup p = pickups[index];
    PlayerStats& st = player_.stats;
    Vec2 textAt = p.pos - Vec2{0, 24};
    if (p.price > st.coins) {
        audio().play(Sfx::Deny);
        floatText(textAt, "Not enough coins", kDenyColor);
        return;
    }
    bool heals = p.kind == Pickup::Kind::Heart ||
                 (p.kind == Pickup::Kind::Item && itemDef(p.item).cls == ItemClass::Potion);
    if (heals && st.hp >= st.maxHp) {
        audio().play(Sfx::Deny);
        floatText(textAt, "Already healthy", kDenyColor);
        return;
    }
    if (p.kind == Pickup::Kind::Item && itemDef(p.item).cls == ItemClass::Relic && st.has(p.item)) {
        audio().play(Sfx::Deny);
        floatText(textAt, "Already yours", kDenyColor);
        return;
    }
    st.coins -= p.price;
    pickups[index].dead = true;
    if (p.group != 0) {
        for (Pickup& other : pickups) {
            if (other.group == p.group) other.dead = true;
        }
    }
    if (p.kind == Pickup::Kind::Item) {
        player_.give(*this, p.item);
        if (p.item == ItemId::CharonObol) {
            for (Pickup& other : pickups) {
                if (!other.dead && other.price > 0) other.price = obolPrice(other.price);
            }
        }
    } else if (p.kind == Pickup::Kind::Heart) {
        player_.heal(*this, kHeartHeal);
    } else {
        player_.addCoins(*this, 1);
    }
}

// Opens any chest the player touches while the room is quiet.
void World::updateChests() {
    if (hostile()) return;
    Rect touch = player_.foot().grown(kChestTouchMargin);
    auto& props = room().props;
    for (size_t i = 0; i < props.size(); ++i) {
        Prop& prop = props[i];
        PropType type = prop.type();
        if (!prop.alive || prop.opened || (type != PropType::Chest && type != PropType::SmallChest)) continue;
        if (propOverlaps(prop, touch)) openChest(prop);
    }
}

// Opens a chest and spills its rewards.
void World::openChest(Prop& chest) {
    chest.opened = true;
    audio().play(Sfx::Chest);
    Rect sr = propRect(chest);
    Vec2 base{sr.center().x, sr.bottom()};
    if (chest.type() == PropType::Chest) {
        int group = nextGroup_++;
        ItemId first = rollItem(rng(), player_.stats);
        ItemId second = rollItem(rng(), player_.stats, ItemPool::Relics, {first});
        spawnPickup(makeItem(first, base + Vec2{-kChestItemSide, kChestItemDrop}, group));
        spawnPickup(makeItem(second, base + Vec2{kChestItemSide, kChestItemDrop}, group));
        return;
    }

    auto scatter = [&] { return rng().direction() * rng().real(kScatterSpeedMin, kScatterSpeedMax); };
    Vec2 from = sr.center();
    int coins = rng().range(kSmallChestCoinsMin, kSmallChestCoinsMax);
    for (int i = 0; i < coins; ++i) spawnPickup(makePickup(Pickup::Kind::Coin, from, scatter()));
    if (rng().chance(kSmallChestHeartChance)) {
        spawnPickup(makePickup(Pickup::Kind::Heart, from, scatter()));
    }
    if (rng().chance(kSmallChestPotionChance)) {
        spawnPickup(makeItem(rollItem(rng(), player_.stats, ItemPool::Potions), from, 0, 0, scatter()));
    }
}

// Knocks a bush down by one; at zero it is destroyed and may leave a coin.
void World::damageBush(Prop& bush) {
    if (!bush.alive) return;
    Vec2 c = propRect(bush).center();
    burst(c, kLeafGreen, 4, 50);
    if (--bush.hp > 0) return;
    bush.alive = false;
    burst(c, kLeafGreen, 18, 90);
    if (rng().chance(kBushCoinChance)) spawnPickup(makePickup(Pickup::Kind::Coin, c));
}

// Arms lightning, applies poison and removes spent zones.
void World::updateZones(float dt) {
    auto& zones = room().zones;
    for (size_t i = 0; i < zones.size(); ++i) {
        Zone& z = zones[i];
        z.age += dt;
        if (z.age < z.delay) continue;
        bool inside = distance(player_.pos, z.pos) <= z.radius;
        Vec2 at = z.pos;
        int damage = z.damage;
        if (z.kind == Zone::Kind::Lightning) {
            if (z.struck) continue;
            z.struck = true;
            audio().play(Sfx::Thunder);
            shake(kThunderShake);
            burst(at, kLightningCore, 12, 110);
            if (inside) damagePlayer(damage, at);
        } else if (z.age < z.delay + z.duration && inside) {
            damagePlayer(damage, at);
        }
    }
    std::erase_if(room().zones, [](const Zone& z) { return z.age >= z.delay + z.duration; });
}

// Moves particles and float texts and drops the expired ones.
void World::updateEffects(float dt) {
    float damping = std::exp(-kParticleDamping * dt);
    for (Particle& p : particles_) {
        p.pos += p.vel * dt;
        p.vel *= damping;
        p.life -= dt;
    }
    std::erase_if(particles_, [](const Particle& p) { return p.life <= 0; });
    for (FloatText& t : texts_) {
        t.pos.y -= kTextRise * dt;
        t.life -= dt;
    }
    std::erase_if(texts_, [](const FloatText& t) { return t.life <= 0; });
}

// Follows the room or player and applies decaying screen shake.
void World::updateCamera(float dt) {
    if (!transition_.active) {
        Vec2 target = cameraTarget(room(), room().span == 1 ? player_.pos : bossRoomFocus());
        if (room().span == 1) {
            cameraBase_ = target;
        } else {
            cameraBase_ = lerp(cameraBase_, target, 1 - std::exp(-kCameraFollow * dt));
        }
    }
    shake_ *= std::exp(-kShakeDecay * dt);
    if (shake_ < 0.1f) shake_ = 0;
    Vec2 offset;
    if (shake_ > 0) offset = rng().direction() * (shake_ * rng().real());
    camera_ = {std::round(cameraBase_.x + offset.x), std::round(cameraBase_.y + offset.y)};
}

// Removes dead enemies, rewarding the player for each, until none are left dying.
void World::reapEnemies() {
    std::vector<std::unique_ptr<Enemy>> fallen;
    for (int pass = 0; pass < 4; ++pass) {
        auto& enemies = room().enemies;
        auto living = std::stable_partition(enemies.begin(), enemies.end(), [](const auto& e) { return !e->dead; });
        if (living == enemies.end()) break;
        for (auto it = living; it != enemies.end(); ++it) fallen.push_back(std::move(*it));
        enemies.erase(living, enemies.end());

        for (auto& e : fallen) {
            if (e->boss) {
                killAllEnemies();
                const PlayerStats& st = player_.stats;
                int owned = 0;
                for (int n : st.items) owned += n;
                SDL_Log("%.*s defeated %.1f s into the floor after a %.1f s fight, level %d, damage %.1f, rate %.2f, "
                        "%d/%d hp, %d items",
                        static_cast<int>(e->name.size()), e->name.data(), time_, time_ - bossStart_, st.level,
                        st.damage, st.fireRate, st.hp, st.maxHp, owned);
            }
            if (!e->boss && e->tempered > 0) player_.addEssence(*this);
            e->onDeath(*this);
            player_.addXp(*this, e->xp);
            player_.stats.kills++;
            dropLoot(*e);
            burst(e->pos, kDeathColor, e->boss ? 40 : 14, e->boss ? 120 : 80);
            audio().play(e->boss ? Sfx::BossDie : Sfx::EnemyDie);
        }
        fallen.clear();
        flushPendingEnemies();
    }
}

// Drops coins and hearts where an enemy died.
void World::dropLoot(const Enemy& enemy) {
    const PlayerStats& st = player_.stats;
    float chance = st.has(ItemId::MidasTouch) ? kMidasCoinChance : kCoinChance;
    auto scatter = [&] { return rng().direction() * rng().real(kScatterSpeedMin, kScatterSpeedMax); };
    int coins = enemy.boss ? kBossCoins : rng().chance(chance) ? 1 : 0;
    for (int i = 0; i < coins; ++i) {
        spawnPickup(makePickup(Pickup::Kind::Coin, enemy.pos, scatter()));
    }
    bool low = st.hp <= st.maxHp * kLowHealth;
    if (rng().chance(low ? kHeartChanceLow : kHeartChance)) {
        spawnPickup(makePickup(Pickup::Kind::Heart, enemy.pos, scatter()));
    }
}

// Opens the room and hands out the rewards for clearing it.
void World::onRoomCleared() {
    Room& r = room();
    r.cleared = true;
    player_.stats.roomsCleared++;
    audio().play(Sfx::Door);
    std::erase_if(shots_, [](const Projectile& shot) { return !shot.fromPlayer; });
    std::erase_if(newShots_, [](const Projectile& shot) { return !shot.fromPlayer; });
    r.zones.clear();
    if (r.kind == RoomKind::Combat) {
        Vec2 at = r.walk.center();
        Rect box = Rect::centered(at, kCoinBox);
        bool onHazard = std::ranges::any_of(r.props, [&](const Prop& prop) {
            return prop.alive && isFloorProp(prop.type()) && propOverlaps(prop, box);
        });
        if (blocked(box, false) || onHazard) at = randomOpenPoint(kCoinBox, false);
        for (int i = 0; i < kClearCoins; ++i) {
            spawnPickup(makePickup(Pickup::Kind::Coin, at, rng().direction() * kClearCoinSpeed));
        }
    }
    if (r.kind != RoomKind::Boss) {
        if (r.portal) r.portalOpen = true;
        return;
    }

    Vec2 center = r.walk.center();
    r.portal = center;
    r.portalOpen = true;
    audio().playMusic(areaDef(area_).music);
    int group = nextGroup_++;
    ItemId first = rollItem(rng(), player_.stats, ItemPool::Relics);
    ItemId second = rollItem(rng(), player_.stats, ItemPool::Relics, {first});
    spawnPickup(makeItem(first, center + kBossRewardItems[0], group));
    spawnPickup(makeItem(second, center + kBossRewardItems[1], group));
    for (Vec2 offset : kBossRewardHearts) {
        spawnPickup(makePickup(Pickup::Kind::Heart, center + offset));
    }
}

bool World::hostile() const {
    auto blocking = [](const auto& e) { return !e->dead && e->blocksClear; };
    return std::ranges::any_of(room().enemies, blocking) || std::ranges::any_of(pendingEnemies_, blocking);
}

Enemy* World::boss() {
    for (auto& e : room().enemies) {
        if (e->boss && !e->dead) return e.get();
    }
    for (auto& e : pendingEnemies_) {
        if (e->boss && !e->dead) return e.get();
    }
    return nullptr;
}

// Index of the nearest item or priced pickup within reach, or -1.
int World::focusedIndex() const {
    const auto& pickups = room().pickups;
    int best = -1;
    float bestDist = kFocusRange;
    for (size_t i = 0; i < pickups.size(); ++i) {
        const Pickup& p = pickups[i];
        if (p.dead || (p.kind != Pickup::Kind::Item && p.price == 0)) continue;
        float d = distance(p.pos, player_.pos);
        if (d <= bestDist) {
            bestDist = d;
            best = static_cast<int>(i);
        }
    }
    return best;
}

const Pickup* World::focusedPickup() const {
    if (transition_.active) return nullptr;
    int index = focusedIndex();
    return index < 0 ? nullptr : &room().pickups[index];
}

MoveResult World::moveBody(Vec2& center, Vec2 size, Vec2 delta, bool flying) {
    MoveResult result;
    result.hitX = moveAxis(center, size, {delta.x, 0}, flying);
    result.hitY = moveAxis(center, size, {0, delta.y}, flying);
    return result;
}

// Moves along one axis, stopping at the walls and, for walkers, at solid footprints. Returns true on contact.
bool World::moveAxis(Vec2& center, Vec2 size, Vec2 delta, bool flying) {
    if (delta.x == 0 && delta.y == 0) return false;
    const Room& r = room();
    Rect before = Rect::centered(center, size);
    Vec2 next = center + delta;
    bool hit = false;
    Vec2 lo = Vec2{r.walk.left(), r.walk.top()} + size / 2;
    Vec2 hi = Vec2{r.walk.right(), r.walk.bottom()} - size / 2;
    if (delta.x != 0 && (next.x < lo.x || next.x > hi.x)) {
        next.x = std::clamp(next.x, lo.x, std::max(lo.x, hi.x));
        hit = true;
    }
    if (delta.y != 0 && (next.y < lo.y || next.y > hi.y)) {
        next.y = std::clamp(next.y, lo.y, std::max(lo.y, hi.y));
        hit = true;
    }

    if (!flying) {
        for (const Prop& prop : r.props) {
            if (!prop.alive || !blocksWalkers(prop.type())) continue;
            for (int i = 0; i < propDef(prop.kind).footCount; ++i) {
                Rect f = footRect(prop, i);
                if (before.overlaps(f.grown(-kFootSlack)) || !Rect::centered(next, size).overlaps(f)) continue;
                if (delta.x > 0) next.x = f.left() - size.x / 2;
                if (delta.x < 0) next.x = f.right() + size.x / 2;
                if (delta.y > 0) next.y = f.top() - size.y / 2;
                if (delta.y < 0) next.y = f.bottom() + size.y / 2;
                hit = true;
            }
        }
    }
    center = next;
    return hit;
}

bool World::blocked(const Rect& box, bool flying) const {
    const Rect& walk = room().walk;
    if (box.left() < walk.left() || box.top() < walk.top() || box.right() > walk.right() ||
        box.bottom() > walk.bottom()) {
        return true;
    }
    if (flying) return false;
    for (const Prop& prop : room().props) {
        if (prop.alive && blocksWalkers(prop.type()) && propOverlaps(prop, box)) return true;
    }
    return false;
}

Vec2 World::randomOpenPoint(Vec2 size, bool flying) {
    const Rect& walk = room().walk;
    Vec2 half = size / 2 + Vec2{kOpenPointMargin, kOpenPointMargin};
    for (int tries = 0; tries < kOpenPointTries; ++tries) {
        Vec2 p{rng().real(walk.left() + half.x, walk.right() - half.x),
               rng().real(walk.top() + half.y, walk.bottom() - half.y)};
        Rect box = Rect::centered(p, size);
        if (blocked(box, flying)) continue;
        bool onHazard = std::ranges::any_of(room().props, [&](const Prop& prop) {
            return prop.alive && isFloorProp(prop.type()) && propOverlaps(prop, box);
        });
        if (!onHazard) return p;
    }
    return walk.center();
}

void World::spawnShot(const Projectile& shot) { newShots_.push_back(shot); }

void World::enemyShot(Vec2 from, Vec2 dir, float speed, ShotLook look, Color tint, int damage, float radius,
                      float life) {
    spawnShot({.pos = from,
               .vel = normalized(dir) * speed,
               .radius = radius,
               .life = life,
               .damage = static_cast<float>(damage),
               .look = look,
               .tint = tint});
}

void World::spawnEnemy(std::unique_ptr<Enemy> enemy) {
    if (enemy) pendingEnemies_.push_back(std::move(enemy));
}

void World::spawnZone(const Zone& zone) { room().zones.push_back(zone); }

void World::spawnPickup(const Pickup& pickup) { room().pickups.push_back(pickup); }

bool World::damagePlayer(int amount, Vec2 from, bool throughDash) {
    bool hit = player_.hurt(*this, amount, from, throughDash);
    if (hit) {
        shake(kHurtShake);
        hitStop(kHurtHitStop);
    }
    return hit;
}

bool World::bossBlow(int amount, Vec2 from) {
    if (!damagePlayer(amount, from)) return false;
    Vec2 away = normalized(player_.pos - from);
    player_.shove((away == Vec2{} ? Vec2{0, 1} : away) * kBossContactKnockback);
    return true;
}

// Floats the damage a hit dealt over a foe; armoured hits show smaller, grey, with sparks and a duller sound.
void World::showHit(Enemy& e, float dealt, float scale, Color color) {
    bool armoured = scale < 1;
    Vec2 at = e.pos - Vec2{rng().real(-kDamageJitter, kDamageJitter), e.size.y / 2};
    floatText(at, std::to_string(std::max(1L, std::lround(dealt * scale))), armoured ? kArmourGrey : color,
              armoured ? kArmouredTextSize : kDamageTextSize);
    if (armoured) {
        burst(at, kSparkGrey, kArmourSparks, kArmourSparkSpeed);
        audio().play(Sfx::Block, kArmourGain);
    } else {
        audio().play(Sfx::EnemyHit, kEnemyHitGain);
    }
}

int World::meleeSweep(Vec2 origin, Vec2 dir, float reach, float halfAngle, float damage, float knockback) {
    Vec2 facing = normalized(dir);
    int hits = 0;
    bool any = false;
    const PlayerStats& st = player_.stats;
    std::vector<const Enemy*> shattered;
    auto& enemies = room().enemies;
    for (size_t i = 0; i < enemies.size(); ++i) {
        Enemy& e = *enemies[i];
        if (e.dead || e.spawning() || !rectInWedge(origin, facing, reach, halfAngle, e.body())) continue;
        bool brittle = e.brittle > 0;
        float dealt = hammerDamage(damage, brittle);
        Hit hit = brittle ? Hit::Shatter : Hit::Hammer;
        float scale = e.damageScale(hit);
        if (!e.hurt(*this, dealt, facing * knockback, hit)) continue;
        hits++;
        if (!e.boss) e.stagger = kHammerStagger;
        showHit(e, dealt, scale, brittle ? kShatterColor : kDamageColor);
        if (!brittle) continue;
        floatText(e.pos - Vec2{0, e.size.y / 2 + kMarkTextRise}, "Shattered!", kShatterColor);
        burst(e.pos, kShatterColor, kShatterBurst, kShatterBurstSpeed);
        shake(kShatterShake);
        audio().play(Sfx::Block);
        shattered.push_back(&e);
    }
    any = hits > 0;

    if (st.has(ItemId::AdamantAnvil)) {
        for (const Enemy* source : shattered) {
            Vec2 center = source->pos;
            burst(center, kSparkGrey, kShatterBurst, kAnvilRadius * 3);
            for (auto& other : enemies) {
                Enemy& o = *other;
                if (&o == source || o.dead || o.spawning() || distance(o.pos, center) > kAnvilRadius) continue;
                float wave = player_.power() * kAnvilDamageScale;
                float scale = o.damageScale(Hit::Hammer);
                if (!o.hurt(*this, wave, normalized(o.pos - center) * kAnvilKnockback, Hit::Hammer)) continue;
                showHit(o, wave, scale, kDamageColor);
            }
        }
    }

    bool reflect = st.has(ItemId::PolishedBronze);
    auto cut = [&](std::vector<Projectile>& shots) {
        for (Projectile& s : shots) {
            if (s.dead || s.fromPlayer || s.wall || !inWedge(origin, facing, reach + s.radius, halfAngle, s.pos)) continue;
            burst(s.pos, kSparkGrey, 5, 60);
            any = true;
            if (!reflect) {
                s.dead = true;
                continue;
            }
            s.fromPlayer = true;
            s.fire = FireType::Forge;
            s.tint = fireColor(FireType::Forge);
            s.vel = -normalized(s.vel) * std::max(length(s.vel), kReflectMinSpeed);
            s.damage = player_.power();
            s.age = 0;
            s.life = kReflectLife;
            s.lastHit = nullptr;
            s.pierce = 0;
        }
    };
    cut(shots_);
    cut(newShots_);
    std::erase_if(newShots_, [](const Projectile& s) { return s.dead; });

    for (Prop& prop : room().props) {
        if (!prop.alive || prop.type() != PropType::Bush) continue;
        bool touched = false;
        for (int i = 0; i < propDef(prop.kind).footCount && !touched; ++i) {
            touched = rectInWedge(origin, facing, reach, halfAngle, footRect(prop, i));
        }
        if (!touched) continue;
        damageBush(prop);
        any = true;
    }

    if (any) {
        hitStop(kMeleeHitStop);
        shake(kMeleeShake);
    }
    return hits;
}

void World::burst(Vec2 pos, Color color, int count, float speed) {
    for (int i = 0; i < count && particles_.size() < kMaxParticles; ++i) {
        float life = rng().real(0.25f, 0.6f);
        particles_.push_back({.pos = pos,
                              .vel = rng().direction() * (speed * rng().real(0.3f, 1)),
                              .life = life,
                              .maxLife = life,
                              .size = rng().real(1.5f, 3),
                              .color = color});
    }
}

void World::floatText(Vec2 pos, std::string text, Color color, float size) {
    texts_.push_back({.pos = pos, .text = std::move(text), .color = color, .size = size});
}

void World::shake(float amount) { shake_ = std::min(kShakeCap, std::max(shake_, amount)); }

void World::hitStop(float seconds) { hitStop_ = std::max(hitStop_, seconds); }

void World::say(std::string line) { sv_.hud.say(std::move(line)); }

void World::banner(std::string title, std::string subtitle) { sv_.hud.banner(std::move(title), std::move(subtitle)); }

void World::killAllEnemies() {
    for (auto& e : room().enemies) e->dead = true;
    for (auto& e : pendingEnemies_) e->dead = true;
}

void World::warpToBoss() {
    for (size_t i = 0; i < rooms_.size(); ++i) {
        const Room& r = rooms_[i];
        if (r.kind != RoomKind::Boss || r.doors.empty() || static_cast<int>(i) == current_) continue;
        const Door& door = r.doors.front();
        Vec2 arrival = doorMouth(door.side, door.cellOrigin) - toVec(door.side) * kArrivalInset;
        transition_.active = false;
        enterRoom(static_cast<int>(i));
        player_.placeAt(arrival);
        cameraBase_ = cameraTarget(rooms_[i], arrival);
        return;
    }
}

Rect World::propRect(const Prop& prop) const {
    Vec2 size = propDef(prop.kind).size;
    return {prop.pos.x, prop.pos.y, size.x, size.y};
}

// Smallest rectangle around all of a prop's footprints.
Rect World::footUnion(const Prop& prop) const {
    Rect u = footRect(prop, 0);
    for (int i = 1; i < propDef(prop.kind).footCount; ++i) {
        Rect f = footRect(prop, i);
        float l = std::min(u.left(), f.left()), t = std::min(u.top(), f.top());
        float r = std::max(u.right(), f.right()), b = std::max(u.bottom(), f.bottom());
        u = {l, t, r - l, b - t};
    }
    return u;
}

Rect World::footRect(const Prop& prop, int i) const {
    Rect sr = propRect(prop);
    const Rect& f = propDef(prop.kind).feet[i];
    return {sr.x + f.x * sr.w, sr.y + f.y * sr.h, f.w * sr.w, f.h * sr.h};
}

bool World::propOverlaps(const Prop& prop, const Rect& box) const {
    for (int i = 0; i < propDef(prop.kind).footCount; ++i) {
        if (footRect(prop, i).overlaps(box)) return true;
    }
    return false;
}

// Point the boss-room view centres on: midway between the hero and the boss, as far as the hero stays
// `kBossViewMargin` inside the screen.
Vec2 World::bossRoomFocus() const {
    const Enemy* boss = nullptr;
    for (const auto& e : room().enemies) {
        if (e->boss && !e->dead && (!boss || e->maxHp > boss->maxHp)) boss = e.get();
    }
    Vec2 hero = player_.pos;
    if (!boss) return hero;
    Vec2 reach = Vec2{static_cast<float>(Gfx::kWidth), static_cast<float>(Gfx::kHeight)} / 2 - kBossViewMargin;
    Vec2 mid = (hero + boss->pos) / 2;
    return {std::clamp(mid.x, hero.x - reach.x, hero.x + reach.x),
            std::clamp(mid.y, hero.y - reach.y, hero.y + reach.y)};
}

// Top-left of the view: the room itself, or the focus point clamped to the boss room.
Vec2 World::cameraTarget(const Room& r, Vec2 focus) const {
    Vec2 origin{r.bounds.x, r.bounds.y};
    if (r.span == 1) return origin;
    Vec2 view{static_cast<float>(Gfx::kWidth), static_cast<float>(Gfx::kHeight)};
    Vec2 want = focus - view / 2;
    return {std::clamp(want.x, r.bounds.left(), r.bounds.right() - view.x),
            std::clamp(want.y, r.bounds.top(), r.bounds.bottom() - view.y)};
}

// Derives the floor's hash seed from its layout and picks each room's decals and wall torches.
void World::planDecor() {
    std::uint32_t h = mixHash(static_cast<std::uint32_t>(area_), static_cast<std::uint32_t>(floor_));
    for (const Room& r : rooms_) {
        h = mixHash(h, static_cast<std::uint32_t>(r.cell.x));
        h = mixHash(h, static_cast<std::uint32_t>(r.cell.y));
        h = mixHash(h, static_cast<std::uint32_t>(r.kind));
        for (const Prop& p : r.props) {
            h = mixHash(h, static_cast<std::uint32_t>(p.kind));
            h = mixHash(h, static_cast<std::uint32_t>(std::lround(p.pos.x)));
            h = mixHash(h, static_cast<std::uint32_t>(std::lround(p.pos.y)));
        }
    }
    floorSeed_ = h;

    decor_.assign(rooms_.size(), {});
    for (const Room& r : rooms_) {
        Decor& d = decor_[r.index];
        Vec2 origin{r.bounds.x, r.bounds.y};
        int scale = r.span > 1 ? kBossDecorScale : 1;
        std::vector<Rect> avoid;
        for (const Prop& prop : r.props) avoid.push_back(propRect(prop).grown(kDecalMargin));
        for (const Door& door : r.doors) avoid.push_back(Rect::centered(doorMouth(door.side, door.cellOrigin), kDoorClearance));
        if (r.portal) avoid.push_back(Rect::centered(*r.portal, kPortalClearance));
        if (r.kind == RoomKind::Boss) avoid.push_back(Rect::centered(r.bounds.center(), kEmblemClearance));
        if (r.kind == RoomKind::Shop) avoid.push_back(kShopClearance.moved(origin));

        std::uint32_t rh = tileHash(r.index, -1, -1);
        int decals = (kDecalsMin + static_cast<int>(rh % (kDecalsMax - kDecalsMin + 1))) * scale;
        Rect area = r.walk.grown(-kDecalMargin - kDecalSize / 2);
        for (int k = 0; k < decals * kDecorTries && static_cast<int>(d.decals.size()) < decals; ++k) {
            std::uint32_t kh = tileHash(r.index, -2, k);
            Vec2 c{std::round(area.x + unit(kh) * area.w), std::round(area.y + unit(kh >> 16) * area.h)};
            Rect box = Rect::centered(c, {kDecalSize, kDecalSize});
            if (std::ranges::any_of(avoid, [&](const Rect& a) { return a.overlaps(box); })) continue;
            d.decals.push_back({c, static_cast<int>(hash32(kh) & 0xffffu)});
            avoid.push_back(box.grown(kDecalMargin));
        }

        int torches = (kTorchesMin + static_cast<int>((rh >> 8) % (kTorchesMax - kTorchesMin + 1))) * r.span;
        int cols = static_cast<int>(r.bounds.w / kTile);
        int span = cols - 2 * kTorchEdgeTiles;
        for (int k = 0; k < torches * kDecorTries && static_cast<int>(d.torches.size()) < torches; ++k) {
            int tx = kTorchEdgeTiles + static_cast<int>(tileHash(r.index, -3, k) % static_cast<std::uint32_t>(span));
            Vec2 at{origin.x + tx * kTile, origin.y};
            float mid = at.x + kTile / 2;
            bool nearDoor = std::ranges::any_of(r.doors, [&](const Door& door) {
                return door.side == Dir::North && std::abs(doorMouth(door.side, door.cellOrigin).x - mid) < kTorchDoorClear;
            });
            bool crowded = std::ranges::any_of(d.torches, [&](Vec2 t) { return std::abs(t.x - at.x) < kTorchSpacing; });
            if (!nearDoor && !crowded) d.torches.push_back(at);
        }
    }
}

// Stable hash of a tile, or of any per-room choice keyed by two numbers.
std::uint32_t World::tileHash(int roomIndex, int x, int y) const {
    std::uint32_t h = mixHash(floorSeed_, static_cast<std::uint32_t>(roomIndex));
    h = mixHash(h, static_cast<std::uint32_t>(x));
    return mixHash(h, static_cast<std::uint32_t>(y));
}

void World::draw() {
    Gfx& g = gfx();
    g.setCamera(camera_);
    if (transition_.active) drawRoom(rooms_[transition_.to], false);
    drawRoom(room(), true);

    for (const Projectile& s : shots_) {
        if (s.dead) continue;
        if (s.look == ShotLook::Fire) {
            addLight(s.pos, kPlayerShotLight * s.radius / kFireShotRadius, fireColor(s.fire));
        } else {
            addLight(s.pos, kEnemyShotLight, s.tint);
        }
    }
    for (const Zone& z : room().zones) {
        if (z.kind != Zone::Kind::Lightning || z.age < z.delay) continue;
        float t = std::clamp((z.age - z.delay) / std::max(z.duration, 0.01f), 0.f, 1.f);
        addLight(z.pos, z.radius * kLightningLight, kLightningCore.faded(1 - t));
    }
    addLight(player_.center() + kHeroLightOffset, kHeroLight, kHeroLightColor, false);

    if (theme().lighting()) drawLighting();
    drawInfo(room());
    lights_.clear();
    g.setCamera({});
}

// Multiplies the scene by a light map of the area's ambient colour plus every light, then adds a faint warm pass.
void World::drawLighting() {
    Gfx& g = gfx();
    Theme& t = theme();
    const Texture* map = g.renderTarget("lightmap");
    if (!map) return;
    Color amb = t.ambient(area_);
    float opacity = g.opacity();
    g.setOpacity(1);
    g.setTarget(map);
    g.clear({amb.r, amb.g, amb.b, 255});
    float half = std::max(t.size(SpriteId::FxLight).x, 2.f) / 2;
    for (const Light& l : lights_) {
        float k = l.radius / half;
        t.draw(g, SpriteId::FxLight, 0, l.pos, {.tint = l.color, .blend = Blend::Additive}, {k, k});
    }
    g.setTarget(nullptr);
    Vec2 camera = g.camera();
    g.setCamera({});
    g.draw({map, {0, 0, static_cast<float>(map->w), static_cast<float>(map->h)}},
           {0, 0, static_cast<float>(Gfx::kWidth), static_cast<float>(Gfx::kHeight)}, {.blend = Blend::Multiply});
    g.setCamera(camera);
    for (const Light& l : lights_) {
        if (!l.glow) continue;
        float k = l.radius / half;
        t.draw(g, SpriteId::FxLight, 0, l.pos, {.tint = l.color.faded(kWarmPass), .blend = Blend::Additive}, {k, k});
    }
    g.setOpacity(opacity);
}

// Everything that must stay readable over the light pass: zones, shots, prices, effects and debug boxes.
void World::drawInfo(const Room& r) {
    for (const Zone& z : r.zones) drawZone(z);
    for (const Projectile& s : shots_) {
        if (!s.dead) drawShot(s);
    }
    for (const Pickup& p : r.pickups) {
        if (p.dead || p.price <= 0) continue;
        Color color = p.price <= player_.stats.coins ? kPriceColor : kPriceTooHigh;
        sv_.text.draw(std::to_string(p.price), p.pos + Vec2{0, 6} - camera_,
                      {.size = 6, .color = color, .align = Align::Center});
    }
    drawEffects();
    for (auto& fn : afterLighting_) fn();
    afterLighting_.clear();
    if (debugBoxes) drawDebug(r);
}

void World::drawShadow(Vec2 groundPoint, float width, float alpha) {
    float k = width / std::max(theme().size(SpriteId::FxShadow).x, 1.f);
    theme().draw(gfx(), SpriteId::FxShadow, 0, groundPoint, {.tint = Color{}.faded(alpha)}, {k, k});
}

void World::addLight(Vec2 pos, float radius, Color color, bool glow) {
    if (theme().lighting() && radius > 0) lights_.push_back({pos, radius, color, glow});
}

void World::drawAfterLighting(std::function<void()> fn) { afterLighting_.push_back(std::move(fn)); }

// Floor, walls and corners of a room, limited to the tiles in view.
void World::drawTiles(const Room& r) {
    Gfx& g = gfx();
    Theme& t = theme();
    int cols = static_cast<int>(r.bounds.w / kTile), rows = static_cast<int>(r.bounds.h / kTile);
    int x0 = std::max(0, static_cast<int>(std::floor((camera_.x - r.bounds.x) / kTile)));
    int y0 = std::max(0, static_cast<int>(std::floor((camera_.y - r.bounds.y) / kTile)));
    int x1 = std::min(cols - 1, static_cast<int>(std::floor((camera_.x + Gfx::kWidth - r.bounds.x) / kTile)));
    int y1 = std::min(rows - 1, static_cast<int>(std::floor((camera_.y + Gfx::kHeight - r.bounds.y) / kTile)));
    for (int ty = y0; ty <= y1; ++ty) {
        for (int tx = x0; tx <= x1; ++tx) {
            std::uint32_t h = tileHash(r.index, tx, ty);
            int pick = static_cast<int>(h >> 16);
            bool west = tx == 0, east = tx == cols - 1, north = ty == 0, south = ty == rows - 1;
            AreaSprite which = AreaSprite::Floor;
            int frame = 0;
            if ((north || south) && (west || east)) {
                which = AreaSprite::WallCorner;
                frame = (south ? 2 : 0) + (east ? 1 : 0);
            } else if (north) {
                which = AreaSprite::WallNorth;
                frame = unit(h) < kWallDetailChance ? 4 + pick % 2 : pick % 4;
            } else if (south) {
                which = AreaSprite::WallSouth;
                frame = pick % 3;
            } else if (west || east) {
                which = AreaSprite::WallWest;
                frame = pick % 3;
            } else {
                frame = unit(h) < kFloorDetailChance ? 4 + pick % 4 : pick % 4;
            }
            Rect dst{r.bounds.x + tx * kTile, r.bounds.y + ty * kTile, kTile, kTile};
            t.drawRect(g, areaSprite(area_, which), frame, dst, {.flipX = east && !north && !south});
        }
    }
}

// The boss emblem, floor decals and wall torches, with the torches' light.
void World::drawDecor(const Room& r) {
    Gfx& g = gfx();
    Theme& t = theme();
    if (r.kind == RoomKind::Boss) t.draw(g, areaSprite(area_, AreaSprite::Emblem), 0, r.bounds.center());
    const Decor& d = decor_[r.index];
    SpriteId decal = areaSprite(area_, AreaSprite::Decal);
    for (const Decal& dc : d.decals) t.draw(g, decal, dc.frame, dc.pos);
    SpriteId torch = areaSprite(area_, AreaSprite::WallTorch);
    for (Vec2 at : d.torches) {
        float phase = noise(static_cast<std::uint32_t>(at.x * 7 + at.y * 3));
        t.drawRect(g, torch, t.frameAt(torch, time_ + phase), {at.x, at.y, kTile, kTile});
        addLight(at + kTorchFlame, kTorchLight + kFlickerAmount * flicker(time_, phase), kFlameLight);
    }
}

// Draws a door from the area's sprites: open, or shut while the room is hostile. Open doors glow.
void World::drawDoor(const Door& door, bool shut) {
    Gfx& g = gfx();
    Theme& t = theme();
    Vec2 out = toVec(door.side);
    Vec2 mouth = doorMouth(door.side, door.cellOrigin);
    AreaSprite which = door.side == Dir::North   ? AreaSprite::DoorNorth
                       : door.side == Dir::South ? AreaSprite::DoorSouth
                                                 : AreaSprite::DoorWest;
    t.draw(g, areaSprite(area_, which), shut ? 1 : 0, mouth + out * (kWall / 2), {.flipX = door.side == Dir::East});
    if (shut) return;
    float pulse = 0.6f + 0.4f * std::sin(time_ * kDoorPulseRate);
    Color accent = areaDef(area_).accent;
    Vec2 at = mouth - out * kDoorLightInset;
    if (t.lighting()) {
        addLight(at, kDoorLight + kDoorLightPulse * pulse, accent.faded(kDoorLightStrength * pulse));
        return;
    }
    float k = kDoorLight / std::max(t.size(SpriteId::FxLight).x / 2, 1.f);
    t.draw(g, SpriteId::FxLight, 0, at, {.tint = accent.faded(0.15f * pulse), .blend = Blend::Additive}, {k, k});
}

// Hermes behind the shop's wares.
void World::drawHermes(const Room& r) {
    Vec2 at = Vec2{r.bounds.x, r.bounds.y} + kHermesSpot;
    drawShadow(at, kHermesShadow);
    theme().draw(gfx(), SpriteId::Hermes, theme().frameAt(SpriteId::Hermes, time_), at);
}

// Draws one room; only the current room draws its creatures, pickups and portal.
void World::drawRoom(Room& r, bool current) {
    drawTiles(r);
    drawDecor(r);
    bool doorsShut = current && hostile();
    for (const Door& door : r.doors) drawDoor(door, doorsShut);
    for (const Prop& prop : r.props) {
        if (prop.alive && isFloorProp(prop.type())) drawProp(prop);
    }
    if (current) drawPortal(r);

    drawList_.clear();
    for (size_t i = 0; i < r.props.size(); ++i) {
        const Prop& prop = r.props[i];
        if (!prop.alive || isFloorProp(prop.type())) continue;
        drawList_.push_back({footUnion(prop).bottom(), DrawKind::Prop, static_cast<int>(i)});
    }
    if (r.kind == RoomKind::Shop) drawList_.push_back({r.bounds.y + kHermesSpot.y, DrawKind::Hermes, 0});
    if (current) {
        for (size_t i = 0; i < r.pickups.size(); ++i) {
            if (!r.pickups[i].dead) drawList_.push_back({r.pickups[i].pos.y, DrawKind::Pickup, static_cast<int>(i)});
        }
        for (size_t i = 0; i < r.enemies.size(); ++i) {
            const Enemy& e = *r.enemies[i];
            if (e.dead) continue;
            float y = e.flat ? r.bounds.top() : e.pos.y + e.size.y / 2;
            drawList_.push_back({y, DrawKind::Enemy, static_cast<int>(i)});
        }
        drawList_.push_back({player_.pos.y, DrawKind::Player, 0});
    }
    std::ranges::sort(drawList_, [](const DrawItem& a, const DrawItem& b) {
        if (a.y != b.y) return a.y < b.y;
        if (a.kind != b.kind) return a.kind < b.kind;
        return a.index < b.index;
    });
    for (const DrawItem& item : drawList_) {
        switch (item.kind) {
            case DrawKind::Prop: drawProp(r.props[item.index]); break;
            case DrawKind::Hermes: drawHermes(r); break;
            case DrawKind::Pickup: drawPickup(r.pickups[item.index]); break;
            case DrawKind::Enemy: r.enemies[item.index]->draw(*this); break;
            case DrawKind::Player: player_.draw(*this); break;
        }
    }
}

// Floor props fill their layout box; standing props stand on the bottom centre of their footprint.
void World::drawProp(const Prop& prop) {
    Gfx& g = gfx();
    Theme& t = theme();
    const PropDef& def = propDef(prop.kind);
    float phase = noise(static_cast<std::uint32_t>(prop.pos.x * 31 + prop.pos.y * 17));
    Rect box = propRect(prop);
    if (isFloorProp(def.type)) {
        t.drawRect(g, def.sprite, t.frameAt(def.sprite, time_ + phase * 4), box);
        if (def.type == PropType::Lava) addLight(box.center(), box.w * kLavaLightScale, kLavaLight);
        if (def.type == PropType::Water) addLight(box.center(), box.w * kWaterLightScale, kWaterLight);
        return;
    }
    Rect feet = footUnion(prop);
    Vec2 ground{feet.center().x, feet.bottom()};
    int frame = 0;
    if (def.type == PropType::Chest || def.type == PropType::SmallChest) frame = prop.opened ? 1 : 0;
    if (def.sprite == SpriteId::PropStatue || def.sprite == SpriteId::PropRock) frame = static_cast<int>(area_);
    if (def.sprite == SpriteId::PropBrazier) {
        frame = t.frameAt(def.sprite, time_ + phase);
        Vec2 flame = ground - Vec2{0, t.info(def.sprite).anchor.y - kBrazierFlameDrop};
        addLight(flame, kBrazierLight + kFlickerAmount * flicker(time_, phase), kFlameLight);
    }
    t.draw(g, def.sprite, frame, ground);
}

// The portal swirl, faint while closed and glowing once open.
void World::drawPortal(const Room& r) {
    if (!r.portal) return;
    DrawOpts opts;
    if (!r.portalOpen) opts.tint = Color{}.faded(kClosedPortalAlpha);
    theme().draw(gfx(), SpriteId::FxPortal, theme().frameAt(SpriteId::FxPortal, time_), *r.portal, opts);
    if (r.portalOpen) addLight(*r.portal, kPortalLightRadius, kPortalLight);
}

void World::drawShot(const Projectile& s) {
    Gfx& g = gfx();
    Theme& t = theme();
    float angle = degrees(angleOf(s.vel));
    switch (s.look) {
        case ShotLook::Fire: {
            SpriteId id = s.fire == FireType::Quench    ? SpriteId::ShotQuench
                          : s.fire == FireType::Temper ? SpriteId::ShotTemper
                                                        : SpriteId::ShotForge;
            float k = s.radius / kFireShotRadius;
            t.draw(g, id, t.frameAt(id, s.age), s.pos, {.angleDeg = angle}, {k, k});
            break;
        }
        case ShotLook::Orb: {
            float k = s.radius / kOrbShotRadius;
            int frame = t.frameAt(SpriteId::ShotOrb, s.age);
            float glow = k * kOrbGlowScale;
            t.draw(g, SpriteId::ShotOrb, frame, s.pos,
                   {.tint = s.tint.faded(kOrbGlowAlpha), .blend = Blend::Additive}, {glow, glow});
            t.draw(g, SpriteId::ShotOrb, frame, s.pos, {.tint = s.tint}, {k, k});
            if (s.wall) g.ring(s.pos, s.radius + kWallRingGap, 1.5f, kWallRingColor);
            break;
        }
        case ShotLook::Spike: {
            float k = s.radius / kSpikeShotRadius;
            t.draw(g, SpriteId::ShotSpike, 0, s.pos, {.angleDeg = s.age * kSpikeSpin}, {k, k});
            break;
        }
        case ShotLook::Feather: {
            float k = s.radius / kFeatherShotRadius;
            t.draw(g, SpriteId::ShotFeather, 0, s.pos, {.angleDeg = angle}, {k, k});
            break;
        }
    }
}

// Hearts and coins bob over a shadow; items and wares sit on a stone base.
void World::drawPickup(const Pickup& p) {
    Gfx& g = gfx();
    Theme& t = theme();
    bool free = p.kind != Pickup::Kind::Item && p.price == 0;
    float bob = std::sin(time_ * 4 + p.pos.x * 0.1f) * 2;
    float phase = noise(static_cast<std::uint32_t>(p.pos.x * 13 + p.pos.y * 5));

    if (free) {
        bool heart = p.kind == Pickup::Kind::Heart;
        SpriteId id = heart ? SpriteId::PickupHeart : SpriteId::PickupCoin;
        drawShadow(p.pos, heart ? kHeartShadow : kCoinShadow);
        t.draw(g, id, t.frameAt(id, time_ + phase), p.pos - Vec2{0, kPickupLift + bob});
        return;
    }

    if (focusedPickup() == &p) g.ring(p.pos, 13, 1.5f, kFocusColor);
    t.draw(g, SpriteId::PickupBase, 0, p.pos);
    Vec2 at = p.pos - Vec2{0, kItemLift + bob};
    if (p.kind == Pickup::Kind::Item) {
        t.draw(g, SpriteId::Items, static_cast<int>(p.item), at);
        addLight(at, kItemLight, kItemLightColor);
    } else {
        t.draw(g, SpriteId::PickupHeart, t.frameAt(SpriteId::PickupHeart, time_ + phase), at);
    }
}

// Lightning warns with a growing ring then strikes; poison is a translucent pool.
void World::drawZone(const Zone& z) {
    Gfx& g = gfx();
    if (z.kind == Zone::Kind::Poison) {
        float grow = std::min(1.f, z.age / std::max(z.delay, 0.01f));
        float end = z.delay + z.duration;
        float fade = std::clamp((end - z.age) / 0.5f, 0.f, 1.f);
        float alpha = (z.age < z.delay ? 0.25f : 0.45f) * fade;
        g.fillCircle(z.pos, z.radius * (0.4f + 0.6f * grow), kPoisonColor.faded(alpha));
        g.ring(z.pos, z.radius * (0.4f + 0.6f * grow), 2, kPoisonColor.faded(alpha * 1.4f));
        return;
    }
    if (z.age < z.delay) {
        float t = z.age / z.delay;
        g.fillCircle(z.pos, z.radius, kLightningWarn.faded(0.12f + 0.15f * t));
        g.ring(z.pos, z.radius * t, 2, kLightningWarn.faded(0.5f + 0.5f * t));
        g.ring(z.pos, z.radius, 1, kLightningWarn.faded(0.5f));
        return;
    }
    float t = std::clamp((z.age - z.delay) / std::max(z.duration, 0.01f), 0.f, 1.f);
    float alpha = 1 - t;
    g.fillCircle(z.pos, z.radius * (1 + 0.3f * t), kLightningCore.faded(0.7f * alpha));
    auto seed = static_cast<std::uint32_t>(z.pos.x * 7 + z.pos.y * 13 + z.age * 40);
    constexpr int kSegments = 7;
    constexpr float kBoltHeight = 150;
    Vec2 prev = z.pos - Vec2{0, kBoltHeight};
    for (int i = 1; i <= kSegments; ++i) {
        float f = static_cast<float>(i) / kSegments;
        float jitter = i == kSegments ? 0 : (noise(seed + i) - 0.5f) * 26;
        Vec2 next = z.pos - Vec2{-jitter, kBoltHeight * (1 - f)};
        g.line(prev, next, kLightningCore.faded(alpha));
        g.line(prev + Vec2{1, 0}, next + Vec2{1, 0}, kLightningCore.faded(alpha * 0.6f));
        prev = next;
    }
}

// Particles and float texts; texts go through the screen-space text renderer.
void World::drawEffects() {
    Gfx& g = gfx();
    for (const Particle& p : particles_) {
        float a = std::clamp(p.life / p.maxLife, 0.f, 1.f);
        g.fillRect(Rect::centered(p.pos, {p.size, p.size}), p.color.faded(a));
    }
    for (const FloatText& t : texts_) {
        float a = std::clamp(t.life / kTextFade, 0.f, 1.f);
        sv_.text.draw(t.text, t.pos - camera_, {.size = t.size, .color = t.color.faded(a), .align = Align::Center});
    }
}

// Outlines walk area, door triggers, footprints, bodies and shots.
void World::drawDebug(const Room& r) {
    Gfx& g = gfx();
    g.strokeRect(r.walk, {255, 255, 255, 120});
    for (const Door& door : r.doors) g.strokeRect(door.trigger, {80, 160, 255, 200});
    for (const Prop& prop : r.props) {
        if (!prop.alive) continue;
        Color c = isFloorProp(prop.type()) ? Color{255, 140, 40, 200} : Color{255, 60, 60, 200};
        for (int i = 0; i < propDef(prop.kind).footCount; ++i) g.strokeRect(footRect(prop, i), c);
    }
    for (const auto& e : r.enemies) g.strokeRect(e->body(), {255, 80, 200, 200});
    g.strokeRect(player_.body(), {80, 255, 120, 200});
    g.strokeRect(player_.foot(), {255, 255, 80, 200});
    for (const Projectile& s : shots_) g.ring(s.pos, s.radius, 1, {255, 255, 255, 160});
}

}  // namespace hh
