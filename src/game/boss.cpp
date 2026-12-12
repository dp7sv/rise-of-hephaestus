#include <algorithm>
#include <array>
#include <cmath>
#include <functional>
#include <memory>
#include <string>
#include <utility>

#include "game/enemy.h"
#include "game/player.h"
#include "game/world.h"

namespace hh {

namespace {

constexpr int kBossContactDamage = 2;
constexpr float kFirstAttackDelay = 1.5f;
constexpr float kBossShotLife = 7;
constexpr int kPlacementTries = 24;
constexpr Vec2 kMinionSize{24, 28};
constexpr float kMinionMinDistance = 140;
constexpr float kPhaseShake = 6;

constexpr Color kWarnRed{255, 80, 60, 255};
constexpr Color kOrange{255, 150, 50, 255};
constexpr Color kCyan{90, 230, 255, 255};
constexpr Color kAimLine{225, 250, 255, 255};
constexpr Color kVenomGreen{120, 230, 90, 255};

constexpr float deg(float d) { return d * kPi / 180; }

// Fractional part of a non-negative number.
float fract(float t) { return t - std::floor(t); }

// Direction from a point toward the hero's body.
Vec2 aimAtHero(World& world, Vec2 from) { return normalized(world.player().center() - from); }

// Random open point at least `minDist` from `from`, or the farthest of several tries.
Vec2 pointAwayFrom(World& world, Vec2 size, bool flying, Vec2 from, float minDist) {
    Vec2 best = world.randomOpenPoint(size, flying);
    for (int i = 0; i < kPlacementTries && distance(best, from) < minDist; ++i) {
        Vec2 p = world.randomOpenPoint(size, flying);
        if (distance(p, from) > distance(best, from)) best = p;
    }
    return best;
}

// Random open point between `minDist` and `maxDist` from `from`, or the nearest to that band of several tries.
Vec2 pointInBand(World& world, Vec2 size, bool flying, Vec2 from, float minDist, float maxDist) {
    auto miss = [&](Vec2 p) {
        float d = distance(p, from);
        return std::max({minDist - d, d - maxDist, 0.f});
    };
    Vec2 best = world.randomOpenPoint(size, flying);
    for (int i = 0; i < kPlacementTries && miss(best) > 0; ++i) {
        Vec2 p = world.randomOpenPoint(size, flying);
        if (miss(p) < miss(best)) best = p;
    }
    return best;
}

// Point where a box with half extents `half`, moving from `from` along `dir`, meets the edge of `area`.
Vec2 rayToEdge(const Rect& area, Vec2 from, Vec2 dir, Vec2 half) {
    constexpr float kNone = 1e6f;
    float t = kNone;
    if (dir.x > 1e-4f) t = std::min(t, (area.right() - half.x - from.x) / dir.x);
    if (dir.x < -1e-4f) t = std::min(t, (area.left() + half.x - from.x) / dir.x);
    if (dir.y > 1e-4f) t = std::min(t, (area.bottom() - half.y - from.y) / dir.y);
    if (dir.y < -1e-4f) t = std::min(t, (area.top() + half.y - from.y) / dir.y);
    return t == kNone ? from : from + dir * std::max(t, 0.f);
}

// Draws a telegraphed lane: a bold centre line and faint edges `halfWidth` either side.
void drawLane(Gfx& gfx, Vec2 a, Vec2 b, float halfWidth, Color c) {
    Vec2 n = normalized(b - a);
    Vec2 side{-n.y, n.x};
    gfx.line(a + side * halfWidth, b + side * halfWidth, c.faded(0.45f));
    gfx.line(a - side * halfWidth, b - side * halfWidth, c.faded(0.45f));
    for (float o : {-1.f, 0.f, 1.f}) gfx.line(a + side * o, b + side * o, c);
}

// Fires `count` orbs in a fan centred on `dir`, `spread` radians apart.
void fireFan(World& world, Vec2 from, Vec2 dir, int count, float spread, float speed, Color tint,
             float radius = 4) {
    float first = -spread * static_cast<float>(count - 1) / 2;
    for (int i = 0; i < count; ++i) {
        Vec2 d = rotated(dir, first + spread * static_cast<float>(i));
        world.enemyShot(from, d, speed, ShotLook::Orb, tint, 1, radius, kBossShotLife);
    }
}

// Fires `count` orbs evenly around a circle, the first at angle `start`.
void fireRing(World& world, Vec2 from, int count, float start, float speed, Color tint) {
    for (int i = 0; i < count; ++i) {
        float a = start + 2 * kPi * static_cast<float>(i) / static_cast<float>(count);
        world.enemyShot(from, fromAngle(a), speed, ShotLook::Orb, tint, 1, 4, kBossShotLife);
    }
}

// Living regular enemies that keep the room hostile, not counting `self` or bosses.
int livingMinions(World& world, const Enemy* self) {
    int n = 0;
    for (const auto& e : world.room().enemies) {
        if (e.get() != self && !e->boss && !e->dead && e->blocksClear) ++n;
    }
    return n;
}

// Summons regular enemies at open points away from the hero.
void summon(World& world, EnemyKind kind, int count, Color puff) {
    for (int i = 0; i < count; ++i) {
        Vec2 at = pointAwayFrom(world, kMinionSize, true, world.player().pos, kMinionMinDistance);
        world.burst(at, puff, 14);
        world.spawnEnemy(makeEnemy(kind, at, world));
    }
}

// Shake, roar and banner for a boss changing phase.
void announcePhase(World& world, std::string title, std::string subtitle = {}) {
    world.shake(kPhaseShake);
    world.audio().play(Sfx::Roar);
    world.banner(std::move(title), std::move(subtitle));
}

// Fills in the stats every boss shares.
void setupBoss(Enemy& e, float health, int xpValue, Vec2 bodySize, bool walker) {
    e.boss = true;
    e.hp = e.maxHp = health;
    e.xp = xpValue;
    e.size = bodySize;
    e.contactDamage = kBossContactDamage;
    e.flying = !walker;
}

constexpr float kCerbHp = 650;
constexpr int kCerbXp = 60;
constexpr Vec2 kCerbSize{60, 60};
constexpr float kCerbHeadHeight = 66;
constexpr Vec2 kCerbEmberOffset{0, -30};
constexpr float kCerbEmberLight = 56;
constexpr Color kCerbEmber{255, 120, 50, 150};
constexpr Color kCerbEnragedTint{255, 175, 165, 255};
constexpr float kCerbEnrageAt = 0.5f;
constexpr float kCerbEnrageSpeed = 1.25f;
constexpr float kCerbProwlTime = 1.6f;
constexpr float kCerbProwlSpeed = 55;
constexpr float kCerbStopDistance = 30;
constexpr float kCerbBarkWarn = 0.5f;
constexpr int kCerbVolleys = 3;
constexpr float kCerbVolleyGap = 0.35f;
constexpr int kCerbFan = 3;
constexpr int kCerbFanEnraged = 5;
constexpr float kCerbFanSpread = deg(16);
constexpr float kCerbBarkSpeed = 150;
constexpr float kCerbChargeWarn = 0.7f;
constexpr float kCerbChargeSpeed = 420;
constexpr float kCerbChargeTime = 1.2f;
constexpr float kCerbStunTime = 1.4f;
constexpr float kCerbStunDamage = 1.5f;
constexpr float kCerbWallShake = 6;
constexpr float kCerbHowlWarn = 0.8f;
constexpr float kCerbHowlChance = 0.35f;
constexpr int kCerbHowlSummons = 2;
constexpr int kCerbMaxMinions = 4;
constexpr Color kCerbHowlColor{190, 110, 255, 255};

// Three-headed hound: prowls, barks fans of fire, charges into walls and, enraged, howls for shades.
class Cerberus final : public Enemy {
public:
    Cerberus(World& world, Vec2 at) : Enemy(areaDef(world.area()).bossName, at) {
        setupBoss(*this, kCerbHp, kCerbXp, kCerbSize, true);
    }

