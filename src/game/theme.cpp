#include "game/theme.h"

#include <algorithm>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <span>
#include <sstream>
#include <string>
#include <unordered_map>

namespace hh {

namespace {

namespace fs = std::filesystem;

constexpr const char* kThemesFolder = "themes";
constexpr float kMaxAtlasFps = 240;
constexpr const char* kConfigFile = "theme.cfg";
constexpr const char* kAtlasExtension = ".atlas";

constexpr SpriteSpec kSpecs[] = {
#define HH_SPRITE(id, name, frames, w, h, ax, ay) {name, frames, w, h, ax, ay},
#include "game/sprites.def"
#undef HH_SPRITE
};
static_assert(std::size(kSpecs) == kSpriteCount);

constexpr const char* kColorNames[] = {"text",     "textDim",   "title",      "accent",    "panelFill", "health",
                                       "healthBack", "xp",      "boss",       "bossTrail", "coin",      "mapRoom",
                                       "mapCurrent", "mapUnseen", "mapLink",  "dim"};
static_assert(std::size(kColorNames) == static_cast<size_t>(ThemeColor::Count));

constexpr Color kDefaultColors[] = {
    {236, 228, 210, 255}, {150, 140, 140, 255}, {255, 210, 110, 255}, {255, 160, 60, 255},
    {20, 16, 26, 230},    {170, 40, 44, 255},   {40, 30, 44, 255},    {190, 70, 190, 255},
    {210, 60, 44, 255},   {255, 160, 60, 255},  {255, 210, 100, 255}, {90, 76, 90, 255},
    {255, 160, 60, 255},  {60, 50, 64, 255},    {60, 50, 64, 255},    {0, 0, 0, 160},
};
static_assert(std::size(kDefaultColors) == static_cast<size_t>(ThemeColor::Count));

constexpr const char* kAreaNames[] = {"sea", "lemnos", "etna", "road", "olympus"};
static_assert(std::size(kAreaNames) == kAreaCount);

constexpr Color kDefaultAmbient[] = {
    {110, 130, 150, 255}, {96, 88, 128, 255}, {128, 88, 76, 255}, {120, 130, 110, 255}, {200, 200, 215, 255}};
static_assert(std::size(kDefaultAmbient) == kAreaCount);

// Sprite id for an atlas name, or Count when the name is unknown.
SpriteId spriteByName(std::string_view name) {
    static const std::unordered_map<std::string_view, SpriteId> table = [] {
        std::unordered_map<std::string_view, SpriteId> map;
        for (size_t i = 0; i < kSpriteCount; ++i) map.emplace(kSpecs[i].name, static_cast<SpriteId>(i));
        return map;
    }();
    auto it = table.find(name);
    return it == table.end() ? SpriteId::Count : it->second;
}

// Reads three or four colour components; false if they are missing or out of range.
bool readColor(std::istringstream& in, Color& out) {
    int r = 0, g = 0, b = 0, a = 255;
    if (!(in >> r >> g >> b)) return false;
    if (!(in >> a)) a = 255;
    auto ok = [](int v) { return v >= 0 && v <= 255; };
    if (!ok(r) || !ok(g) || !ok(b) || !ok(a)) return false;
    out = {static_cast<std::uint8_t>(r), static_cast<std::uint8_t>(g), static_cast<std::uint8_t>(b),
           static_cast<std::uint8_t>(a)};
    return true;
}

// The line without its comment and surrounding blanks.
std::string stripped(const std::string& line) {
    std::string s = line.substr(0, line.find('#'));
    size_t first = s.find_first_not_of(" \t\r");
    if (first == std::string::npos) return {};
    size_t last = s.find_last_not_of(" \t\r");
    return s.substr(first, last - first + 1);
}

}  // namespace

const SpriteSpec& spriteSpec(SpriteId id) { return kSpecs[static_cast<size_t>(id)]; }

std::vector<std::string> Theme::available(const std::string& resourceDir) {
    std::vector<std::string> out;
    std::error_code ec;
    fs::path root = fs::path(resourceDir) / kThemesFolder;
    for (const auto& entry : fs::directory_iterator(root, ec)) {
        if (entry.is_directory(ec) && fs::exists(entry.path() / kConfigFile, ec)) {
            out.push_back(entry.path().filename().string());
        }
    }
    std::ranges::sort(out);
    return out;
}

bool Theme::load(Gfx& gfx, std::string_view id) {
    std::string folder = std::string(kThemesFolder) + "/" + std::string(id);
    fs::path dir = fs::path(gfx.resourceDir()) / folder;
    std::error_code ec;
    if (id.empty() || !fs::is_directory(dir, ec) || !fs::exists(dir / kConfigFile, ec)) {
        SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Theme %.*s not found in %s", static_cast<int>(id.size()),
                     id.data(), dir.string().c_str());
        return false;
    }

