#pragma once

#include <vector>

#include "core/input.h"
#include "core/math.h"
#include "game/defs.h"

namespace hh {

class Enemy;
class World;

// Plays the game on its own for soak tests: fights what is in the room,
// collects loot, then explores toward the portal.
class Bot {
public:
    Input think(World& world, float dt);

private:
    // Identifies a chest or pickup the bot has given up on reaching.
    struct GoalKey {
        int area = 0, floor = 0, room = 0, kind = 0, x = 0, y = 0;
        bool operator==(const GoalKey&) const = default;
    };

    Vec2 fight(World& world, Input& input);
    void chooseFlame(World& world, const Enemy* target, Input& input, float dt);
    Vec2 explore(World& world, Input& input, float dt);
    // Steers out of the path of enemy shots about to hit, harder the sooner they would land.
    Vec2 dodgeShots(World& world) const;
    Vec2 walkThroughDoor(World& world, int door) const;
    Vec2 avoidance(World& world, bool walls, bool lava) const;
    bool pursue(const GoalKey& key, float dt);
    int chooseDoor(World& world) const;

    Vec2 lastPos_;
    float stuckTimer_ = 0;
    float wanderTimer_ = 0;
    Vec2 wanderDir_;
    int wanderCount_ = 0;
    float time_ = 0;
    int ticks_ = 0;
    GoalKey goal_;
    bool hasGoal_ = false;
    float goalTimer_ = 0;
    float quenchTimer_ = 0;
    float hugTimer_ = 0;
    float backOff_ = 0;
    std::vector<GoalKey> skipped_;
};

}  // namespace hh
