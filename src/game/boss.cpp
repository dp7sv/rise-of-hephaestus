#include <algorithm>
#include <array>
#include <cmath>
#include <functional>
#include <memory>
#include <string>
#include <utility>
#include <vector>

#include "game/enemy.h"
#include "game/player.h"
#include "game/world.h"

namespace hh {

namespace {

constexpr std::array<float, kAreaCount> kBossHp{3200, 15000, 19000, 21000, 30000};
constexpr std::array<int, kAreaCount> kBossShotDamage{1, 1, 2, 2, 3};
constexpr std::array<int, kAreaCount> kBossContactDamage{2, 2, 3, 3, 4};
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

// Damage of a boss's shots and zones in the current area.
int bossDamage(const World& world) { return kBossShotDamage[static_cast<size_t>(world.area())]; }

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
             float radius = 4, ShotLook look = ShotLook::Orb) {
    float first = -spread * static_cast<float>(count - 1) / 2;
    for (int i = 0; i < count; ++i) {
        Vec2 d = rotated(dir, first + spread * static_cast<float>(i));
        world.enemyShot(from, d, speed, look, tint, bossDamage(world), radius, kBossShotLife);
    }
}

// Fires `count` orbs evenly around a circle, the first at angle `start`.
void fireRing(World& world, Vec2 from, int count, float start, float speed, Color tint) {
    for (int i = 0; i < count; ++i) {
        float a = start + 2 * kPi * static_cast<float>(i) / static_cast<float>(count);
        world.enemyShot(from, fromAngle(a), speed, ShotLook::Orb, tint, bossDamage(world), 4, kBossShotLife);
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

// Summons regular enemies, ready to fight, at open points away from the hero.
void summon(World& world, EnemyKind kind, int count, Color puff) {
    for (int i = 0; i < count; ++i) {
        Vec2 at = pointAwayFrom(world, kMinionSize, false, world.player().pos, kMinionMinDistance);
        world.burst(at, puff, 14);
        world.spawnEnemy(makeEnemy(kind, at, world, true));
    }
}

// Shake, roar and banner for a boss changing phase.
void announcePhase(World& world, std::string title, std::string subtitle = {}) {
    world.shake(kPhaseShake);
    world.audio().play(Sfx::Roar);
    world.banner(std::move(title), std::move(subtitle));
}

// Fills in the stats every boss shares.
void setupBoss(Enemy& e, const World& world, int xpValue, Vec2 bodySize, bool walker) {
    e.boss = true;
    e.hp = e.maxHp = kBossHp[static_cast<size_t>(world.area())];
    e.xp = xpValue;
    e.size = bodySize;
    e.contactDamage = kBossContactDamage[static_cast<size_t>(world.area())];
    e.flying = !walker;
}

constexpr int kTalosXp = 100;
constexpr Vec2 kTalosSize{60, 60};
constexpr float kTalosHeadHeight = 66;
constexpr Vec2 kTalosEmberOffset{0, -30};
constexpr float kTalosEmberLight = 56;
constexpr Color kTalosEmber{255, 120, 50, 150};
constexpr Color kTalosEnragedTint{255, 175, 165, 255};
constexpr float kTalosEnrageAt = 0.5f;
constexpr float kTalosEnrageSpeed = 1.25f;
constexpr float kTalosArmour = 0.4f;
constexpr float kTalosHeelScale = 2.0f;
constexpr float kTalosArmourBannerAt = 3.0f;
constexpr float kTalosProwlTime = 1.6f;
constexpr float kTalosProwlSpeed = 55;
constexpr float kTalosStopDistance = 30;
constexpr float kTalosThrowWarn = 0.5f;
constexpr float kTalosThrowHold = 0.5f;
constexpr Vec2 kTalosHand{0, -50};
constexpr int kTalosBoulders = 3;
constexpr int kTalosBouldersHot = 5;
constexpr float kBoulderFlight = 0.9f;
constexpr float kBoulderRadius = 26;
constexpr float kBoulderArc = 90;
constexpr float kBoulderRock = 8;
constexpr float kBoulderScatterMin = 70;
constexpr float kBoulderScatterMax = 140;
constexpr float kBoulderShake = 3;
constexpr float kTalosChargeWarn = 0.7f;
constexpr float kTalosChargeSpeed = 420;
constexpr float kTalosChargeTime = 1.2f;
constexpr float kTalosStunTime = 2.2f;
constexpr float kTalosWallShake = 6;
constexpr float kTalosStompRange = 90;
constexpr float kTalosStompPatience = 0.7f;
constexpr float kTalosStompWarn = 0.6f;
constexpr float kTalosStompRecover = 0.5f;
constexpr float kTalosStompRadius = 80;
constexpr float kTalosStompWave = 0.3f;
constexpr float kTalosStompShake = 6;
constexpr float kTalosCallWarn = 0.8f;
constexpr float kTalosCallChance = 0.35f;
constexpr int kTalosCallSummons = 2;
constexpr int kTalosMaxMinions = 4;
constexpr Color kTalosCallColor{255, 190, 90, 255};
constexpr Color kRockDark{95, 80, 70, 255};
constexpr Color kRockLight{160, 140, 120, 255};
constexpr Color kDust{180, 170, 160, 255};

// Bronze giant: armoured against plain blows, lobs boulders at marked rings, stomps a hero who crowds him,
// charges into walls, where his heel lies open, and, running hot, calls automatons.
class Talos final : public Enemy {
public:
    Talos(World& world, Vec2 at) : Enemy(areaDef(world.area()).bossName, at) {
        setupBoss(*this, world, kTalosXp, kTalosSize, true);
    }

    void update(World& world, float dt) override;
    void draw(World& world) const override;
    float damageScale(Hit hit) const override;

private:
    enum class State { Intro, Prowl, ThrowWarn, Throw, ChargeWarn, Charge, Stunned, CallWarn, StompWarn, Stomp };

    struct Boulder {
        Vec2 from, to;
        float age = 0;
    };

    void enter(State s, float time) {
        state_ = s;
        timer_ = time;
    }
    float speedScale() const { return enraged_ ? kTalosEnrageSpeed : 1.f; }
    void prowl(World& world, float dt);
    void chooseAttack(World& world);
    void startStomp(World& world);
    void stomp(World& world);
    void lob(World& world);
    void updateBoulders(World& world, float dt);
    void charge(World& world, float dt);
    void call(World& world);
    void drawBoulders(World& world) const;
    std::pair<SpriteId, int> pose(const Theme& theme) const;

    State state_ = State::Intro;
    float timer_ = 0;
    float close_ = 0;
    float wave_ = 0;
    Vec2 chargeDir_{0, 1};
    std::vector<Boulder> boulders_;
    bool enraged_ = false;
    bool warned_ = false;
};

// Runs the prowl, attack and recovery cycle and the boulders in flight.
void Talos::update(World& world, float dt) {
    wave_ = std::max(0.f, wave_ - dt);
    updateBoulders(world, dt);
    if (!tick(world, dt)) return;
    if (!warned_ && age >= kTalosArmourBannerAt) {
        warned_ = true;
        world.banner("Bronze turns the flame", "Heat it, quench it, break it");
    }
    if (!enraged_ && hp <= maxHp * kTalosEnrageAt) {
        enraged_ = true;
        announcePhase(world, "Talos runs hot", "The ichor in his vein glows");
    }
    timer_ -= dt;
    switch (state_) {
    case State::Intro:
        if (age >= kFirstAttackDelay) enter(State::Prowl, kTalosProwlTime);
        break;
    case State::Prowl:
        prowl(world, dt);
        if (close_ >= kTalosStompPatience) startStomp(world);
        else if (timer_ <= 0) chooseAttack(world);
        break;
    case State::ThrowWarn:
        if (timer_ <= 0) lob(world);
        break;
    case State::ChargeWarn:
        if (timer_ <= 0) {
            world.audio().play(Sfx::Roar, 0.6f);
            enter(State::Charge, kTalosChargeTime);
        }
        break;
    case State::Charge:
        charge(world, dt);
        break;
    case State::StompWarn:
        if (timer_ <= 0) stomp(world);
        break;
    case State::Throw:
    case State::Stunned:
    case State::Stomp:
        if (timer_ <= 0) enter(State::Prowl, kTalosProwlTime);
        break;
    case State::CallWarn:
        if (timer_ <= 0) call(world);
        break;
    }
}

// Walks toward the hero and counts how long they have stood close.
void Talos::prowl(World& world, float dt) {
    Vec2 to = world.player().pos - pos;
    close_ = length(to) < kTalosStompRange ? close_ + dt : 0;
    if (length(to) < kTalosStopDistance) return;
    world.moveBody(pos, size, normalized(to) * (kTalosProwlSpeed * speedScale() * pace() * dt), flying);
}

// Picks the next attack and starts its warning: a stomp when the hero is close.
void Talos::chooseAttack(World& world) {
    if (distance(world.player().pos, pos) < kTalosStompRange) {
        startStomp(world);
    } else if (enraged_ && livingMinions(world, this) < kTalosMaxMinions && world.rng().chance(kTalosCallChance)) {
        world.audio().play(Sfx::Roar, 0.7f);
        enter(State::CallWarn, kTalosCallWarn);
    } else if (world.rng().chance(0.55f)) {
        world.audio().play(Sfx::Warn);
        enter(State::ThrowWarn, kTalosThrowWarn);
    } else {
        Vec2 dir = normalized(world.player().pos - pos);
        chargeDir_ = dir == Vec2{} ? Vec2{0, 1} : dir;
        world.audio().play(Sfx::Warn);
        enter(State::ChargeWarn, kTalosChargeWarn);
    }
}

// Raises a foot to stomp.
void Talos::startStomp(World& world) {
    close_ = 0;
    world.audio().play(Sfx::Warn);
    enter(State::StompWarn, kTalosStompWarn);
}

// Brings the foot down: a shockwave that hurts and throws back a hero in reach.
void Talos::stomp(World& world) {
    wave_ = kTalosStompWave;
    world.shake(kTalosStompShake);
    world.audio().play(Sfx::Thunder, 0.6f);
    world.burst(pos + Vec2{0, size.y / 2}, kDust, 24, 140);
    if (distance(world.player().pos, pos) < kTalosStompRadius) world.bossBlow(contactDamage, pos);
    enter(State::Stomp, kTalosStompRecover);
}

// Lobs a boulder at the hero and the rest at points around them.
void Talos::lob(World& world) {
    const Rect& walk = world.room().walk;
    Vec2 target = world.player().pos;
    int count = enraged_ ? kTalosBouldersHot : kTalosBoulders;
    float turn = world.rng().real(0, 2 * kPi);
    for (int i = 0; i < count; ++i) {
        Vec2 at = target;
        if (i > 0) {
            float a = turn + 2 * kPi * static_cast<float>(i) / static_cast<float>(count - 1);
            at += fromAngle(a) * world.rng().real(kBoulderScatterMin, kBoulderScatterMax);
        }
        at.x = std::clamp(at.x, walk.left() + kBoulderRadius, walk.right() - kBoulderRadius);
        at.y = std::clamp(at.y, walk.top() + kBoulderRadius, walk.bottom() - kBoulderRadius);
        boulders_.push_back({pos + kTalosHand, at});
    }
    world.audio().play(Sfx::Slash, 0.7f);
    enter(State::Throw, kTalosThrowHold);
}

// Flies the boulders and lands those that arrive, hurting a hero inside the ring.
void Talos::updateBoulders(World& world, float dt) {
    Player& hero = world.player();
    for (Boulder& b : boulders_) {
        b.age += dt;
        if (b.age < kBoulderFlight) continue;
        world.shake(kBoulderShake);
        world.audio().play(Sfx::Thunder, 0.35f);
        world.burst(b.to, kRockLight, 14, 110);
        if (distance(hero.pos, b.to) <= kBoulderRadius) world.damagePlayer(bossDamage(world), b.to);
    }
    std::erase_if(boulders_, [](const Boulder& b) { return b.age >= kBoulderFlight; });
}

// Dashes along the locked line; a wall stuns.
void Talos::charge(World& world, float dt) {
    MoveResult r = world.moveBody(pos, size, chargeDir_ * (kTalosChargeSpeed * speedScale() * pace() * dt), flying);
    if (r.hitX || r.hitY) {
        world.shake(kTalosWallShake);
        world.audio().play(Sfx::Thunder, 0.5f);
        world.burst(pos + chargeDir_ * (size.x / 2), kDust, 20, 110);
        world.floatText(pos + Vec2{0, -60}, "Heel exposed!", Color{255, 230, 120, 255});
        enter(State::Stunned, kTalosStunTime);
    } else if (timer_ <= 0) {
        enter(State::Prowl, kTalosProwlTime);
    }
}

// Calls automatons to the giant's side.
void Talos::call(World& world) {
    int room = kTalosMaxMinions - livingMinions(world, this);
    summon(world, EnemyKind::Automaton, std::min(kTalosCallSummons, room), kTalosCallColor);
    enter(State::Prowl, kTalosProwlTime);
}

// Bronze turns flames and plain blows; shock, brittleness and shatters get through, and the heel takes double.
float Talos::damageScale(Hit hit) const {
    if (state_ == State::Stunned) return kTalosHeelScale;
    if (brittle > 0 || hit == Hit::Shock || hit == Hit::Shatter) return 1;
    return kTalosArmour;
}

// Sprite and frame for the giant's current state.
std::pair<SpriteId, int> Talos::pose(const Theme& theme) const {
    switch (state_) {
    case State::ThrowWarn:
    case State::StompWarn: return {SpriteId::TalosThrow, 0};
    case State::Throw: return {SpriteId::TalosThrow, 1};
    case State::ChargeWarn:
    case State::Stomp: return {SpriteId::TalosCharge, 0};
    case State::Charge: return {SpriteId::TalosCharge, theme.frameAt(SpriteId::TalosCharge, age)};
    case State::Stunned: return {SpriteId::TalosStunned, theme.frameAt(SpriteId::TalosStunned, age)};
    case State::CallWarn: return {SpriteId::TalosCall, 0};
    case State::Intro:
    case State::Prowl: break;
    }
    return {SpriteId::TalosIdle, theme.frameAt(SpriteId::TalosIdle, age)};
}

// Draws each boulder's landing ring, its shadow and the rock on its arc.
void Talos::drawBoulders(World& world) const {
    for (const Boulder& b : boulders_) {
        float t = std::clamp(b.age / kBoulderFlight, 0.f, 1.f);
        Vec2 ground = lerp(b.from, b.to, t);
        Vec2 rock = ground - Vec2{0, kBoulderArc * 4 * t * (1 - t)};
        Vec2 to = b.to;
        world.drawShadow(ground, kBoulderRock * 2 * (0.5f + 0.5f * t), 0.4f + 0.6f * t);
        world.drawAfterLighting([&world, to, rock, t] {
            Gfx& g = world.gfx();
            g.fillCircle(to, kBoulderRadius, kWarnRed.faded(0.1f + 0.2f * t));
            g.ring(to, kBoulderRadius, 1.5f, kWarnRed.faded(0.6f));
            g.ring(to, kBoulderRadius * t, 2, kWarnRed.faded(0.5f + 0.5f * t));
            g.fillCircle(rock, kBoulderRock, kRockDark);
            g.fillCircle(rock - Vec2{2, 2}, kBoulderRock * 0.55f, kRockLight);
        });
    }
}

// Draws the giant, his molten glow, warnings, stomp wave, boulders and stun stars.
void Talos::draw(World& world) const {
    if (state_ == State::ChargeWarn) {
        Vec2 from = pos, end = rayToEdge(world.room().walk, pos, chargeDir_, size / 2);
        float p = 1 - timer_ / kTalosChargeWarn;
        float half = size.x / 2;
        world.drawAfterLighting(
            [&world, from, end, half, p] { drawLane(world.gfx(), from, end, half, kWarnRed.faded(0.4f + 0.6f * p)); });
    }
    if (state_ == State::StompWarn || wave_ > 0) {
        Vec2 at = pos;
        bool warning = state_ == State::StompWarn;
        float p = warning ? 1 - timer_ / kTalosStompWarn : 1 - wave_ / kTalosStompWave;
        world.drawAfterLighting([&world, at, warning, p] {
            Gfx& g = world.gfx();
            if (warning) {
                g.fillCircle(at, kTalosStompRadius, kWarnRed.faded(0.08f + 0.15f * p));
                g.ring(at, kTalosStompRadius, 2, kWarnRed.faded(0.5f + 0.5f * p));
            } else {
                g.ring(at, kTalosStompRadius * (0.4f + 0.6f * p), 4, kDust.faded(1 - p));
                g.ring(at, kTalosStompRadius * (0.3f + 0.6f * p), 2, kOrange.faded(1 - p));
            }
        });
    }
    auto [sprite, frame] = pose(world.theme());
    drawBody(world, sprite, frame, {.tint = enraged_ ? kTalosEnragedTint : Color{}});
    world.addLight(pos + kTalosEmberOffset, kTalosEmberLight, kTalosEmber);
    drawBoulders(world);

    switch (state_) {
    case State::ThrowWarn:
        drawWarning(world, 1 - timer_ / kTalosThrowWarn, kOrange);
        break;
    case State::ChargeWarn:
        drawWarning(world, 1 - timer_ / kTalosChargeWarn, kWarnRed);
        break;
    case State::StompWarn:
        drawWarning(world, 1 - timer_ / kTalosStompWarn, kWarnRed);
        break;
    case State::CallWarn:
        drawWarning(world, 1 - timer_ / kTalosCallWarn, kTalosCallColor);
        break;
    case State::Stunned: {
        Vec2 head = pos - Vec2{0, kTalosHeadHeight};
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

constexpr int kKetosXp = 60;
constexpr Vec2 kKetosSize{60, 80};
constexpr float kKetosRippleRise = 8;
constexpr float kKetosEnrageAt = 0.5f;
constexpr float kKetosQuick = 0.8f;
constexpr float kKetosRiseTime = 0.5f;
constexpr float kKetosSinkTime = 0.5f;
constexpr float kKetosUnderTime = 1.0f;
constexpr float kKetosLingerTime = 0.4f;
constexpr float kKetosSurfaceMin = 100;
constexpr float kKetosSurfaceMax = 170;
constexpr int kKetosAttacksPerSurface = 3;
constexpr float kKetosWarn = 0.6f;
constexpr int kKetosBursts = 3;
constexpr float kKetosBurstGap = 0.4f;
constexpr int kKetosBurstOrbs = 3;
constexpr float kKetosBurstSpread = deg(10);
constexpr float kKetosBurstSpeed = 170;
constexpr int kKetosSpiralOrbs = 16;
constexpr float kKetosSpiralTime = 1.6f;
constexpr float kKetosSpiralTurn = deg(27);
constexpr float kKetosSpiralSpeed = 115;
constexpr Color kKetosSpiralColor{170, 140, 255, 255};

constexpr Vec2 kWhirlSize{60, 60};
constexpr float kWhirlHp = 1;
constexpr int kWhirlContactDamage = 1;
constexpr float kWhirlEndInset = 140;
constexpr float kWhirlPullRadius = 440;
constexpr float kWhirlPullEdge = 25;
constexpr float kWhirlPullCentre = 110;
constexpr float kWhirlSpinUp = 1.5f;
constexpr float kWhirlActive = 7.0f;
constexpr float kWhirlSpitWarn = 0.8f;
constexpr float kWhirlRest = kWhirlSpinUp + kWhirlActive + kWhirlSpitWarn;
constexpr float kWhirlRestSpin = 0.3f;
constexpr float kWhirlActiveSpin = 1.6f;
constexpr float kWhirlRestAlpha = 0.3f;
constexpr int kWhirlSpitOrbs = 10;
constexpr float kWhirlSpitSpeed = 90;
constexpr Color kWhirlColor{120, 200, 255, 255};

// Sea monster that surfaces near the hero, attacks a few times, and dives again.
class Ketos final : public Enemy {
public:
    Ketos(World& world, Vec2 at) : Enemy(areaDef(world.area()).bossName, at) {
        setupBoss(*this, world, kKetosXp, kKetosSize, false);
        invulnerable = true;
        touchHurts = false;
        timer_ = kKetosUnderTime;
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
    float quick() const { return enraged_ ? kKetosQuick : 1.f; }
    float spiralTime() const { return kKetosSpiralTime * quick(); }
    // How far out of the water it is, 0 to 1.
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
void Ketos::update(World& world, float dt) {
    if (!tick(world, dt)) return;
    if (!enraged_ && hp <= maxHp * kKetosEnrageAt) {
        enraged_ = true;
        announcePhase(world, "Ketos rages", "The tide quickens");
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
            enter(State::Warn, kKetosWarn * quick());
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
                enter(State::Warn, kKetosWarn * quick());
            } else {
                touchHurts = false;
                enter(State::Sinking, kKetosSinkTime * quick());
            }
        }
        break;
    case State::Sinking:
        if (timer_ <= 0) dive(world);
        break;
    }
}

float Ketos::emerge() const {
    switch (state_) {
    case State::Under:
        return 0;
    case State::Rising:
        return std::clamp(1 - timer_ / (kKetosRiseTime * quick()), 0.f, 1.f);
    case State::Sinking:
        return std::clamp(timer_ / (kKetosSinkTime * quick()), 0.f, 1.f);
    default:
        return 1;
    }
}

// Goes under and moves to the next surfacing spot.
void Ketos::dive(World& world) {
    invulnerable = true;
    touchHurts = false;
    pos = pointInBand(world, size, flying, world.player().pos, kKetosSurfaceMin, kKetosSurfaceMax);
    enter(State::Under, kKetosUnderTime * quick());
}

// Starts rising, moving first if the hero has come too close to the ripples.
void Ketos::rise(World& world) {
    if (distance(pos, world.player().pos) < kKetosSurfaceMin) {
        pos = pointInBand(world, size, flying, world.player().pos, kKetosSurfaceMin, kKetosSurfaceMax);
    }
    attacksLeft_ = kKetosAttacksPerSurface;
    invulnerable = false;
    world.audio().play(Sfx::Roar, 0.4f);
    enter(State::Rising, kKetosRiseTime * quick());
}

// Begins the attack whose turn it is.
void Ketos::startAttack(World& world) {
    if (nextSpiral_) {
        shotsLeft_ = kKetosSpiralOrbs;
        spiralAngle_ = angleOf(aimAtHero(world, pos));
        enter(State::Spiral, 0);
    } else {
        shotsLeft_ = kKetosBursts;
        enter(State::Burst, 0);
    }
    nextSpiral_ = !nextSpiral_;
}

// Fires one aimed burst of three.
void Ketos::burst(World& world) {
    Vec2 mouth = pos + Vec2{0, -30};
    fireFan(world, mouth, aimAtHero(world, mouth), kKetosBurstOrbs, kKetosBurstSpread, kKetosBurstSpeed,
            kCyan);
    world.audio().play(Sfx::Fireball, 0.5f);
    if (--shotsLeft_ > 0) enter(State::Burst, kKetosBurstGap * quick());
    else enter(State::Linger, kKetosLingerTime);
}

// Fires the next orb of the spiral.
void Ketos::spiral(World& world) {
    world.enemyShot(pos, fromAngle(spiralAngle_), kKetosSpiralSpeed, ShotLook::Orb, kKetosSpiralColor, bossDamage(world),
                    4, kBossShotLife);
    spiralAngle_ += kKetosSpiralTurn;
    if (--shotsLeft_ > 0) enter(State::Spiral, spiralTime() / kKetosSpiralOrbs);
    else enter(State::Linger, kKetosLingerTime);
}

// Takes the whirlpools down with it.
void Ketos::onDeath(World& world) {
    for (auto& e : world.room().enemies) {
        if (e.get() != this && e->name == "Whirlpool") e->dead = true;
    }
}

// Draws ripples while under and, while rising or sinking, the frame from its top down to a cut on the waterline.
void Ketos::draw(World& world) const {
    const Theme& theme = world.theme();
    Vec2 water = pos + Vec2{0, size.y / 2};
    float e = emerge();
    if (e < 1) {
        Vec2 ripples = water - Vec2{0, kKetosRippleRise};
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
    SpriteId id = attacking ? SpriteId::KetosAttack : SpriteId::KetosIdle;
    int frame = attacking ? (state_ == State::Warn ? 0 : 1) : theme.frameAt(id, age);
    const SpriteInfo& info = theme.info(id);
    Sprite sprite = theme.frame(id, frame);
    float full = info.first.h;
    float shown = full * e;
    sprite.src.h *= e;
    Vec2 topLeft{std::round(water.x - info.anchor.x), std::round(water.y - info.anchor.y + full - shown)};
    drawBodyRegion(world, sprite, {topLeft.x, topLeft.y, info.first.w, shown}, {.alpha = 0.35f + 0.65f * e});

    if (state_ == State::Warn) {
        drawWarning(world, 1 - timer_ / (kKetosWarn * quick()), nextSpiral_ ? kKetosSpiralColor : kCyan);
    }
}

// One of two fixed whirlpools that take turns: it spins up, drags the hero in, spits a ring of orbs and rests
// while the other has its turn. Resting, it is faint and harmless.
class Whirlpool final : public Enemy {
public:
    Whirlpool(Vec2 at, bool first) : Enemy("Whirlpool", at) {
        size = kWhirlSize;
        hp = maxHp = kWhirlHp;
        xp = 0;
        contactDamage = kWhirlContactDamage;
        invulnerable = true;
        flat = true;
        blocksClear = false;
        if (first) enter(State::SpinUp, kWhirlSpinUp + kFirstAttackDelay);
        else enter(State::Rest, kWhirlRest + kFirstAttackDelay);
    }

    void update(World& world, float dt) override;
    void draw(World& world) const override;

private:
    enum class State { Rest, SpinUp, Active, SpitWarn };

    void enter(State s, float time) {
        state_ = s;
        timer_ = time;
        touchHurts = s == State::Active || s == State::SpitWarn;
    }
    void pull(World& world);
    // How strongly it turns, 0 resting to 1 active.
    float strength() const;

    State state_ = State::Rest;
    float timer_ = 0;
    float spin_ = 0;
};

// Runs the turn cycle and pulls the hero while active.
void Whirlpool::update(World& world, float dt) {
    spin_ += dt * lerp(kWhirlRestSpin, kWhirlActiveSpin, strength());
    if (!tick(world, dt)) return;
    if (touchHurts) pull(world);
    timer_ -= dt;
    if (timer_ > 0) return;
    switch (state_) {
    case State::Rest:
        world.audio().play(Sfx::Warn, 0.5f);
        enter(State::SpinUp, kWhirlSpinUp);
        break;
    case State::SpinUp:
        enter(State::Active, kWhirlActive);
        break;
    case State::Active:
        world.audio().play(Sfx::Warn);
        enter(State::SpitWarn, kWhirlSpitWarn);
        break;
    case State::SpitWarn:
        fireRing(world, pos, kWhirlSpitOrbs, world.rng().real(0, 2 * kPi), kWhirlSpitSpeed, kWhirlColor);
        world.audio().play(Sfx::Fireball, 0.6f);
        enter(State::Rest, kWhirlRest);
        break;
    }
}

float Whirlpool::strength() const {
    switch (state_) {
    case State::Rest: return 0;
    case State::SpinUp: return std::clamp(1 - timer_ / kWhirlSpinUp, 0.f, 1.f);
    default: return 1;
    }
}

// Drags the hero toward the centre, gently at the edge of its reach and hard near the middle.
void Whirlpool::pull(World& world) {
    Player& hero = world.player();
    if (hero.dead()) return;
    Vec2 to = pos - hero.pos;
    float d = length(to);
    if (d >= kWhirlPullRadius || d < 1) return;
    hero.push(to / d * lerp(kWhirlPullCentre, kWhirlPullEdge, d / kWhirlPullRadius));
}

// Draws the whirlpool, faint and slow at rest, with its reach and inward rings once it turns.
void Whirlpool::draw(World& world) const {
    float s = strength();
    float alpha = lerp(kWhirlRestAlpha, 1, s);
    drawBody(world, SpriteId::WhirlpoolSpin, world.theme().frameAt(SpriteId::WhirlpoolSpin, spin_),
             {.alpha = alpha, .shadow = false});
    if (s <= 0) return;
    Vec2 at = pos;
    float phase = spin_;
    float warn = state_ == State::SpitWarn ? 1 - timer_ / kWhirlSpitWarn : -1;
    world.drawAfterLighting([&world, at, s, phase, warn] {
        Gfx& gfx = world.gfx();
        gfx.ring(at, kWhirlPullRadius, 1.5f, kWhirlColor.faded(0.25f * s));
        for (int k = 0; k < 3; ++k) {
            float t = fract(phase + static_cast<float>(k) / 3);
            float r = lerp(kWhirlPullRadius * 0.85f, kWhirlSize.x / 2, t);
            gfx.ring(at, r, 2, kWhirlColor.faded(s * (0.2f + 0.5f * t)));
        }
        if (warn >= 0) gfx.ring(at, kWhirlSize.x / 2 + 30 * warn, 3, kWarnRed.faded(0.4f + 0.6f * warn));
    });
}

constexpr int kTyphonXp = 200;
constexpr Vec2 kTyphonSize{110, 60};
constexpr Vec2 kTyphonMouth{0, -45};
constexpr float kTyphonHumpHeight = 30;
constexpr float kTyphonHumpHalfWidth = 36;
constexpr float kTyphonHumpSag = 8;
constexpr float kTyphonMaxLean = deg(55);
constexpr float kTyphonMinFan = 0.5f;
constexpr float kTyphonBobRate = 2.6f;
constexpr float kTyphonBobPhase = 1.9f;
constexpr float kTyphonBobAngle = deg(3);
constexpr float kTyphonStumpHeight = 32;
constexpr float kTyphonSpitHold = 0.2f;
constexpr float kTyphonHeadShiftTime = 0.45f;
constexpr float kTyphonMinGrowth = 0.05f;
constexpr int kTyphonStartHeads = 3;
constexpr int kTyphonMaxHeads = 7;
constexpr float kTyphonInterval = 2.2f;
constexpr float kTyphonFastInterval = 1.6f;
constexpr int kTyphonFastHeads = 5;
constexpr float kTyphonWarn = 0.5f;
constexpr float kTyphonSpread = deg(14);
constexpr float kTyphonOrbSpeed = 140;
constexpr int kTyphonVenomEvery = 3;
constexpr float kVenomRadius = 30;
constexpr float kVenomDelay = 0.6f;
constexpr float kVenomDuration = 4.5f;
constexpr float kVenomScatterMin = 45;
constexpr float kVenomScatterMax = 95;
constexpr float kTyphonWoundTime = 3.5f;
constexpr int kTyphonSearHits = 3;
constexpr float kTyphonSearBonus = 0.02f;
constexpr int kTyphonRegrow = 2;
constexpr int kTyphonWisps = 2;
constexpr std::array<float, 4> kTyphonSeverAt{0.8f, 0.6f, 0.4f, 0.2f};
constexpr float kBreathBaseChance = 0.1f;
constexpr float kBreathChancePerHead = 0.06f;
constexpr float kBreathWarn = 0.8f;
constexpr float kBreathTime = 1.6f;
constexpr float kBreathHalfWidth = deg(25);
constexpr float kBreathSweep = deg(120);
constexpr float kBreathReach = 260;
constexpr int kBreathEmbers = 2;
constexpr Color kBreathCore{255, 220, 120, 220};
constexpr Color kBreathEdge{255, 90, 30, 60};
constexpr Color kVenomPurple{190, 90, 220, 255};

// Typhon, the many-headed monster pinned under Etna: never moves, spits fans and venom pools and sweeps a cone
// of fire across the room; severed heads must be seared or they double.
class Typhon final : public Enemy {
public:
    Typhon(World& world, Vec2 at) : Enemy(areaDef(world.area()).bossName, at) {
        setupBoss(*this, world, kTyphonXp, kTyphonSize, true);
    }

    void update(World& world, float dt) override;
    void draw(World& world) const override;
    bool hurt(World& world, float amount, Vec2 knockback, Hit hit) override;

private:
    enum class State { Intro, Idle, Warn, BreathWarn, Breath };

    void enter(State s, float time) {
        state_ = s;
        timer_ = time;
    }
    float interval() const { return heads_ >= kTyphonFastHeads ? kTyphonFastInterval : kTyphonInterval; }
    int attackingHeads() const { return heads_ - (wound_ > 0 ? 1 : 0); }
    bool venomNext() const { return attacks_ % kTyphonVenomEvery == kTyphonVenomEvery - 1; }
    void chooseAttack(World& world);
    void breathe(World& world);
    // Direction of the breath cone now.
    float breathAngle() const;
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
    void drawBreath(World& world) const;
    // Base and lean of neck `i` when `count` heads are fanned along the hump.
    std::pair<Vec2, float> neck(int count, int i) const;

    State state_ = State::Intro;
    float timer_ = 0;
    int heads_ = kTyphonStartHeads;
    int fromHeads_ = kTyphonStartHeads;
    float headShift_ = 1;
    float sinceAttack_ = 0;
    int attacks_ = 0;
    float wound_ = 0;
    int searHits_ = 0;
    int pendingSevers_ = 0;
    size_t nextSever_ = 0;
    float breathStart_ = 0;
    float breathTurn_ = 1;
    bool breathed_ = false;
};

// Creeps, handles wounds and runs the attack cycle.
void Typhon::update(World& world, float dt) {
    headShift_ = std::min(1.f, headShift_ + dt / kTyphonHeadShiftTime);
    if (!tick(world, dt)) return;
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
        if (timer_ <= 0 && attackingHeads() > 0) chooseAttack(world);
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
    case State::BreathWarn:
        if (timer_ <= 0) {
            world.audio().play(Sfx::Fireball);
            world.audio().play(Sfx::Roar, 0.5f);
            enter(State::Breath, kBreathTime);
        }
        break;
    case State::Breath:
        breathe(world);
        if (timer_ <= 0) {
            sinceAttack_ = 0;
            enter(State::Idle, interval());
        }
        break;
    }
}

// Starts the next attack's warning: venom on its turn, otherwise a breath sweep, likelier with more heads,
// or a fan of spit.
void Typhon::chooseAttack(World& world) {
    float breathChance = kBreathBaseChance + kBreathChancePerHead * static_cast<float>(attackingHeads());
    bool breath = !venomNext() && !breathed_ && world.rng().chance(breathChance);
    breathed_ = breath;
    world.audio().play(Sfx::Warn);
    if (!breath) {
        enter(State::Warn, kTyphonWarn);
        return;
    }
    breathTurn_ = world.rng().chance(0.5f) ? 1.f : -1.f;
    breathStart_ = angleOf(aimAtHero(world, pos + kTyphonMouth)) - breathTurn_ * kBreathSweep / 2;
    enter(State::BreathWarn, kBreathWarn);
}

float Typhon::breathAngle() const {
    float t = state_ == State::Breath ? 1 - timer_ / kBreathTime : 0;
    return breathStart_ + breathTurn_ * kBreathSweep * std::clamp(t, 0.f, 1.f);
}

// Burns a hero inside the cone and throws embers along it.
void Typhon::breathe(World& world) {
    Vec2 mouth = pos + kTyphonMouth;
    float a = breathAngle();
    for (int i = 0; i < kBreathEmbers; ++i) {
        Vec2 at = mouth + fromAngle(a + world.rng().real(-kBreathHalfWidth, kBreathHalfWidth)) *
                              world.rng().real(20, kBreathReach);
        world.burst(at, kOrange, 1, 40);
    }
    Player& hero = world.player();
    Vec2 rel = hero.center() - mouth;
    float d = length(rel);
    float slack = hero.body().w / 2 / std::max(d, 1.f);
    if (d < kBreathReach && std::abs(std::remainder(angleOf(rel) - a, 2 * kPi)) < kBreathHalfWidth + slack) {
        world.damagePlayer(bossDamage(world), mouth);
    }
}

// Each attacking head spits one orb in a fan aimed at the hero.
void Typhon::spit(World& world) {
    int count = attackingHeads();
    if (count <= 0) return;
    Vec2 mouth = pos + kTyphonMouth;
    fireFan(world, mouth, aimAtHero(world, mouth), count, kTyphonSpread, kTyphonOrbSpeed, kVenomGreen);
    world.audio().play(Sfx::Fireball, 0.5f);
}

// Drops a poison pool on the hero and one more nearby per two heads.
void Typhon::venom(World& world) {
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
        zone.damage = bossDamage(world);
        world.spawnZone(zone);
    }
    world.audio().play(Sfx::Roar, 0.4f);
}

// Queues one sever for every health threshold passed, in order.
void Typhon::queueSevers() {
    while (nextSever_ < kTyphonSeverAt.size() && hp <= maxHp * kTyphonSeverAt[nextSever_]) {
        ++nextSever_;
        ++pendingSevers_;
    }
}

// Opens a wound window: one head stops attacking until seared or regrown.
void Typhon::sever(World& world) {
    --pendingSevers_;
    wound_ = kTyphonWoundTime;
    searHits_ = 0;
    world.shake(kPhaseShake);
    world.audio().play(Sfx::Roar);
    world.burst(pos + kTyphonMouth, kVenomGreen, 26, 120);
    world.banner("A head is severed!", "Sear the wound with Forge fire");
}

// Seals the wound: one head fewer and bonus damage.
void Typhon::cauterise(World& world) {
    wound_ = 0;
    setHeads(std::max(1, heads_ - 1));
    hp = std::max(0.f, hp - kTyphonSearBonus * maxHp);
    flash = 0.2f;
    if (hp <= 0) dead = true;
    world.audio().play(Sfx::EnemyDie);
    world.burst(pos + kTyphonMouth, kOrange, 30, 130);
    world.floatText(pos + Vec2{0, -70}, "Cauterised!", kOrange, 16);
    queueSevers();
}

// The unseared wound sprouts two heads and wisps come to help.
void Typhon::regrow(World& world) {
    wound_ = 0;
    setHeads(std::min(kTyphonMaxHeads, heads_ - 1 + kTyphonRegrow));
    summon(world, EnemyKind::Wisp, kTyphonWisps, kVenomGreen);
    announcePhase(world, "Two heads grow back", "The wound was left unseared");
}

// Counts fire hits on an open wound.
bool Typhon::hurt(World& world, float amount, Vec2 knockback, Hit hit) {
    if (!Enemy::hurt(world, amount, knockback, hit)) return false;
    if (wound_ > 0 && hit == Hit::Fire && ++searHits_ >= kTyphonSearHits) cauterise(world);
    queueSevers();
    return true;
}

std::pair<Vec2, float> Typhon::neck(int count, int i) const {
    if (count <= 1) return {pos - Vec2{0, kTyphonHumpHeight}, 0};
    float t = 2 * static_cast<float>(i) / static_cast<float>(count - 1) - 1;
    float fan = lerp(kTyphonMinFan, 1, static_cast<float>(count - 1) / (kTyphonMaxHeads - 1));
    Vec2 base = pos + Vec2{t * fan * kTyphonHumpHalfWidth, -kTyphonHumpHeight + kTyphonHumpSag * t * t};
    return {base, t * fan * kTyphonMaxLean};
}

// Draws the body, a fanned neck per head that slides into place when the count changes,
// and the open wound with its sear progress.
void Typhon::draw(World& world) const {
    const Theme& theme = world.theme();
    drawBody(world, SpriteId::TyphonBody, theme.frameAt(SpriteId::TyphonBody, age));

    float shift = headShift_ * headShift_ * (3 - 2 * headShift_);
    bool grew = heads_ > fromHeads_;
    int firstNew = grew ? fromHeads_ - 1 : heads_;
    bool justSpat = attacks_ > 0 && state_ == State::Idle && sinceAttack_ < kTyphonSpitHold;
    bool spitting = state_ == State::Warn || state_ == State::BreathWarn || state_ == State::Breath || justSpat;
    int severed = wound_ > 0 ? heads_ - 1 : -1;
    BodyLook look{.shadow = false};
    Vec2 woundTip = pos + kTyphonMouth;

    auto drawHead = [&](int i) {
        auto [base, lean] = neck(heads_, i);
        float grow = 1;
        if (i < firstNew && i < fromHeads_) {
            auto [oldBase, oldLean] = neck(fromHeads_, i);
            base = lerp(oldBase, base, shift);
            lean = lerp(oldLean, lean, shift);
        } else if (i >= firstNew) {
            grow = std::max(shift, kTyphonMinGrowth);
        }
        lean += kTyphonBobAngle * std::sin(age * kTyphonBobRate + kTyphonBobPhase * static_cast<float>(i));
        if (i == severed) woundTip = base + fromAngle(lean - kPi / 2) * kTyphonStumpHeight;
        look.angleDeg = lean * 180 / kPi;
        look.scale = {1, grow};
        look.offset = base - pos;
        drawBody(world, SpriteId::TyphonHead, i == severed ? 2 : spitting ? 1 : 0, look);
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
            for (int i = 0; i < kTyphonSearHits; ++i) {
                Vec2 at = woundTip + Vec2{9 * static_cast<float>(i - 1), -24};
                if (i < hits) g.fillCircle(at, 3, kOrange);
                else g.ring(at, 3, 1, kOrange);
            }
        });
    }
    if (state_ == State::Warn) {
        drawWarning(world, 1 - timer_ / kTyphonWarn, venomNext() ? kVenomPurple : kVenomGreen);
    }
    if (state_ == State::BreathWarn || state_ == State::Breath) drawBreath(world);
}

// Draws the breath: while warning, the sweep's whole path faintly and the cone where it starts; then the fire.
void Typhon::drawBreath(World& world) const {
    Vec2 mouth = pos + kTyphonMouth;
    float a = breathAngle();
    float lo = std::min(breathStart_, breathStart_ + breathTurn_ * kBreathSweep) - kBreathHalfWidth;
    float hi = std::max(breathStart_, breathStart_ + breathTurn_ * kBreathSweep) + kBreathHalfWidth;
    if (state_ == State::BreathWarn) {
        float p = 1 - timer_ / kBreathWarn;
        float pulse = 0.5f + 0.5f * std::abs(std::sin(age * 12));
        drawWarning(world, p, kOrange);
        world.drawAfterLighting([&world, mouth, a, lo, hi, p, pulse] {
            Gfx& g = world.gfx();
            g.arc(mouth, 0, kBreathReach, lo, hi, kWarnRed.faded(0.04f + 0.08f * p), kWarnRed.faded(0.02f));
            g.arc(mouth, 0, kBreathReach, a - kBreathHalfWidth, a + kBreathHalfWidth, kWarnRed.faded(0.15f * pulse),
                  kWarnRed.faded(0.35f * pulse));
            for (float edge : {lo, hi, a - kBreathHalfWidth, a + kBreathHalfWidth}) {
                g.line(mouth, mouth + fromAngle(edge) * kBreathReach, kWarnRed.faded(0.4f + 0.5f * p));
            }
        });
        return;
    }
    world.addLight(mouth + fromAngle(a) * kBreathReach / 2, kBreathReach / 2, kOrange);
    world.drawAfterLighting([&world, mouth, a] {
        Gfx& g = world.gfx();
        g.arc(mouth, 0, kBreathReach, a - kBreathHalfWidth, a + kBreathHalfWidth, kBreathCore, kBreathEdge);
        g.arc(mouth, 0, kBreathReach * 0.7f, a - kBreathHalfWidth / 2, a + kBreathHalfWidth / 2, kBreathCore,
              kOrange.faded(0.3f));
    });
}

constexpr int kAresXp = 240;
constexpr Vec2 kAresSize{48, 76};
constexpr Vec2 kAresHand{0, -20};
constexpr std::array<float, 2> kAresPhaseAt{0.66f, 0.33f};
constexpr float kAresWalkSpeed = 72;
constexpr float kAresWalkSpeedFast = 90;
constexpr float kAresStopDistance = 44;
constexpr float kAresStride = 1.0f;
constexpr float kAresStrideFast = 0.7f;
constexpr float kAresThrustRange = 120;
constexpr float kAresRushRange = 280;
constexpr float kAresThrustWarn = 0.55f;
constexpr float kAresThrustTime = 0.15f;
constexpr float kAresThrustReach = 120;
constexpr float kAresThrustHalfWidth = 14;
constexpr float kAresThrustLunge = 260;
constexpr float kAresRushWarn = 0.7f;
constexpr float kAresRushSpeed = 380;
constexpr float kAresRushTime = 1.3f;
constexpr float kAresOpenTime = 0.9f;
constexpr float kAresWallOpenTime = 1.4f;
constexpr float kAresOpenDamage = 1.5f;
constexpr float kAresWallShake = 6;
constexpr float kAresThrowWarn = 0.6f;
constexpr float kAresThrowHold = 0.3f;
constexpr int kAresSpears = 3;
constexpr int kAresSpearsFast = 5;
constexpr float kAresSpearSpread = deg(13);
constexpr float kAresSpearSpeed = 240;
constexpr float kAresSpearRadius = 5;
constexpr float kAresCallWarn = 0.8f;
constexpr float kAresCallChance = 0.3f;
constexpr int kAresCallSummons = 2;
constexpr int kAresMaxMinions = 4;
constexpr float kAresLight = 48;
constexpr Color kAresLightColor{255, 90, 60, 120};
constexpr Color kAresSpearTint{255, 255, 255, 255};
constexpr Color kAresCallColor{200, 60, 50, 255};
constexpr Color kAresEnragedTint{255, 190, 180, 255};

// God of war on foot: walks the hero down and, all telegraphed, thrusts his spear along a lane, rushes behind
// his shield (left open when it ends), throws spear volleys and, in his last phase, calls spartoi.
class Ares final : public Enemy {
public:
    Ares(World& world, Vec2 at) : Enemy(areaDef(world.area()).bossName, at) {
        setupBoss(*this, world, kAresXp, kAresSize, true);
    }

    void update(World& world, float dt) override;
    void draw(World& world) const override;
    float damageScale(Hit hit) const override;
    void onDeath(World& world) override;

private:
    enum class State { Intro, Walk, ThrustWarn, Thrust, RushWarn, Rush, Open, ThrowWarn, Throw, CallWarn };
    enum class Attack { Thrust, Rush, Throw, Call };

    void enter(State s, float time) {
        state_ = s;
        timer_ = time;
    }
    void enterPhase(World& world, int next);
    void walk(World& world, float dt);
    void chooseAttack(World& world);
    void start(World& world, Attack attack);
    void thrust(World& world, float dt);
    void rush(World& world, float dt);
    void endAttack() { enter(State::Walk, phase_ >= 2 ? kAresStrideFast : kAresStride); }
    // Sprite and frame for the current state.
    std::pair<SpriteId, int> pose(const Theme& theme) const;

    State state_ = State::Intro;
    float timer_ = 0;
    int phase_ = 1;
    Attack last_ = Attack::Throw;
    Vec2 lock_{0, 1};
    bool struck_ = false;
    bool facingLeft_ = false;
};

// Checks phases and runs the walk, attack and recovery cycle.
void Ares::update(World& world, float dt) {
    if (!tick(world, dt)) return;
    while (phase_ <= static_cast<int>(kAresPhaseAt.size()) && hp <= maxHp * kAresPhaseAt[phase_ - 1]) {
        enterPhase(world, phase_ + 1);
    }
    timer_ -= dt;
    switch (state_) {
    case State::Intro:
        if (age >= kFirstAttackDelay) endAttack();
        break;
    case State::Walk:
        walk(world, dt);
        if (timer_ <= 0) chooseAttack(world);
        break;
    case State::ThrustWarn:
        if (timer_ <= 0) {
            struck_ = false;
            world.audio().play(Sfx::Slash);
            enter(State::Thrust, kAresThrustTime);
        }
        break;
    case State::Thrust:
        thrust(world, dt);
        break;
    case State::RushWarn:
        if (timer_ <= 0) {
            world.audio().play(Sfx::Roar, 0.6f);
            enter(State::Rush, kAresRushTime);
        }
        break;
    case State::Rush:
        rush(world, dt);
        break;
    case State::Open:
        if (timer_ <= 0) endAttack();
        break;
    case State::ThrowWarn:
        if (timer_ <= 0) {
            Vec2 hand = pos + kAresHand;
            fireFan(world, hand, aimAtHero(world, hand), phase_ >= 3 ? kAresSpearsFast : kAresSpears,
                    kAresSpearSpread, kAresSpearSpeed, kAresSpearTint, kAresSpearRadius, ShotLook::Feather);
            world.audio().play(Sfx::Slash, 0.7f);
            enter(State::Throw, kAresThrowHold);
        }
        break;
    case State::Throw:
        if (timer_ <= 0) endAttack();
        break;
    case State::CallWarn:
        if (timer_ <= 0) {
            summon(world, EnemyKind::Spartos, std::min(kAresCallSummons, kAresMaxMinions - livingMinions(world, this)),
                   kAresCallColor);
            endAttack();
        }
        break;
    }
    if (state_ == State::Walk || state_ == State::Intro) facingLeft_ = world.player().pos.x < pos.x;
    else facingLeft_ = lock_.x < 0;
}

// Announces a new phase.
void Ares::enterPhase(World& world, int next) {
    phase_ = next;
    if (phase_ == 2) announcePhase(world, "Ares is bloodied", "He fights faster for it");
    else announcePhase(world, "Ares calls his sown men", "Spartoi rise from the road");
}

// Walks toward the hero.
void Ares::walk(World& world, float dt) {
    Vec2 to = world.player().pos - pos;
    if (length(to) < kAresStopDistance) return;
    float speed = phase_ >= 2 ? kAresWalkSpeedFast : kAresWalkSpeed;
    world.moveBody(pos, size, normalized(to) * (speed * pace() * dt), flying);
}

// Picks an attack by range, never the rush twice running, and calls spartoi in the last phase.
void Ares::chooseAttack(World& world) {
    Rng& rng = world.rng();
    float d = distance(world.player().pos, pos);
    if (phase_ >= 3 && last_ != Attack::Call && livingMinions(world, this) < kAresMaxMinions &&
        rng.chance(kAresCallChance)) {
        start(world, Attack::Call);
    } else if (d < kAresThrustRange) {
        start(world, last_ != Attack::Rush && rng.chance(0.35f) ? Attack::Rush : Attack::Thrust);
    } else if (d < kAresRushRange) {
        start(world, last_ != Attack::Rush && rng.chance(0.45f) ? Attack::Rush : Attack::Throw);
    } else {
        start(world, Attack::Throw);
    }
}

// Locks the attack's direction and starts its warning.
void Ares::start(World& world, Attack attack) {
    last_ = attack;
    Vec2 dir = normalized(world.player().pos - pos);
    lock_ = dir == Vec2{} ? Vec2{0, 1} : dir;
    world.audio().play(Sfx::Warn);
    switch (attack) {
    case Attack::Thrust: enter(State::ThrustWarn, kAresThrustWarn); break;
    case Attack::Rush: enter(State::RushWarn, kAresRushWarn); break;
    case Attack::Throw: enter(State::ThrowWarn, kAresThrowWarn); break;
    case Attack::Call:
        world.audio().play(Sfx::Roar, 0.7f);
        enter(State::CallWarn, kAresCallWarn);
        break;
    }
}

// Lunges a step along the lane and strikes the hero once if they stand in it.
void Ares::thrust(World& world, float dt) {
    world.moveBody(pos, size, lock_ * (kAresThrustLunge * pace() * dt), flying);
    if (!struck_) {
        struck_ = true;
        Player& hero = world.player();
        Vec2 rel = hero.center() - pos;
        float along = dot(rel, lock_);
        float across = std::abs(rel.x * lock_.y - rel.y * lock_.x);
        if (along > 0 && along < kAresThrustReach && across < kAresThrustHalfWidth + hero.body().w / 2) {
            world.bossBlow(contactDamage, pos);
        }
    }
    if (timer_ <= 0) endAttack();
}

// Rushes along the locked lane; when it ends he is left open, longer if he hit a wall.
void Ares::rush(World& world, float dt) {
    MoveResult r = world.moveBody(pos, size, lock_ * (kAresRushSpeed * pace() * dt), flying);
    if (r.hitX || r.hitY) {
        world.shake(kAresWallShake);
        world.audio().play(Sfx::Thunder, 0.5f);
        world.burst(pos + lock_ * (size.x / 2), Color{180, 170, 160, 255}, 20, 110);
        world.floatText(pos + Vec2{0, -60}, "Opening!", Color{255, 230, 120, 255});
        enter(State::Open, kAresWallOpenTime);
    } else if (timer_ <= 0) {
        enter(State::Open, kAresOpenTime);
    }
}

// Takes extra damage while left open after a rush.
float Ares::damageScale(Hit) const { return state_ == State::Open ? kAresOpenDamage : 1.f; }

std::pair<SpriteId, int> Ares::pose(const Theme& theme) const {
    switch (state_) {
    case State::Walk: return {SpriteId::AresWalk, theme.frameAt(SpriteId::AresWalk, age)};
    case State::ThrustWarn: return {SpriteId::AresThrust, 0};
    case State::Thrust: return {SpriteId::AresThrust, 1};
    case State::RushWarn: return {SpriteId::AresRush, 0};
    case State::Rush: return {SpriteId::AresRush, theme.frameAt(SpriteId::AresRush, age)};
    case State::Open: return {SpriteId::AresStunned, theme.frameAt(SpriteId::AresStunned, age)};
    case State::ThrowWarn: return {SpriteId::AresThrow, 0};
    case State::Throw: return {SpriteId::AresThrow, 1};
    case State::Intro:
    case State::CallWarn: break;
    }
    return {SpriteId::AresIdle, theme.frameAt(SpriteId::AresIdle, age)};
}

// Draws the war god, his lanes and warnings.
void Ares::draw(World& world) const {
    if (state_ == State::ThrustWarn) {
        float p = 1 - timer_ / kAresThrustWarn;
        Vec2 from = pos, end = pos + lock_ * kAresThrustReach;
        world.drawAfterLighting([&world, from, end, p] {
            drawLane(world.gfx(), from, end, kAresThrustHalfWidth, kWarnRed.faded(0.4f + 0.6f * p));
        });
    }
    if (state_ == State::RushWarn) {
        float p = 1 - timer_ / kAresRushWarn;
        Vec2 from = pos, end = rayToEdge(world.room().walk, pos, lock_, size / 2);
        float half = size.x / 2;
        world.drawAfterLighting(
            [&world, from, end, half, p] { drawLane(world.gfx(), from, end, half, kWarnRed.faded(0.4f + 0.6f * p)); });
    }
    auto [sprite, frame] = pose(world.theme());
    drawBody(world, sprite, frame, {.flip = facingLeft_, .tint = phase_ >= 3 ? kAresEnragedTint : Color{}});
    world.addLight(pos, kAresLight, kAresLightColor);
    switch (state_) {
    case State::ThrustWarn: drawWarning(world, 1 - timer_ / kAresThrustWarn, kWarnRed); break;
    case State::RushWarn: drawWarning(world, 1 - timer_ / kAresRushWarn, kWarnRed); break;
    case State::ThrowWarn: drawWarning(world, 1 - timer_ / kAresThrowWarn, kAimLine); break;
    case State::CallWarn: drawWarning(world, 1 - timer_ / kAresCallWarn, kAresCallColor); break;
    default: break;
    }
}

// Announces that the war god gives up the road.
void Ares::onDeath(World& world) { world.banner("Ares yields the road"); }

constexpr int kHeraXp = 300;
constexpr Vec2 kHeraSize{56, 80};
constexpr float kHeraThrustHold = 0.15f;
constexpr Vec2 kHeraLightOffset{0, -20};
constexpr float kHeraLight = 64;
constexpr Color kHeraLightColor{255, 215, 140, 150};
constexpr Vec2 kHeraHand{0, -25};
constexpr std::array<float, 2> kHeraPhaseAt{0.66f, 0.33f};
constexpr float kHeraRest = 0.9f;
constexpr float kHeraRestPhase3 = 0.6f;
constexpr float kHeraCrowdRange = 80;
constexpr float kHeraCrowdTime = 2.0f;
constexpr float kHeraCrowdDecay = 1.0f;
constexpr float kHeraRepelWarn = 0.8f;
constexpr float kHeraRepelRadius = 100;
constexpr float kHeraRepelPush = 1100;
constexpr int kBoltShots = 3;
constexpr float kBoltGap = 0.3f;
constexpr float kBoltWarn = 0.45f;
constexpr float kBoltSpeed = 260;
constexpr float kBoltRadius = 6;
constexpr float kBoltTime = kBoltGap * (kBoltShots - 1) + kBoltWarn + 0.15f;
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
constexpr int kHeraNymphs = 3;
constexpr Color kHeraGold{255, 215, 110, 255};
constexpr Color kStormColor{200, 220, 255, 255};
constexpr Color kNymphPuff{230, 150, 255, 255};

// Queen of the gods, bound to the golden throne: hurls bolts, sends a wall of light with one gap and calls
// storms, and drives off a hero who crowds her with a telegraphed ring. She never moves.
class Hera final : public Enemy {
public:
    Hera(World& world, Vec2 at) : Enemy(areaDef(world.area()).bossName, at) {
        setupBoss(*this, world, kHeraXp, kHeraSize, true);
    }

    void update(World& world, float dt) override;
    void draw(World& world) const override;
    bool hurt(World& world, float amount, Vec2 knockback, Hit hit) override;
    void onDeath(World& world) override;

private:
    enum class State { Intro, Rest, Bolt, WaveWarn, StormWarn, Storm, RepelWarn };
    enum class Attack { Bolt, Wave, Storm };

    void enter(State s, float time) {
        state_ = s;
        timer_ = time;
    }
    void enterPhase(World& world, int next);
    void watchCrowding(World& world, float dt);
    void chooseAttack(World& world);
    void bolts(World& world);
    void launchWave(World& world);
    void storm(World& world);
    void repel(World& world);
    float restTime() const { return phase_ >= 3 ? kHeraRestPhase3 : kHeraRest; }
    // Sprite and frame for the current state.
    std::pair<SpriteId, int> pose(const Theme& theme) const;
    // Queues the bolt aim lines, the wave warning and the repel ring to draw after lighting.
    void drawTelegraphs(World& world) const;

    State state_ = State::Intro;
    float timer_ = 0;
    int phase_ = 1;
    Attack last_ = Attack::Storm;
    std::array<Vec2, kBoltShots> aims_{};
    int aimed_ = 0;
    int fired_ = 0;
    Dir waveSide_ = Dir::North;
    float waveGap_ = 0;
    float waveCooldown_ = 0;
    int strikes_ = 0;
    float crowd_ = 0;
};

// Checks phases, tracks a crowding hero and runs the attack cycle.
void Hera::update(World& world, float dt) {
    if (!tick(world, dt)) return;
    while (phase_ <= static_cast<int>(kHeraPhaseAt.size()) && hp <= maxHp * kHeraPhaseAt[phase_ - 1]) {
        enterPhase(world, phase_ + 1);
    }
    watchCrowding(world, dt);
    waveCooldown_ -= dt;
    timer_ -= dt;
    switch (state_) {
    case State::Intro:
        if (age >= kFirstAttackDelay) chooseAttack(world);
        break;
    case State::Rest:
        if (timer_ <= 0) chooseAttack(world);
        break;
    case State::Bolt:
        bolts(world);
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
    case State::RepelWarn:
        if (timer_ <= 0) repel(world);
        break;
    }
}

// Announces a new phase; phase 3 also summons nymphs.
void Hera::enterPhase(World& world, int next) {
    phase_ = next;
    if (phase_ == 2) {
        announcePhase(world, "Hera stirs", "The throne holds her, not her power");
    } else {
        announcePhase(world, "Hera's wrath", "The heavens answer their queen");
        summon(world, EnemyKind::Nephele, kHeraNymphs, kNymphPuff);
    }
}

// Builds up while the hero stands close and drains while they keep away.
void Hera::watchCrowding(World& world, float dt) {
    bool close = distance(world.player().pos, pos) < kHeraCrowdRange && !world.player().dead();
    crowd_ = close ? crowd_ + dt : std::max(0.f, crowd_ - kHeraCrowdDecay * dt);
}

// Answers crowding with the repel ring, otherwise picks the next attack for the phase and starts its warning.
void Hera::chooseAttack(World& world) {
    if (crowd_ >= kHeraCrowdTime) {
        world.audio().play(Sfx::Warn);
        world.audio().play(Sfx::Roar, 0.5f);
        enter(State::RepelWarn, kHeraRepelWarn);
        return;
    }
    bool waveReady = phase_ >= 2 && waveCooldown_ <= 0 && last_ != Attack::Wave;
    bool stormReady = phase_ >= 2 && last_ != Attack::Storm;
    float roll = world.rng().real();
    float stormChance = phase_ >= 3 ? kStormChancePhase3 : kStormChancePhase2;
    Attack pick = Attack::Bolt;
    if (stormReady && roll < stormChance) pick = Attack::Storm;
    else if (waveReady && roll < stormChance + kWaveChance) pick = Attack::Wave;
    last_ = pick;

    switch (pick) {
    case Attack::Bolt:
        aimed_ = fired_ = 0;
        enter(State::Bolt, kBoltTime);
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
void Hera::bolts(World& world) {
    float elapsed = kBoltTime - timer_;
    Vec2 hand = pos + kHeraHand;
    while (aimed_ < kBoltShots && elapsed >= kBoltGap * static_cast<float>(aimed_)) {
        Vec2 dir = aimAtHero(world, hand);
        aims_[static_cast<size_t>(aimed_++)] = dir == Vec2{} ? Vec2{0, 1} : dir;
        world.audio().play(Sfx::Warn, 0.5f);
    }
    while (fired_ < kBoltShots && elapsed >= kBoltGap * static_cast<float>(fired_) + kBoltWarn) {
        world.enemyShot(hand, aims_[static_cast<size_t>(fired_++)], kBoltSpeed, ShotLook::Orb, kHeraGold,
                        bossDamage(world), kBoltRadius, kBossShotLife);
        world.audio().play(Sfx::Fireball, 0.6f);
    }
    if (timer_ <= 0) enter(State::Rest, restTime());
}

// Sends a wall of orbs from the chosen edge with one gap.
void Hera::launchWave(World& world) {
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
        world.spawnShot({.pos = at,
                         .vel = inward * kWaveSpeed,
                         .radius = kWaveRadius,
                         .life = life,
                         .damage = static_cast<float>(bossDamage(world)),
                         .look = ShotLook::Orb,
                         .tint = kHeraGold,
                         .wall = true});
    }
    world.shake(3);
    world.audio().play(Sfx::Thunder, 0.5f);
    waveCooldown_ = kWaveCooldown;
    enter(State::Rest, restTime());
}

// Calls lightning in turn on the hero and at random points.
void Hera::storm(World& world) {
    float elapsed = kStormTime - timer_;
    while (strikes_ < kStormStrikes &&
           elapsed >= kStormTime * static_cast<float>(strikes_) / static_cast<float>(kStormStrikes)) {
        Zone zone;
        zone.kind = Zone::Kind::Lightning;
        zone.pos = strikes_ % 2 == 0 ? world.player().pos : world.randomOpenPoint({8, 8}, true);
        zone.radius = kStormRadius;
        zone.delay = kStormDelay;
        zone.duration = kStormDuration;
        zone.damage = bossDamage(world);
        world.spawnZone(zone);
        ++strikes_;
    }
    if (timer_ <= 0) enter(State::Rest, restTime());
}

// Releases the ring: a hero inside it, unless dashing through, is hurt and thrown back.
void Hera::repel(World& world) {
    Player& hero = world.player();
    crowd_ = 0;
    world.shake(5);
    world.audio().play(Sfx::Thunder, 0.6f);
    world.burst(pos, kHeraGold, 30, 160);
    if (distance(hero.pos, pos) < kHeraRepelRadius && !hero.dodging()) {
        Vec2 away = normalized(hero.pos - pos);
        hero.shove((away == Vec2{} ? Vec2{0, 1} : away) * kHeraRepelPush);
        world.damagePlayer(bossDamage(world), pos);
    }
    enter(State::Rest, restTime());
}

// Takes damage but is never moved by it.
bool Hera::hurt(World& world, float amount, Vec2, Hit hit) { return Enemy::hurt(world, amount, {}, hit); }

std::pair<SpriteId, int> Hera::pose(const Theme& theme) const {
    switch (state_) {
    case State::Bolt: {
        float elapsed = kBoltTime - timer_;
        float sinceFire = elapsed - kBoltGap * static_cast<float>(fired_ - 1) - kBoltWarn;
        bool thrust = fired_ >= kBoltShots || (fired_ > 0 && sinceFire < kHeraThrustHold);
        return {SpriteId::HeraCast, thrust ? 1 : 0};
    }
    case State::WaveWarn:
    case State::StormWarn:
    case State::RepelWarn:
    case State::Storm: return {SpriteId::HeraStorm, 0};
    default: break;
    }
    return {SpriteId::HeraIdle, theme.frameAt(SpriteId::HeraIdle, age)};
}

// Draws the queen with her light and the telegraphs of each attack.
void Hera::draw(World& world) const {
    drawTelegraphs(world);
    auto [sprite, frame] = pose(world.theme());
    drawBody(world, sprite, frame);
    world.addLight(pos + kHeraLightOffset, kHeraLight, kHeraLightColor);
    if (state_ == State::StormWarn) drawWarning(world, 1 - timer_ / kStormWarn, kStormColor);
    if (state_ == State::WaveWarn) drawWarning(world, 1 - timer_ / kWaveWarn, kHeraGold);
}

void Hera::drawTelegraphs(World& world) const {
    const Rect walk = world.room().walk;
    if (state_ == State::Bolt) {
        float elapsed = kBoltTime - timer_;
        Vec2 hand = pos + kHeraHand;
        for (int i = fired_; i < aimed_; ++i) {
            float p = std::clamp((elapsed - kBoltGap * static_cast<float>(i)) / kBoltWarn, 0.f, 1.f);
            Vec2 end = rayToEdge(walk, hand, aims_[static_cast<size_t>(i)], {});
            world.drawAfterLighting(
                [&world, hand, end, p] { world.gfx().line(hand, end, kAimLine.faded(0.3f + 0.7f * p), 1 + p); });
        }
    }
    if (state_ == State::RepelWarn) {
        float p = 1 - timer_ / kHeraRepelWarn;
        Vec2 at = pos;
        float pulse = std::abs(std::sin(age * 14));
        world.drawAfterLighting([&world, at, p, pulse] {
            Gfx& gfx = world.gfx();
            gfx.ring(at, kHeraRepelRadius, 2.5f, kHeraGold.faded(0.4f + 0.6f * pulse));
            gfx.ring(at, kHeraRepelRadius * p, 1.5f, kWarnRed.faded(0.5f + 0.5f * p));
        });
    }
    if (state_ == State::WaveWarn) {
        float p = 1 - timer_ / kWaveWarn;
        Color c = kHeraGold.faded(0.4f + 0.6f * std::abs(std::sin(age * 12)));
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

// Announces that the queen yields.
void Hera::onDeath(World& world) { world.banner("Hera yields"); }

}  // namespace

// Places the area's boss, and the two whirlpools beside Ketos, the farther from the hero turning first.
void spawnBoss(World& world) {
    Vec2 centre = world.room().bounds.center();
    switch (world.area()) {
    case Area::Sea:
    {
        const Rect& walk = world.room().walk;
        Vec2 west{walk.left() + kWhirlEndInset, centre.y}, east{walk.right() - kWhirlEndInset, centre.y};
        bool westFirst = distance(west, world.player().pos) > distance(east, world.player().pos);
        world.spawnEnemy(std::make_unique<Ketos>(world, centre + Vec2{0, -100}));
        world.spawnEnemy(std::make_unique<Whirlpool>(west, westFirst));
        world.spawnEnemy(std::make_unique<Whirlpool>(east, !westFirst));
        break;
    }
    case Area::Lemnos:
        world.spawnEnemy(std::make_unique<Talos>(world, centre + Vec2{0, -60}));
        break;
    case Area::Etna:
        world.spawnEnemy(std::make_unique<Typhon>(world, centre));
        break;
    case Area::Road:
        world.spawnEnemy(std::make_unique<Ares>(world, centre + Vec2{0, -60}));
        break;
    case Area::Olympus:
        world.spawnEnemy(std::make_unique<Hera>(world, centre + Vec2{0, -80}));
        break;
    }
}

}  // namespace hh
