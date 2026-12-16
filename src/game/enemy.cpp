#include "game/enemy.h"

#include <algorithm>
#include <cmath>
#include <cstdint>

#include "game/player.h"
#include "game/smith.h"
#include "game/world.h"

namespace hh {

namespace {

constexpr float kDeg = kPi / 180;

constexpr float kFlashTime = 0.12f;
constexpr float kSlowTime = 2.5f;
constexpr float kFreezeTime = 1.0f;
constexpr float kBossKnockScale = 0.15f;
constexpr float kKnockDamping = 10;
constexpr float kKnockRest = 4;
constexpr float kFreezeGain = 0.7f;
constexpr float kWarnGain = 0.5f;
constexpr Color kFrozenTint{140, 190, 255, 255};
constexpr Color kSlowTint{175, 210, 255, 255};
constexpr float kShadowScale = 1.1f;
constexpr float kFlierShadowScale = 0.8f;
constexpr float kFlierShadowDrop = 5;
constexpr float kWalkerShadowDrop = 1;
constexpr float kFlierShadowAlpha = 0.75f;
constexpr Vec2 kHealthBarSize{20, 3};
constexpr float kHealthBarGap = 6;
constexpr Color kHealthBarBack{0, 0, 0, 170};
constexpr Color kHealthBarFill{220, 60, 60, 255};

constexpr Color kHeatGlow{255, 130, 40, 255};
constexpr float kHeatGlowAlpha = 0.6f;
constexpr float kHeatLightBase = 10;
constexpr float kHeatLightPerHeat = 5;
constexpr Color kBrittleTint{205, 225, 255, 255};
constexpr Color kBrittleFlash{220, 240, 255, 255};
constexpr float kBrittleFlicker = 14;
constexpr float kBrittleFlashAlpha = 0.45f;
constexpr float kBrittleGlowAlpha = 0.22f;
constexpr Vec2 kPipSize{3, 3};
constexpr float kPipGap = 1;
constexpr Color kPipBack{40, 20, 10, 200};
constexpr Color kBrittleMark{220, 240, 255, 255};

constexpr float kHealthPerTier = 0.45f;
constexpr float kSpeedPerTier = 0.04f;
constexpr int kStrongContactTier = 4;
constexpr int kStrongShotTier = 7;

std::uint8_t toByte(float v) { return static_cast<std::uint8_t>(std::clamp(v, 0.f, 255.f)); }

// Multiplies two colours channel by channel.
Color modulate(Color a, Color b) {
    return {toByte(a.r * b.r / 255.f), toByte(a.g * b.g / 255.f), toByte(a.b * b.b / 255.f),
            toByte(a.a * b.a / 255.f)};
}

// Fraction of a countdown that has elapsed, from 0 to 1.
float elapsed(float timer, float total) { return std::clamp(1 - timer / total, 0.f, 1.f); }

// Unit vector from one point to another, or a fallback when they coincide.
Vec2 heading(Vec2 from, Vec2 to, Vec2 fallback = {1, 0}) {
    Vec2 d = normalized(to - from);
    return d == Vec2{} ? fallback : d;
}

// Shared tier scaling and helpers for the regular enemy kinds.
class Regular : public Enemy {
public:
    Regular(std::string_view kindName, Vec2 at, const World& world, Vec2 bodySize, float baseHp, int baseXp,
            bool flies)
        : Enemy(kindName, at), tier_(world.tier()) {
        size = bodySize;
        maxHp = hp = baseHp * (1 + kHealthPerTier * tier_);
        contactDamage = tier_ < kStrongContactTier ? 1 : 2;
        xp = static_cast<int>(std::lround(baseXp * (1 + tier_ / 2.f)));
        speedScale_ = 1 + kSpeedPerTier * tier_;
        shotDamage_ = tier_ >= kStrongShotTier ? 2 : 1;
        flying = flies;
    }

protected:
    // Moves the body by a velocity for one tick, slowed by frost.
    MoveResult move(World& world, Vec2 velocity, float dt) {
        return world.moveBody(pos, size, velocity * pace() * dt, flying);
    }

    // Plays the attack warning sound.
    static void announce(World& world) { world.audio().play(Sfx::Warn, kWarnGain); }

    // Draws a short line along a locked attack direction, after lighting.
    void drawAim(World& world, Vec2 dir, float progress, Color color) const {
        float reach = std::max(size.x, size.y) * 0.5f + 8 + 24 * progress;
        Vec2 from = pos, to = pos + dir * reach;
        Color c = color.faded(0.4f + 0.6f * progress);
        world.drawAfterLighting([&world, from, to, c] { world.gfx().line(from, to, c); });
    }

    // Frame of a looping sprite at the enemy's age.
    int loopFrame(World& world, SpriteId sprite) const { return world.theme().frameAt(sprite, age); }

    int tier_;
    float speedScale_ = 1;
    int shotDamage_ = 1;
};

namespace wisp {
constexpr Vec2 kBody{18, 24};
constexpr float kHp = 22;
constexpr int kXp = 3;
constexpr float kDriftSpeed = 38;
constexpr float kArcFreq = 1.3f;
constexpr float kArcSway = 0.9f;
constexpr float kCooldownMin = 3, kCooldownMax = 5;
constexpr float kWarnTime = 0.45f;
constexpr float kSwoopSpeed = 170;
constexpr float kSwoopTime = 0.5f;
constexpr float kAlpha = 0.69f;
constexpr Color kWarnColor{255, 190, 120, 255};
constexpr float kLightRadius = 20;
constexpr Color kLightColor{255, 150, 70, 90};
}  // namespace wisp

// Wisp, a translucent forge spirit that drifts in arcs and swoops at the hero.
class Wisp final : public Regular {
public:
    Wisp(Vec2 at, World& world)
        : Regular("Wisp", at, world, wisp::kBody, wisp::kHp, wisp::kXp, true),
          phase_(world.rng().real(0, 2 * kPi)),
          timer_(world.rng().real(wisp::kCooldownMin, wisp::kCooldownMax)) {}

    void update(World& world, float dt) override {
        using namespace wisp;
        if (!tick(world, dt)) return;
        timer_ -= dt;
        Vec2 hero = world.player().center();
        switch (state_) {
        case State::Drift: {
            Vec2 dir = heading(pos, hero);
            Vec2 side{-dir.y, dir.x};
            float sway = std::sin(age * kArcFreq + phase_) * kArcSway;
            vel = normalized(dir + side * sway) * kDriftSpeed * speedScale_;
            move(world, vel, dt);
            if (timer_ <= 0) {
                state_ = State::Warn;
                timer_ = kWarnTime;
                lock_ = dir;
                announce(world);
            }
            break;
        }
        case State::Warn:
            if (timer_ <= 0) {
                state_ = State::Swoop;
                timer_ = kSwoopTime;
                vel = lock_ * kSwoopSpeed * speedScale_;
            }
            break;
        case State::Swoop:
            move(world, vel, dt);
            if (timer_ <= 0) {
                state_ = State::Drift;
                timer_ = world.rng().real(kCooldownMin, kCooldownMax);
            }
            break;
        }
    }

