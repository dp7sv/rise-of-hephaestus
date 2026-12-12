#pragma once

#include <SDL3_ttf/SDL_ttf.h>

#include <array>
#include <string>
#include <string_view>
#include <unordered_map>

#include "core/gfx.h"

namespace hh {

enum class FontId { Pixel, Mono, Count };
enum class Align { Left, Center, Right };

struct TextStyle {
    float size = 8;
    Color color;
    Align align = Align::Left;
    FontId font = FontId::Pixel;
    float wrap = 0;
    bool shadow = true;
};

// Draws screen-space text, rasterised at the window's real resolution and cached.
class TextRenderer {
public:
    bool init(Gfx& gfx);
    void shutdown();
    void beginFrame();

    // Draws text anchored at pos according to the style's alignment and returns its size.
    Vec2 draw(std::string_view text, Vec2 pos, const TextStyle& style = {});
    Vec2 measure(std::string_view text, const TextStyle& style = {});

private:
    struct Entry {
        SDL_Texture* texture = nullptr;
        Vec2 size;
        unsigned lastUsed = 0;
    };

    const Entry* lookup(std::string_view text, const TextStyle& style);
    void clear();

    Gfx* gfx_ = nullptr;
    std::array<TTF_Font*, static_cast<size_t>(FontId::Count)> fonts_{};
    std::unordered_map<std::string, Entry> cache_;
    float cachedScale_ = 0;
    unsigned frame_ = 0;
};

}  // namespace hh
