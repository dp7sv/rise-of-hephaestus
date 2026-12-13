#pragma once

#include <array>
#include <string>
#include <string_view>
#include <vector>

#include "core/gfx.h"
#include "game/defs.h"

namespace hh {

enum class SpriteId {
#define HH_SPRITE(id, name, frames, w, h, ax, ay) id,
#include "game/sprites.def"
#undef HH_SPRITE
    Count
};
inline constexpr size_t kSpriteCount = static_cast<size_t>(SpriteId::Count);

// Name, frame count, frame size and anchor a sprite is expected to have.
struct SpriteSpec {
    const char* name;
    int frames;
    int w, h;
    int anchorX, anchorY;
};

const SpriteSpec& spriteSpec(SpriteId id);

// The per-area tile sprites, in the order they repeat in sprites.def.
enum class AreaSprite {
    Floor, WallNorth, WallSouth, WallWest, WallCorner, WallTorch, DoorNorth, DoorSouth, DoorWest, Decal,
    Emblem, Count
};

constexpr SpriteId areaSprite(Area area, AreaSprite which) {
    return static_cast<SpriteId>(static_cast<int>(SpriteId::SeaFloor) +
                                 static_cast<int>(area) * static_cast<int>(AreaSprite::Count) +
                                 static_cast<int>(which));
}
static_assert(areaSprite(Area::Olympus, AreaSprite::Emblem) == SpriteId::OlympusEmblem);

// Interface colours a theme sets in theme.cfg.
enum class ThemeColor {
    Text, TextDim, Title, Accent, PanelFill, Health, HealthBack, Xp, Boss, BossTrail, Coin, MapRoom,
    MapCurrent, MapUnseen, MapLink, Dim, Count
};

// Where a sprite's frames live. Frames run left to right from `first`.
struct SpriteInfo {
    const Texture* tex = nullptr;
    Rect first;
    Vec2 anchor;
    int frames = 1;
    float fps = 0;
};

// One visual style: the sprites, colours and lighting read from resources/themes/<id>.
class Theme {
public:
    // Folder names of the installed themes, sorted.
    static std::vector<std::string> available(const std::string& resourceDir);

    // Loads theme.cfg and every .atlas file of a theme. Sprites the theme
    // lacks are logged and drawn as a placeholder box. False if the folder is unusable.
    bool load(Gfx& gfx, std::string_view id);

    const std::string& id() const { return id_; }
    // Name shown in the menu.
    const std::string& title() const { return title_; }

    const SpriteInfo& info(SpriteId id) const { return sprites_[static_cast<size_t>(id)]; }
    int frames(SpriteId id) const { return info(id).frames; }
    Vec2 size(SpriteId id) const { return info(id).first.size(); }
    // Frame by index, wrapped into range.
    Sprite frame(SpriteId id, int index = 0) const;
    // Frame of a looping animation at a time, using the sprite's own rate.
    int frameAt(SpriteId id, float time) const;
    // Frame for progress 0..1 through a one-shot animation.
    int frameFor(SpriteId id, float progress) const;

    // Draws a frame at its natural size times `scale`, with its anchor on `at`.
    // Mirroring and rotation pivot on the anchor.
    void draw(Gfx& gfx, SpriteId id, int frame, Vec2 at, const DrawOpts& opts = {}, Vec2 scale = {1, 1}) const;
    // Stretches a frame over a rectangle, ignoring its anchor.
    void drawRect(Gfx& gfx, SpriteId id, int frame, Rect dst, const DrawOpts& opts = {}) const;
    // Draws a frame as a nine-slice with fixed-size borders.
    void drawPanel(Gfx& gfx, SpriteId id, Rect dst, float border, Color tint = {}) const;

    Color color(ThemeColor c) const { return colors_[static_cast<size_t>(c)]; }
    // Whether rooms are darkened and lit by their light sources.
    bool lighting() const { return lighting_; }
    // Colour unlit parts of a room are multiplied by.
    Color ambient(Area area) const { return ambient_[static_cast<size_t>(area)]; }

private:
    bool loadConfig(const std::string& path);
    bool loadAtlas(Gfx& gfx, const std::string& dir, const std::string& file);

    std::string id_, title_;
    std::array<SpriteInfo, kSpriteCount> sprites_{};
    std::array<bool, kSpriteCount> missing_{};
    std::array<Color, static_cast<size_t>(ThemeColor::Count)> colors_{};
    std::array<Color, kAreaCount> ambient_{};
    bool lighting_ = false;
    Color backing_{0, 0, 0, 0};
};

}  // namespace hh