    void draw(World& world) const override {
        using namespace wisp;
        bool swooping = state_ != State::Drift;
        if (swooping) {
            int frame = state_ == State::Warn ? 0 : 1;
            drawBody(world, SpriteId::WispSwoop, frame, {.flip = lock_.x < 0, .alpha = kAlpha});
        } else {
            drawBody(world, SpriteId::WispFloat, loopFrame(world, SpriteId::WispFloat), {.alpha = kAlpha});
        }
        world.addLight(pos, kLightRadius, kLightColor);
        if (state_ == State::Warn) {
            float p = elapsed(timer_, kWarnTime);
            drawWarning(world, p, kWarnColor);
            drawAim(world, lock_, p, kWarnColor);
        }
        drawHealthBar(world);
    }

private:
    enum class State { Drift, Warn, Swoop };

    State state_ = State::Drift;
    float phase_;
    float timer_;
    Vec2 lock_;
};

namespace jelly {
constexpr Vec2 kBody{20, 26};
constexpr float kHp = 30;
constexpr int kXp = 4;
constexpr float kKickSpeed = 120;
constexpr float kGlideDrag = 3;
constexpr float kPulseMin = 1.1f, kPulseMax = 1.6f;
constexpr float kAimChance = 0.6f;
constexpr float kAimSpread = 40 * kDeg;
constexpr int kAttackEvery = 3, kAttackEveryLate = 2;
constexpr int kLateAttackTier = 1;
constexpr float kWarnTime = 0.35f;
constexpr int kOrbs = 4, kOrbsLate = 8;
constexpr int kManyOrbsTier = 5;
constexpr float kOrbSpeed = 85;
constexpr Color kOrbTint{120, 220, 255, 255};
constexpr float kSquash = 0.05f;
constexpr float kLightRadius = 34;
constexpr Color kLightColor{90, 220, 255, 200};
}  // namespace jelly

// Pulsing jellyfish that glides about and periodically releases a ring of orbs.
class Jellyfish final : public Regular {
public:
    Jellyfish(Vec2 at, World& world)
        : Regular("Jellyfish", at, world, jelly::kBody, jelly::kHp, jelly::kXp, true),
          timer_(world.rng().real(jelly::kPulseMin, jelly::kPulseMax)) {}

    void update(World& world, float dt) override {
        using namespace jelly;
        if (!tick(world, dt)) return;
        vel *= std::exp(-kGlideDrag * dt);
        MoveResult hit = move(world, vel, dt);
        if (hit.hitX) vel.x = -vel.x;
        if (hit.hitY) vel.y = -vel.y;

        timer_ -= dt;
        if (timer_ > 0) return;
        if (warning_) {
            warning_ = false;
            fireRing(world);
            kick(world);
            return;
        }
        int every = tier_ >= kLateAttackTier ? kAttackEveryLate : kAttackEvery;
        if (++pulses_ % every == 0) {
            warning_ = true;
            timer_ = kWarnTime;
            announce(world);
        } else {
            kick(world);
        }
    }

    void draw(World& world) const override {
        using namespace jelly;
        float k = std::min(length(vel) / (kKickSpeed * speedScale_), 1.f);
        Vec2 scale{1 - kSquash * k, 1 + kSquash * k};
        drawBody(world, SpriteId::JellyPulse, loopFrame(world, SpriteId::JellyPulse), {.scale = scale});
        world.addLight(pos, kLightRadius, kLightColor);
        if (warning_) drawWarning(world, elapsed(timer_, kWarnTime), kOrbTint);
        drawHealthBar(world);
    }

private:
    // Pushes off toward the hero or in a random direction and restarts the pulse timer.
    void kick(World& world) {
        using namespace jelly;
        Rng& rng = world.rng();
        Vec2 dir = rng.chance(kAimChance)
                       ? rotated(heading(pos, world.player().center()), rng.real(-kAimSpread, kAimSpread))
                       : rng.direction();
        vel = dir * kKickSpeed * speedScale_;
        timer_ = rng.real(kPulseMin, kPulseMax);
    }

    // Fires an evenly spaced ring of orbs.
    void fireRing(World& world) {
        using namespace jelly;
        int count = tier_ >= kManyOrbsTier ? kOrbsLate : kOrbs;
        float start = world.rng().real(0, 2 * kPi);
        for (int i = 0; i < count; ++i) {
            world.enemyShot(pos, fromAngle(start + i * 2 * kPi / count), kOrbSpeed, ShotLook::Orb, kOrbTint,
                            shotDamage_);
        }
    }

    float timer_;
    int pulses_ = 0;
    bool warning_ = false;
};

namespace crab {
constexpr Vec2 kBody{26, 16};
constexpr float kHp = 34;
constexpr int kXp = 5;
constexpr float kCircleRadius = 95;
constexpr float kCircleSlack = 35;
constexpr float kSideSpeed = 70;
constexpr float kCircleMin = 1.6f, kCircleMax = 2.6f;
constexpr float kRaiseTime = 0.5f;
constexpr float kScuttleSpeed = 290;
constexpr float kScuttleTime = 0.45f;
constexpr float kSnapTime = 0.25f;
constexpr float kRecoverTime = 0.55f;
constexpr float kWalkAnimRate = 1.6f;
constexpr Color kWarnColor{255, 120, 90, 255};
}  // namespace crab

// Crab: an armoured walker that sidles around the hero at middle distance, raises its claws, then scuttles
// straight in and snaps.
class Crab final : public Regular {
public:
    Crab(Vec2 at, World& world)
        : Regular("Crab", at, world, crab::kBody, crab::kHp, crab::kXp, false),
          sideSign_(world.rng().chance(0.5f) ? 1.f : -1.f),
          timer_(world.rng().real(crab::kCircleMin, crab::kCircleMax)) {}

    void update(World& world, float dt) override {
        using namespace crab;
        if (!tick(world, dt)) return;
        timer_ -= dt;
        Vec2 hero = world.player().pos;
        Vec2 dir = heading(pos, hero);
        switch (state_) {
        case State::Circle: {
            Vec2 side = Vec2{-dir.y, dir.x} * sideSign_;
            float radial = std::clamp((distance(pos, hero) - kCircleRadius) / kCircleSlack, -1.f, 1.f);
            vel = normalized(side + dir * radial) * kSideSpeed * speedScale_;
            MoveResult hit = move(world, vel, dt);
            if (hit.hitX || hit.hitY) sideSign_ = -sideSign_;
            if (timer_ <= 0) {
                state_ = State::Raise;
                timer_ = kRaiseTime;
                lock_ = dir;
                vel = {};
                announce(world);
            }
            break;
        }
        case State::Raise:
            if (timer_ <= 0) {
                state_ = State::Scuttle;
                timer_ = kScuttleTime;
                vel = lock_ * kScuttleSpeed * speedScale_;
            }
            break;
        case State::Scuttle: {
            MoveResult hit = move(world, vel, dt);
            if (timer_ <= 0 || hit.hitX || hit.hitY) {
                state_ = State::Snap;
                timer_ = kSnapTime;
                vel = {};
            }
            break;
        }
        case State::Snap:
            if (timer_ <= 0) {
                state_ = State::Recover;
                timer_ = kRecoverTime;
            }
            break;
        case State::Recover:
            if (timer_ <= 0) {
                state_ = State::Circle;
                timer_ = world.rng().real(kCircleMin, kCircleMax);
                if (world.rng().chance(0.5f)) sideSign_ = -sideSign_;
            }
            break;
        }
        facingRight_ = state_ == State::Circle || state_ == State::Recover ? hero.x > pos.x : lock_.x > 0;
    }