    void update(World& world, float dt) override;
    void draw(World& world) const override;
    bool hurt(World& world, float amount, Vec2 knockback, Hit hit) override;

private:
    enum class State { Intro, Prowl, BarkWarn, Bark, ChargeWarn, Charge, Stunned, HowlWarn };

    void enter(State s, float time) {
        state_ = s;
        timer_ = time;
    }
    float speedScale() const { return enraged_ ? kCerbEnrageSpeed : 1.f; }
    void prowl(World& world, float dt);
    void chooseAttack(World& world);
    void bark(World& world);
    void charge(World& world, float dt);
    void howl(World& world);
    std::pair<SpriteId, int> pose(const Theme& theme) const;

    State state_ = State::Intro;
    float timer_ = 0;
    int volleysLeft_ = 0;
    Vec2 chargeDir_{0, 1};
    bool enraged_ = false;
};

// Runs the prowl, attack and recovery cycle.
void Cerberus::update(World& world, float dt) {
    if (!tick(world, dt)) return;
    if (!enraged_ && hp <= maxHp * kCerbEnrageAt) {
        enraged_ = true;
        announcePhase(world, "Cerberus is enraged");
    }
    timer_ -= dt;
    switch (state_) {
    case State::Intro:
        if (age >= kFirstAttackDelay) enter(State::Prowl, kCerbProwlTime);
        break;
    case State::Prowl:
        prowl(world, dt);
        if (timer_ <= 0) chooseAttack(world);
        break;
    case State::BarkWarn:
        if (timer_ <= 0) {
            volleysLeft_ = kCerbVolleys;
            enter(State::Bark, 0);
        }
        break;
    case State::Bark:
        if (timer_ <= 0) bark(world);
        break;
    case State::ChargeWarn:
        if (timer_ <= 0) {
            world.audio().play(Sfx::Roar, 0.6f);
            enter(State::Charge, kCerbChargeTime);
        }
        break;
    case State::Charge:
        charge(world, dt);
        break;
    case State::Stunned:
        if (timer_ <= 0) enter(State::Prowl, kCerbProwlTime);
        break;
    case State::HowlWarn:
        if (timer_ <= 0) howl(world);
        break;
    }
}

// Walks toward the hero.
void Cerberus::prowl(World& world, float dt) {
    Vec2 to = world.player().pos - pos;
    if (length(to) < kCerbStopDistance) return;
    world.moveBody(pos, size, normalized(to) * (kCerbProwlSpeed * speedScale() * pace() * dt), flying);
}

// Picks the next attack and starts its warning.
void Cerberus::chooseAttack(World& world) {
    if (enraged_ && livingMinions(world, this) < kCerbMaxMinions && world.rng().chance(kCerbHowlChance)) {
        world.audio().play(Sfx::Roar, 0.7f);
        enter(State::HowlWarn, kCerbHowlWarn);
    } else if (world.rng().chance(0.5f)) {
        world.audio().play(Sfx::Warn);
        enter(State::BarkWarn, kCerbBarkWarn);
    } else {
        Vec2 dir = normalized(world.player().pos - pos);
        chargeDir_ = dir == Vec2{} ? Vec2{0, 1} : dir;
        world.audio().play(Sfx::Warn);
        enter(State::ChargeWarn, kCerbChargeWarn);
    }
}

// Fires one volley of the triple bark.
void Cerberus::bark(World& world) {
    Vec2 mouth = pos + Vec2{0, -20};
    fireFan(world, mouth, aimAtHero(world, mouth), enraged_ ? kCerbFanEnraged : kCerbFan, kCerbFanSpread,
            kCerbBarkSpeed, kOrange);
    world.audio().play(Sfx::Fireball, 0.6f);
    if (--volleysLeft_ > 0) enter(State::Bark, kCerbVolleyGap);
    else enter(State::Prowl, kCerbProwlTime);
}

// Dashes along the locked line; a wall stuns.
void Cerberus::charge(World& world, float dt) {
    MoveResult r = world.moveBody(pos, size, chargeDir_ * (kCerbChargeSpeed * speedScale() * pace() * dt), flying);
    if (r.hitX || r.hitY) {
        world.shake(kCerbWallShake);
        world.audio().play(Sfx::Thunder, 0.5f);
        world.burst(pos + chargeDir_ * (size.x / 2), Color{180, 170, 160, 255}, 20, 110);
        world.floatText(pos + Vec2{0, -60}, "Stunned!", Color{255, 230, 120, 255});
        enter(State::Stunned, kCerbStunTime);
    } else if (timer_ <= 0) {
        enter(State::Prowl, kCerbProwlTime);
    }
}

// Calls shades to the hound's side.
void Cerberus::howl(World& world) {
    int room = kCerbMaxMinions - livingMinions(world, this);
    summon(world, EnemyKind::Shade, std::min(kCerbHowlSummons, room), kCerbHowlColor);
    enter(State::Prowl, kCerbProwlTime);
}

// Takes extra damage while stunned against a wall.
bool Cerberus::hurt(World& world, float amount, Vec2 knockback, Hit hit) {
    return Enemy::hurt(world, state_ == State::Stunned ? amount * kCerbStunDamage : amount, knockback, hit);
}

// Sprite and frame for the hound's current state.
std::pair<SpriteId, int> Cerberus::pose(const Theme& theme) const {
    switch (state_) {
    case State::BarkWarn: return {SpriteId::CerberusBark, 0};
    case State::Bark: return {SpriteId::CerberusBark, 1};
    case State::ChargeWarn: return {SpriteId::CerberusCharge, 0};
    case State::Charge: return {SpriteId::CerberusCharge, theme.frameAt(SpriteId::CerberusCharge, age)};
    case State::Stunned: return {SpriteId::CerberusStunned, theme.frameAt(SpriteId::CerberusStunned, age)};
    case State::HowlWarn: return {SpriteId::CerberusHowl, 0};
    case State::Intro:
    case State::Prowl: break;
    }
    return {SpriteId::CerberusIdle, theme.frameAt(SpriteId::CerberusIdle, age)};
}

// Draws the hound, its ember glow, warnings and stun stars.
void Cerberus::draw(World& world) const {
    if (state_ == State::ChargeWarn) {
        Vec2 from = pos, end = rayToEdge(world.room().walk, pos, chargeDir_, size / 2);
        float p = 1 - timer_ / kCerbChargeWarn;
        float half = size.x / 2;
        world.drawAfterLighting(
            [&world, from, end, half, p] { drawLane(world.gfx(), from, end, half, kWarnRed.faded(0.4f + 0.6f * p)); });
    }
    auto [sprite, frame] = pose(world.theme());
    drawBody(world, sprite, frame, {.tint = enraged_ ? kCerbEnragedTint : Color{}});
    world.addLight(pos + kCerbEmberOffset, kCerbEmberLight, kCerbEmber);

    switch (state_) {
    case State::BarkWarn:
        drawWarning(world, 1 - timer_ / kCerbBarkWarn, kOrange);
        break;
    case State::ChargeWarn:
        drawWarning(world, 1 - timer_ / kCerbChargeWarn, kWarnRed);
        break;
    case State::HowlWarn:
        drawWarning(world, 1 - timer_ / kCerbHowlWarn, kCerbHowlColor);
        break;
    case State::Stunned: {
        Vec2 head = pos - Vec2{0, kCerbHeadHeight};
        float spin = age;
        world.drawAfterLighting([&world, head, spin] {
            for (int i = 0; i < 3; ++i) {
                float a = spin * 5 + 2 * kPi * static_cast<float>(i) / 3;
                Vec2 star = head + Vec2{std::cos(a) * 18, std::sin(a) * 5};
                world.gfx().fillCircle(star, 2.5f, Color{255, 235, 120, 255});
            }
        });
        break;
    }
    default:
        break;
    }
}

constexpr float kScyllaHp = 1000;
constexpr int kScyllaXp = 120;
constexpr Vec2 kScyllaSize{60, 80};
constexpr float kScyllaRippleRise = 8;
constexpr float kScyllaEnrageAt = 0.5f;
constexpr float kScyllaQuick = 0.7f;
constexpr float kScyllaRiseTime = 0.5f;
constexpr float kScyllaSinkTime = 0.5f;
constexpr float kScyllaUnderTime = 1.0f;
constexpr float kScyllaLingerTime = 0.4f;
constexpr float kScyllaSurfaceMin = 100;
constexpr float kScyllaSurfaceMax = 170;
constexpr int kScyllaAttacksPerSurface = 3;
constexpr float kScyllaWarn = 0.6f;
constexpr int kScyllaBursts = 3;
constexpr float kScyllaBurstGap = 0.4f;
constexpr int kScyllaBurstOrbs = 3;
constexpr float kScyllaBurstSpread = deg(10);
constexpr float kScyllaBurstSpeed = 170;
constexpr int kScyllaSpiralOrbs = 24;
constexpr float kScyllaSpiralTime = 1.6f;
constexpr float kScyllaSpiralTurn = deg(27);
constexpr float kScyllaSpiralSpeed = 115;
constexpr Color kScyllaSpiralColor{170, 140, 255, 255};

constexpr Vec2 kCharybSize{60, 60};
constexpr float kCharybInhaleSpin = 2.5f;
constexpr float kCharybHp = 1;
constexpr int kCharybContactDamage = 1;
constexpr float kCharybDrift = 35;
constexpr float kCharybStopDistance = 20;
constexpr float kCharybPullRadius = 260;
constexpr float kCharybPullEdge = 30;
constexpr float kCharybPullCentre = 95;
constexpr float kCharybInhalePull = 2.4f;
constexpr float kCharybCycleMin = 6.5f;
constexpr float kCharybCycleMax = 7.5f;
constexpr float kCharybInhaleWarn = 0.6f;
constexpr float kCharybInhaleTime = 1.5f;
constexpr int kCharybSpitOrbs = 12;
constexpr float kCharybSpitSpeed = 105;
constexpr Color kCharybColor{120, 200, 255, 255};

// Sea monster that surfaces near the hero, attacks a few times, and dives again.
class Scylla final : public Enemy {
public:
    Scylla(World& world, Vec2 at) : Enemy(areaDef(world.area()).bossName, at) {
        setupBoss(*this, kScyllaHp, kScyllaXp, kScyllaSize, false);
        invulnerable = true;
        touchHurts = false;
        timer_ = kScyllaUnderTime;
    }

