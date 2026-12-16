#include "game/game.h"

#include <algorithm>
#include <array>
#include <charconv>
#include <cstdio>
#include <filesystem>
#include <format>
#include <fstream>
#include <random>
#include <sstream>
#include <string_view>
#include <vector>

#include "game/hud.h"

namespace hh {

namespace {

constexpr const char* kWindowTitle = "The Rise of Hephaestus";
constexpr double kMaxFrameSeconds = 0.25;
constexpr int kMaxTicksPerFrame = 5;
constexpr float kFloorFadeSeconds = 0.6f;
constexpr float kEndScreenDelay = 1.0f;
constexpr float kDeathFadeSeconds = 1.0f;
constexpr float kBotRestartDelay = 2.0f;
constexpr int kDefaultShotEvery = 60;
constexpr Color kBlack{0, 0, 0, 255};
constexpr const char* kDefaultTheme = "mythic";
constexpr const char* kPrefOrg = "";
constexpr const char* kPrefApp = "hephaestus";
constexpr const char* kSettingsFile = "settings.cfg";

constexpr float kScreenW = Gfx::kWidth;
constexpr float kScreenH = Gfx::kHeight;
constexpr float kPanelBorder = 8;
constexpr float kMenuSpacing = 16;
constexpr float kCursorGap = 6;
constexpr float kTitleMenuTop = 276;
constexpr float kTitlePromptY = 370;
constexpr float kPauseMinW = 200;
constexpr float kPausePad = 14;
constexpr float kPauseTitleH = 28;
constexpr float kEndTitleY = 122;
constexpr float kEndSubtitleY = 142;
constexpr float kDeathSummaryY = 166;
constexpr float kVictorySummaryY = 176;
constexpr float kEndPromptY = 240;
constexpr float kEndHeadlineMaxW = Gfx::kWidth - 24;
constexpr float kEndTextFadeSeconds = 0.5f;

constexpr std::array<const char*, 4> kOpeningLines = {
    "Hera took one look at her lame baby and threw me off Olympus. A long fall, and then the sea.",
    "Thetis pulled me out of the waves and kept me in her cave. Nine years at her fire taught me what it can do.",
    "The first flame is the forge: it burns. The second is the quench: it chills and slows. The third is the "
    "temper: whatever dies with its mark on it mends me.",
    "A smith needs his forge and a god needs his seat. I am going back up, and Hera can watch me climb.",
};
constexpr const char* kCycleLine =
    "A smith's rhythm: heat it with the forge, quench it, then strike it with the hammer.";

constexpr std::array<int, kAreaCount + 1> kKitLevels{1, 7, 10, 13, 16, 19};
constexpr int kKitRollsPerArea = 3;
constexpr int kKitRollsAtBoss = 2;

constexpr int kHeadlessDrawEvery = 8;

constexpr const char* kUsage =
    "Usage: hephaestus [options]\n"
    "  --headless       run without a visible window or sound, one tick per frame\n"
    "  --dev            enable developer keys (F1 kill all, F2 next floor, F3 hitboxes,\n"
    "                   F4 god, F5 boss room)\n"
    "  --bot            let the bot play; restarts automatically after death or victory\n"
    "  --god            start every run invulnerable\n"
    "  --seed N         random seed, N >= 1 (default: random)\n"
    "  --frames N       quit after N frames\n"
    "  --shots DIR      save screenshots into DIR\n"
    "  --shot-every N   screenshot every N frames (default 60)\n"
    "  --area 0..4      start area (Sea, Lemnos, Etna, Road, Olympus)\n"
    "  --floor 0..1     start floor within the area\n"
    "  --boss           start at the door of the area's boss room\n"
    "  --kit            start with the level and boons and relics typical for that point\n"
    "                   of a run (use with --area, --floor, --boss)\n"
    "  --theme ID       visual style for this run, a folder in resources/themes\n"
    "                   (default: the style chosen in the menu, else mythic)\n"
    "  --press F:KEY    press a key on tick F; repeatable. Keys: confirm, back, pause, map,\n"
    "                   stats, up, down, left, right, kill, next\n"
    "  --dump-audio DIR write every music track and sound effect to WAV files in DIR and exit\n"
    "  --help           show this text\n";


// Formats seconds as m:ss.
std::string formatTime(float seconds) {
    int total = static_cast<int>(seconds);
    return std::format("{}:{:02}", total / 60, total % 60);
}

// Parses a whole decimal number within [lo, hi].
std::optional<long long> parseNumber(std::string_view text, long long lo, long long hi) {
    long long value = 0;
    auto [end, ec] = std::from_chars(text.data(), text.data() + text.size(), value);
    if (ec != std::errc{} || end != text.data() + text.size() || value < lo || value > hi) return std::nullopt;
    return value;
}

// The Input flag a scripted key name refers to, or null for an unknown name.
bool Input::* scriptedKey(std::string_view name) {
    constexpr std::pair<std::string_view, bool Input::*> keys[] = {
        {"confirm", &Input::confirm}, {"back", &Input::back},   {"pause", &Input::pause},
        {"map", &Input::map},         {"stats", &Input::stats}, {"up", &Input::menuUp},
        {"down", &Input::menuDown},   {"left", &Input::menuLeft}, {"right", &Input::menuRight},
        {"kill", &Input::devKill},    {"next", &Input::devNextFloor},
    };
    for (const auto& [key, member] : keys) {
        if (key == name) return member;
    }
    return nullptr;
}

// Full path of the settings file in the user's preferences folder, or empty when there is none.
std::string settingsPath() {
    char* base = SDL_GetPrefPath(kPrefOrg, kPrefApp);
    if (!base) return {};
    std::string path = std::string(base) + kSettingsFile;
    SDL_free(base);
    return path;
}

// Reads `key value` lines into the settings, skipping anything it cannot parse; the theme takes the rest of its line.
void readSettings(const std::string& path, std::string& theme, bool& music, bool& sfx) {
    std::ifstream in(path);
    std::string line;
    while (std::getline(in, line)) {
        std::istringstream words(line);
        std::string key, value;
        if (!(words >> key >> value) || key.starts_with('#')) continue;
        if (key == "theme") {
            std::string rest;
            std::getline(words, rest);
            theme = value + rest;
            theme.erase(theme.find_last_not_of(" \t\r") + 1);
        } else if ((key == "music" || key == "sound") && (value == "0" || value == "1")) {
            (key == "music" ? music : sfx) = value == "1";
        }
    }
}

// First candidate folder that holds the room files, or empty when none does.
std::string findResourceDir() {
    namespace fs = std::filesystem;
    std::vector<fs::path> candidates;
    if (const char* base = SDL_GetBasePath()) {
        fs::path root(base);
        candidates.push_back(root / "resources");
        candidates.push_back(root / ".." / "resources");
        candidates.push_back(root / ".." / ".." / "resources");
    }
    candidates.push_back(fs::path(".") / "resources");
    candidates.push_back(HH_SOURCE_RESOURCE_DIR);
    for (const fs::path& dir : candidates) {
        std::error_code ec;
        if (fs::exists(dir / "rooms" / "sea.rooms", ec)) return dir.lexically_normal().string();
    }
    return {};
}

}  // namespace

std::optional<Options> parseOptions(int argc, char** argv) {
    for (int i = 1; i < argc; ++i) {
        std::string_view arg = argv[i];
        if (arg == "--help" || arg == "-h") {
            std::fputs(kUsage, stdout);
            return std::nullopt;
        }
    }

    Options options;
    auto fail = [](std::string_view message) {
        std::fprintf(stderr, "hephaestus: %.*s\n\n%s", static_cast<int>(message.size()), message.data(), kUsage);
        return std::nullopt;
    };
    for (int i = 1; i < argc; ++i) {
        std::string_view arg = argv[i];
        if (arg == "--headless") {
            options.headless = true;
        } else if (arg == "--dev") {
            options.dev = true;
        } else if (arg == "--bot") {
            options.bot = true;
        } else if (arg == "--god") {
            options.god = true;
        } else if (arg == "--boss") {
            options.startAtBoss = true;
        } else if (arg == "--kit") {
            options.kit = true;
        } else if (arg == "--press") {
            if (i + 1 >= argc) return fail("--press needs FRAME:KEY");
            std::string_view value = argv[++i];
            size_t colon = value.find(':');
            auto frame = parseNumber(value.substr(0, colon), 0, 1000000000LL);
            if (colon == std::string_view::npos || !frame || !scriptedKey(value.substr(colon + 1))) {
                return fail(std::format("--press expects FRAME:KEY, got '{}'", value));
            }
            options.presses.emplace_back(static_cast<long>(*frame), std::string(value.substr(colon + 1)));
        } else if (arg == "--theme") {
            if (i + 1 >= argc || std::string_view(argv[i + 1]).empty()) return fail("--theme needs a theme name");
            options.theme = argv[++i];
        } else if (arg == "--seed" || arg == "--frames" || arg == "--shots" || arg == "--shot-every" ||
                   arg == "--area" || arg == "--floor" || arg == "--dump-audio") {
            if (i + 1 >= argc) return fail(std::format("{} needs a value", arg));
            std::string_view value = argv[++i];
            if (arg == "--shots" || arg == "--dump-audio") {
                if (value.empty()) return fail(std::format("{} needs a folder", arg));
                (arg == "--shots" ? options.shotDir : options.dumpAudioDir) = value;
                continue;
            }
            long long hi = arg == "--seed"         ? 4294967295LL
                           : arg == "--frames"     ? 1000000000LL
                           : arg == "--shot-every" ? 1000000LL
                           : arg == "--area"       ? kAreaCount - 1
                                                   : kFloorsPerArea - 1;
            long long lo = (arg == "--area" || arg == "--floor") ? 0 : 1;
            auto number = parseNumber(value, lo, hi);
            if (!number) return fail(std::format("{} expects a number from {} to {}, got '{}'", arg, lo, hi, value));
            if (arg == "--seed") options.seed = static_cast<unsigned>(*number);
            else if (arg == "--frames") options.maxFrames = static_cast<long>(*number);
            else if (arg == "--shot-every") options.shotEvery = static_cast<int>(*number);
            else if (arg == "--area") options.startArea = static_cast<int>(*number);
            else options.startFloor = static_cast<int>(*number);
        } else {
            return fail(std::format("unknown option '{}'", arg));
        }
    }
    if (options.startAtBoss) options.startFloor = kFloorsPerArea - 1;
    if (!options.shotDir.empty() && options.shotEvery == 0) options.shotEvery = kDefaultShotEvery;
    return options;
}

bool Game::init(const Options& options) {
    options_ = options;
    if (!options_.dumpAudioDir.empty()) {
        if (!dumpAudio(options_.dumpAudioDir)) return false;
        quit_ = true;
        return true;
    }
    if (options_.headless) {
        SDL_SetHint(SDL_HINT_VIDEO_DRIVER, "dummy");
        SDL_SetHint(SDL_HINT_AUDIO_DRIVER, "dummy");
    }
    if (!SDL_Init(SDL_INIT_VIDEO | SDL_INIT_GAMEPAD)) {
        SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "SDL_Init failed: %s", SDL_GetError());
        return false;
    }