    void draw(World& world) const override {
        using namespace crab;
        BodyLook look{.flip = !facingRight_};
        switch (state_) {
        case State::Circle:
            drawBody(world, SpriteId::CrabWalk, world.theme().frameAt(SpriteId::CrabWalk, age * kWalkAnimRate),
                     look);
            break;
        case State::Recover: drawBody(world, SpriteId::CrabWalk, 0, look); break;
        case State::Raise:
        case State::Scuttle: drawBody(world, SpriteId::CrabSnap, 0, look); break;
        case State::Snap: drawBody(world, SpriteId::CrabSnap, 1, look); break;
        }
        if (state_ == State::Raise) {
            float p = elapsed(timer_, kRaiseTime);
            drawWarning(world, p, kWarnColor);
            drawAim(world, lock_, p, kWarnColor);
        }
        drawHealthBar(world);
    }

private:
    enum class State { Circle, Raise, Scuttle, Snap, Recover };

    State state_ = State::Circle;
    float sideSign_;
    float timer_;
    Vec2 lock_{1, 0};
    bool facingRight_ = true;
};

namespace bird {
constexpr Vec2 kBody{20, 18};
constexpr float kHp = 24;
constexpr int kXp = 5;
constexpr float kOrbitRadius = 110;
constexpr float kOrbitSlack = 40;
constexpr float kOrbitSpeed = 95;
constexpr float kCooldownMin = 2.2f, kCooldownMax = 3.4f;
constexpr float kShootChance = 0.6f;
constexpr float kAimWarnTime = 0.4f;
constexpr float kStingerSpeed = 170;
constexpr float kDiveWarnTime = 0.5f;
constexpr float kDiveSpeed = 300;
constexpr float kDiveTime = 0.45f;
constexpr float kRestTime = 0.6f;
constexpr float kHoverDrag = 8;
constexpr Color kStingerTint{255, 255, 255, 255};
constexpr Color kWarnColor{255, 220, 90, 255};
}  // namespace bird

// Stymphalian bird that circles the hero, firing bronze feathers or diving at them.
class Bird final : public Regular {
public:
    Bird(Vec2 at, World& world)
        : Regular("Stymphalian Bird", at, world, bird::kBody, bird::kHp, bird::kXp, true),
          orbitSign_(world.rng().chance(0.5f) ? 1.f : -1.f),
          timer_(world.rng().real(bird::kCooldownMin, bird::kCooldownMax)) {}

    void update(World& world, float dt) override {
        using namespace bird;
        if (!tick(world, dt)) return;
        timer_ -= dt;
        Vec2 hero = world.player().center();
        Vec2 dir = heading(pos, hero);
        switch (state_) {
        case State::Orbit: {
            Vec2 tangent = Vec2{-dir.y, dir.x} * orbitSign_;
            float radial = std::clamp((distance(pos, hero) - kOrbitRadius) / kOrbitSlack, -1.f, 1.f);
            vel = normalized(tangent + dir * radial) * kOrbitSpeed * speedScale_;
            MoveResult hit = move(world, vel, dt);
            if (hit.hitX || hit.hitY) orbitSign_ = -orbitSign_;
            if (timer_ <= 0) {
                bool shoot = world.rng().chance(kShootChance);
                state_ = shoot ? State::AimWarn : State::DiveWarn;
                timer_ = shoot ? kAimWarnTime : kDiveWarnTime;
                lock_ = dir;
                announce(world);
            }
            break;
        }
        case State::AimWarn:
            hover(world, dt);
            if (timer_ <= 0) {
                world.enemyShot(pos, dir, kStingerSpeed, ShotLook::Feather, kStingerTint, shotDamage_);
                resume(world);
            }
            break;
        case State::DiveWarn:
            hover(world, dt);
            if (timer_ <= 0) {
                state_ = State::Dive;
                timer_ = kDiveTime;
                vel = lock_ * kDiveSpeed * speedScale_;
            }
            break;
        case State::Dive: {
            MoveResult hit = move(world, vel, dt);
            if (timer_ <= 0 || hit.hitX || hit.hitY) {
                state_ = State::Rest;
                timer_ = kRestTime;
                vel = {};
            }
            break;
        }
        case State::Rest:
            if (timer_ <= 0) resume(world);
            break;
        }
        facingRight_ = state_ == State::Dive ? vel.x > 0 : hero.x > pos.x;
    }

    void draw(World& world) const override {
        using namespace bird;
        if (state_ == State::Dive) {
            drawBody(world, SpriteId::BirdDive, 0, {.flip = !facingRight_});
        } else {
            drawBody(world, SpriteId::BirdFly, loopFrame(world, SpriteId::BirdFly), {.flip = !facingRight_});
        }
        if (state_ == State::AimWarn) drawWarning(world, elapsed(timer_, kAimWarnTime), kWarnColor);
        if (state_ == State::DiveWarn) {
            float p = elapsed(timer_, kDiveWarnTime);
            drawWarning(world, p, kWarnColor);
            drawAim(world, lock_, p, kWarnColor);
        }
        drawHealthBar(world);
    }

private:
    enum class State { Orbit, AimWarn, DiveWarn, Dive, Rest };

    // Bleeds off speed while holding position for an attack.
    void hover(World& world, float dt) {
        vel *= std::exp(-bird::kHoverDrag * dt);
        move(world, vel, dt);
    }

    // Returns to orbiting and schedules the next attack.
    void resume(World& world) {
        state_ = State::Orbit;
        timer_ = world.rng().real(bird::kCooldownMin, bird::kCooldownMax);
    }

    State state_ = State::Orbit;
    float orbitSign_;
    float timer_;
    Vec2 lock_;
    bool facingRight_ = false;
};

namespace nephele {
constexpr Vec2 kBody{18, 22};
constexpr float kHp = 28;
constexpr int kXp = 6;
constexpr float kNear = 90, kFar = 170;
constexpr float kSpeed = 60;
constexpr float kStrafeScale = 0.5f;
constexpr float kCooldownMin = 2.4f, kCooldownMax = 3.2f;
constexpr float kWarnTime = 0.5f;
constexpr float kFanStep = 18 * kDeg;
constexpr int kFan = 3, kFanLate = 5;
constexpr int kWideFanTier = 8;
constexpr float kOrbSpeed = 120;
constexpr float kFadeTime = 0.3f;
constexpr int kBlinkTries = 8;
constexpr Color kOrbTint{230, 150, 255, 255};
constexpr Vec2 kOrbOffset{0, -8};
constexpr float kLightRadius = 18;
constexpr float kLightGrowth = 14;
}  // namespace nephele

// Cloud nymph that keeps its distance, fires a fan of orbs and then blinks elsewhere.
class Nephele final : public Regular {
public:
    Nephele(Vec2 at, World& world)
        : Regular("Nephele", at, world, nephele::kBody, nephele::kHp, nephele::kXp, true),
          strafeSign_(world.rng().chance(0.5f) ? 1.f : -1.f),
          timer_(world.rng().real(nephele::kCooldownMin, nephele::kCooldownMax)) {}

