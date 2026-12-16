#include "game/bot.h"

#include <algorithm>
#include <cmath>
#include <deque>
#include <limits>

#include "game/player.h"
#include "game/world.h"

namespace hh {

namespace {

constexpr float kStuckTime = 0.7f;
constexpr float kStuckDistance = 2;
constexpr float kWanderTime = 0.5f;
constexpr float kMoving = 0.1f;
constexpr float kGiveUpTime = 12;

constexpr float kKeepNear = 80;
constexpr float kKeepFar = 130;
constexpr float kBossNear = 140;
constexpr float kBossFar = 220;
constexpr float kStrafeFlip = 2;
constexpr float kStrafeWeight = 0.8f;
constexpr float kMeleeRange = 34;
constexpr float kDodgeRadius = 90;
constexpr float kDodgeSpeed = 140;
constexpr float kPanicRadius = 22;
constexpr float kAvoidWeight = 1.4f;
constexpr float kShotLookAhead = 0.6f;
constexpr float kShotClearance = 14;
constexpr float kShotDodgeWeight = 2.5f;
constexpr float kZoneMargin = 16;
constexpr float kHugLimit = 1.2f;
constexpr float kBackOffTime = 2;
constexpr float kWallMargin = 48;
constexpr float kLavaMargin = 18;
constexpr int kQuenchHeat = 3;
constexpr float kQuenchHold = 0.7f;
constexpr float kShatterReach = 26;

constexpr float kTakeRange = 14;
constexpr float kPortalStepOff = 48;
constexpr float kDoorInset = 10;
constexpr float kDoorAlign = 14;
constexpr float kDoorReach = 40;
constexpr float kLateralGain = 1.f / 20;
constexpr float kCentreSlack = 20;

enum GoalKind { kChestGoal, kLootGoal, kItemGoal };

constexpr int kNoPath = -2;

// Nearest point of a rectangle to a point.
Vec2 nearestOn(const Rect& r, Vec2 p) {
    return {std::clamp(p.x, r.left(), r.right()), std::clamp(p.y, r.top(), r.bottom())};
}

// True for rooms that hold the floor's way out.
bool hasPortal(const Room& room) { return room.portalOpen || room.portal.has_value(); }

}  // namespace

Input Bot::think(World& world, float dt) {
    time_ += dt;
    ++ticks_;
    Input input;
    Player& player = world.player();
    if (player.dead() || world.inTransition()) {
        stuckTimer_ = 0;
        wanderTimer_ = 0;
        lastPos_ = player.pos;
        return input;
    }

    Vec2 move = world.hostile() ? fight(world, input) : explore(world, input, dt);
    if (!world.hostile()) chooseFlame(world, nullptr, input, dt);

    if (wanderTimer_ > 0) {
        wanderTimer_ -= dt;
        move = wanderDir_;
    } else if (length(move) > kMoving) {
        stuckTimer_ += dt;
        if (stuckTimer_ >= kStuckTime) {
            if (distance(player.pos, lastPos_) <= kStuckDistance) {
                Vec2 side = normalized(Vec2{-move.y, move.x});
                wanderDir_ = wanderCount_++ % 2 == 0 ? side : -side;
                wanderTimer_ = kWanderTime;
                move = wanderDir_;
            }
            stuckTimer_ = 0;
            lastPos_ = player.pos;
        }
    } else {
        stuckTimer_ = 0;
        lastPos_ = player.pos;
    }

    input.move = normalized(move);
    return input;
}

// Aims at the nearest enemy that can be hurt, keeps its distance while strafing,
// swings when close and dodges anything rushing in.
Vec2 Bot::fight(World& world, Input& input) {
    const Player& player = world.player();
    Vec2 me = player.center();
    const Enemy* target = nullptr;
    const Enemy* nearest = nullptr;
    float targetDist = std::numeric_limits<float>::max();
    float nearestDist = targetDist;
    for (const auto& e : world.room().enemies) {
        if (e->dead) continue;
        float d = distance(me, e->pos);
        if (d < nearestDist) {
            nearestDist = d;
            nearest = e.get();
        }
        if (e->invulnerable || e->spawning()) continue;
        if (d < targetDist) {
            targetDist = d;
            target = e.get();
        }
    }

    Vec2 move = avoidance(world, true, true) * kAvoidWeight + dodgeShots(world) * kShotDodgeWeight;
    const Enemy* focus = target ? target : nearest;
    if (!focus) return move + normalized(world.room().walk.center() - player.pos);

    Vec2 to = focus->pos - me;
    float d = length(to);
    Vec2 dir = normalized(to);
    float side = static_cast<int>(time_ / kStrafeFlip) % 2 == 0 ? 1.f : -1.f;
    Vec2 tangent = Vec2{-dir.y, dir.x} * side;
    float lo = focus->boss ? kBossNear : kKeepNear;
    float hi = focus->boss ? kBossFar : kKeepFar;
    backOff_ = std::max(0.f, backOff_ - kTick);
    hugTimer_ = focus->boss && d < kBossNear ? hugTimer_ + kTick : 0;
    if (hugTimer_ > kHugLimit) {
        hugTimer_ = 0;
        backOff_ = kBackOffTime;
    }
    if (target && target->brittle > 0 && backOff_ <= 0) {
        lo = 0;
        hi = std::max(target->size.x, target->size.y) / 2 + kShatterReach;
    }
    float radial = d < lo ? -1.f : d > hi ? 1.f : 0.f;
    move += dir * radial + tangent * kStrafeWeight;

    chooseFlame(world, target, input, kTick);
    if (target) {
        input.aim = dir;
        float reach = d - std::min(target->size.x, target->size.y) / 2;
        if (reach < kMeleeRange && ticks_ % 2 == 0) input.melee = true;
    }

    for (const auto& e : world.room().enemies) {
        if (e->dead || e->spawning()) continue;
        Vec2 rel = me - e->pos;
        float dist = length(rel);
        if (dist > kDodgeRadius) continue;
        bool rushing = dot(e->vel, normalized(rel)) > kDodgeSpeed;
        bool touching = e->touchHurts && e->contactDamage > 0 &&
                        dist < kPanicRadius + std::max(e->size.x, e->size.y) / 2;
        if (rushing || touching) {
            Vec2 away = normalized(rel);
            input.dodge = true;
            return Vec2{-away.y, away.x} * side + away * 0.5f + avoidance(world, true, false);
        }
    }
    return move;
}

// Plays the smith's cycle: Forge by default, one Quench shot once the target holds enough heat.
void Bot::chooseFlame(World& world, const Enemy* target, Input& input, float dt) {
    FireType fire = world.player().fire;
    if (fire == FireType::Quench) {
        quenchTimer_ -= dt;
        bool spent = !target || target->heat == 0;
        if (spent || quenchTimer_ <= 0) input.selectFire = static_cast<int>(FireType::Forge);
        return;
    }
    if (fire != FireType::Forge) {
        input.selectFire = static_cast<int>(FireType::Forge);
        return;
    }
    if (target && target->heat >= kQuenchHeat) {
        input.selectFire = static_cast<int>(FireType::Quench);
        quenchTimer_ = kQuenchHold;
    }
}

// Quiet-room behaviour: chests, loot, items, then the next unexplored room or the portal.
Vec2 Bot::explore(World& world, Input& input, float dt) {
    const Player& player = world.player();
    Room& room = world.room();
    Vec2 pos = player.pos;
    auto keyFor = [&](int kind, Vec2 at) {
        return GoalKey{static_cast<int>(world.area()), world.floor(), world.currentRoom(), kind,
                       static_cast<int>(std::lround(at.x)), static_cast<int>(std::lround(at.y))};
    };
    auto skipped = [&](const GoalKey& key) { return std::ranges::find(skipped_, key) != skipped_.end(); };

    const Prop* chest = nullptr;
    Vec2 chestAt;
    float best = std::numeric_limits<float>::max();
    for (const Prop& prop : room.props) {
        PropType type = prop.type();
        if (!prop.alive || prop.opened || (type != PropType::Chest && type != PropType::SmallChest)) continue;
        std::vector<Rect> feet = prop.feet(world.gfx());
        Vec2 at = feet.empty() ? prop.spriteRect(world.gfx()).center() : feet.front().center();
        float d = distance(pos, at);
        if (d < best && !skipped(keyFor(kChestGoal, prop.pos))) {
            best = d;
            chest = &prop;
            chestAt = at;
        }
    }
    if (chest && pursue(keyFor(kChestGoal, chest->pos), dt)) return normalized(chestAt - pos);

    bool hurt = player.stats.hp < player.stats.maxHp;
    const Pickup* loot = nullptr;
    const Pickup* item = nullptr;
    float lootDist = std::numeric_limits<float>::max();
    float itemDist = lootDist;
    for (const Pickup& p : room.pickups) {
        if (p.dead) continue;
        float d = distance(pos, p.pos);
        bool free = p.price == 0;
        if (free && (p.kind == Pickup::Kind::Coin || (p.kind == Pickup::Kind::Heart && hurt))) {
            if (d < lootDist && !skipped(keyFor(kLootGoal, p.pos))) {
                lootDist = d;
                loot = &p;
            }
            continue;
        }
        bool heals = p.kind == Pickup::Kind::Heart ||
                     (p.kind == Pickup::Kind::Item && itemDef(p.item).cls == ItemClass::Potion);
        bool wanted = heals ? hurt : p.kind == Pickup::Kind::Item;
        bool affordable = free || p.price <= player.stats.coins;
        if (wanted && affordable && d < itemDist && !skipped(keyFor(kItemGoal, p.pos))) {
            itemDist = d;
            item = &p;
        }
    }
    if (loot && pursue(keyFor(kLootGoal, loot->pos), dt)) {
        return normalized(loot->pos - pos) + avoidance(world, false, true);
    }
    if (item && pursue(keyFor(kItemGoal, item->pos), dt)) {
        input.interact = ticks_ % 2 == 0;
        if (world.focusedPickup() == item || itemDist <= kTakeRange) return {};
        return normalized(item->pos - pos) + avoidance(world, false, true);
    }

    hasGoal_ = false;
    int door = chooseDoor(world);
    if (door >= 0) return walkThroughDoor(world, door) + avoidance(world, false, true) * 0.5f;
    if (room.portal && room.portalOpen) {
        if (room.portalArmed) return normalized(*room.portal - pos);
        Vec2 away = room.walk.center() + Vec2{kPortalStepOff, 0} - pos;
        return normalized(away);
    }
    Vec2 toCentre = room.walk.center() - pos;
    return length(toCentre) > kCentreSlack ? normalized(toCentre) : Vec2{};
}

// Steers to just inside a door's trigger, then pushes into the wall so the world sends the hero through.
Vec2 Bot::walkThroughDoor(World& world, int door) const {
    const Door& d = world.room().doors[door];
    Vec2 pos = world.player().pos;
    Vec2 out = toVec(d.side);
    Vec2 across{std::abs(out.y), std::abs(out.x)};
    Vec2 aim = d.trigger.center() - out * kDoorInset;
    Vec2 delta = aim - pos;
    float lateral = dot(delta, across);
    float depth = dot(delta, out);
    if (std::abs(lateral) < kDoorAlign && depth < kDoorReach) {
        return out + across * std::clamp(lateral * kLateralGain, -0.5f, 0.5f);
    }
    return normalized(delta);
}

// Repulsion from walls and corners and from lava and hazard zones near the hero's feet.
Vec2 Bot::avoidance(World& world, bool walls, bool lava) const {
    Vec2 pos = world.player().pos;
    const Room& room = world.room();
    Vec2 push;
    if (walls) {
        const Rect& w = room.walk;
        float left = pos.x - w.left(), right = w.right() - pos.x;
        float top = pos.y - w.top(), bottom = w.bottom() - pos.y;
        if (left < kWallMargin) push.x += (kWallMargin - left) / kWallMargin;
        if (right < kWallMargin) push.x -= (kWallMargin - right) / kWallMargin;
        if (top < kWallMargin) push.y += (kWallMargin - top) / kWallMargin;
        if (bottom < kWallMargin) push.y -= (kWallMargin - bottom) / kWallMargin;
    }
    if (lava) {
        for (const Prop& prop : room.props) {
            if (!prop.alive || prop.type() != PropType::Lava) continue;
            for (const Rect& f : prop.feet(world.gfx())) {
                Vec2 edge = nearestOn(f, pos);
                float d = distance(pos, edge);
                if (d >= kLavaMargin) continue;
                Vec2 away = d > 0.5f ? normalized(pos - edge) : normalized(pos - f.center());
                push += away * ((kLavaMargin - d) / kLavaMargin);
            }
        }
        for (const Zone& z : room.zones) {
            float d = distance(pos, z.pos);
            float reach = z.radius + kZoneMargin;
            if (d >= reach) continue;
            Vec2 away = d > 0.5f ? normalized(pos - z.pos) : Vec2{1, 0};
            push += away * (2 * (reach - d) / reach);
        }
    }
    return push;
}

Vec2 Bot::dodgeShots(World& world) const {
    const Player& player = world.player();
    Vec2 me = player.center();
    Vec2 push;
    for (const Projectile& s : world.shots()) {
        if (s.dead || s.fromPlayer) continue;
        Vec2 rel = me - s.pos;
        float speed2 = dot(s.vel, s.vel);
        float along = dot(rel, s.vel);
        if (speed2 < 1 || along <= 0) continue;
        float t = along / speed2;
        if (t > kShotLookAhead) continue;
        Vec2 miss = rel - s.vel * t;
        float gap = length(miss);
        if (gap > s.radius + kShotClearance + player.body().w / 2) continue;
        Vec2 away = gap > 0.5f ? miss / gap : normalized(Vec2{-s.vel.y, s.vel.x});
        push += away * (1 - t / kShotLookAhead);
    }
    return push;
}

// Tracks time spent on one goal; gives up on it after a while. Returns false once given up.
bool Bot::pursue(const GoalKey& key, float dt) {
    if (!hasGoal_ || !(goal_ == key)) {
        goal_ = key;
        goalTimer_ = 0;
        hasGoal_ = true;
    }
    goalTimer_ += dt;
    if (goalTimer_ <= kGiveUpTime) return true;
    skipped_.push_back(key);
    hasGoal_ = false;
    return false;
}

// Door of the current room on the shortest path to the nearest unvisited room,
// or else to the room with the portal. Returns -1 when there is nowhere to go.
int Bot::chooseDoor(World& world) const {
    const std::vector<Room>& rooms = world.rooms();
    int start = world.currentRoom();
    auto search = [&](auto isGoal) {
        std::vector<int> firstDoor(rooms.size(), kNoPath);
        std::deque<int> queue{start};
        firstDoor[start] = -1;
        while (!queue.empty()) {
            int r = queue.front();
            queue.pop_front();
            if (r != start && isGoal(rooms[r])) return firstDoor[r];
            const std::vector<Door>& doors = rooms[r].doors;
            for (size_t i = 0; i < doors.size(); ++i) {
                int t = doors[i].target;
                if (t < 0 || t >= static_cast<int>(rooms.size()) || firstDoor[t] != kNoPath) {
                    continue;
                }
                firstDoor[t] = r == start ? static_cast<int>(i) : firstDoor[r];
                queue.push_back(t);
            }
        }
        return kNoPath;
    };

    int door = search([](const Room& r) { return !r.visited; });
    if (door >= 0) return door;
    if (hasPortal(rooms[start])) return -1;
    door = search([](const Room& r) { return hasPortal(r); });
    return door >= 0 ? door : -1;
}

}  // namespace hh