    void update(World& world, float dt) override;
    void draw(World& world) const override;
    void onDeath(World& world) override;

private:
    enum class State { Under, Rising, Warn, Burst, Spiral, Linger, Sinking };

    void enter(State s, float time) {
        state_ = s;
        timer_ = time;
    }
    float quick() const { return enraged_ ? kScyllaQuick : 1.f; }
    float spiralTime() const { return kScyllaSpiralTime * quick(); }
    // How far out of the water she is, 0 to 1.
    float emerge() const;
    void dive(World& world);
    void rise(World& world);
    void startAttack(World& world);
    void burst(World& world);
    void spiral(World& world);

    State state_ = State::Under;
    float timer_ = 0;
    int attacksLeft_ = 0;
    int shotsLeft_ = 0;
    float spiralAngle_ = 0;
    bool nextSpiral_ = false;
    bool enraged_ = false;
};

// Runs the surface, attack, dive cycle.
void Scylla::update(World& world, float dt) {
    if (!tick(world, dt)) return;
    if (!enraged_ && hp <= maxHp * kScyllaEnrageAt) {
        enraged_ = true;
        announcePhase(world, "Scylla rages", "The tides quicken");
    }
    timer_ -= dt;
    switch (state_) {
    case State::Under:
        if (timer_ <= 0 && age >= kFirstAttackDelay) rise(world);
        break;
    case State::Rising:
        if (timer_ <= 0) {
            touchHurts = true;
            world.audio().play(Sfx::Warn);
            enter(State::Warn, kScyllaWarn * quick());
        }
        break;
    case State::Warn:
        if (timer_ <= 0) startAttack(world);
        break;
    case State::Burst:
        if (timer_ <= 0) burst(world);
        break;
    case State::Spiral:
        if (timer_ <= 0) spiral(world);
        break;
    case State::Linger:
        if (timer_ <= 0) {
            if (--attacksLeft_ > 0) {
                world.audio().play(Sfx::Warn);
                enter(State::Warn, kScyllaWarn * quick());
            } else {
                touchHurts = false;
                enter(State::Sinking, kScyllaSinkTime * quick());
            }
        }
        break;
    case State::Sinking:
        if (timer_ <= 0) dive(world);
        break;
    }
}

float Scylla::emerge() const {
    switch (state_) {
    case State::Under:
        return 0;
    case State::Rising:
        return std::clamp(1 - timer_ / (kScyllaRiseTime * quick()), 0.f, 1.f);
    case State::Sinking:
        return std::clamp(timer_ / (kScyllaSinkTime * quick()), 0.f, 1.f);
    default:
        return 1;
    }
}

// Goes under and moves to the next surfacing spot.
void Scylla::dive(World& world) {
    invulnerable = true;
    touchHurts = false;
    pos = pointInBand(world, size, flying, world.player().pos, kScyllaSurfaceMin, kScyllaSurfaceMax);
    enter(State::Under, kScyllaUnderTime * quick());
}

// Starts rising, moving first if the hero has come too close to the ripples.
void Scylla::rise(World& world) {
    if (distance(pos, world.player().pos) < kScyllaSurfaceMin) {
        pos = pointInBand(world, size, flying, world.player().pos, kScyllaSurfaceMin, kScyllaSurfaceMax);
    }
    attacksLeft_ = kScyllaAttacksPerSurface;
    invulnerable = false;
    world.audio().play(Sfx::Roar, 0.4f);
    enter(State::Rising, kScyllaRiseTime * quick());
}

// Begins the attack whose turn it is.
void Scylla::startAttack(World& world) {
    if (nextSpiral_) {
        shotsLeft_ = kScyllaSpiralOrbs;
        spiralAngle_ = angleOf(aimAtHero(world, pos));
        enter(State::Spiral, 0);
    } else {
        shotsLeft_ = kScyllaBursts;
        enter(State::Burst, 0);
    }
    nextSpiral_ = !nextSpiral_;
}

// Fires one aimed burst of three.
void Scylla::burst(World& world) {
    Vec2 mouth = pos + Vec2{0, -30};
    fireFan(world, mouth, aimAtHero(world, mouth), kScyllaBurstOrbs, kScyllaBurstSpread, kScyllaBurstSpeed,
            kCyan);
    world.audio().play(Sfx::Fireball, 0.5f);
    if (--shotsLeft_ > 0) enter(State::Burst, kScyllaBurstGap * quick());
    else enter(State::Linger, kScyllaLingerTime);
}

// Fires the next step of the spiral, on two arms when enraged.
void Scylla::spiral(World& world) {
    int arms = enraged_ ? 2 : 1;
    for (int arm = 0; arm < arms; ++arm) {
        float a = spiralAngle_ + kPi * static_cast<float>(arm);
        world.enemyShot(pos, fromAngle(a), kScyllaSpiralSpeed, ShotLook::Orb, kScyllaSpiralColor, 1, 4,
                        kBossShotLife);
    }
    spiralAngle_ += kScyllaSpiralTurn;
    if (--shotsLeft_ > 0) enter(State::Spiral, spiralTime() / kScyllaSpiralOrbs);
    else enter(State::Linger, kScyllaLingerTime);
}

// Takes Charybdis down with her.
void Scylla::onDeath(World& world) {
    for (auto& e : world.room().enemies) {
        if (e.get() != this && e->name == "Charybdis") e->dead = true;
    }
}

// Draws ripples while under and, while rising or sinking, the frame from its top down to a cut on the waterline.
void Scylla::draw(World& world) const {
    const Theme& theme = world.theme();
    Vec2 water = pos + Vec2{0, size.y / 2};
    float e = emerge();
    if (e < 1) {
        Vec2 ripples = water - Vec2{0, kScyllaRippleRise};
        float phase = age;
        world.drawAfterLighting([&world, ripples, phase] {
            for (int k = 0; k < 2; ++k) {
                float t = fract(phase * 0.8f + static_cast<float>(k) / 2);
                world.gfx().ring(ripples, 12 + 28 * t, 2, kCyan.faded(0.55f * (1 - t)));
            }
        });
    }
    if (e <= 0) return;

    bool attacking = state_ == State::Warn || state_ == State::Burst || state_ == State::Spiral;
    SpriteId id = attacking ? SpriteId::ScyllaAttack : SpriteId::ScyllaIdle;
    int frame = attacking ? (state_ == State::Warn ? 0 : 1) : theme.frameAt(id, age);
    const SpriteInfo& info = theme.info(id);
    Sprite sprite = theme.frame(id, frame);
    float full = info.first.h;
    float shown = full * e;
    sprite.src.h *= e;
    Vec2 topLeft{std::round(water.x - info.anchor.x), std::round(water.y - info.anchor.y + full - shown)};
    drawBodyRegion(world, sprite, {topLeft.x, topLeft.y, info.first.w, shown}, {.alpha = 0.35f + 0.65f * e});

    if (state_ == State::Warn) {
        drawWarning(world, 1 - timer_ / (kScyllaWarn * quick()), nextSpiral_ ? kScyllaSpiralColor : kCyan);
    }
}

// Whirlpool that drifts after the hero, drags them in and periodically spits a ring of orbs.
class Charybdis final : public Enemy {
public:
    explicit Charybdis(Vec2 at) : Enemy("Charybdis", at) {
        size = kCharybSize;
        hp = maxHp = kCharybHp;
        xp = 0;
        contactDamage = kCharybContactDamage;
        invulnerable = true;
        flat = true;
        blocksClear = false;
        timer_ = kCharybCycleMax;
    }