    void update(World& world, float dt) override {
        using namespace nephele;
        if (!tick(world, dt)) return;
        timer_ -= dt;
        Vec2 hero = world.player().center();
        switch (state_) {
        case State::Keep: {
            Vec2 dir = heading(pos, hero);
            float d = distance(pos, hero);
            Vec2 strafe = Vec2{-dir.y, dir.x} * (strafeSign_ * kStrafeScale);
            Vec2 want = d < kNear ? -dir : d > kFar ? dir : strafe;
            vel = want * kSpeed * speedScale_;
            MoveResult hit = move(world, vel, dt);
            if (hit.hitX || hit.hitY) strafeSign_ = -strafeSign_;
            if (timer_ <= 0) {
                state_ = State::Warn;
                timer_ = kWarnTime;
                announce(world);
            }
            break;
        }
        case State::Warn:
            if (timer_ <= 0) {
                fireFan(world, heading(pos, hero));
                state_ = State::FadeOut;
                timer_ = kFadeTime;
                setFaded(true);
            }
            break;
        case State::FadeOut:
            if (timer_ <= 0) {
                pos = blinkTarget(world, hero);
                state_ = State::FadeIn;
                timer_ = kFadeTime;
            }
            break;
        case State::FadeIn:
            if (timer_ <= 0) {
                setFaded(false);
                state_ = State::Keep;
                timer_ = world.rng().real(kCooldownMin, kCooldownMax);
            }
            break;
        }
    }

    void draw(World& world) const override {
        using namespace nephele;
        float alpha = state_ == State::FadeOut ? 1 - elapsed(timer_, kFadeTime)
                      : state_ == State::FadeIn ? elapsed(timer_, kFadeTime)
                                                : 1;
        if (state_ == State::Warn || state_ == State::FadeOut) {
            float p = state_ == State::Warn ? elapsed(timer_, kWarnTime) : 1;
            int frame = world.theme().frameFor(SpriteId::NepheleCast, p);
            drawBody(world, SpriteId::NepheleCast, frame, {.alpha = alpha});
            world.addLight(pos + kOrbOffset, kLightRadius + kLightGrowth * p, kOrbTint.faded(alpha));
        } else {
            drawBody(world, SpriteId::NepheleIdle, loopFrame(world, SpriteId::NepheleIdle), {.alpha = alpha});
        }
        if (state_ == State::Warn) drawWarning(world, elapsed(timer_, kWarnTime), kOrbTint);
        if (!invulnerable) drawHealthBar(world);
    }

private:
    enum class State { Keep, Warn, FadeOut, FadeIn };

    // Makes the nephele untouchable while it is faded.
    void setFaded(bool faded) {
        invulnerable = faded;
        touchHurts = !faded;
    }

    // Fires a fan of orbs centred on a direction.
    void fireFan(World& world, Vec2 dir) {
        using namespace nephele;
        int count = tier_ >= kWideFanTier ? kFanLate : kFan;
        for (int i = 0; i < count; ++i) {
            float offset = (i - (count - 1) / 2.f) * kFanStep;
            world.enemyShot(pos, rotated(dir, offset), kOrbSpeed, ShotLook::Orb, kOrbTint, shotDamage_);
        }
    }

    // Picks an open point, preferring one outside the near range of the hero.
    Vec2 blinkTarget(World& world, Vec2 hero) const {
        using namespace nephele;
        Vec2 best = pos;
        for (int i = 0; i < kBlinkTries; ++i) {
            best = world.randomOpenPoint(size, flying);
            if (distance(best, hero) >= kNear) break;
        }
        return best;
    }

    State state_ = State::Keep;
    float strafeSign_;
    float timer_;
};

namespace tripod {
constexpr Vec2 kRollBody{24, 24};
constexpr Vec2 kPlantBody{36, 36};
constexpr float kHp = 45;
constexpr int kXp = 6;
constexpr float kRollSpeed = 70;
constexpr float kRollMin = 3.5f, kRollMax = 5;
constexpr float kRollAngleJitter = 20 * kDeg;
constexpr float kRollDamage = 0.5f;
constexpr float kGrowTime = 0.4f;
constexpr int kTiersPerBurst = 3;
constexpr float kBurstGap = 0.7f;
constexpr int kSpikes = 8;
constexpr float kBurstTwist = 22.5f * kDeg;
constexpr float kSpikeSpeed = 95;
constexpr float kSpikeRadius = 4.5f;
constexpr float kExposedTime = 0.8f;
constexpr Color kSpikeTint{255, 255, 255, 255};
constexpr Color kWarnColor{255, 120, 80, 255};
constexpr float kRollLight = 14;
constexpr float kPlantLight = 30;
constexpr float kExposedLight = 10;
constexpr Color kCoreLight{255, 150, 70, 200};
constexpr Color kSeaCoreLight{120, 230, 210, 160};
}  // namespace tripod

// Sprites of the tripod or, in the Sea Cave, the sea urchin.
struct TripodLook {
    SpriteId roll, plant, exposed;
    Color light;
};

constexpr TripodLook kTripodLook{SpriteId::TripodRoll, SpriteId::TripodPlant, SpriteId::TripodExposed,
                                 tripod::kCoreLight};
constexpr TripodLook kUrchinLook{SpriteId::UrchinRoll, SpriteId::UrchinPlant, SpriteId::UrchinExposed,
                                 tripod::kSeaCoreLight};

// Tripod (a sea urchin in the Sea Cave): rolls about the room, then plants itself and fires rings of spikes.
class Tripod final : public Regular {
public:
    Tripod(Vec2 at, World& world)
        : Regular(world.area() == Area::Sea ? "Sea Urchin" : "Tripod", at, world, tripod::kRollBody, tripod::kHp,
                  tripod::kXp, false),
          look_(world.area() == Area::Sea ? kUrchinLook : kTripodLook),
          bursts_(1 + tier_ / tripod::kTiersPerBurst) {
        startRolling(world);
    }

    void update(World& world, float dt) override {
        using namespace tripod;
        if (!tick(world, dt)) return;
        timer_ -= dt;
        switch (state_) {
        case State::Roll: {
            MoveResult hit = move(world, vel, dt);
            if (hit.hitX) vel.x = -vel.x;
            if (hit.hitY) vel.y = -vel.y;
            rollTime_ += dt * pace();
            if (timer_ <= 0) {
                state_ = State::Grow;
                timer_ = kGrowTime;
                vel = {};
                announce(world);
            }
            break;
        }
        case State::Grow:
            setGrowth(world, elapsed(timer_, kGrowTime));
            if (timer_ <= 0) {
                state_ = State::Fire;
                timer_ = 0;
                burst_ = 0;
            }
            break;
        case State::Fire:
            if (timer_ <= 0) {
                fireBurst(world);
                if (++burst_ < bursts_) {
                    timer_ = kBurstGap;
                } else {
                    state_ = State::Exposed;
                    timer_ = kExposedTime;
                }
            }
            break;
        case State::Exposed:
            if (timer_ <= 0) {
                state_ = State::Shrink;
                timer_ = kGrowTime;
            }
            break;
        case State::Shrink:
            setGrowth(world, 1 - elapsed(timer_, kGrowTime));
            if (timer_ <= 0) startRolling(world);
            break;
        }
    }