    std::string resourceDir = findResourceDir();
    if (resourceDir.empty()) {
        SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Could not find the resources folder (rooms/sea.rooms)");
        shutdown();
        return false;
    }
    SDL_Log("Resources: %s", resourceDir.c_str());

    if (!options_.shotDir.empty()) {
        std::error_code ec;
        std::filesystem::create_directories(options_.shotDir, ec);
        if (ec) {
            SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Could not create %s: %s", options_.shotDir.c_str(),
                         ec.message().c_str());
            shutdown();
            return false;
        }
    }

    if (!gfx_.init(kWindowTitle, options_.headless, resourceDir)) {
        SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Graphics initialisation failed");
        shutdown();
        return false;
    }
    textStarted_ = true;
    if (!text_.init(gfx_)) {
        SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Text initialisation failed");
        shutdown();
        return false;
    }
    if (!audio_.init()) SDL_Log("Audio unavailable, continuing without sound");
    loadSettings();
    audio_.setMusicEnabled(settings_.music);
    audio_.setSfxEnabled(settings_.sfx);

    std::vector<std::string> themes = Theme::available(resourceDir);
    auto installed = [&](const std::string& id) { return std::ranges::find(themes, id) != themes.end(); };
    std::string wanted = !options_.theme.empty() ? options_.theme : settings_.theme;
    if (!installed(wanted)) {
        std::string fallback = installed(kDefaultTheme) || themes.empty() ? kDefaultTheme : themes.front();
        if (!options_.theme.empty()) {
            std::string list;
            for (const std::string& name : themes) list += (list.empty() ? "" : ", ") + name;
            SDL_Log("Unknown theme '%s'; available: %s. Using %s", options_.theme.c_str(),
                    list.empty() ? "none" : list.c_str(), fallback.c_str());
        }
        wanted = fallback;
    }
    bool themeLoaded = theme_.load(gfx_, wanted);
    for (const std::string& other : themes) {
        if (themeLoaded) break;
        if (other == wanted) continue;
        SDL_Log("Theme %s could not be loaded, trying %s", wanted.c_str(), other.c_str());
        themeLoaded = theme_.load(gfx_, other);
    }
    if (!themeLoaded) {
        SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "No theme could be loaded from %s/themes", resourceDir.c_str());
        shutdown();
        return false;
    }

    if (auto loaded = library_.load(resourceDir); !loaded) {
        SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Could not load rooms: %s", loaded.error().c_str());
        shutdown();
        return false;
    }

    unsigned seed = options_.seed != 0 ? options_.seed : std::random_device{}();
    rng_.seed(seed);
    SDL_Log("Seed %u (replay with --seed %u)", seed, seed);

    hud_.emplace(gfx_, text_, theme_);
    services_.emplace(Services{gfx_, text_, audio_, *hud_, rng_, theme_});

    lastTicks_ = SDL_GetTicksNS();
    if (options_.bot || options_.startArea != 0 || options_.startFloor != 0) {
        startRun();
    } else {
        setState(State::Title);
    }
    return true;
}

