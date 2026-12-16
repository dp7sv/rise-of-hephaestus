#pragma once

#include <array>
#include <cstdint>
#include <functional>
#include <memory>
#include <optional>
#include <string>
#include <vector>

#include "core/audio.h"
#include "core/gfx.h"
#include "core/input.h"
#include "core/text.h"
#include "game/assets.h"
#include "game/dungeon.h"
#include "game/enemy.h"
#include "game/items.h"
#include "game/roomdata.h"
#include "game/theme.h"

namespace hh {

class Hud;
class Player;

// Engine systems shared by everything in a run.
struct Services {
    Gfx& gfx;
    TextRenderer& text;
    Audio& audio;
    Hud& hud;
    Rng& rng;
    Theme& theme;
};

struct Prop {
    PropKind kind;
    Vec2 pos;
    bool alive = true;
    bool opened = false;
    int hp = 3;

    PropType type() const { return propDef(kind).type; }
    // The layout box in world space.
    Rect spriteRect(Gfx& gfx) const;
    // Footprint rectangles in world space.
    std::vector<Rect> feet(Gfx& gfx) const;
};

enum class ShotLook { Fire, Orb, Spike, Feather };

struct Projectile {
    Vec2 pos, vel;
    float radius = 4;
    float life = 1.5f;
    float age = 0;
    bool fromPlayer = false;
    FireType fire = FireType::Forge;
    float damage = 1;
    ShotLook look = ShotLook::Orb;
    Color tint;
    int pierce = 0;
    const Enemy* lastHit = nullptr;
    // True for a shot that neither a dash nor the hammer gets past.
    bool wall = false;
    bool dead = false;
};

struct Pickup {
    enum class Kind { Heart, Coin, Item };

    Kind kind = Kind::Coin;
    Vec2 pos, vel;
    ItemId item = ItemId::MinorPotion;
    int price = 0;
    int group = 0;
    float age = 0;
    bool dead = false;
};

// A circular ground effect. It is harmless for `delay` seconds (drawn as a
// warning), then active for `duration`. Lightning strikes once when it arms.
struct Zone {
    enum class Kind { Lightning, Poison };

    Kind kind = Kind::Lightning;
    Vec2 pos;
    float radius = 20;
    float delay = 0.8f;
    float duration = 0.3f;
    int damage = 1;
    float age = 0;
    bool struck = false;
};

struct Particle {
    Vec2 pos, vel;
    float life = 0.4f, maxLife = 0.4f;
    float size = 2;
    Color color;
};

struct FloatText {
    Vec2 pos;
    std::string text;
    Color color;
    float size = 8;
    float life = 0.8f;
};

struct Door {
    Dir side;
    int target;
    // Top-left of the grid cell the door sits on, in world space.
    Vec2 cellOrigin;
    // Area just inside the wall that sends the player through when walked into.
    Rect trigger;
};

struct Room {
    int index = 0;
    RoomKind kind = RoomKind::Combat;
    Cell cell;
    int span = 1;
    Rect bounds;
    Rect walk;
    std::vector<Door> doors;
    const RoomTemplate* tmpl = nullptr;
    std::vector<Prop> props;
    std::vector<std::unique_ptr<Enemy>> enemies;
    std::vector<Pickup> pickups;
    std::vector<Zone> zones;
    std::optional<Vec2> portal;
    bool portalOpen = false;
    bool portalArmed = false;
    bool visited = false;
    bool seen = false;
    bool cleared = false;
    float stormTimer = 2;
};

struct MoveResult {
    bool hitX = false;
    bool hitY = false;
};

// One floor of the dungeon: its rooms, everything alive in the current room,
// and the rules that connect them.
class World {
public:
    World(Services& services, Player& player, const RoomLibrary& library, Area area, int floor);
    ~World();
    World(const World&) = delete;
    World& operator=(const World&) = delete;

    // Advances the floor by one tick.
    void update(const Input& input, float dt);
    // Draws the visible rooms and everything in them, then resets the camera.
    void draw();

    Services& services() { return sv_; }
    Gfx& gfx() { return sv_.gfx; }
    Theme& theme() { return sv_.theme; }
    Audio& audio() { return sv_.audio; }
    Rng& rng() { return sv_.rng; }
    Player& player() { return player_; }
    const Player& player() const { return player_; }

    Area area() const { return area_; }
    int floor() const { return floor_; }
    // Difficulty step from 0 (first floor of the Sea Cave) to 9.
    int tier() const { return static_cast<int>(area_) * kFloorsPerArea + floor_; }
    Room& room() { return rooms_[current_]; }
    const Room& room() const { return rooms_[current_]; }
    const std::vector<Room>& rooms() const { return rooms_; }
    int currentRoom() const { return current_; }
    Vec2 camera() const { return camera_; }

    bool inTransition() const { return transition_.active; }
    // True while living enemies keep the doors shut.
    bool hostile() const;
    // The boss of the current room while it lives.
    Enemy* boss();
    // Set once the player steps into an open portal; the floor is over.
    bool portalEntered() const { return portalEntered_; }
    const std::vector<Projectile>& shots() const { return shots_; }
    // Nearest item pickup within reach of the player, for the HUD prompt.
    const Pickup* focusedPickup() const;

    // Moves a box centred on `center` by `delta`, one axis at a time, stopping
    // at the room walls and, for walkers, at obstacles and pits.
    MoveResult moveBody(Vec2& center, Vec2 size, Vec2 delta, bool flying);
    bool blocked(const Rect& box, bool flying) const;
    // A random point in the room that a body of the given size can stand on.
    Vec2 randomOpenPoint(Vec2 size, bool flying);