    bool hurt(World& world, float amount, Vec2 knockback, Hit hit) override {
        if (state_ == State::Roll) amount *= tripod::kRollDamage;
        return Enemy::hurt(world, amount, knockback, hit);
    }

    void draw(World& world) const override {
        using namespace tripod;
        Theme& theme = world.theme();
        switch (state_) {
        case State::Roll:
            drawBody(world, look_.roll, theme.frameAt(look_.roll, rollTime_), {.flip = vel.x < 0});
            world.addLight(pos, kRollLight, look_.light);
            break;
        case State::Grow:
        case State::Shrink:
        case State::Fire: {
            float k = lerp(kRollBody.x / kPlantBody.x, 1.f, growth_);
            drawBody(world, look_.plant, loopFrame(world, look_.plant), {.scale = {k, k}});
            world.addLight(pos, lerp(kRollLight, kPlantLight, growth_), look_.light);
            break;
        }
        case State::Exposed:
            drawBody(world, look_.exposed, 0);
            world.addLight(pos, kExposedLight, look_.light);
            break;
        }
        if (state_ == State::Grow) drawWarning(world, growth_, kWarnColor);
        if (state_ == State::Fire && timer_ > 0) drawWarning(world, elapsed(timer_, kBurstGap), kWarnColor);
        drawHealthBar(world);
    }

private:
    enum class State { Roll, Grow, Fire, Exposed, Shrink };

    // Starts rolling along a diagonal-ish line for a random time.
    void startRolling(World& world) {
        using namespace tripod;
        Rng& rng = world.rng();
        float angle = (45 + 90 * rng.range(0, 3)) * kDeg + rng.real(-kRollAngleJitter, kRollAngleJitter);
        vel = fromAngle(angle) * kRollSpeed * speedScale_;
        state_ = State::Roll;
        timer_ = rng.real(kRollMin, kRollMax);
    }

    // Resizes the body between rolling and planted, keeping it inside the room.
    void setGrowth(World& world, float g) {
        using namespace tripod;
        growth_ = std::clamp(g, 0.f, 1.f);
        size = lerp(kRollBody, kPlantBody, growth_);
        const Rect& walk = world.room().walk;
        pos.x = std::clamp(pos.x, walk.left() + size.x / 2, walk.right() - size.x / 2);
        pos.y = std::clamp(pos.y, walk.top() + size.y / 2, walk.bottom() - size.y / 2);
    }

    // Fires one ring of spikes, twisted on alternate bursts.
    void fireBurst(World& world) {
        using namespace tripod;
        float start = burst_ % 2 ? kBurstTwist : 0;
        for (int i = 0; i < kSpikes; ++i) {
            world.enemyShot(pos, fromAngle(start + i * 2 * kPi / kSpikes), kSpikeSpeed, ShotLook::Spike,
                            kSpikeTint, shotDamage_, kSpikeRadius);
        }
    }

    TripodLook look_;
    State state_ = State::Roll;
    int bursts_;
    int burst_ = 0;
    float timer_ = 0;
    float growth_ = 0;
    float rollTime_ = 0;
};

namespace gadfly {
constexpr Vec2 kBody{16, 24};
constexpr float kHp = 26;
constexpr int kXp = 4;
constexpr float kAccel = 220;
constexpr float kTopSpeed = 62;
constexpr float kTopSpeedPerTier = 3;
constexpr float kLungeRange = 70;
constexpr float kWarnTime = 0.3f;
constexpr float kLungeSpeed = 210;
constexpr float kLungeTime = 0.3f;
constexpr float kTiredTime = 0.7f;
constexpr float kBrake = 6;
constexpr Color kWarnColor{170, 240, 255, 255};
constexpr float kLightRadius = 18;
constexpr Color kLightColor{150, 200, 230, 80};
}  // namespace gadfly

// Gadfly, Hera's pest: a relentless chaser that lunges when close.
class Gadfly final : public Regular {
public:
    Gadfly(Vec2 at, const World& world)
        : Regular("Gadfly", at, world, gadfly::kBody, gadfly::kHp, gadfly::kXp, true) {}

    void update(World& world, float dt) override {
        using namespace gadfly;
        if (!tick(world, dt)) return;
        timer_ -= dt;
        Vec2 hero = world.player().center();
        switch (state_) {
        case State::Chase: {
            float top = kTopSpeed + kTopSpeedPerTier * tier_;
            vel += heading(pos, hero) * kAccel * dt;
            if (length(vel) > top) vel = normalized(vel) * top;
            move(world, vel, dt);
            if (distance(pos, hero) < kLungeRange) {
                state_ = State::Warn;
                timer_ = kWarnTime;
                lock_ = heading(pos, hero);
                announce(world);
            }
            break;
        }
        case State::Warn:
            brake(world, dt);
            if (timer_ <= 0) {
                state_ = State::Lunge;
                timer_ = kLungeTime;
                vel = lock_ * kLungeSpeed * speedScale_;
            }
            break;
        case State::Lunge:
            move(world, vel, dt);
            if (timer_ <= 0) {
                state_ = State::Tired;
                timer_ = kTiredTime;
            }
            break;
        case State::Tired:
            brake(world, dt);
            if (timer_ <= 0) state_ = State::Chase;
            break;
        }
    }

    void draw(World& world) const override {
        using namespace gadfly;
        if (state_ == State::Warn || state_ == State::Lunge) {
            drawBody(world, SpriteId::GadflyLunge, state_ == State::Warn ? 0 : 1, {.flip = lock_.x < 0});
        } else {
            Vec2 hero = world.player().center();
            bool left = std::abs(vel.x) > 1 ? vel.x < 0 : hero.x < pos.x;
            drawBody(world, SpriteId::GadflyFly, loopFrame(world, SpriteId::GadflyFly), {.flip = left});
        }
        world.addLight(pos, kLightRadius, kLightColor);
        if (state_ == State::Warn) {
            float p = elapsed(timer_, kWarnTime);
            drawWarning(world, p, kWarnColor);
            drawAim(world, lock_, p, kWarnColor);
        }
        drawHealthBar(world);
    }

private:
    enum class State { Chase, Warn, Lunge, Tired };

    // Slows to a stop while still drifting.
    void brake(World& world, float dt) {
        vel *= std::exp(-gadfly::kBrake * dt);
        move(world, vel, dt);
    }