    void update(World& world, float dt) override;
    void draw(World& world) const override;

private:
    enum class State { Drift, InhaleWarn, Inhale };

    void enter(State s, float time) {
        state_ = s;
        timer_ = time;
    }
    void pull(World& world);

    State state_ = State::Drift;
    float timer_ = 0;
};

// Drifts, pulls and runs the inhale cycle.
void Charybdis::update(World& world, float dt) {
    if (!tick(world, dt)) return;
    Vec2 to = world.player().pos - pos;
    if (length(to) > kCharybStopDistance) {
        world.moveBody(pos, size, normalized(to) * (kCharybDrift * pace() * dt), flying);
    }
    pull(world);

    timer_ -= dt;
    switch (state_) {
    case State::Drift:
        if (timer_ <= 0) {
            world.audio().play(Sfx::Warn);
            enter(State::InhaleWarn, kCharybInhaleWarn);
        }
        break;
    case State::InhaleWarn:
        if (timer_ <= 0) enter(State::Inhale, kCharybInhaleTime);
        break;
    case State::Inhale:
        if (timer_ <= 0) {
            float start = world.rng().real(0, 2 * kPi);
            fireRing(world, pos, kCharybSpitOrbs, start, kCharybSpitSpeed, kCharybColor);
            world.audio().play(Sfx::Fireball, 0.6f);
            enter(State::Drift, world.rng().real(kCharybCycleMin, kCharybCycleMax));
        }
        break;
    }
}

// Drags the hero toward the centre, harder the closer they are and while inhaling.
void Charybdis::pull(World& world) {
    Player& hero = world.player();
    if (hero.dead()) return;
    Vec2 to = pos - hero.pos;
    float d = length(to);
    if (d >= kCharybPullRadius || d < 1) return;
    float strength = lerp(kCharybPullCentre, kCharybPullEdge, d / kCharybPullRadius);
    if (state_ == State::Inhale) strength *= kCharybInhalePull;
    hero.push(to / d * strength);
}

// Draws the spinning whirlpool, faster while inhaling, then its reach and the inward rings of an inhale.
void Charybdis::draw(World& world) const {
    float spin = state_ == State::Inhale ? age * kCharybInhaleSpin : age;
    drawBody(world, SpriteId::CharybdisSpin, world.theme().frameAt(SpriteId::CharybdisSpin, spin), {.shadow = false});
    Vec2 at = pos;
    float strength = state_ == State::Inhale ? 0.8f : state_ == State::InhaleWarn ? 0.4f : 0;
    float phase = age;
    world.drawAfterLighting([&world, at, strength, phase] {
        Gfx& gfx = world.gfx();
        gfx.ring(at, kCharybPullRadius, 1.5f, kCharybColor.faded(0.12f));
        if (strength <= 0) return;
        for (int k = 0; k < 3; ++k) {
            float t = fract(phase * 1.2f + static_cast<float>(k) / 3);
            float r = lerp(kCharybPullRadius * 0.85f, kCharybSize.x / 2, t);
            gfx.ring(at, r, 2.5f, kCharybColor.faded(strength * (0.3f + 0.7f * t)));
        }
    });
}

constexpr float kHydraHp = 1500;
constexpr int kHydraXp = 200;
constexpr Vec2 kHydraSize{110, 60};
constexpr Vec2 kHydraMouth{0, -45};
constexpr float kHydraHumpHeight = 30;
constexpr float kHydraHumpHalfWidth = 36;
constexpr float kHydraHumpSag = 8;
constexpr float kHydraMaxLean = deg(55);
constexpr float kHydraMinFan = 0.5f;
constexpr float kHydraBobRate = 2.6f;
constexpr float kHydraBobPhase = 1.9f;
constexpr float kHydraBobAngle = deg(3);
constexpr float kHydraStumpHeight = 32;
constexpr float kHydraSpitHold = 0.2f;
constexpr float kHydraHeadShiftTime = 0.45f;
constexpr float kHydraMinGrowth = 0.05f;
constexpr float kHydraSpeed = 35;
constexpr float kHydraStopDistance = 40;
constexpr int kHydraStartHeads = 3;
constexpr int kHydraMaxHeads = 7;
constexpr float kHydraInterval = 2.2f;
constexpr float kHydraFastInterval = 1.6f;
constexpr int kHydraFastHeads = 5;
constexpr float kHydraWarn = 0.5f;
constexpr float kHydraSpread = deg(14);
constexpr float kHydraOrbSpeed = 140;
constexpr int kHydraVenomEvery = 3;
constexpr float kVenomRadius = 30;
constexpr float kVenomDelay = 0.6f;
constexpr float kVenomDuration = 4.5f;
constexpr float kVenomScatterMin = 45;
constexpr float kVenomScatterMax = 95;
constexpr float kHydraWoundTime = 3.5f;
constexpr int kHydraSearHits = 3;
constexpr float kHydraSearBonus = 60;
constexpr int kHydraRegrow = 2;
constexpr int kHydraWasps = 2;
constexpr std::array<float, 3> kHydraSeverAt{0.75f, 0.5f, 0.25f};
constexpr Color kVenomPurple{190, 90, 220, 255};

// Many-headed serpent: spits fans and venom pools; severed heads must be seared or they double.
class Hydra final : public Enemy {
public:
    Hydra(World& world, Vec2 at) : Enemy(areaDef(world.area()).bossName, at) {
        setupBoss(*this, kHydraHp, kHydraXp, kHydraSize, true);
    }