void Game::shutdown() {
    world_.reset();
    services_.reset();
    hud_.reset();
    input_.shutdown();
    audio_.shutdown();
    if (textStarted_) text_.shutdown();
    textStarted_ = false;
    gfx_.shutdown();
}

void Game::handleEvent(const SDL_Event& event) { input_.handleEvent(event); }

bool Game::iterate() {
    if (quit_) return false;
    Uint64 now = SDL_GetTicksNS();
    if (options_.headless) {
        runTick();
    } else {
        double elapsed = static_cast<double>(now - lastTicks_) / 1e9;
        accumulator_ += std::min(elapsed, kMaxFrameSeconds);
        int ticks = 0;
        while (accumulator_ >= kTick && ticks < kMaxTicksPerFrame && !quit_) {
            runTick();
            accumulator_ -= kTick;
            ++ticks;
        }
        if (ticks == kMaxTicksPerFrame) accumulator_ = std::min(accumulator_, static_cast<double>(kTick));
    }
    lastTicks_ = now;
    if (quit_) return false;

    bool shot = !options_.shotDir.empty() && frame_ % options_.shotEvery == 0;
    if (!options_.headless || shot || frame_ % kHeadlessDrawEvery == 0) {
        draw();
        if (shot) saveFrame();
        gfx_.present();
    }
    ++frame_;
    return options_.maxFrames <= 0 || frame_ < options_.maxFrames;
}