    State state_ = State::Chase;
    float timer_ = 0;
    Vec2 lock_;
};

namespace spartos {
constexpr Vec2 kStandBody{16, 26};
constexpr Vec2 kPileBody{24, 8};
constexpr float kHp = 38;
constexpr int kXp = 6;
constexpr float kWakeRange = 95;
constexpr float kRiseTime = 0.5f;
constexpr float kChaseSpeed = 68;
constexpr float kLungeRange = 38;
constexpr float kWarnTime = 0.35f;
constexpr float kLungeSpeed = 260;
constexpr float kLungeTime = 0.22f;
constexpr float kRecoverTime = 0.55f;
constexpr float kCollapseHealth = 0.3f;
constexpr float kCollapseTime = 3.5f;
constexpr float kStuckProgress = 0.3f;
constexpr float kStuckTime = 0.25f;
constexpr float kSidestepTime = 0.5f;
constexpr Color kWarnColor{255, 240, 200, 255};
}  // namespace spartos

// Name and sprites of a spartos or an automaton.
struct SpartosLook {
    const char* name;
    SpriteId pile, rise, walk, lunge;
};

constexpr SpartosLook kSpartosLook{"Spartos", SpriteId::SpartosPile, SpriteId::SpartosRise, SpriteId::SpartosWalk,
                                   SpriteId::SpartosLunge};
constexpr SpartosLook kAutomatonLook{"Automaton", SpriteId::AutomatonPile, SpriteId::AutomatonRise,
                                     SpriteId::AutomatonWalk, SpriteId::AutomatonLunge};

// Spartos, a sown hoplite (or an automaton of scrap bronze): lies as a heap, rises to chase and lunge, and
// collapses once before dying. A summoned one rises at once.
class Spartos final : public Regular {
public:
    Spartos(Vec2 at, const World& world, const SpartosLook& look, bool summoned)
        : Regular(look.name, at, world, spartos::kStandBody, spartos::kHp, spartos::kXp, false),
          look_(look),
          awake_(summoned) {
        lieDown();
        touchHurts = false;
    }

    void update(World& world, float dt) override {
        using namespace spartos;
        if (!tick(world, dt)) return;
        timer_ -= dt;
        Vec2 hero = world.player().center();
        switch (state_) {
        case State::Dormant:
            if (awake_ || distance(pos, hero) < kWakeRange) {
                awake_ = true;
                tryRise(world);
            }
            break;
        case State::Collapsed:
            if (timer_ <= 0) tryRise(world);
            break;
        case State::Rising:
            if (timer_ <= 0) {
                state_ = State::Chase;
                touchHurts = true;
            }
            break;
        case State::Chase:
            chase(world, hero, dt);
            if (distance(pos, hero) < kLungeRange) {
                state_ = State::Warn;
                timer_ = kWarnTime;
                lock_ = heading(pos, hero);
                announce(world);
            }
            break;
        case State::Warn:
            if (timer_ <= 0) {
                state_ = State::Lunge;
                timer_ = kLungeTime;
                vel = lock_ * kLungeSpeed * speedScale_;
            }
            break;
        case State::Lunge: {
            MoveResult hit = move(world, vel, dt);
            if (timer_ <= 0 || hit.hitX || hit.hitY) {
                state_ = State::Recover;
                timer_ = kRecoverTime;
                vel = {};
            }
            break;
        }
        case State::Recover:
            if (timer_ <= 0) state_ = State::Chase;
            break;
        }
        if (std::abs(vel.x) > 1) facingRight_ = vel.x > 0;
        else if (state_ == State::Warn) facingRight_ = lock_.x > 0;
    }

    bool hurt(World& world, float amount, Vec2 knockback, Hit hit) override {
        if (!Enemy::hurt(world, amount, knockback, hit)) return false;
        if (state_ == State::Dormant) awake_ = true;
        if (dead && !collapsedOnce_) {
            dead = false;
            collapsedOnce_ = true;
            hp = maxHp * spartos::kCollapseHealth;
            if (standing_) lieDown();
            state_ = State::Collapsed;
            timer_ = spartos::kCollapseTime;
            touchHurts = false;
            vel = {};
        }
        if (!standing_) knock = {};
        return true;
    }

    void draw(World& world) const override {
        using namespace spartos;
        BodyLook look{.flip = !facingRight_};
        if (!standing_) {
            drawBody(world, look_.pile, 0, look);
        } else if (state_ == State::Rising) {
            int frame = world.theme().frameFor(look_.rise, elapsed(timer_, kRiseTime));
            drawBody(world, look_.rise, frame, look);
        } else if (state_ == State::Warn || state_ == State::Lunge) {
            drawBody(world, look_.lunge, 0, look);
        } else {
            int frame = state_ == State::Chase ? loopFrame(world, look_.walk) : 0;
            drawBody(world, look_.walk, frame, look);
        }
        if (state_ == State::Warn) {
            float p = elapsed(timer_, kWarnTime);
            drawWarning(world, p, kWarnColor);
            drawAim(world, lock_, p, kWarnColor);
        }
        drawHealthBar(world);
    }

private:
    enum class State { Dormant, Rising, Chase, Warn, Lunge, Recover, Collapsed };

    static constexpr float kFeetShift = (spartos::kStandBody.y - spartos::kPileBody.y) / 2;

    // Turns the body into a pile, keeping the feet where they are.
    void lieDown() {
        pos.y += kFeetShift;
        size = spartos::kPileBody;
        standing_ = false;
    }

    // Stands up into the rising state if there is room above the pile.
    void tryRise(World& world) {
        Vec2 at{pos.x, pos.y - kFeetShift};
        if (world.blocked(Rect::centered(at, spartos::kStandBody), flying)) return;
        pos = at;
        size = spartos::kStandBody;
        standing_ = true;
        state_ = State::Rising;
        timer_ = spartos::kRiseTime;
    }

    // Walks toward the hero, sidestepping when an obstacle stops progress.
    void chase(World& world, Vec2 hero, float dt) {
        using namespace spartos;
        Vec2 dir = heading(pos, hero);
        if (sidestep_ > 0) {
            sidestep_ -= dt;
            dir = Vec2{-dir.y, dir.x} * sideSign_;
        }
        vel = dir * kChaseSpeed * speedScale_;
        Vec2 before = pos;
        MoveResult hit = move(world, vel, dt);
        float expected = length(vel) * pace() * dt;
        bool stalled = (hit.hitX || hit.hitY) && distance(before, pos) < expected * kStuckProgress;
        stuck_ = stalled ? stuck_ + dt : 0;
        if (stuck_ > kStuckTime) {
            stuck_ = 0;
            sidestep_ = kSidestepTime;
            sideSign_ = world.rng().chance(0.5f) ? 1.f : -1.f;
        }
    }