    void update(World& world, float dt) override;
    void draw(World& world) const override;
    bool hurt(World& world, float amount, Vec2 knockback, Hit hit) override;

private:
    enum class State { Intro, Idle, Warn };

    void enter(State s, float time) {
        state_ = s;
        timer_ = time;
    }
    float interval() const { return heads_ >= kHydraFastHeads ? kHydraFastInterval : kHydraInterval; }
    int attackingHeads() const { return heads_ - (wound_ > 0 ? 1 : 0); }
    bool venomNext() const { return attacks_ % kHydraVenomEvery == kHydraVenomEvery - 1; }
    void creep(World& world, float dt);
    void spit(World& world);
    void venom(World& world);
    void queueSevers();
    void sever(World& world);
    void cauterise(World& world);
    void regrow(World& world);
    // Changes the head count and starts the heads sliding to their new places.
    void setHeads(int n) {
        fromHeads_ = heads_;
        heads_ = n;
        headShift_ = 0;
    }
    // Base and lean of neck `i` when `count` heads are fanned along the hump.
    std::pair<Vec2, float> neck(int count, int i) const;

    State state_ = State::Intro;
    float timer_ = 0;
    int heads_ = kHydraStartHeads;
    int fromHeads_ = kHydraStartHeads;
    float headShift_ = 1;
    float sinceAttack_ = 0;
    int attacks_ = 0;
    float wound_ = 0;
    int searHits_ = 0;
    int pendingSevers_ = 0;
    size_t nextSever_ = 0;
};

// Creeps, handles wounds and runs the attack cycle.
void Hydra::update(World& world, float dt) {
    headShift_ = std::min(1.f, headShift_ + dt / kHydraHeadShiftTime);
    if (!tick(world, dt)) return;
    creep(world, dt);
    if (wound_ > 0) {
        wound_ -= dt;
        if (wound_ <= 0) regrow(world);
    }
    if (wound_ <= 0 && pendingSevers_ > 0) sever(world);

    timer_ -= dt;
    sinceAttack_ += dt;
    switch (state_) {
    case State::Intro:
        if (age >= kFirstAttackDelay) enter(State::Idle, 0);
        break;
    case State::Idle:
        if (timer_ <= 0 && attackingHeads() > 0) {
            world.audio().play(Sfx::Warn);
            enter(State::Warn, kHydraWarn);
        }
        break;
    case State::Warn:
        if (timer_ <= 0) {
            if (venomNext()) venom(world);
            else spit(world);
            ++attacks_;
            sinceAttack_ = 0;
            enter(State::Idle, interval());
        }
        break;
    }
}

// Moves slowly toward the hero.
void Hydra::creep(World& world, float dt) {
    Vec2 to = world.player().pos - pos;
    if (length(to) < kHydraStopDistance) return;
    world.moveBody(pos, size, normalized(to) * (kHydraSpeed * pace() * dt), flying);
}

// Each attacking head spits one orb in a fan aimed at the hero.
void Hydra::spit(World& world) {
    int count = attackingHeads();
    if (count <= 0) return;
    Vec2 mouth = pos + kHydraMouth;
    fireFan(world, mouth, aimAtHero(world, mouth), count, kHydraSpread, kHydraOrbSpeed, kVenomGreen);
    world.audio().play(Sfx::Fireball, 0.5f);
}

// Drops a poison pool on the hero and one more nearby per two heads.
void Hydra::venom(World& world) {
    const Rect& walk = world.room().walk;
    Vec2 target = world.player().pos;
    int extra = heads_ / 2;
    for (int i = 0; i <= extra; ++i) {
        Vec2 at = target;
        if (i > 0) at += world.rng().direction() * world.rng().real(kVenomScatterMin, kVenomScatterMax);
        at.x = std::clamp(at.x, walk.left() + kVenomRadius, walk.right() - kVenomRadius);
        at.y = std::clamp(at.y, walk.top() + kVenomRadius, walk.bottom() - kVenomRadius);
        Zone zone;
        zone.kind = Zone::Kind::Poison;
        zone.pos = at;
        zone.radius = kVenomRadius;
        zone.delay = kVenomDelay;
        zone.duration = kVenomDuration;
        world.spawnZone(zone);
    }
    world.audio().play(Sfx::Roar, 0.4f);
}

// Queues one sever for every health threshold passed, in order.
void Hydra::queueSevers() {
    while (nextSever_ < kHydraSeverAt.size() && hp <= maxHp * kHydraSeverAt[nextSever_]) {
        ++nextSever_;
        ++pendingSevers_;
    }
}

// Opens a wound window: one head stops attacking until seared or regrown.
void Hydra::sever(World& world) {
    --pendingSevers_;
    wound_ = kHydraWoundTime;
    searHits_ = 0;
    world.shake(kPhaseShake);
    world.audio().play(Sfx::Roar);
    world.burst(pos + kHydraMouth, kVenomGreen, 26, 120);
    world.banner("A head is severed!", "Sear the wound with Phlegethon's fire");
}

// Seals the wound: one head fewer and bonus damage.
void Hydra::cauterise(World& world) {
    wound_ = 0;
    setHeads(std::max(1, heads_ - 1));
    hp = std::max(0.f, hp - kHydraSearBonus);
    flash = 0.2f;
    if (hp <= 0) dead = true;
    world.audio().play(Sfx::EnemyDie);
    world.burst(pos + kHydraMouth, kOrange, 30, 130);
    world.floatText(pos + Vec2{0, -70}, "Cauterised!", kOrange, 16);
    queueSevers();
}

// The unseared wound sprouts two heads and wasps come to help.
void Hydra::regrow(World& world) {
    wound_ = 0;
    setHeads(std::min(kHydraMaxHeads, heads_ - 1 + kHydraRegrow));
    summon(world, EnemyKind::Bird, kHydraWasps, kVenomGreen);
    announcePhase(world, "Two heads grow back", "The wound was left unseared");
}

// Counts fire hits on an open wound.
bool Hydra::hurt(World& world, float amount, Vec2 knockback, Hit hit) {
    if (!Enemy::hurt(world, amount, knockback, hit)) return false;
    if (wound_ > 0 && hit == Hit::Fire && ++searHits_ >= kHydraSearHits) cauterise(world);
    queueSevers();
    return true;
}

std::pair<Vec2, float> Hydra::neck(int count, int i) const {
    if (count <= 1) return {pos - Vec2{0, kHydraHumpHeight}, 0};
    float t = 2 * static_cast<float>(i) / static_cast<float>(count - 1) - 1;
    float fan = lerp(kHydraMinFan, 1, static_cast<float>(count - 1) / (kHydraMaxHeads - 1));
    Vec2 base = pos + Vec2{t * fan * kHydraHumpHalfWidth, -kHydraHumpHeight + kHydraHumpSag * t * t};
    return {base, t * fan * kHydraMaxLean};
}

// Draws the body, a fanned neck per head that slides into place when the count changes,
// and the open wound with its sear progress.
void Hydra::draw(World& world) const {
    const Theme& theme = world.theme();
    drawBody(world, SpriteId::HydraBody, theme.frameAt(SpriteId::HydraBody, age));

    float shift = headShift_ * headShift_ * (3 - 2 * headShift_);
    bool grew = heads_ > fromHeads_;
    int firstNew = grew ? fromHeads_ - 1 : heads_;
    bool justSpat = attacks_ > 0 && state_ == State::Idle && sinceAttack_ < kHydraSpitHold;
    bool spitting = state_ == State::Warn || justSpat;
    int severed = wound_ > 0 ? heads_ - 1 : -1;
    BodyLook look{.shadow = false};
    Vec2 woundTip = pos + kHydraMouth;

    auto drawHead = [&](int i) {
        auto [base, lean] = neck(heads_, i);
        float grow = 1;
        if (i < firstNew && i < fromHeads_) {
            auto [oldBase, oldLean] = neck(fromHeads_, i);
            base = lerp(oldBase, base, shift);
            lean = lerp(oldLean, lean, shift);
        } else if (i >= firstNew) {
            grow = std::max(shift, kHydraMinGrowth);
        }
        lean += kHydraBobAngle * std::sin(age * kHydraBobRate + kHydraBobPhase * static_cast<float>(i));
        if (i == severed) woundTip = base + fromAngle(lean - kPi / 2) * kHydraStumpHeight;
        look.angleDeg = lean * 180 / kPi;
        look.scale = {1, grow};
        look.offset = base - pos;
        drawBody(world, SpriteId::HydraHead, i == severed ? 2 : spitting ? 1 : 0, look);
    };
    for (int k = 0; k < (heads_ + 1) / 2; ++k) {
        drawHead(k);
        if (heads_ - 1 - k != k) drawHead(heads_ - 1 - k);
    }
    if (wound_ > 0) {
        float pulse = std::sin(age * 10);
        int hits = searHits_;
        world.drawAfterLighting([&world, woundTip, pulse, hits] {
            Gfx& g = world.gfx();
            g.ring(woundTip, 16 + 3 * pulse, 2, kWarnRed);
            for (int i = 0; i < kHydraSearHits; ++i) {
                Vec2 at = woundTip + Vec2{9 * static_cast<float>(i - 1), -24};
                if (i < hits) g.fillCircle(at, 3, kOrange);
                else g.ring(at, 3, 1, kOrange);
            }
        });
    }
    if (state_ == State::Warn) {
        drawWarning(world, 1 - timer_ / kHydraWarn, venomNext() ? kVenomPurple : kVenomGreen);
    }
}

constexpr float kPoseHp = 2200;
constexpr int kPoseXp = 300;
constexpr Vec2 kPoseSize{56, 80};
constexpr float kPoseThrustHold = 0.15f;
constexpr Vec2 kPoseLightOffset{0, -20};
constexpr float kPoseLight = 64;
constexpr Color kPoseLightColor{120, 180, 255, 150};
constexpr Vec2 kPoseHand{0, -25};
constexpr std::array<float, 2> kPosePhaseAt{0.66f, 0.33f};
constexpr float kPoseFadeTime = 0.4f;
constexpr float kPoseTeleportMin = 110;
constexpr float kPoseTeleportMax = 180;
constexpr int kPoseAttacksPerStand = 3;
constexpr float kPoseRest = 0.9f;
constexpr float kPoseRestPhase3 = 0.6f;
constexpr int kTridentShots = 3;
constexpr float kTridentGap = 0.3f;
constexpr float kTridentWarn = 0.45f;
constexpr float kTridentSpeed = 260;
constexpr float kTridentRadius = 6;
constexpr float kTridentTime = kTridentGap * (kTridentShots - 1) + kTridentWarn + 0.15f;
constexpr float kWaveWarn = 1.0f;
constexpr float kWaveSpeed = 110;
constexpr float kWaveGap = 110;
constexpr float kWaveSpacing = 22;
constexpr float kWaveRadius = 6;
constexpr float kWaveCooldown = 7;
constexpr float kStormWarn = 0.5f;
constexpr int kStormStrikes = 6;
constexpr float kStormTime = 2.0f;
constexpr float kStormRadius = 22;
constexpr float kStormDelay = 0.9f;
constexpr float kStormDuration = 0.25f;
constexpr float kStormChancePhase2 = 0.25f;
constexpr float kStormChancePhase3 = 0.4f;
constexpr float kWaveChance = 0.4f;
constexpr int kPoseNymphs = 3;
constexpr Color kStormColor{200, 220, 255, 255};
constexpr Color kNymphPuff{230, 150, 255, 255};

// The sea god: throws trident bolts, sends tidal waves and calls storms, moving to a new spot every few attacks.
class Poseidon final : public Enemy {
public:
    Poseidon(World& world, Vec2 at) : Enemy(areaDef(world.area()).bossName, at) {
        setupBoss(*this, kPoseHp, kPoseXp, kPoseSize, false);
    }