// Samples input once and advances the game by one tick, letting the bot drive play when enabled.
void Game::runTick() {
    Input real = input_.sample();
    for (const auto& [frame, key] : options_.presses) {
        if (frame == tick_) real.*scriptedKey(key) = true;
    }
    ++tick_;
    if (!options_.bot || state_ != State::Playing || !world_) {
        tick(real);
        return;
    }
    Input input = bot_.think(*world_, kTick);
    input.pause = real.pause;
    input.back = real.back;
    input.map = real.map;
    input.stats = real.stats;
    input.toggleSfx = real.toggleSfx;
    input.toggleMusic = real.toggleMusic;
    input.fullscreen = real.fullscreen;
    input.devKill = real.devKill;
    input.devNextFloor = real.devNextFloor;
    input.devHitboxes = real.devHitboxes;
    input.devGod = real.devGod;
    input.devBoss = real.devBoss;
    tick(input);
}

// Writes the current frame to the screenshot folder.
void Game::saveFrame() {
    std::string path = std::format("{}/frame_{:06}.png", options_.shotDir, frame_);
    if (!gfx_.saveScreenshot(path) && !shotFailed_) {
        SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Could not save %s: %s", path.c_str(), SDL_GetError());
        shotFailed_ = true;
    }
}

// Begins a new run from the configured start area and floor.
void Game::startRun() {
    player_.reset();
    player_.god = options_.god;
    hud_->reset();
    bot_ = Bot{};
    showStats_ = false;
    showMap_ = false;
    if (options_.kit) applyKit();
    Area area = static_cast<Area>(options_.startArea);
    startFloor(area, options_.startFloor);
    if (area == Area::Sea && options_.startFloor == 0) {
        for (const char* line : kOpeningLines) hud_->say(line);
    }
    hud_->say(kCycleLine);
    setState(State::Playing);
    if (options_.startAtBoss) world_->warpToBoss();
}

