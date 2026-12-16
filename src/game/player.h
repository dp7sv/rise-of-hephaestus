#pragma once

#include <array>

#include "core/input.h"
#include "game/items.h"
#include "game/theme.h"

namespace hh {

class World;

// The hero. Position is the centre of the feet.
class Player {
public:
    // Restores the starting stats for a new run.
    void reset();
    void update(World& world, const Input& input, float dt);
    void draw(World& world) const;

    // Takes damage unless dodging, flashing from a recent hit or shielded.
    // Returns true when health was lost.
    bool hurt(World& world, int amount, Vec2 from, bool throughDash = false);
    void heal(World& world, int amount);
    // Applies an item, shows its line and strikes the item pose.
    void give(World& world, ItemId item);
    void addXp(World& world, int amount);
    void addCoins(World& world, int amount);
    // Counts one Temper kill toward the next heal.
    void addEssence(World& world);
    // Adds an outside velocity for this tick, e.g. a whirlpool's pull.
    void push(Vec2 velocity) { external_ += velocity; }
    // Knocks the hero away with a velocity that fades over a moment.
    void shove(Vec2 velocity) { knockback_ = velocity; }
    // Moves the feet by a distance through the world's collision.
    void slide(World& world, Vec2 delta);
    // Base damage of flames and hammer after the Necklace of Harmonia.
    float power() const;
    // Moves the hero without colliding and clears momentary state.
    void placeAt(Vec2 feet);
    // Called when a new room is entered.
    void onRoomEntered(World& world);

    Rect foot() const { return Rect::centered({pos.x, pos.y - 3}, {12, 7}); }
    Rect body() const { return Rect::centered({pos.x, pos.y - 16}, {12, 22}); }
    Vec2 center() const { return {pos.x, pos.y - 16}; }
    bool dead() const { return stats.hp <= 0; }
    // True once the death animation has played out.
    bool deathFinished() const { return dead() && deathTimer_ > 2.2f; }
    bool dodging() const { return dodgeTimer_ > 0; }
    bool invulnerable() const { return god || dodging() || invulnTimer_ > 0 || dead(); }

    PlayerStats stats;
    Vec2 pos;
    Vec2 facing{0, 1};
    FireType fire = FireType::Forge;
    // Set by the world each tick while the feet are in water.
    bool inWater = false;
    bool god = false;

private:
    void updateMovement(World& world, const Input& input, float dt);
    void updateFire(World& world, const Input& input, float dt);
    void updateMelee(World& world, const Input& input, float dt);
    void updateTrail(const Theme& theme, float dt);

    // A sprite frame and its mirroring.
    struct Pose {
        SpriteId sprite = SpriteId::HeroIdleDown;
        int frame = 0;
        bool flip = false;
    };

    // The hero's frame for the current state.
    Pose currentPose(const Theme& theme) const;
    // Draws the hammer swoosh over the light pass.
    void drawSlash(World& world) const;

    // A fading copy of the sprite left behind while dashing.
    struct Afterimage {
        Vec2 pos;
        Pose pose;
        float life = 0;
    };

    std::array<Afterimage, 6> trail_{};
    size_t nextTrail_ = 0;
    Vec2 external_;
    Vec2 knockback_;
    Vec2 dodgeDir_;
    Vec2 slashDir_;
    float fireCooldown_ = 0;
    float fireAnimTimer_ = 0;
    float meleeCooldown_ = 0;
    float slashTimer_ = 0;
    float dodgeTimer_ = 0;
    float dodgeCooldown_ = 0;
    float invulnTimer_ = 0;
    float poseTimer_ = 0;
    float deathTimer_ = 0;
    float animTime_ = 0;
    float trailTimer_ = 0;
    bool moving_ = false;
    bool shieldReady_ = false;
};

}  // namespace hh
