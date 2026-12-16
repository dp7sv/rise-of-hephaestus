#pragma once

#include <memory>
#include <string_view>
#include <vector>

#include "core/gfx.h"
#include "game/defs.h"
#include "game/roomdata.h"
#include "game/theme.h"

namespace hh {

class World;

inline constexpr float kSpawnTime = 0.7f;

// How Enemy::drawBody shows a frame: mirroring, opacity, tint, scale and rotation about the
// anchor, whether a ground shadow is drawn, and where the anchor sits relative to the body centre.
struct BodyLook {
    bool flip = false;
    float alpha = 1;
    Color tint{};
    Vec2 scale{1, 1};
    float angleDeg = 0;
    bool shadow = true;
    Vec2 offset{};
};

// Anything hostile in a room. Position is the centre of the body box.
class Enemy {
public:
    Enemy(std::string_view enemyName, Vec2 at) : name(enemyName), pos(at) {}
    virtual ~Enemy() = default;

    virtual void update(World& world, float dt) = 0;
    virtual void draw(World& world) const = 0;
    // Applies a hit. Forge adds heat, Quench slows, Temper marks, Shock spends the heat and may leave the foe
    // brittle, Shatter ends brittleness. Returns false when it had no effect.
    virtual bool hurt(World& world, float amount, Vec2 knockback, Hit hit);
    // Called once when the enemy is removed after dying.
    virtual void onDeath(World&) {}
    // Multiplier applied to a hit's damage: below 1 for armour, above 1 for an opening.
    virtual float damageScale(Hit) const { return 1; }

    Rect body() const { return Rect::centered(pos, size); }
    // Enemies fade in for a moment and neither act nor hurt while they do.
    bool spawning() const { return age < kSpawnTime; }
    // Movement multiplier from frost, the Golden Net and hammer blows: 0 frozen, held or staggered, 0.5
    // slowed, 1 normal.
    float pace() const { return frozen > 0 || held > 0 || stagger > 0 ? 0.f : slow > 0 ? 0.5f : 1.f; }
    // Draws the heat pips and brittle mark centred above a point, after lighting.
    void drawSmithMarks(World& world, Vec2 at) const;

    std::string_view name;
    Vec2 pos, vel, knock;
    Vec2 size{20, 20};
    float hp = 10, maxHp = 10;
    int contactDamage = 1;
    int xp = 3;
    float age = 0;
    float flash = 0;
    float slow = 0;
    float frozen = 0;
    // Forge heat from 0 to kHeatMax, lost kHeatHold seconds after the last Forge hit.
    int heat = 0;
    float heatTimer = 0;
    // Seconds left brittle after a thermal shock; a hammer blow shatters it.
    float brittle = 0;
    // Seconds left held in place by the Golden Net.
    float held = 0;
    // Seconds left reeling from a hammer blow, unable to act or hurt on touch.
    float stagger = 0;
    // Seconds left of a Temper mark; a foe that dies marked feeds the hero essence.
    float tempered = 0;
    bool dead = false;
    bool flying = true;
    bool boss = false;
    bool invulnerable = false;
    // True for things lying on the floor, drawn beneath everything that stands.
    bool flat = false;
    // False for things that must not keep the doors shut, like the Whirlpool.
    bool blocksClear = true;
    // False while the body should not hurt on touch.
    bool touchHurts = true;

protected:
    // Advances age, flash, frost and knockback. Returns false while the
    // enemy cannot act (still spawning, frozen or staggered).
    bool tick(World& world, float dt);
    // Draws a theme frame with its anchor on the body centre plus the look's offset, with shadow,
    // spawn fade, frost tint and hit flash.
    void drawBody(World& world, SpriteId sprite, int frame, const BodyLook& look = {}) const;
    // Draws part of a frame into a rectangle with the same fade, frost tint and hit flash as drawBody.
    void drawBodyRegion(World& world, const Sprite& sprite, Rect dst, const BodyLook& look = {}) const;
    // Small bar above the body, shown once damaged; drawn after lighting.
    void drawHealthBar(World& world) const;
    // Expanding ring used to warn of an attack, drawn after lighting; progress runs 0 to 1.
    void drawWarning(World& world, float progress, Color color) const;

private:
    // Look's tint with the spawn fade, frost and brittleness applied.
    Color bodyTint(const BodyLook& look) const;
    // Additive tints drawn over the body for heat, a brittle flicker and the hit flash.
    std::vector<Color> overlays(float alpha) const;
};

// Creates a regular enemy scaled for the world's tier. A summoned one skips lying dormant.
std::unique_ptr<Enemy> makeEnemy(EnemyKind kind, Vec2 pos, World& world, bool summoned = false);

// Spawns the area's boss, and anything that fights beside it, into the current room.
void spawnBoss(World& world);

}  // namespace hh