// Raises the hero to the level typical for the start point and rolls its boons and relics from the item table:
// three per area before it, one more on its second floor and two at its boss.
void Game::applyKit() {
    PlayerStats& st = player_.stats;
    auto area = static_cast<size_t>(options_.startArea);
    int first = kKitLevels[area], next = kKitLevels[area + 1];
    int level = options_.startAtBoss ? next - 1 : options_.startFloor > 0 ? (first + next) / 2 : first;
    int rolls = kKitRollsPerArea * options_.startArea +
                (options_.startAtBoss ? kKitRollsAtBoss : options_.startFloor > 0 ? 1 : 0);
    while (st.level < level) hh::addXp(st, st.xpNeeded - st.xp);
    std::vector<ItemId> potions;
    for (size_t i = 0; i < kItemCount; ++i) {
        auto id = static_cast<ItemId>(i);
        if (itemDef(id).cls == ItemClass::Potion) potions.push_back(id);
    }
    for (int i = 0; i < rolls; ++i) applyItem(st, rollItem(rng_, st, false, potions));
    st.hp = st.maxHp;
    int owned = 0;
    for (int n : st.items) owned += n;
    SDL_Log("Kit: level %d, damage %.1f, rate %.2f, %d max hp, %d items", st.level, st.damage, st.fireRate, st.maxHp,
            owned);
}

// Builds a fresh floor, announces it and fades in from black.
void Game::startFloor(Area area, int floor) {
    area_ = area;
    floor_ = floor;
    world_.reset();
    world_ = std::make_unique<World>(*services_, player_, library_, area, floor);
    const AreaDef& def = areaDef(area);
    audio_.playMusic(def.music);
    hud_->banner(def.name, floor == 0 ? std::string("Floor 1") : std::format("Floor 2: {} awaits", def.bossName));
    if (floor == 0 && area != Area::Sea) hud_->say(def.arrival);
    fade_ = 1;
    SDL_Log("Frame %ld: %s floor %d, level %d, %d/%d hp", frame_, def.name, floor + 1, player_.stats.level,
            player_.stats.hp, player_.stats.maxHp);
}

// Moves to the next floor, the next area, or the victory screen after Olympus.
void Game::advanceFloor() {
    int floor = floor_ + 1;
    int area = static_cast<int>(area_);
    if (floor >= kFloorsPerArea) {
        floor = 0;
        ++area;
    }
    if (area >= kAreaCount) {
        setState(State::Victory);
        return;
    }
    startFloor(static_cast<Area>(area), floor);
}

// Advances one logic tick in the current state.
void Game::tick(const Input& input) {
    stateTime_ += kTick;
    if (input.fullscreen) gfx_.toggleFullscreen();
    if (input.toggleSfx) setSfx(!audio_.sfxEnabled());
    if (input.toggleMusic) setMusic(!audio_.musicEnabled());

    switch (state_) {
        case State::Title:
            if (input.back) {
                quit_ = true;
            } else if (auto chosen = tickMenu(input, kTitleMenu)) {
                if (*chosen == MenuItem::NewRun) startRun();
                else if (*chosen == MenuItem::Quit) quit_ = true;
            }
            break;
        case State::Playing:
            tickPlaying(input);
            break;
        case State::Paused:
            tickPaused(input);
            break;
        case State::Dead:
        case State::Victory:
            if (options_.bot && stateTime_ >= kBotRestartDelay) {
                startRun();
            } else if (stateTime_ >= kEndScreenDelay) {
                if (input.confirm) {
                    audio_.play(Sfx::MenuSelect);
                    startRun();
                } else if (input.back) {
                    audio_.play(Sfx::MenuSelect);
                    setState(State::Title);
                }
            }
            break;
    }
}