    void update(World& world, float dt) override;
    void draw(World& world) const override;
    void onDeath(World& world) override;

private:
    enum class State { Intro, Rest, Trident, WaveWarn, StormWarn, Storm, FadeOut, FadeIn };
    enum class Attack { Trident, Wave, Storm };

    void enter(State s, float time) {
        state_ = s;
        timer_ = time;
    }
    void enterPhase(World& world, int next);
    void chooseAttack(World& world);
    void trident(World& world);
    void launchWave(World& world);
    void storm(World& world);
    void endAttack(World& world);
    void vanish(World& world);
    // Opacity from the fades, 0 to 1.
    float alpha() const;
    float restTime() const { return phase_ >= 3 ? kPoseRestPhase3 : kPoseRest; }
    // Sprite and frame for the god's current state.
    std::pair<SpriteId, int> pose(const Theme& theme) const;
    // Queues the trident aim lines and the wave warning to draw after lighting.
    void drawTelegraphs(World& world) const;

    State state_ = State::Intro;
    float timer_ = 0;
    int phase_ = 1;
    Attack last_ = Attack::Storm;
    int attacksLeft_ = kPoseAttacksPerStand;
    std::array<Vec2, kTridentShots> aims_{};
    int aimed_ = 0;
    int fired_ = 0;
    Dir waveSide_ = Dir::North;
    float waveGap_ = 0;
    float waveCooldown_ = 0;
    int strikes_ = 0;
};

// Checks phases and runs the attack and teleport cycle.
void Poseidon::update(World& world, float dt) {
    if (!tick(world, dt)) return;
    while (phase_ <= static_cast<int>(kPosePhaseAt.size()) && hp <= maxHp * kPosePhaseAt[phase_ - 1]) {
        enterPhase(world, phase_ + 1);
    }
    waveCooldown_ -= dt;
    timer_ -= dt;
    switch (state_) {
    case State::Intro:
        if (age >= kFirstAttackDelay) chooseAttack(world);
        break;
    case State::Rest:
        if (timer_ <= 0) chooseAttack(world);
        break;
    case State::Trident:
        trident(world);
        break;
    case State::WaveWarn:
        if (timer_ <= 0) launchWave(world);
        break;
    case State::StormWarn:
        if (timer_ <= 0) {
            strikes_ = 0;
            enter(State::Storm, kStormTime);
        }
        break;
    case State::Storm:
        storm(world);
        break;
    case State::FadeOut:
        if (timer_ <= 0) {
            pos = pointInBand(world, size, flying, world.player().pos, kPoseTeleportMin, kPoseTeleportMax);
            enter(State::FadeIn, kPoseFadeTime);
        }
        break;
    case State::FadeIn:
        if (timer_ <= 0) {
            invulnerable = false;
            touchHurts = true;
            attacksLeft_ = kPoseAttacksPerStand;
            enter(State::Rest, restTime());
        }
        break;
    }
}

// Announces a new phase; phase 3 also summons nymphs.
void Poseidon::enterPhase(World& world, int next) {
    phase_ = next;
    if (phase_ == 2) {
        announcePhase(world, "The sea rises", "Poseidon calls the tide");
    } else {
        announcePhase(world, "Poseidon's wrath", "The heavens answer the sea");
        summon(world, EnemyKind::Nephele, kPoseNymphs, kNymphPuff);
    }
}

// Picks the next attack for the current phase and starts its warning.
void Poseidon::chooseAttack(World& world) {
    bool waveReady = phase_ >= 2 && waveCooldown_ <= 0 && last_ != Attack::Wave;
    bool stormReady = phase_ >= 2 && last_ != Attack::Storm;
    float roll = world.rng().real();
    float stormChance = phase_ >= 3 ? kStormChancePhase3 : kStormChancePhase2;
    Attack pick = Attack::Trident;
    if (stormReady && roll < stormChance) pick = Attack::Storm;
    else if (waveReady && roll < stormChance + kWaveChance) pick = Attack::Wave;
    last_ = pick;

    switch (pick) {
    case Attack::Trident:
        aimed_ = fired_ = 0;
        enter(State::Trident, kTridentTime);
        break;
    case Attack::Wave:
        waveSide_ = static_cast<Dir>(world.rng().range(0, 3));
        {
            const Rect& walk = world.room().walk;
            bool alongX = waveSide_ == Dir::North || waveSide_ == Dir::South;
            float lo = (alongX ? walk.left() : walk.top()) + kWaveGap;
            float hi = (alongX ? walk.right() : walk.bottom()) - kWaveGap;
            waveGap_ = world.rng().real(lo, hi);
        }
        world.audio().play(Sfx::Warn);
        world.audio().play(Sfx::Roar, 0.5f);
        enter(State::WaveWarn, kWaveWarn);
        break;
    case Attack::Storm:
        world.audio().play(Sfx::Roar, 0.6f);
        enter(State::StormWarn, kStormWarn);
        break;
    }
}

// Locks each bolt's aim as its warning starts and fires it when the warning ends.
void Poseidon::trident(World& world) {
    float elapsed = kTridentTime - timer_;
    Vec2 hand = pos + kPoseHand;
    while (aimed_ < kTridentShots && elapsed >= kTridentGap * static_cast<float>(aimed_)) {
        Vec2 dir = aimAtHero(world, hand);
        aims_[static_cast<size_t>(aimed_++)] = dir == Vec2{} ? Vec2{0, 1} : dir;
        world.audio().play(Sfx::Warn, 0.5f);
    }
    while (fired_ < kTridentShots && elapsed >= kTridentGap * static_cast<float>(fired_) + kTridentWarn) {
        world.enemyShot(hand, aims_[static_cast<size_t>(fired_++)], kTridentSpeed, ShotLook::Orb, kCyan, 1,
                        kTridentRadius, kBossShotLife);
        world.audio().play(Sfx::Fireball, 0.6f);
    }
    if (timer_ <= 0) endAttack(world);
}

// Sends a wall of orbs from the chosen edge with one gap.
void Poseidon::launchWave(World& world) {
    const Rect& walk = world.room().walk;
    bool alongX = waveSide_ == Dir::North || waveSide_ == Dir::South;
    float start = alongX ? walk.left() : walk.top();
    float extent = alongX ? walk.w : walk.h;
    float across = alongX ? walk.h : walk.w;
    float inset = kWaveRadius + 2;
    Vec2 inward = -toVec(waveSide_);
    float life = across / kWaveSpeed + 0.5f;
    for (float s = start + kWaveSpacing / 2; s < start + extent; s += kWaveSpacing) {
        if (std::abs(s - waveGap_) < kWaveGap / 2) continue;
        Vec2 at;
        switch (waveSide_) {
        case Dir::North: at = {s, walk.top() + inset}; break;
        case Dir::South: at = {s, walk.bottom() - inset}; break;
        case Dir::West: at = {walk.left() + inset, s}; break;
        case Dir::East: at = {walk.right() - inset, s}; break;
        }
        world.enemyShot(at, inward, kWaveSpeed, ShotLook::Orb, kCyan, 1, kWaveRadius, life);
    }
    world.shake(3);
    world.audio().play(Sfx::Thunder, 0.5f);
    waveCooldown_ = kWaveCooldown;
    endAttack(world);
}

// Calls lightning in turn on the hero and at random points.
void Poseidon::storm(World& world) {
    float elapsed = kStormTime - timer_;
    while (strikes_ < kStormStrikes &&
           elapsed >= kStormTime * static_cast<float>(strikes_) / static_cast<float>(kStormStrikes)) {
        Zone zone;
        zone.kind = Zone::Kind::Lightning;
        zone.pos = strikes_ % 2 == 0 ? world.player().pos : world.randomOpenPoint({8, 8}, true);
        zone.radius = kStormRadius;
        zone.delay = kStormDelay;
        zone.duration = kStormDuration;
        world.spawnZone(zone);
        ++strikes_;
    }
    if (timer_ <= 0) endAttack(world);
}

// Rests where he stands, or moves on once his attacks from this spot are spent.
void Poseidon::endAttack(World& world) {
    if (--attacksLeft_ > 0) enter(State::Rest, restTime());
    else vanish(world);
}

// Starts fading out, untouchable until he reappears.
void Poseidon::vanish(World& world) {
    invulnerable = true;
    touchHurts = false;
    world.burst(pos, kCyan, 16, 60);
    enter(State::FadeOut, kPoseFadeTime);
}

float Poseidon::alpha() const {
    switch (state_) {
    case State::FadeOut:
        return std::clamp(timer_ / kPoseFadeTime, 0.f, 1.f);
    case State::FadeIn:
        return std::clamp(1 - timer_ / kPoseFadeTime, 0.f, 1.f);
    default:
        return 1;
    }
}

std::pair<SpriteId, int> Poseidon::pose(const Theme& theme) const {
    switch (state_) {
    case State::Trident: {
        float elapsed = kTridentTime - timer_;
        float sinceFire = elapsed - kTridentGap * static_cast<float>(fired_ - 1) - kTridentWarn;
        bool thrust = fired_ >= kTridentShots || (fired_ > 0 && sinceFire < kPoseThrustHold);
        return {SpriteId::PoseidonCast, thrust ? 1 : 0};
    }
    case State::WaveWarn:
    case State::StormWarn:
    case State::Storm: return {SpriteId::PoseidonStorm, 0};
    default: break;
    }
    return {SpriteId::PoseidonIdle, theme.frameAt(SpriteId::PoseidonIdle, age)};
}

// Draws the god with his fades and light, and the telegraphs of each attack.
void Poseidon::draw(World& world) const {
    drawTelegraphs(world);
    float a = alpha();
    if (a > 0.01f) {
        auto [sprite, frame] = pose(world.theme());
        drawBody(world, sprite, frame, {.alpha = a});
        world.addLight(pos + kPoseLightOffset, kPoseLight, kPoseLightColor.faded(a));
    }
    if (state_ == State::StormWarn) drawWarning(world, 1 - timer_ / kStormWarn, kStormColor);
    if (state_ == State::WaveWarn) drawWarning(world, 1 - timer_ / kWaveWarn, kCyan);
}

void Poseidon::drawTelegraphs(World& world) const {
    const Rect walk = world.room().walk;
    if (state_ == State::Trident) {
        float elapsed = kTridentTime - timer_;
        Vec2 hand = pos + kPoseHand;
        for (int i = fired_; i < aimed_; ++i) {
            float p = std::clamp((elapsed - kTridentGap * static_cast<float>(i)) / kTridentWarn, 0.f, 1.f);
            Vec2 end = rayToEdge(walk, hand, aims_[static_cast<size_t>(i)], {});
            world.drawAfterLighting(
                [&world, hand, end, p] { world.gfx().line(hand, end, kAimLine.faded(0.3f + 0.7f * p), 1 + p); });
        }
    }
    if (state_ == State::WaveWarn) {
        float p = 1 - timer_ / kWaveWarn;
        Color c = kCyan.faded(0.4f + 0.6f * std::abs(std::sin(age * 12)));
        Dir side = waveSide_;
        float gap = waveGap_;
        world.drawAfterLighting([&world, walk, p, c, side, gap] {
            Gfx& gfx = world.gfx();
            bool alongX = side == Dir::North || side == Dir::South;
            float start = alongX ? walk.left() : walk.top();
            float end = alongX ? walk.right() : walk.bottom();
            Vec2 inward = -toVec(side);
            auto point = [&](float s, float depth) {
                Vec2 edge = alongX ? Vec2{s, side == Dir::North ? walk.top() : walk.bottom()}
                                   : Vec2{side == Dir::West ? walk.left() : walk.right(), s};
                return edge + inward * depth;
            };
            for (float depth : {2.f, 4.f, 6.f, 8.f * (1 + p)}) {
                gfx.line(point(start, depth), point(gap - kWaveGap / 2, depth), c);
                gfx.line(point(gap + kWaveGap / 2, depth), point(end, depth), c);
            }
        });
    }
}

// Announces the god's fall.
void Poseidon::onDeath(World& world) { world.banner("Poseidon falls"); }

}  // namespace

// Places the area's boss, and Charybdis beside Scylla, around the arena centre.
void spawnBoss(World& world) {
    Vec2 centre = world.room().bounds.center();
    switch (world.area()) {
    case Area::Hades:
        world.spawnEnemy(std::make_unique<Cerberus>(world, centre + Vec2{0, -60}));
        break;
    case Area::Ocean:
        world.spawnEnemy(std::make_unique<Scylla>(world, centre + Vec2{0, -100}));
        world.spawnEnemy(std::make_unique<Charybdis>(centre + Vec2{0, 60}));
        break;
    case Area::Forest:
        world.spawnEnemy(std::make_unique<Hydra>(world, centre + Vec2{0, -60}));
        break;
    case Area::Olympus:
        world.spawnEnemy(std::make_unique<Poseidon>(world, centre + Vec2{0, -80}));
        break;
    }
}

}  // namespace hh
