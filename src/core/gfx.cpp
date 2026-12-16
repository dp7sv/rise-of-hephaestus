#include "core/gfx.h"

#include <utility>
#include <vector>

#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#else
#include <SDL3_image/SDL_image.h>
#endif

namespace hh {

namespace {

SDL_FColor toFColor(Color c) {
    return {c.r / 255.f, c.g / 255.f, c.b / 255.f, c.a / 255.f};
}

SDL_FRect toFRect(Rect r, Vec2 camera) {
    return {r.x - camera.x, r.y - camera.y, r.w, r.h};
}

SDL_BlendMode toBlendMode(Blend blend) {
    switch (blend) {
        case Blend::Additive: return SDL_BLENDMODE_ADD;
        case Blend::Multiply: return SDL_BLENDMODE_MUL;
        default: return SDL_BLENDMODE_BLEND;
    }
}

#ifdef __EMSCRIPTEN__

// Loads a PNG as a texture with SDL's own decoder.
SDL_Texture* loadPng(SDL_Renderer* renderer, const char* path) {
    SDL_Surface* surface = SDL_LoadPNG(path);
    if (!surface) return nullptr;
    SDL_Texture* texture = SDL_CreateTextureFromSurface(renderer, surface);
    SDL_DestroySurface(surface);
    return texture;
}

bool savePng(SDL_Surface* surface, const char* path) { return SDL_SavePNG(surface, path); }

#else

SDL_Texture* loadPng(SDL_Renderer* renderer, const char* path) { return IMG_LoadTexture(renderer, path); }

bool savePng(SDL_Surface* surface, const char* path) { return IMG_SavePNG(surface, path); }

#endif

}  // namespace

bool Gfx::init(const char* title, bool headless, std::string resourceDir) {
    resourceDir_ = std::move(resourceDir);
    if (headless) SDL_SetHint(SDL_HINT_RENDER_DRIVER, "software");

    SDL_WindowFlags flags = SDL_WINDOW_RESIZABLE | SDL_WINDOW_HIGH_PIXEL_DENSITY;
    if (headless) flags |= SDL_WINDOW_HIDDEN;
    if (!SDL_CreateWindowAndRenderer(title, kWidth * 2, kHeight * 2, flags, &window_, &renderer_)) {
        SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Could not create window: %s", SDL_GetError());
        return false;
    }
    SDL_SetRenderLogicalPresentation(renderer_, kWidth, kHeight, SDL_LOGICAL_PRESENTATION_LETTERBOX);
    SDL_SetRenderVSync(renderer_, headless ? 0 : 1);
    SDL_SetRenderDrawBlendMode(renderer_, SDL_BLENDMODE_BLEND);

    SDL_Surface* surface = SDL_CreateSurface(8, 8, SDL_PIXELFORMAT_RGBA32);
    if (surface) {
        SDL_FillSurfaceRect(surface, nullptr, SDL_MapSurfaceRGBA(surface, 255, 0, 255, 255));
        placeholder_ = {SDL_CreateTextureFromSurface(renderer_, surface), 8, 8};
        SDL_DestroySurface(surface);
    }
    return true;
}

void Gfx::shutdown() {
    for (auto& [path, tex] : textures_) {
        if (tex->handle != placeholder_.handle) SDL_DestroyTexture(tex->handle);
    }
    textures_.clear();
    for (auto& [name, tex] : targets_) SDL_DestroyTexture(tex->handle);
    targets_.clear();
    if (placeholder_.handle) SDL_DestroyTexture(placeholder_.handle);
    placeholder_ = {};
    if (renderer_) SDL_DestroyRenderer(renderer_);
    if (window_) SDL_DestroyWindow(window_);
    renderer_ = nullptr;
    window_ = nullptr;
}

const Texture* Gfx::texture(std::string_view path) {
    std::string key(path);
    if (auto it = textures_.find(key); it != textures_.end()) return it->second.get();

    auto tex = std::make_unique<Texture>(placeholder_);
    std::string full = resourceDir_ + "/" + key;
    if (SDL_Texture* loaded = loadPng(renderer_, full.c_str())) {
        float w = 0, h = 0;
        SDL_GetTextureSize(loaded, &w, &h);
        SDL_SetTextureScaleMode(loaded, SDL_SCALEMODE_NEAREST);
        *tex = {loaded, static_cast<int>(w), static_cast<int>(h)};
    } else {
        SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Missing texture %s: %s", full.c_str(), SDL_GetError());
    }
    return textures_.emplace(std::move(key), std::move(tex)).first->second.get();
}

void Gfx::releaseTextures(std::string_view prefix) {
    std::erase_if(textures_, [&](const auto& entry) {
        if (!entry.first.starts_with(prefix)) return false;
        if (entry.second->handle != placeholder_.handle) SDL_DestroyTexture(entry.second->handle);
        return true;
    });
}

Sprite Gfx::placeholder() const {
    return {&placeholder_, {0, 0, static_cast<float>(placeholder_.w), static_cast<float>(placeholder_.h)}};
}

const Texture* Gfx::renderTarget(std::string_view name, int w, int h) {
    std::string key(name);
    if (auto it = targets_.find(key); it != targets_.end()) return it->second.get();
    SDL_Texture* handle = SDL_CreateTexture(renderer_, SDL_PIXELFORMAT_RGBA32, SDL_TEXTUREACCESS_TARGET, w, h);
    if (!handle) {
        SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Could not create render target %s: %s", key.c_str(),
                     SDL_GetError());
        return nullptr;
    }
    SDL_SetTextureScaleMode(handle, SDL_SCALEMODE_NEAREST);
    auto tex = std::make_unique<Texture>(Texture{handle, w, h});
    return targets_.emplace(std::move(key), std::move(tex)).first->second.get();
}