    SpartosLook look_;
    State state_ = State::Dormant;
    float timer_ = 0;
    float stuck_ = 0;
    float sidestep_ = 0;
    float sideSign_ = 1;
    Vec2 lock_;
    bool awake_;
    bool standing_ = true;
    bool collapsedOnce_ = false;
    bool facingRight_ = false;
};

namespace bull {
constexpr Vec2 kBody{28, 22};
constexpr float kHp = 60;
constexpr int kXp = 8;
constexpr float kWalkSpeed = 42;
constexpr float kStopDistance = 30;
constexpr float kCooldownMin = 1.6f, kCooldownMax = 2.6f;
constexpr float kChargeRange = 230;
constexpr float kPawTime = 0.75f;
constexpr float kChargeSpeed = 300;
constexpr float kChargeTime = 1.0f;
constexpr float kLaneLength = 180;
constexpr float kLaneHalfWidth = 11;
constexpr float kBreathWarn = 0.35f;
constexpr float kBreathTime = 0.7f;
constexpr float kBreathEvery = 0.07f;
constexpr float kBreathSpread = 22 * kDeg;
constexpr float kBreathSpeed = 150;
constexpr float kBreathLife = 0.55f;
constexpr float kBreathRadius = 5;
constexpr float kRecoverTime = 0.8f;
constexpr float kWallShake = 3;
constexpr Color kWarnColor{255, 140, 60, 255};
constexpr Color kFlame{255, 150, 50, 255};
constexpr float kLightRadius = 22;
constexpr Color kLightColor{255, 140, 60, 140};
}  // namespace bull

// Bronze Bull: plods after the hero, paws the ground, charges along a lane, then stops to breathe a short
// cone of fire.
class Bull final : public Regular {
public:
    Bull(Vec2 at, World& world)
        : Regular("Bronze Bull", at, world, bull::kBody, bull::kHp, bull::kXp, false),
          timer_(world.rng().real(bull::kCooldownMin, bull::kCooldownMax)) {}

    void update(World& world, float dt) override {
        using namespace bull;
        if (!tick(world, dt)) return;
        timer_ -= dt;
        Vec2 hero = world.player().center();
        switch (state_) {
        case State::Walk:
            if (distance(pos, hero) > kStopDistance) {
                vel = heading(pos, hero) * kWalkSpeed * speedScale_;
                move(world, vel, dt);
            }
            if (timer_ <= 0 && distance(pos, hero) < kChargeRange) {
                state_ = State::Paw;
                timer_ = kPawTime;
                lock_ = heading(pos, hero);
                vel = {};
                announce(world);
            }
            break;
        case State::Paw:
            if (timer_ <= 0) {
                state_ = State::Charge;
                timer_ = kChargeTime;
                vel = lock_ * kChargeSpeed * speedScale_;
            }
            break;
        case State::Charge: {
            MoveResult hit = move(world, vel, dt);
            if (hit.hitX || hit.hitY) world.shake(kWallShake);
            if (timer_ <= 0 || hit.hitX || hit.hitY) {
                state_ = State::BreathWarn;
                timer_ = kBreathWarn;
                vel = {};
                lock_ = heading(pos, hero);
                announce(world);
            }
            break;
        }
        case State::BreathWarn:
            if (timer_ <= 0) {
                state_ = State::Breath;
                timer_ = kBreathTime;
                puff_ = 0;
            }
            break;
        case State::Breath:
            puff_ -= dt;
            while (puff_ <= 0) {
                puff_ += kBreathEvery;
                Vec2 dir = rotated(lock_, world.rng().real(-kBreathSpread, kBreathSpread));
                world.enemyShot(pos + lock_ * (size.x / 2), dir, kBreathSpeed * speedScale_, ShotLook::Fire, kFlame,
                                shotDamage_, kBreathRadius, kBreathLife);
            }
            if (timer_ <= 0) {
                state_ = State::Recover;
                timer_ = kRecoverTime;
            }
            break;
        case State::Recover:
            if (timer_ <= 0) {
                state_ = State::Walk;
                timer_ = world.rng().real(kCooldownMin, kCooldownMax);
            }
            break;
        }
        if (state_ == State::Walk && std::abs(vel.x) > 1) facingRight_ = vel.x > 0;
        else if (state_ != State::Walk && state_ != State::Recover) facingRight_ = lock_.x > 0;
    }

    void draw(World& world) const override {
        using namespace bull;
        BodyLook look{.flip = !facingRight_};
        switch (state_) {
        case State::Walk: drawBody(world, SpriteId::BullWalk, loopFrame(world, SpriteId::BullWalk), look); break;
        case State::Paw:
        case State::Recover: drawBody(world, SpriteId::BullWalk, 0, look); break;
        case State::Charge: drawBody(world, SpriteId::BullCharge, loopFrame(world, SpriteId::BullCharge), look); break;
        case State::BreathWarn: drawBody(world, SpriteId::BullBreath, 0, look); break;
        case State::Breath: drawBody(world, SpriteId::BullBreath, 1, look); break;
        }
        world.addLight(pos, kLightRadius * (state_ == State::Breath ? 2.f : 1.f), kLightColor);
        if (state_ == State::Paw) {
            float p = elapsed(timer_, kPawTime);
            Vec2 from = pos, to = pos + lock_ * kLaneLength;
            Vec2 side = Vec2{-lock_.y, lock_.x} * kLaneHalfWidth;
            Color c = kWarnColor.faded(0.35f + 0.65f * p);
            world.drawAfterLighting([&world, from, to, side, c] {
                Gfx& gfx = world.gfx();
                gfx.line(from + side, to + side, c.faded(0.5f));
                gfx.line(from - side, to - side, c.faded(0.5f));
                gfx.line(from, to, c);
            });
            drawWarning(world, p, kWarnColor);
        }
        if (state_ == State::BreathWarn) {
            float p = elapsed(timer_, kBreathWarn);
            drawWarning(world, p, kFlame);
            drawAim(world, rotated(lock_, kBreathSpread), p, kFlame);
            drawAim(world, rotated(lock_, -kBreathSpread), p, kFlame);
        }
        drawHealthBar(world);
    }

private:
    enum class State { Walk, Paw, Charge, BreathWarn, Breath, Recover };