// Runs one tick of play: overlays, developer keys, the world and the floor's end.
void Game::tickPlaying(const Input& input) {
    if (input.pause) {
        setState(State::Paused);
        return;
    }
    if (input.stats) showStats_ = !showStats_;
    if (input.map) {
        showMap_ = !showMap_;
        if (showMap_) audio_.setWalking(false);
    }
    if (options_.dev) {
        if (input.devKill) world_->killAllEnemies();
        if (input.devBoss) world_->warpToBoss();
        if (input.devHitboxes) world_->debugBoxes = !world_->debugBoxes;
        if (input.devGod) {
            player_.god = !player_.god;
            world_->floatText(player_.center(), player_.god ? "GOD ON" : "GOD OFF", theme_.color(ThemeColor::Accent));
        }
        if (input.devNextFloor) {
            advanceFloor();
            return;
        }
    }

    if (!showMap_) {
        world_->update(input, kTick);
        player_.stats.time += kTick;
    }
    hud_->update(kTick);
    fade_ = std::max(0.f, fade_ - kTick / kFloorFadeSeconds);

    if (world_->portalEntered()) advanceFloor();
    else if (player_.deathFinished()) setState(State::Dead);
}

// Moves through the pause menu and applies the chosen entry.
void Game::tickPaused(const Input& input) {
    if (input.pause) {
        setState(State::Playing);
        return;
    }
    auto chosen = tickMenu(input, kPauseMenu);
    if (!chosen) return;
    switch (*chosen) {
        case MenuItem::Resume: setState(State::Playing); break;
        case MenuItem::Title:
            world_.reset();
            setState(State::Title);
            break;
        case MenuItem::Quit: quit_ = true; break;
        default: break;
    }
}

// Moves the cursor through a menu and changes settings in place. Returns an entry the caller must act on.
std::optional<Game::MenuItem> Game::tickMenu(const Input& input, std::span<const MenuItem> items) {
    int count = static_cast<int>(items.size());
    menuIndex_ = std::clamp(menuIndex_, 0, count - 1);
    if (input.menuUp || input.menuDown) {
        audio_.play(Sfx::MenuMove);
        menuIndex_ = (menuIndex_ + (input.menuUp ? count - 1 : 1)) % count;
        return std::nullopt;
    }
    MenuItem item = items[static_cast<size_t>(menuIndex_)];
    if (input.menuLeft || input.menuRight) {
        adjustMenuItem(item, input.menuLeft ? -1 : 1);
        return std::nullopt;
    }
    if (!input.confirm || adjustMenuItem(item, 1)) return std::nullopt;
    audio_.play(Sfx::MenuSelect);
    if (item == MenuItem::Fullscreen) {
        gfx_.toggleFullscreen();
        return std::nullopt;
    }
    return item;
}

// Steps a setting entry forwards or backwards. False if the entry is not a setting.
bool Game::adjustMenuItem(MenuItem item, int step) {
    switch (item) {
        case MenuItem::Style: cycleTheme(step); return true;
        case MenuItem::Music: setMusic(!audio_.musicEnabled()); break;
        case MenuItem::Sound: setSfx(!audio_.sfxEnabled()); break;
        default: return false;
    }
    audio_.play(Sfx::MenuMove);
    return true;
}

// Loads the next or previous installed theme. A theme that fails to load leaves the current one in place.
void Game::cycleTheme(int step) {
    std::vector<std::string> themes = Theme::available(gfx_.resourceDir());
    if (themes.empty()) {
        audio_.play(Sfx::Deny);
        return;
    }
    int count = static_cast<int>(themes.size());
    auto it = std::ranges::find(themes, theme_.id());
    int next = it == themes.end() ? 0 : (static_cast<int>(it - themes.begin()) + step % count + count) % count;
    if (!theme_.load(gfx_, themes[static_cast<size_t>(next)])) {
        audio_.play(Sfx::Deny);
        return;
    }
    audio_.play(Sfx::MenuSelect);
    settings_.theme = theme_.id();
    saveSettings();
}

void Game::setMusic(bool on) {
    audio_.setMusicEnabled(on);
    settings_.music = on;
    saveSettings();
}

void Game::setSfx(bool on) {
    audio_.setSfxEnabled(on);
    settings_.sfx = on;
    saveSettings();
}

// Reads the settings file, unless running headless.
void Game::loadSettings() {
    if (options_.headless) return;
    settingsPath_ = settingsPath();
    if (!settingsPath_.empty()) readSettings(settingsPath_, settings_.theme, settings_.music, settings_.sfx);
}