void Gfx::setTarget(const Texture* target) { SDL_SetRenderTarget(renderer_, target ? target->handle : nullptr); }

void Gfx::clear(Color c) {
    SDL_SetRenderDrawColor(renderer_, c.r, c.g, c.b, c.a);
    SDL_RenderClear(renderer_);
}

void Gfx::beginFrame(Color clear) {
    SDL_FRect present{};
    if (SDL_GetRenderLogicalPresentationRect(renderer_, &present) && present.w > 0) {
        pixelScale_ = present.w / kWidth;
    }
    SDL_SetRenderDrawColor(renderer_, clear.r, clear.g, clear.b, 255);
    SDL_RenderClear(renderer_);
}

void Gfx::present() { SDL_RenderPresent(renderer_); }

void Gfx::draw(const Sprite& sprite, Rect dst, const DrawOpts& opts) {
    if (!sprite.tex || !sprite.tex->handle || opts.tint.a == 0) return;
    SDL_Texture* tex = sprite.tex->handle;
    SDL_SetTextureColorMod(tex, opts.tint.r, opts.tint.g, opts.tint.b);
    SDL_SetTextureAlphaMod(tex, opts.tint.faded(opacity_).a);
    SDL_SetTextureBlendMode(tex, toBlendMode(opts.blend));
    SDL_FRect src{sprite.src.x, sprite.src.y, sprite.src.w, sprite.src.h};
    SDL_FRect out = toFRect(dst, camera_);
    SDL_FPoint pivot{};
    if (opts.pivot) pivot = {opts.pivot->x, opts.pivot->y};
    SDL_RenderTextureRotated(renderer_, tex, &src, &out, opts.angleDeg, opts.pivot ? &pivot : nullptr,
                             opts.flipX ? SDL_FLIP_HORIZONTAL : SDL_FLIP_NONE);
}

void Gfx::fillRect(Rect r, Color c) {
    SDL_SetRenderDrawColor(renderer_, c.r, c.g, c.b, c.faded(opacity_).a);
    SDL_FRect out = toFRect(r, camera_);
    SDL_RenderFillRect(renderer_, &out);
}

void Gfx::strokeRect(Rect r, Color c) {
    SDL_SetRenderDrawColor(renderer_, c.r, c.g, c.b, c.faded(opacity_).a);
    SDL_FRect out = toFRect(r, camera_);
    SDL_RenderRect(renderer_, &out);
}

