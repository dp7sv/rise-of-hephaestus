#pragma once

#include <SDL3/SDL.h>

#include <memory>
#include <optional>
#include <string>
#include <string_view>
#include <unordered_map>

#include "core/color.h"
#include "core/math.h"

namespace hh {

struct Texture {
    SDL_Texture* handle = nullptr;
    int w = 0, h = 0;
};

// A rectangular region of a texture.
struct Sprite {
    const Texture* tex = nullptr;
    Rect src;
};

// How a draw combines with what is already there. Multiply darkens by the
// source colour; additive brightens by it.
enum class Blend { Normal, Additive, Multiply };

struct DrawOpts {
    Color tint{};
    bool flipX = false;
    float angleDeg = 0;
    Blend blend = Blend::Normal;
    // Rotation centre relative to the destination's top-left; the centre of the rectangle when unset.
    std::optional<Vec2> pivot{};
};

// Window, renderer and texture cache. Everything is drawn in a fixed
// 512x384 logical space that SDL scales to the window.
class Gfx {
public:
    static constexpr int kWidth = 512;
    static constexpr int kHeight = 384;

    bool init(const char* title, bool headless, std::string resourceDir);
    void shutdown();

    // Returns the cached texture for a path relative to the resource folder.
    const Texture* texture(std::string_view path);
    // Destroys every cached texture whose path starts with `prefix`; pointers to them become invalid.
    void releaseTextures(std::string_view prefix);
    // The magenta stand-in used for textures that failed to load.
    Sprite placeholder() const;

    // Returns the render target with this name, creating it on first use at the given size.
    // Targets live until shutdown. Draw calls go to a target after setTarget(target).
    const Texture* renderTarget(std::string_view name, int w = kWidth, int h = kHeight);
    // Sends the following draw calls to a render target, or to the screen when null.
    void setTarget(const Texture* target);
    // Overwrites the current target, alpha included, with a colour.
    void clear(Color c);

    void beginFrame(Color clear);
    void present();

    // World-space offset subtracted from every draw call.
    void setCamera(Vec2 topLeft) { camera_ = topLeft; }
    Vec2 camera() const { return camera_; }

    // Multiplies the alpha of every following draw call, text included.
    void setOpacity(float opacity) { opacity_ = opacity; }
    float opacity() const { return opacity_; }

    // Colour drawn 1 px around every following line and ring so they hold on light floors; alpha 0 turns it off.
    void setStrokeBacking(Color c) { backing_ = c; }

    void draw(const Sprite& sprite, Rect dst, const DrawOpts& opts = {});
    void fillRect(Rect r, Color c);
    void strokeRect(Rect r, Color c);
    void fillCircle(Vec2 center, float radius, Color c);
    void ring(Vec2 center, float radius, float thickness, Color c);
    void line(Vec2 a, Vec2 b, Color c, float width = 1);
    // Draws an annular wedge between two angles, fading from inner to outer colour.
    void arc(Vec2 center, float innerR, float outerR, float a0, float a1, Color inner, Color outer);

    // Output pixels per logical pixel, used to rasterise text crisply.
    float pixelScale() const { return pixelScale_; }
    void toggleFullscreen();
    bool saveScreenshot(const std::string& path);

    SDL_Renderer* renderer() { return renderer_; }
    const std::string& resourceDir() const { return resourceDir_; }

private:
    void band(Vec2 center, float innerR, float outerR, float a0, float a1, Color inner, Color outer);

    SDL_Window* window_ = nullptr;
    SDL_Renderer* renderer_ = nullptr;
    std::string resourceDir_;
    std::unordered_map<std::string, std::unique_ptr<Texture>> textures_;
    std::unordered_map<std::string, std::unique_ptr<Texture>> targets_;
    Texture placeholder_;
    Vec2 camera_;
    float pixelScale_ = 1;
    float opacity_ = 1;
    Color backing_{0, 0, 0, 0};
    [[maybe_unused]] bool fullscreen_ = false;
};

}  // namespace hh