    gfx.releaseTextures(std::string(kThemesFolder) + "/");
    id_ = id;
    title_ = id_;
    lighting_ = false;
    backing_ = Color{0, 0, 0, 0};
    sprites_.fill({});
    missing_.fill(true);
    std::ranges::copy(kDefaultColors, colors_.begin());
    std::ranges::copy(kDefaultAmbient, ambient_.begin());
    loadConfig((dir / kConfigFile).string());
    gfx.setStrokeBacking(backing_);

    std::vector<std::string> atlases;
    for (const auto& entry : fs::directory_iterator(dir, ec)) {
        if (entry.is_regular_file(ec) && entry.path().extension() == kAtlasExtension) {
            atlases.push_back(entry.path().filename().string());
        }
    }
    // Placeholder sheets (leading underscore) load first so real art overrides them.
    std::ranges::sort(atlases, [](const std::string& a, const std::string& b) {
        bool pa = a.starts_with('_'), pb = b.starts_with('_');
        return pa != pb ? pa : a < b;
    });
    for (const std::string& file : atlases) loadAtlas(gfx, folder, file);

    Sprite stand = gfx.placeholder();
    int missingCount = 0;
    for (size_t i = 0; i < kSpriteCount; ++i) {
        if (!missing_[i]) continue;
        const SpriteSpec& spec = kSpecs[i];
        sprites_[i] = {stand.tex,
                       {0, 0, static_cast<float>(spec.w), static_cast<float>(spec.h)},
                       {static_cast<float>(spec.anchorX), static_cast<float>(spec.anchorY)},
                       spec.frames,
                       0};
        SDL_Log("Theme %s: sprite %s missing, drawing a placeholder", id_.c_str(), spec.name);
        ++missingCount;
    }
    SDL_Log("Theme %s (%s): %zu atlas files, %d of %zu sprites missing", id_.c_str(), title_.c_str(),
            atlases.size(), missingCount, kSpriteCount);
    return true;
}

bool Theme::loadConfig(const std::string& path) {
    std::ifstream in(path);
    if (!in) {
        SDL_Log("Theme %s: cannot read %s, using defaults", id_.c_str(), path.c_str());
        return false;
    }
    std::array<bool, static_cast<size_t>(ThemeColor::Count)> colorSet{};
    std::array<bool, kAreaCount> ambientSet{};
    std::string raw;
    int lineNo = 0;
    while (std::getline(in, raw)) {
        ++lineNo;
        std::string line = stripped(raw);
        if (line.empty()) continue;
        std::istringstream words(line);
        std::string key;
        words >> key;
        bool ok = true;
        if (key == "title") {
            std::string rest;
            std::getline(words >> std::ws, rest);
            if (!rest.empty()) title_ = rest;
        } else if (key == "lighting") {
            int on = 0;
            ok = static_cast<bool>(words >> on);
            lighting_ = on != 0;
        } else if (key == "backing") {
            ok = readColor(words, backing_);
        } else if (key == "ambient" || key == "color") {
            std::string name;
            words >> name;
            Color c;
            ok = readColor(words, c);
            bool ambient = key == "ambient";
            auto names = ambient ? std::span<const char* const>(kAreaNames) : std::span<const char* const>(kColorNames);
            auto it = std::ranges::find(names, name);
            if (ok && it != names.end()) {
                size_t index = static_cast<size_t>(it - names.begin());
                (ambient ? ambient_[index] : colors_[index]) = c;
                (ambient ? ambientSet[index] : colorSet[index]) = true;
            } else if (ok) {
                SDL_Log("Theme %s: theme.cfg:%d unknown %s name '%s'", id_.c_str(), lineNo, key.c_str(), name.c_str());
            }
        } else {
            SDL_Log("Theme %s: theme.cfg:%d unknown key '%s'", id_.c_str(), lineNo, key.c_str());
        }
        if (!ok) SDL_Log("Theme %s: theme.cfg:%d could not be read: %s", id_.c_str(), lineNo, line.c_str());
    }
    for (size_t i = 0; i < colorSet.size(); ++i) {
        if (!colorSet[i]) SDL_Log("Theme %s: colour %s not set, using the default", id_.c_str(), kColorNames[i]);
    }
    for (size_t i = 0; i < ambientSet.size(); ++i) {
        if (!ambientSet[i]) SDL_Log("Theme %s: ambient %s not set, using the default", id_.c_str(), kAreaNames[i]);
    }
    return true;
}