void Gfx::line(Vec2 a, Vec2 b, Color c, float width) {
    if (backing_.a > 0) {
        Color under = std::exchange(backing_, Color{0, 0, 0, 0});
        line(a, b, under.faded(static_cast<float>(c.a) / 255), width + 2);
        backing_ = under;
    }
    Vec2 side = rotated(normalized(b - a), kPi / 2) * (width / 2);
    SDL_FColor color = toFColor(c.faded(opacity_));
    SDL_Vertex verts[4];
    Vec2 corners[4] = {a + side, b + side, b - side, a - side};
    for (int i = 0; i < 4; ++i) {
        verts[i] = {{corners[i].x - camera_.x, corners[i].y - camera_.y}, color, {0, 0}};
    }
    constexpr int indices[6] = {0, 1, 2, 0, 2, 3};
    SDL_RenderGeometry(renderer_, nullptr, verts, 4, indices, 6);
}

void Gfx::band(Vec2 center, float innerR, float outerR, float a0, float a1, Color inner, Color outer) {
    float sweep = std::abs(a1 - a0);
    int segments = std::clamp(static_cast<int>(sweep * std::max(outerR, 4.f) / 3), 4, 96);
    std::vector<SDL_Vertex> verts;
    std::vector<int> indices;
    verts.reserve((segments + 1) * 2);
    indices.reserve(segments * 6);
    Vec2 origin = center - camera_;
    for (int i = 0; i <= segments; ++i) {
        Vec2 dir = fromAngle(lerp(a0, a1, static_cast<float>(i) / segments));
        Vec2 in = origin + dir * innerR, out = origin + dir * outerR;
        verts.push_back({{in.x, in.y}, toFColor(inner.faded(opacity_)), {0, 0}});
        verts.push_back({{out.x, out.y}, toFColor(outer.faded(opacity_)), {0, 0}});
    }
    for (int i = 0; i < segments; ++i) {
        int base = i * 2;
        indices.insert(indices.end(), {base, base + 1, base + 2, base + 1, base + 3, base + 2});
    }
    SDL_RenderGeometry(renderer_, nullptr, verts.data(), static_cast<int>(verts.size()), indices.data(),
                       static_cast<int>(indices.size()));
}

void Gfx::fillCircle(Vec2 center, float radius, Color c) {
    if (radius > 0) band(center, 0, radius, 0, 2 * kPi, c, c);
}

void Gfx::ring(Vec2 center, float radius, float thickness, Color c) {
    if (radius <= 0) return;
    if (backing_.a > 0) {
        Color under = backing_.faded(static_cast<float>(c.a) / 255);
        band(center, std::max(radius - thickness - 1, 0.f), radius + 1, 0, 2 * kPi, under, under);
    }
    band(center, std::max(radius - thickness, 0.f), radius, 0, 2 * kPi, c, c);
}

void Gfx::arc(Vec2 center, float innerR, float outerR, float a0, float a1, Color inner, Color outer) {
    band(center, innerR, outerR, a0, a1, inner, outer);
}

// Switches fullscreen. In the browser the whole page goes fullscreen, so the page keeps laying out the
// canvas; a request the browser refuses outside a key handler is repeated on the key's release.
void Gfx::toggleFullscreen() {
#ifdef __EMSCRIPTEN__
    // clang-format off
    EM_ASM({
        if (document.fullscreenElement) {
            document.exitFullscreen();
            return;
        }
        var root = document.documentElement;
        root.requestFullscreen().catch(function() {
            window.addEventListener("keyup", function() {
                root.requestFullscreen().catch(function() {});
            }, {once: true, capture: true});
        });
    });
    // clang-format on
#else
    fullscreen_ = !fullscreen_;
    SDL_SetWindowFullscreen(window_, fullscreen_);
#endif
}

bool Gfx::saveScreenshot(const std::string& path) {
    SDL_Surface* shot = SDL_RenderReadPixels(renderer_, nullptr);
    if (!shot) return false;
    bool ok = savePng(shot, path.c_str());
    SDL_DestroySurface(shot);
    return ok;
}

}  // namespace hh