// Writes the settings file through a temporary copy, unless running headless.
void Game::saveSettings() const {
    if (settingsPath_.empty()) return;
    std::string temp = settingsPath_ + ".tmp";
    {
        std::ofstream out(temp, std::ios::trunc);
        out << "# The Rise of Hephaestus settings\n"
            << "theme " << settings_.theme << "\n"
            << "music " << (settings_.music ? 1 : 0) << "\n"
            << "sound " << (settings_.sfx ? 1 : 0) << "\n";
        out.close();
        if (!out) {
            SDL_Log("Could not write %s", temp.c_str());
            return;
        }
    }
    std::error_code ec;
    std::filesystem::rename(temp, settingsPath_, ec);
    if (ec) SDL_Log("Could not save %s: %s", settingsPath_.c_str(), ec.message().c_str());
}

// Label of a menu entry, reflecting the current settings.
std::string Game::menuLabel(MenuItem item) const {
    switch (item) {
        case MenuItem::NewRun: return "New run";
        case MenuItem::Resume: return "Resume";
        case MenuItem::Style: return "Style: " + theme_.title();
        case MenuItem::Music: return audio_.musicEnabled() ? "Music: on" : "Music: off";
        case MenuItem::Sound: return audio_.sfxEnabled() ? "Sound: on" : "Sound: off";
        case MenuItem::Fullscreen: return "Fullscreen";
        case MenuItem::Title: return "Quit to title";
        case MenuItem::Quit: return "Quit game";
    }
    return {};
}

// Switches state, restarting the state timer and the state's music.
void Game::setState(State state) {
    State previous = state_;
    state_ = state;
    stateTime_ = 0;
    if (previous == State::Playing && state != State::Playing) audio_.setWalking(false);
    switch (state) {
        case State::Title:
            showStats_ = false;
            showMap_ = false;
            menuIndex_ = 0;
            audio_.playMusic(Track::Title);
            break;
        case State::Playing:
            if (previous != State::Paused) audio_.playMusic(areaDef(area_).music);
            break;
        case State::Paused:
            menuIndex_ = 0;
            break;
        case State::Dead:
            SDL_Log("Frame %ld: died in %s floor %d at level %d", frame_, areaDef(area_).name, floor_ + 1,
                    player_.stats.level);
            audio_.playMusic(Track::GameOver);
            break;
        case State::Victory:
            SDL_Log("Frame %ld: victory at level %d", frame_, player_.stats.level);
            audio_.playMusic(Track::Victory);
            break;
    }
}

// Draws the frame for the current state, without presenting it.
void Game::draw() {
    gfx_.beginFrame(kBlack);
    text_.beginFrame();
    switch (state_) {
        case State::Title:
            drawTitle();
            break;
        case State::Playing:
            world_->draw();
            hud_->draw(*world_, showStats_, showMap_);
            if (fade_ > 0) gfx_.fillRect({0, 0, Gfx::kWidth, Gfx::kHeight}, kBlack.faded(fade_));
            break;
        case State::Paused:
            world_->draw();
            hud_->draw(*world_, false, false);
            drawPause();
            break;
        case State::Dead:
            drawEndScreen(false);
            break;
        case State::Victory:
            drawEndScreen(true);
            break;
    }
}

// Draws the title picture with its menu and a line of key hints.
void Game::drawTitle() {
    theme_.drawRect(gfx_, SpriteId::ScreenTitle, 0, {0, 0, kScreenW, kScreenH});
    drawMenu(kTitleMenu, kTitleMenuTop);
    text_.draw("Up/Down: choose   Left/Right: change   Enter: select   Esc: quit", {kScreenW / 2, kTitlePromptY},
               uiSmall(theme_.color(ThemeColor::TextDim), Align::Center));
}

// Draws menu entries centred from a height, with the cursor beside the selected one.
void Game::drawMenu(std::span<const MenuItem> items, float top, float alpha) {
    Vec2 cursor = theme_.size(SpriteId::UiCursor);
    for (size_t i = 0; i < items.size(); ++i) {
        bool selected = static_cast<int>(i) == menuIndex_;
        std::string label = menuLabel(items[i]);
        Color color = theme_.color(selected ? ThemeColor::Accent : ThemeColor::Text).faded(alpha);
        float y = top + static_cast<float>(i) * kMenuSpacing;
        Vec2 size = text_.draw(label, {kScreenW / 2, y}, uiText(color, Align::Center));
        if (!selected) continue;
        float x = std::round(kScreenW / 2 - size.x / 2 - kCursorGap - cursor.x);
        theme_.drawRect(gfx_, SpriteId::UiCursor, 0, {x, std::round(y + (size.y - cursor.y) / 2), cursor.x, cursor.y},
                        {.tint = Color{}.faded(alpha)});
    }
}

