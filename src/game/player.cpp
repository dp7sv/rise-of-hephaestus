#include "game/player.h"

#include <array>
#include <cmath>
#include <format>

#include "game/world.h"

namespace hh {

namespace {

constexpr float kWaterSlow = 0.55f;
constexpr float kMoveThreshold = 0.1f;

constexpr float kDodgeTime = 0.22f;
constexpr float kDodgeSpeed = 430;
constexpr float kDodgeCooldown = 0.9f;
constexpr float kDodgeCooldownWings = 0.45f;
constexpr float kTrailInterval = 0.04f;
constexpr float kTrailLife = 0.25f;

constexpr float kShotSpeed = 270;
constexpr float kShotRadius = 5;
constexpr float kShotLife = 0.85f;
constexpr float kForgeSpeedScale = 1.25f;
constexpr float kForgeRadius = 6.5f;
constexpr float kForgeLife = 1.0f;
constexpr float kShotMuzzle = 10;
constexpr float kTwinOffset = 5;
constexpr float kTwinDamageScale = 0.7f;
constexpr float kQuenchDamageScale = 0.6f;
constexpr float kTemperDamageScale = 0.4f;
constexpr float kFireGain = 0.5f;

constexpr float kMeleeCooldown = 0.42f;
constexpr float kMeleeReach = 50;
constexpr float kMeleeHalfAngle = 60 * kPi / 180;
constexpr float kMeleeDamageScale = 2.2f;
constexpr float kMeleeKnockback = 220;
constexpr float kMaulReach = 60;
constexpr float kMaulHalfAngle = 80 * kPi / 180;
constexpr float kMaulDamageScale = 1.6f;
constexpr float kWhetstoneBonus = 0.2f;
constexpr float kHarmoniaScale = 1.5f;
constexpr float kSlashTime = 0.16f;

constexpr float kHurtSafety = 1.1f;
constexpr float kHurtSafetyStyx = 1.7f;
constexpr float kBlockSafety = 0.6f;
constexpr float kRekindleSafety = 2;
constexpr int kRekindleBurst = 50;
constexpr float kRekindleBurstSpeed = 150;
constexpr float kRekindleShake = 5;
constexpr float kHurtKnockback = 160;
constexpr float kKnockbackDamping = 10;
constexpr float kPoseTime = 0.8f;
constexpr float kKneelTime = 0.5f;
constexpr float kBlinkRate = 16;

constexpr float kCastTime = 2 / 7.f;
constexpr Vec2 kFootSize{12, 7};
constexpr float kFootOffset = 3;
constexpr float kTextRise = 20;
constexpr float kShadowWidth = 18;
constexpr float kHandReach = 10;
constexpr float kHandLight = 30;
constexpr float kShieldRadius = 18;
constexpr float kDodgeAlpha = 0.5f;
constexpr float kTrailAlpha = 0.5f;

constexpr Color kHurtColor{220, 40, 40, 255};
constexpr Color kHealColor{110, 230, 110, 255};
constexpr Color kGoldColor{255, 210, 80, 255};
constexpr Color kBlockColor{200, 210, 230, 255};
constexpr Color kRekindleColor{255, 170, 60, 255};
constexpr const char* kRekindleLine = "Not yet. Prometheus stole this fire from my forge; tonight it pays me back.";
constexpr Color kShieldRingColor{200, 210, 230, 60};

// Down, side and up variants of one hero action, in that order.
using HeroSet = std::array<SpriteId, 3>;
constexpr HeroSet kIdle{SpriteId::HeroIdleDown, SpriteId::HeroIdleSide, SpriteId::HeroIdleUp};
constexpr HeroSet kWalk{SpriteId::HeroWalkDown, SpriteId::HeroWalkSide, SpriteId::HeroWalkUp};
constexpr HeroSet kCast{SpriteId::HeroCastDown, SpriteId::HeroCastSide, SpriteId::HeroCastUp};
constexpr HeroSet kSlash{SpriteId::HeroSlashDown, SpriteId::HeroSlashSide, SpriteId::HeroSlashUp};
constexpr HeroSet kDash{SpriteId::HeroDashDown, SpriteId::HeroDashSide, SpriteId::HeroDashUp};

// Picks the down, side or up sprite of a set for the dominant axis of a direction; side mirrors for left.
SpriteId cardinal(const HeroSet& set, Vec2 dir, bool& flip) {
    flip = false;
    if (std::abs(dir.x) >= std::abs(dir.y)) {
        flip = dir.x < 0;
        return set[1];
    }
    return set[dir.y < 0 ? 2 : 0];
}

}  // namespace

// Restores the starting stats and clears all transient state.
void Player::reset() {
    bool keepGod = god;
    *this = Player{};
    god = keepGod;
}

// Advances one tick: movement, dodge, flames, hammer and timers.
void Player::update(World& world, const Input& input, float dt) {
    if (dead()) {
        deathTimer_ += dt;
        external_ = {};
        return;
    }

    animTime_ += dt;
    fireAnimTimer_ = std::max(fireAnimTimer_ - dt, 0.f);
    meleeCooldown_ = std::max(meleeCooldown_ - dt, 0.f);
    slashTimer_ = std::max(slashTimer_ - dt, 0.f);
    dodgeTimer_ = std::max(dodgeTimer_ - dt, 0.f);
    dodgeCooldown_ = std::max(dodgeCooldown_ - dt, 0.f);
    invulnTimer_ = std::max(invulnTimer_ - dt, 0.f);
    poseTimer_ = std::max(poseTimer_ - dt, 0.f);
    updateTrail(world.theme(), dt);

    if (input.selectFire >= 0 && input.selectFire < 3 && static_cast<int>(fire) != input.selectFire) {
        fire = static_cast<FireType>(input.selectFire);
        world.floatText(center() - Vec2{0, kTextRise}, fireName(fire), fireColor(fire));
    } else if (input.cycleFire) {
        fire = static_cast<FireType>((static_cast<int>(fire) + 1) % 3);
        world.floatText(center() - Vec2{0, kTextRise}, fireName(fire), fireColor(fire));
    }

    updateMovement(world, input, dt);
    updateFire(world, input, dt);
    updateMelee(world, input, dt);
}

// Ages the dash afterimages and drops new ones while dashing.
void Player::updateTrail(const Theme& theme, float dt) {
    for (Afterimage& a : trail_) a.life = std::max(a.life - dt, 0.f);
    if (!dodging()) {
        trailTimer_ = 0;
        return;
    }
    trailTimer_ -= dt;
    if (trailTimer_ > 0) return;
    trailTimer_ += kTrailInterval;
    Afterimage& a = trail_[nextTrail_];
    nextTrail_ = (nextTrail_ + 1) % trail_.size();
    a.pos = pos;
    a.pose = currentPose(theme);
    a.life = kTrailLife;
}

// Walks, dashes and applies pushes through the world's collision.
void Player::updateMovement(World& world, const Input& input, float dt) {
    bool canAct = poseTimer_ <= 0;
    Vec2 velocity = external_ + knockback_;
    external_ = {};
    knockback_ *= std::max(0.f, 1 - kKnockbackDamping * dt);

    if (canAct && input.dodge && !dodging() && dodgeCooldown_ <= 0) {
        Vec2 dir = length(input.move) > kMoveThreshold ? normalized(input.move) : facing;
        dodgeDir_ = normalized(dir);
        dodgeTimer_ = kDodgeTime;
        dodgeCooldown_ = stats.has(ItemId::IcarusWings) ? kDodgeCooldownWings : kDodgeCooldown;
        trailTimer_ = 0;
        world.audio().play(Sfx::Dash);
    }

    moving_ = false;
    if (dodging()) {
        velocity += dodgeDir_ * kDodgeSpeed;
    } else if (canAct && length(input.move) > kMoveThreshold) {
        float speed = stats.moveSpeed * (inWater ? kWaterSlow : 1);
        velocity += input.move * speed;
        moving_ = true;
    }

    if (canAct) {
        if (length(input.aim) > 0) facing = normalized(input.aim);
        else if (moving_) facing = normalized(input.move);
    }

    if (velocity != Vec2{}) {
        Vec2 foot = {pos.x, pos.y - kFootOffset};
        world.moveBody(foot, kFootSize, velocity * dt, false);
        pos = {foot.x, foot.y + kFootOffset};
    }
    world.audio().setWalking(moving_);
}

// Fires flames along the aim while the cooldown allows.
void Player::updateFire(World& world, const Input& input, float dt) {
    fireCooldown_ -= dt;
    bool aiming = length(input.aim) > 0;
    if (!aiming || poseTimer_ > 0 || dodging() || fireCooldown_ > 0) {
        fireCooldown_ = std::max(fireCooldown_, 0.f);
        return;
    }
    fireCooldown_ = std::max(fireCooldown_ + 1 / stats.fireRate, 0.f);

    Vec2 dir = normalized(input.aim);
    bool forge = stats.has(ItemId::GreatBellows);
    float damage = power();
    if (fire == FireType::Quench) damage *= kQuenchDamageScale;
    if (fire == FireType::Temper) damage *= kTemperDamageScale;

    Projectile shot;
    shot.pos = center() + dir * kShotMuzzle;
    shot.vel = dir * kShotSpeed * (forge ? kForgeSpeedScale : 1);
    shot.radius = forge ? kForgeRadius : kShotRadius;
    shot.life = forge ? kForgeLife : kShotLife;
    shot.fromPlayer = true;
    shot.fire = fire;
    shot.look = ShotLook::Fire;
    shot.tint = fireColor(fire);
    shot.pierce = stats.has(ItemId::PiercingEmbers) ? 1 : 0;
    shot.damage = damage;

    if (stats.has(ItemId::TwinFlames)) {
        Vec2 side = Vec2{-dir.y, dir.x} * kTwinOffset;
        shot.damage = damage * kTwinDamageScale;
        Projectile second = shot;
        shot.pos += side;
        second.pos -= side;
        world.spawnShot(shot);
        world.spawnShot(second);
    } else {
        world.spawnShot(shot);
    }

    fireAnimTimer_ = kCastTime;
    world.audio().play(fire == FireType::Quench     ? Sfx::FireFrost
                       : fire == FireType::Temper ? Sfx::FireSoul
                                                   : Sfx::Fireball,
                       kFireGain);
}

// Swings the hammer in the facing direction.
void Player::updateMelee(World& world, const Input& input, float) {
    if (!input.melee || poseTimer_ > 0 || dodging() || meleeCooldown_ > 0) return;
    bool maul = stats.has(ItemId::CyclopsMaul);
    meleeCooldown_ = kMeleeCooldown;
    slashDir_ = facing;
    slashTimer_ = kSlashTime;
    float whetstone = 1 + kWhetstoneBonus * static_cast<float>(stats.count(ItemId::Whetstone));
    float damage = power() * kMeleeDamageScale * (maul ? kMaulDamageScale : 1) * whetstone;
    world.meleeSweep(center(), slashDir_, maul ? kMaulReach : kMeleeReach,
                     maul ? kMaulHalfAngle : kMeleeHalfAngle, damage, kMeleeKnockback);
    world.audio().play(Sfx::Slash);
}

// Takes a hit unless invulnerable or shielded; `throughDash` hits a dashing hero too. Returns true when
// health was lost.
bool Player::hurt(World& world, int amount, Vec2 from, bool throughDash) {
    bool safe = throughDash ? god || invulnTimer_ > 0 || dead() : invulnerable();
    if (safe || amount <= 0) return false;
    Vec2 text = center() - Vec2{0, kTextRise};

    if (shieldReady_) {
        shieldReady_ = false;
        invulnTimer_ = kBlockSafety;
        world.audio().play(Sfx::Block);
        world.floatText(text, "Blocked", kBlockColor);
        world.burst(center(), kBlockColor, 10);
        return false;
    }

    knockback_ = normalized(pos - from) * kHurtKnockback;
    if (stats.hp - amount <= 0 && stats.has(ItemId::StolenFire) && !stats.fireSpent) {
        stats.fireSpent = true;
        stats.hp = std::max(1, (stats.maxHp + 1) / 2);
        invulnTimer_ = kRekindleSafety;
        world.audio().play(Sfx::LevelUp);
        world.burst(center(), kRekindleColor, kRekindleBurst, kRekindleBurstSpeed);
        world.shake(kRekindleShake);
        world.floatText(text, "Rekindled", kRekindleColor);
        world.say(kRekindleLine);
        return true;
    }

    stats.hp = std::max(stats.hp - amount, 0);
    invulnTimer_ = stats.has(ItemId::StyxWater) ? kHurtSafetyStyx : kHurtSafety;
    world.audio().play(Sfx::Hurt);
    world.burst(center(), kHurtColor, 12);

    if (dead()) {
        world.audio().play(Sfx::Death);
        world.audio().setWalking(false);
        deathTimer_ = 0;
        dodgeTimer_ = 0;
        slashTimer_ = 0;
        poseTimer_ = 0;
        moving_ = false;
        knockback_ = {};
    }
    return true;
}

// Moves the feet by a distance through the world's collision.
void Player::slide(World& world, Vec2 delta) {
    Vec2 foot = {pos.x, pos.y - kFootOffset};
    world.moveBody(foot, kFootSize, delta, false);
    pos = {foot.x, foot.y + kFootOffset};
}

// Base damage of flames and hammer after the Necklace of Harmonia.
float Player::power() const { return stats.damage * (stats.has(ItemId::HarmoniaNecklace) ? kHarmoniaScale : 1.f); }

// Restores health up to the maximum and shows the amount gained.
void Player::heal(World& world, int amount) {
    if (dead() || amount <= 0) return;
    int before = stats.hp;
    stats.hp = std::min(stats.maxHp, stats.hp + amount);
    int gained = stats.hp - before;
    if (gained <= 0) return;
    world.floatText(center() - Vec2{0, kTextRise}, std::format("+{}", gained), kHealColor);
    world.audio().play(Sfx::Heal);
}

// Applies an item, shows its line and strikes the item pose.
void Player::give(World& world, ItemId item) {
    const ItemDef& def = itemDef(item);
    applyItem(stats, item);
    if (item == ItemId::Aegis) shieldReady_ = true;
    world.say(def.line);
    world.floatText(center() - Vec2{0, kTextRise}, def.name, itemClassColor(def.cls));
    world.audio().play(Sfx::Pickup);
    poseTimer_ = kPoseTime;
    invulnTimer_ = std::max(invulnTimer_, kPoseTime);
    dodgeTimer_ = 0;
    moving_ = false;
    world.audio().setWalking(false);
}

// Adds experience and celebrates any level gained.
void Player::addXp(World& world, int amount) {
    if (hh::addXp(stats, amount) <= 0) return;
    world.audio().play(Sfx::LevelUp);
    world.burst(center(), kGoldColor, 20, 90);
    world.floatText(center() - Vec2{0, kTextRise}, "LEVEL UP", kGoldColor);
}

// Adds coins.
void Player::addCoins(World& world, int amount) {
    stats.coins += amount;
    world.audio().play(Sfx::Coin);
}

// Counts a Temper kill and heals once enough essence has gathered.
void Player::addEssence(World& world) {
    if (dead()) return;
    stats.essence += stats.has(ItemId::Ichor) ? 2 : 1;
    while (stats.essence >= kEssencePerHeal) {
        stats.essence -= kEssencePerHeal;
        heal(world, 1);
    }
}

// Moves the hero without colliding and clears momentary motion.
void Player::placeAt(Vec2 feet) {
    pos = feet;
    external_ = {};
    knockback_ = {};
    dodgeTimer_ = 0;
    slashTimer_ = 0;
    trailTimer_ = 0;
    for (Afterimage& a : trail_) a.life = 0;
}

// Re-arms the Aegis for the new room.
void Player::onRoomEntered(World&) { shieldReady_ = stats.has(ItemId::Aegis); }

// Chooses the sprite, frame and mirroring for the current state.
Player::Pose Player::currentPose(const Theme& theme) const {
    Pose p;
    if (dead()) {
        p.sprite = deathTimer_ < kKneelTime ? SpriteId::HeroKneel : SpriteId::HeroDead;
        return p;
    }
    if (poseTimer_ > 0) {
        p.sprite = SpriteId::HeroItemGet;
        return p;
    }
    if (slashTimer_ > 0) {
        p.sprite = cardinal(kSlash, slashDir_, p.flip);
        p.frame = theme.frameFor(p.sprite, 1 - slashTimer_ / kSlashTime);
        return p;
    }
    if (fireAnimTimer_ > 0) {
        p.sprite = cardinal(kCast, facing, p.flip);
        p.frame = theme.frameFor(p.sprite, 1 - fireAnimTimer_ / kCastTime);
        return p;
    }
    if (dodging()) {
        p.sprite = cardinal(kDash, dodgeDir_, p.flip);
        p.frame = theme.frameFor(p.sprite, 1 - dodgeTimer_ / kDodgeTime);
        return p;
    }
    if (moving_) {
        p.sprite = cardinal(kWalk, facing, p.flip);
    } else {
        p.sprite = cardinal(kIdle, facing, p.flip);
    }
    p.frame = theme.frameAt(p.sprite, animTime_);
    return p;
}

// Draws the shadow, afterimages, hero sprite, hand light, Aegis ring and hammer swoosh.
void Player::draw(World& world) const {
    Gfx& gfx = world.gfx();
    const Theme& theme = world.theme();

    world.drawShadow(pos, kShadowWidth);

    for (const Afterimage& a : trail_) {
        if (a.life <= 0) continue;
        Color tint = fireColor(fire).faded(kTrailAlpha * a.life / kTrailLife);
        theme.draw(gfx, a.pose.sprite, a.pose.frame, a.pos, {.tint = tint, .flipX = a.pose.flip});
    }

    bool blinkOff = !dead() && poseTimer_ <= 0 && invulnTimer_ > 0 &&
                    static_cast<int>(invulnTimer_ * kBlinkRate) % 2 == 1;
    if (!blinkOff) {
        Pose p = currentPose(theme);
        Color tint = dodging() ? Color{}.faded(kDodgeAlpha) : Color{};
        theme.draw(gfx, p.sprite, p.frame, pos, {.tint = tint, .flipX = p.flip});
    }

    if (fireAnimTimer_ > 0 && !dead()) {
        world.addLight(center() + facing * kHandReach, kHandLight * fireAnimTimer_ / kCastTime, fireColor(fire));
    }
    if (shieldReady_ && !dead()) gfx.ring(center(), kShieldRadius, 1.5f, kShieldRingColor);
    if (slashTimer_ > 0) drawSlash(world);
}

// Queues fx.slash along the swing, stepped through its frames and scaled to the melee reach and width.
void Player::drawSlash(World& world) const {
    const Theme& theme = world.theme();
    bool maul = stats.has(ItemId::CyclopsMaul);
    float reach = maul ? kMaulReach : kMeleeReach;
    float half = maul ? kMaulHalfAngle : kMeleeHalfAngle;
    Vec2 size = theme.size(SpriteId::FxSlash);
    float sx = reach / std::max(size.x, 1.f);
    float sy = sx * std::sin(half) / std::sin(kMeleeHalfAngle);
    int frame = theme.frameFor(SpriteId::FxSlash, 1 - slashTimer_ / kSlashTime);
    float angle = angleOf(slashDir_) * 180 / kPi;
    Vec2 at = center();
    world.drawAfterLighting([&world, frame, at, angle, sx, sy] {
        world.theme().draw(world.gfx(), SpriteId::FxSlash, frame, at, {.angleDeg = angle}, {sx, sy});
    });
}

}  // namespace hh