    State state_ = State::Walk;
    float timer_;
    float puff_ = 0;
    Vec2 lock_{1, 0};
    bool facingRight_ = true;
};

}  // namespace

bool Enemy::hurt(World& world, float amount, Vec2 knockback, Hit hit) {
    if (dead || invulnerable || spawning()) return false;
    hp -= amount * damageScale(hit);
    flash = kFlashTime;
    knock += knockback * (boss ? kBossKnockScale : 1.f);
    const PlayerStats& stats = world.player().stats;
    switch (hit) {
    case Hit::Fire:
        heat = heatAfterForge(heat, stats.has(ItemId::SmithTongs));
        heatTimer = kHeatHold;
        break;
    case Hit::Frost:
        slow = kSlowTime;
        if (!boss && stats.has(ItemId::BoreasBreath)) {
            frozen = kFreezeTime;
            world.audio().play(Sfx::Freeze, kFreezeGain);
        }
        break;
    case Hit::Drain: tempered = kTemperMark; break;
    case Hit::Shock:
        if (shockMakesBrittle(heat)) {
            brittle = kBrittleTime;
            if (stats.has(ItemId::GoldenNet)) {
                if (boss) slow = std::max(slow, kBrittleTime);
                else held = kBrittleTime;
            }
        }
        heat = 0;
        heatTimer = 0;
        break;
    case Hit::Shatter:
        brittle = 0;
        held = 0;
        break;
    case Hit::Hammer: break;
    }
    if (hp <= 0) {
        hp = 0;
        dead = true;
    }
    return true;
}

bool Enemy::tick(World& world, float dt) {
    age += dt;
    flash = std::max(0.f, flash - dt);
    slow = std::max(0.f, slow - dt);
    frozen = std::max(0.f, frozen - dt);
    brittle = std::max(0.f, brittle - dt);
    held = std::max(0.f, held - dt);
    stagger = std::max(0.f, stagger - dt);
    tempered = std::max(0.f, tempered - dt);
    heatTimer = std::max(0.f, heatTimer - dt);
    if (heatTimer <= 0) heat = 0;
    if (knock != Vec2{}) {
        MoveResult hit = world.moveBody(pos, size, knock * dt, flying);
        if (hit.hitX) knock.x = 0;
        if (hit.hitY) knock.y = 0;
        knock *= std::exp(-kKnockDamping * dt);
        if (length(knock) < kKnockRest) knock = {};
    }
    return !spawning() && frozen <= 0 && stagger <= 0;
}

Color Enemy::bodyTint(const BodyLook& look) const {
    float fade = std::clamp(age / kSpawnTime, 0.f, 1.f);
    Color frost = frozen > 0 ? kFrozenTint : slow > 0 ? kSlowTint : Color{};
    if (brittle > 0) frost = modulate(frost, kBrittleTint);
    return modulate(look.tint, frost).faded(fade * look.alpha);
}

void Enemy::drawBody(World& world, SpriteId sprite, int frame, const BodyLook& look) const {
    Gfx& gfx = world.gfx();
    const Theme& theme = world.theme();
    if (look.shadow) {
        float fade = std::clamp(age / kSpawnTime, 0.f, 1.f) * look.alpha;
        Vec2 ground{pos.x, body().bottom() + (flying ? kFlierShadowDrop : kWalkerShadowDrop)};
        float width = size.x * kShadowScale * (flying ? kFlierShadowScale : 1.f);
        world.drawShadow(ground, width, fade * (flying ? kFlierShadowAlpha : 1.f));
    }

    DrawOpts opts{.tint = bodyTint(look), .flipX = look.flip, .angleDeg = look.angleDeg};
    Vec2 at = pos + look.offset;
    theme.draw(gfx, sprite, frame, at, opts, look.scale);
    float alpha = opts.tint.a / 255.f;
    opts.blend = Blend::Additive;
    for (Color overlay : overlays(alpha)) {
        opts.tint = overlay;
        theme.draw(gfx, sprite, frame, at, opts, look.scale);
    }
    if (heat > 0) world.addLight(pos, kHeatLightBase + kHeatLightPerHeat * heat, kHeatGlow);
}

void Enemy::drawBodyRegion(World& world, const Sprite& sprite, Rect dst, const BodyLook& look) const {
    Gfx& gfx = world.gfx();
    DrawOpts opts{.tint = bodyTint(look), .flipX = look.flip};
    gfx.draw(sprite, dst, opts);
    float alpha = opts.tint.a / 255.f;
    opts.blend = Blend::Additive;
    for (Color overlay : overlays(alpha)) {
        opts.tint = overlay;
        gfx.draw(sprite, dst, opts);
    }
}

std::vector<Color> Enemy::overlays(float alpha) const {
    std::vector<Color> out;
    if (heat > 0) out.push_back(kHeatGlow.faded(kHeatGlowAlpha * static_cast<float>(heat) / kHeatMax * alpha));
    if (brittle > 0) {
        float flicker = std::sin(age * kBrittleFlicker) > 0 ? kBrittleFlashAlpha : kBrittleGlowAlpha;
        out.push_back(kBrittleFlash.faded(flicker * alpha));
    }
    if (flash > 0) out.push_back(Color{}.faded(flash / kFlashTime * alpha));
    return out;
}

void Enemy::drawHealthBar(World& world) const {
    if (boss || dead) return;
    Rect bar = Rect::centered({pos.x, body().top() - kHealthBarGap}, kHealthBarSize);
    drawSmithMarks(world, {pos.x, bar.top() - kPipSize.y - 2});
    if (hp >= maxHp) return;
    float fill = std::clamp(hp / maxHp, 0.f, 1.f);
    world.drawAfterLighting([&world, bar, fill] {
        Gfx& gfx = world.gfx();
        gfx.fillRect(bar.grown(1), kHealthBarBack);
        gfx.fillRect({bar.x, bar.y, bar.w * fill, bar.h}, kHealthBarFill);
    });
}

void Enemy::drawSmithMarks(World& world, Vec2 at) const {
    if (dead || (heat <= 0 && brittle <= 0)) return;
    int pips = heat;
    bool cracked = brittle > 0 && std::sin(age * kBrittleFlicker) > -0.5f;
    world.drawAfterLighting([&world, at, pips, cracked] {
        Gfx& gfx = world.gfx();
        float w = kHeatMax * (kPipSize.x + kPipGap) - kPipGap;
        float x = std::round(at.x - w / 2), y = std::round(at.y);
        for (int i = 0; i < pips; ++i) {
            Rect pip{x + i * (kPipSize.x + kPipGap), y, kPipSize.x, kPipSize.y};
            gfx.fillRect(pip.grown(1), kPipBack);
            gfx.fillRect(pip, kHeatGlow);
        }
        if (cracked) {
            Vec2 c{std::round(at.x), y + 1};
            gfx.line(c + Vec2{-4, -3}, c + Vec2{0, 1}, kBrittleMark);
            gfx.line(c + Vec2{0, 1}, c + Vec2{4, -3}, kBrittleMark);
        }
    });
}

void Enemy::drawWarning(World& world, float progress, Color color) const {
    float p = std::clamp(progress, 0.f, 1.f);
    float base = std::max(size.x, size.y) * 0.5f;
    Vec2 at = pos;
    world.drawAfterLighting([&world, at, base, p, color] {
        Gfx& gfx = world.gfx();
        gfx.ring(at, base + 4 + 14 * p, 2, color.faded(0.35f + 0.65f * p));
        gfx.ring(at, base + 2, 1, color.faded(0.5f * p));
    });
}

std::unique_ptr<Enemy> makeEnemy(EnemyKind kind, Vec2 pos, World& world, bool summoned) {
    switch (kind) {
    case EnemyKind::Jelly: return std::make_unique<Jellyfish>(pos, world);
    case EnemyKind::Bird: return std::make_unique<Bird>(pos, world);
    case EnemyKind::Nephele: return std::make_unique<Nephele>(pos, world);
    case EnemyKind::Tripod: return std::make_unique<Tripod>(pos, world);
    case EnemyKind::Gadfly: return std::make_unique<Gadfly>(pos, world);
    case EnemyKind::Spartos: return std::make_unique<Spartos>(pos, world, kSpartosLook, summoned);
    case EnemyKind::Automaton: return std::make_unique<Spartos>(pos, world, kAutomatonLook, summoned);
    case EnemyKind::Bull: return std::make_unique<Bull>(pos, world);
    case EnemyKind::Crab: return std::make_unique<Crab>(pos, world);
    case EnemyKind::Wisp:
    case EnemyKind::Count: break;
    }
    return std::make_unique<Wisp>(pos, world);
}

}  // namespace hh