// Draws the dimmed game with the pause menu in a panel.
void Game::drawPause() {
    gfx_.fillRect({0, 0, kScreenW, kScreenH}, theme_.color(ThemeColor::Dim));
    float cursor = theme_.size(SpriteId::UiCursor).x + kCursorGap;
    float widest = text_.measure("Paused", uiLarge({})).x;
    for (MenuItem item : kPauseMenu) widest = std::max(widest, text_.measure(menuLabel(item), uiText({})).x);
    float w = std::ceil(std::clamp(widest + 2 * (cursor + kPausePad), kPauseMinW, kScreenW - 2 * kPausePad));
    float h = kPausePad + kPauseTitleH + static_cast<float>(kPauseMenu.size()) * kMenuSpacing + kPausePad;
    Rect panel{std::round((kScreenW - w) / 2), std::round((kScreenH - h) / 2), w, h};
    theme_.drawPanel(gfx_, SpriteId::UiPanel, panel, kPanelBorder);
    text_.draw("Paused", {kScreenW / 2, panel.y + kPausePad}, uiLarge(theme_.color(ThemeColor::Title), Align::Center));
    drawMenu(kPauseMenu, panel.y + kPausePad + kPauseTitleH);
    text_.draw("Esc: resume", {kScreenW / 2, panel.bottom() + 6}, uiSmall(theme_.color(ThemeColor::TextDim), Align::Center));
}

// Draws the run summary lines starting at a height.
void Game::drawSummary(float y, float alpha) {
    constexpr float kLine = 14;
    TextStyle line = uiText(theme_.color(ThemeColor::Text).faded(alpha), Align::Center);
    const PlayerStats& s = player_.stats;
    text_.draw(std::format("Reached {}, floor {}", areaDef(area_).name, floor_ + 1), {kScreenW / 2, y}, line);
    text_.draw(std::format("Level {}   Kills {}   Rooms cleared {}", s.level, s.kills, s.roomsCleared),
               {kScreenW / 2, y + kLine}, line);
    text_.draw(std::format("Time {}", formatTime(s.time)), {kScreenW / 2, y + 2 * kLine}, line);
}

// Draws the death or victory screen: the picture fades in, then the text, then the prompt.
void Game::drawEndScreen(bool victory) {
    float cx = kScreenW / 2;
    if (!victory && world_) {
        world_->draw();
        hud_->draw(*world_, false, false);
        gfx_.fillRect({0, 0, kScreenW, kScreenH}, theme_.color(ThemeColor::Dim));
    }
    float pictureAlpha = std::clamp(stateTime_ / kDeathFadeSeconds, 0.f, 1.f);
    float textAlpha = std::clamp((stateTime_ - kDeathFadeSeconds) / kEndTextFadeSeconds, 0.f, 1.f);
    theme_.drawRect(gfx_, victory ? SpriteId::ScreenVictory : SpriteId::ScreenDead, 0, {0, 0, kScreenW, kScreenH},
                    {.tint = Color{}.faded(pictureAlpha)});
    if (textAlpha <= 0) return;

    Color title = theme_.color(ThemeColor::Title).faded(textAlpha);
    float summaryY = kDeathSummaryY;
    if (victory) {
        constexpr std::string_view kHeadline = "Hera yields";
        TextStyle headline = uiLarge(title, Align::Center);
        if (text_.measure(kHeadline, headline).x > kEndHeadlineMaxW) headline = uiText(title, Align::Center);
        text_.draw(kHeadline, {cx, kEndTitleY}, headline);
        text_.draw("I free her. She gives me my seat among the twelve.", {cx, kEndSubtitleY},
                   uiText(theme_.color(ThemeColor::TextDim).faded(textAlpha), Align::Center));
        summaryY = kVictorySummaryY;
    } else {
        text_.draw("You Fell", {cx, kEndTitleY}, uiLarge(title, Align::Center));
    }
    drawSummary(summaryY, textAlpha);
    if (stateTime_ >= kEndScreenDelay) {
        text_.draw("Space: try again   Esc: title", {cx, kEndPromptY},
                   uiText(theme_.color(ThemeColor::Accent).faded(textAlpha), Align::Center));
    }
}

}  // namespace hh
