#include "core/text.h"

#include <cmath>
#include <format>

namespace hh {

namespace {

constexpr const char* kFontFiles[] = {"fonts/start2p.ttf", "fonts/vt323.ttf"};
constexpr float kFontScale[] = {1, 1.45f};
constexpr size_t kMaxEntries = 400;
constexpr unsigned kKeepFrames = 180;

}  // namespace

bool TextRenderer::init(Gfx& gfx) {
    gfx_ = &gfx;
    if (!TTF_Init()) {
        SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "TTF_Init failed: %s", SDL_GetError());
        return false;
    }
    for (size_t i = 0; i < fonts_.size(); ++i) {
        std::string path = gfx.resourceDir() + "/" + kFontFiles[i];
        fonts_[i] = TTF_OpenFont(path.c_str(), 16);
        if (!fonts_[i]) {
            SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Missing font %s: %s", path.c_str(), SDL_GetError());
            return false;
        }
    }
    return true;
}

void TextRenderer::shutdown() {
    clear();
    for (TTF_Font*& font : fonts_) {
        if (font) TTF_CloseFont(font);
        font = nullptr;
    }
    TTF_Quit();
}

void TextRenderer::clear() {
    for (auto& [key, entry] : cache_) SDL_DestroyTexture(entry.texture);
    cache_.clear();
}

void TextRenderer::beginFrame() {
    ++frame_;
    if (gfx_->pixelScale() != cachedScale_) {
        clear();
        cachedScale_ = gfx_->pixelScale();
    }
    if (cache_.size() > kMaxEntries) {
        std::erase_if(cache_, [&](auto& item) {
            bool stale = frame_ - item.second.lastUsed > kKeepFrames;
            if (stale) SDL_DestroyTexture(item.second.texture);
            return stale;
        });
    }
}

const TextRenderer::Entry* TextRenderer::lookup(std::string_view text, const TextStyle& style) {
    if (text.empty()) return nullptr;
    std::string key = std::format("{}|{}|{}|{}", static_cast<int>(style.font), style.size, style.wrap, text);
    if (auto it = cache_.find(key); it != cache_.end()) {
        it->second.lastUsed = frame_;
        return &it->second;
    }

    float scale = std::max(gfx_->pixelScale(), 1.f);
    TTF_Font* font = fonts_[static_cast<size_t>(style.font)];
    TTF_SetFontSize(font, style.size * kFontScale[static_cast<size_t>(style.font)] * scale);
    SDL_Color white{255, 255, 255, 255};
    SDL_Surface* surface =
        style.wrap > 0 ? TTF_RenderText_Blended_Wrapped(font, text.data(), text.size(), white,
                                                         static_cast<int>(style.wrap * scale))
                       : TTF_RenderText_Blended(font, text.data(), text.size(), white);
    if (!surface) return nullptr;

    Entry entry;
    entry.texture = SDL_CreateTextureFromSurface(gfx_->renderer(), surface);
    entry.size = {surface->w / scale, surface->h / scale};
    entry.lastUsed = frame_;
    SDL_DestroySurface(surface);
    if (!entry.texture) return nullptr;
    SDL_SetTextureScaleMode(entry.texture, SDL_SCALEMODE_NEAREST);
    return &cache_.emplace(std::move(key), entry).first->second;
}

Vec2 TextRenderer::measure(std::string_view text, const TextStyle& style) {
    const Entry* entry = lookup(text, style);
    return entry ? entry->size : Vec2{};
}

Vec2 TextRenderer::draw(std::string_view text, Vec2 pos, const TextStyle& style) {
    const Entry* entry = lookup(text, style);
    if (!entry) return {};

    if (style.align == Align::Center) pos.x -= entry->size.x / 2;
    if (style.align == Align::Right) pos.x -= entry->size.x;
    float scale = std::max(gfx_->pixelScale(), 1.f);
    SDL_FRect dst{std::round(pos.x * scale) / scale, std::round(pos.y * scale) / scale, entry->size.x,
                  entry->size.y};

    Uint8 alpha = style.color.faded(gfx_->opacity()).a;
    if (style.shadow) {
        float offset = std::max(1.f, style.size / 10);
        SDL_FRect shadow{dst.x + offset, dst.y + offset, dst.w, dst.h};
        SDL_SetTextureColorMod(entry->texture, 0, 0, 0);
        SDL_SetTextureAlphaMod(entry->texture, static_cast<Uint8>(alpha * 0.7f));
        SDL_RenderTexture(gfx_->renderer(), entry->texture, nullptr, &shadow);
    }
    SDL_SetTextureColorMod(entry->texture, style.color.r, style.color.g, style.color.b);
    SDL_SetTextureAlphaMod(entry->texture, alpha);
    SDL_RenderTexture(gfx_->renderer(), entry->texture, nullptr, &dst);
    return entry->size;
}

}  // namespace hh