    void spawnShot(const Projectile& shot);
    // Fires an enemy shot along `dir` (normalised here).
    void enemyShot(Vec2 from, Vec2 dir, float speed, ShotLook look, Color tint, int damage = 1,
                   float radius = 4, float life = 4);
    // Queues an enemy to join the room at the end of the tick.
    void spawnEnemy(std::unique_ptr<Enemy> enemy);
    void spawnZone(const Zone& zone);
    void spawnPickup(const Pickup& pickup);

    // Hurts the player unless they are invulnerable; `throughDash` hits a dashing hero too. Returns true on
    // a real hit.
    bool damagePlayer(int amount, Vec2 from, bool throughDash = false);
    // Hurts the player with a boss's blow from `from` and throws them back. Returns true on a real hit.
    bool bossBlow(int amount, Vec2 from);
    // Hits every enemy inside a wedge and destroys enemy shots in it.
    // Returns the number of enemies hit.
    int meleeSweep(Vec2 origin, Vec2 dir, float reach, float halfAngle, float damage, float knockback);

    void burst(Vec2 pos, Color color, int count, float speed = 70);
    void floatText(Vec2 pos, std::string text, Color color, float size = 8);
    void shake(float amount);
    void hitStop(float seconds);
    void say(std::string line);
    void banner(std::string title, std::string subtitle = {});

    // Draws fx.shadow centred on a ground point, stretched to a width.
    void drawShadow(Vec2 groundPoint, float width, float alpha = 1);
    // Adds a light in world space for this frame's light pass; ignored when the theme has no lighting.
    // A light without glow only lifts the darkness and adds no colour of its own.
    void addLight(Vec2 pos, float radius, Color color, bool glow = true);
    // Queues a draw to run after the light pass, with the world camera still set, for
    // telegraphs and bars that must stay fully readable.
    void drawAfterLighting(std::function<void()> draw);

    // Developer helpers.
    void killAllEnemies();
    // Moves the player to the doorway of this floor's boss room, if it has one.
    void warpToBoss();
    bool debugBoxes = false;

private:
    struct Transition {
        bool active = false;
        int from = 0, to = 0;
        Dir side = Dir::North;
        float t = 0;
        Vec2 playerFrom, playerTo;
        Vec2 cameraFrom, cameraTo;
    };

    enum class DrawKind : unsigned char { Prop, Hermes, Pickup, Enemy, Player };

    struct Light {
        Vec2 pos;
        float radius;
        Color color;
        bool glow;
    };

    struct Decal {
        Vec2 pos;
        int frame;
    };

    // Scenery chosen once per room from a hash: floor decals and north-wall torches.
    struct Decor {
        std::vector<Decal> decals;
        std::vector<Vec2> torches;
    };

    // One entry of the y-sorted draw pass.
    struct DrawItem {
        float y;
        DrawKind kind;
        int index;
    };

    void build(const RoomLibrary& library);
    void enterRoom(int index);
    void populate(Room& room);
    void stockShop(Room& room);
    int shopPrice(int price) const;
    void startTransition(const Door& door);
    void updateTransition(float dt);
    bool updateDoors(const Input& input);
    void updateEnemies(float dt);
    void flushPendingEnemies();
    void updateShots(float dt);
    bool hitEnemies(Projectile& shot);
    void thermalShock(Enemy& target);
    void showHit(Enemy& e, float dealt, float scale, Color color);
    void separateFromBosses();
    void updatePickups(const Input& input, float dt);
    void buyPickup(int index);
    void updateChests();
    void updateZones(float dt);
    void updateHazards(float dt);
    void updateEffects(float dt);
    void updateCamera(float dt);
    void reapEnemies();
    void onRoomCleared();
    void openChest(Prop& chest);
    void damageBush(Prop& bush);
    void dropLoot(const Enemy& enemy);
    int focusedIndex() const;
    bool moveAxis(Vec2& center, Vec2 size, Vec2 delta, bool flying);
    Rect propRect(const Prop& prop) const;
    Rect footUnion(const Prop& prop) const;
    Rect footRect(const Prop& prop, int i) const;
    bool propOverlaps(const Prop& prop, const Rect& box) const;
    Vec2 bossRoomFocus() const;
    Vec2 cameraTarget(const Room& room, Vec2 focus) const;
    void planDecor();
    std::uint32_t tileHash(int room, int x, int y) const;
    void drawRoom(Room& room, bool current);
    void drawTiles(const Room& room);
    void drawDecor(const Room& room);
    void drawDoor(const Door& door, bool shut);
    void drawHermes(const Room& room);
    void drawLighting();
    void drawInfo(const Room& room);
    Input latchPresses(const Input& input, bool acting);
    void updatePortal();
    void drawProp(const Prop& prop);
    void drawPortal(const Room& room);
    void drawShot(const Projectile& shot);
    void drawPickup(const Pickup& pickup);
    void drawZone(const Zone& zone);
    void drawEffects();
    void drawDebug(const Room& room);

    Services& sv_;
    Player& player_;
    Area area_;
    int floor_;
    std::vector<Room> rooms_;
    int current_ = 0;
    std::vector<Projectile> shots_;
    std::vector<Projectile> newShots_;
    std::vector<std::unique_ptr<Enemy>> pendingEnemies_;
    std::vector<Particle> particles_;
    std::vector<FloatText> texts_;
    std::vector<DrawItem> drawList_;
    std::vector<Decor> decor_;
    std::vector<Light> lights_;
    std::vector<std::function<void()>> afterLighting_;
    std::uint32_t floorSeed_ = 0;
    bool shopGreeted_ = false;
    Transition transition_;
    Vec2 cameraBase_;
    Vec2 camera_;
    float shake_ = 0;
    float hitStop_ = 0;
    float time_ = 0;
    float bossStart_ = 0;
    Input held_;
    int nextGroup_ = 1;
    bool portalEntered_ = false;
};

}  // namespace hh