bool Theme::loadAtlas(Gfx& gfx, const std::string& dir, const std::string& file) {
    std::string path = gfx.resourceDir() + "/" + dir + "/" + file;
    std::ifstream in(path);
    if (!in) {
        SDL_Log("Theme %s: cannot read %s", id_.c_str(), path.c_str());
        return false;
    }
    std::string raw;
    int lineNo = 0;
    while (std::getline(in, raw)) {
        ++lineNo;
        std::string line = stripped(raw);
        if (line.empty()) continue;
        std::istringstream words(line);
        std::string name, image;
        float x = 0, y = 0, w = 0, h = 0, ax = 0, ay = 0, fps = 0;
        int frames = 0;
        if (!(words >> name >> image >> x >> y >> w >> h >> ax >> ay >> frames >> fps) || w <= 0 || h <= 0 ||
            frames <= 0 || !(fps >= 0 && fps <= kMaxAtlasFps)) {
            SDL_Log("Theme %s: %s:%d could not be read", id_.c_str(), file.c_str(), lineNo);
            continue;
        }
        SpriteId id = spriteByName(name);
        if (id == SpriteId::Count) {
            SDL_Log("Theme %s: %s:%d unknown sprite %s", id_.c_str(), file.c_str(), lineNo, name.c_str());
            continue;
        }
        const Texture* tex = gfx.texture(dir + "/" + image);
        if (x < 0 || y < 0 || x + w * frames > tex->w || y + h > tex->h) {
            SDL_Log("Theme %s: %s:%d sprite %s lies outside %s", id_.c_str(), file.c_str(), lineNo, name.c_str(),
                    image.c_str());
            continue;
        }
        auto index = static_cast<size_t>(id);
        const SpriteSpec& spec = kSpecs[index];
        if (frames < spec.frames) {
            SDL_Log("Theme %s: sprite %s has %d frames, expected %d", id_.c_str(), name.c_str(), frames, spec.frames);
        }
        if (!missing_[index]) SDL_Log("Theme %s: sprite %s defined again in %s, using it", id_.c_str(), name.c_str(), file.c_str());
        sprites_[index] = {tex, {x, y, w, h}, {ax, ay}, frames, fps};
        missing_[index] = false;
    }
    return true;
}

Sprite Theme::frame(SpriteId id, int index) const {
    const SpriteInfo& s = info(id);
    if (missing_[static_cast<size_t>(id)]) {
        return {s.tex, {0, 0, s.tex ? static_cast<float>(s.tex->w) : 0, s.tex ? static_cast<float>(s.tex->h) : 0}};
    }
    int n = std::max(s.frames, 1);
    int i = ((index % n) + n) % n;
    return {s.tex, s.first.moved({s.first.w * i, 0})};
}

int Theme::frameAt(SpriteId id, float time) const {
    const SpriteInfo& s = info(id);
    if (s.fps <= 0 || s.frames <= 1) return 0;
    return static_cast<int>(std::max(time, 0.f) * s.fps) % s.frames;
}

int Theme::frameFor(SpriteId id, float progress) const {
    int n = std::max(frames(id), 1);
    return std::clamp(static_cast<int>(progress * n), 0, n - 1);
}

void Theme::draw(Gfx& gfx, SpriteId id, int index, Vec2 at, const DrawOpts& opts, Vec2 scale) const {
    const SpriteInfo& s = info(id);
    Vec2 k{std::abs(scale.x), std::abs(scale.y)};
    Vec2 size{s.first.w * k.x, s.first.h * k.y};
    Vec2 anchor{(opts.flipX ? s.first.w - s.anchor.x : s.anchor.x) * k.x, s.anchor.y * k.y};
    Vec2 origin = at - anchor;
    if (opts.angleDeg == 0) origin = {std::round(origin.x), std::round(origin.y)};
    DrawOpts o = opts;
    o.pivot = anchor;
    if (missing_[static_cast<size_t>(id)]) o.tint = {255, 255, 255, opts.tint.a};
    gfx.draw(frame(id, index), {origin.x, origin.y, size.x, size.y}, o);
}

void Theme::drawRect(Gfx& gfx, SpriteId id, int index, Rect dst, const DrawOpts& opts) const {
    gfx.draw(frame(id, index), dst, opts);
}

void Theme::drawPanel(Gfx& gfx, SpriteId id, Rect dst, float border, Color tint) const {
    if (missing_[static_cast<size_t>(id)]) {
        gfx.draw(frame(id), dst, {.tint = tint});
        return;
    }
    Sprite whole = frame(id);
    const Rect& s = whole.src;
    float b = std::min({border, s.w / 2, s.h / 2});
    float bx = std::min(b, dst.w / 2), by = std::min(b, dst.h / 2);
    const float sx[] = {s.x, s.x + b, s.x + s.w - b};
    const float sw[] = {b, s.w - 2 * b, b};
    const float sy[] = {s.y, s.y + b, s.y + s.h - b};
    const float sh[] = {b, s.h - 2 * b, b};
    const float dx[] = {dst.x, dst.x + bx, dst.x + dst.w - bx};
    const float dw[] = {bx, dst.w - 2 * bx, bx};
    const float dy[] = {dst.y, dst.y + by, dst.y + dst.h - by};
    const float dh[] = {by, dst.h - 2 * by, by};
    DrawOpts opts{.tint = tint};
    for (int row = 0; row < 3; ++row) {
        for (int col = 0; col < 3; ++col) {
            if (dw[col] <= 0 || dh[row] <= 0 || sw[col] <= 0 || sh[row] <= 0) continue;
            gfx.draw({whole.tex, {sx[col], sy[row], sw[col], sh[row]}}, {dx[col], dy[row], dw[col], dh[row]}, opts);
        }
    }
}

}  // namespace hh
