#pragma once

#include <array>
#include <memory>
#include <optional>
#include <span>
#include <string>
#include <utility>
#include <vector>

#include "core/audio.h"
#include "core/gfx.h"
#include "core/input.h"
#include "core/text.h"
#include "game/bot.h"
#include "game/hud.h"
#include "game/player.h"
#include "game/roomdata.h"
#include "game/theme.h"
#include "game/world.h"

namespace hh {

struct Options {
    bool headless = false;
    bool dev = false;
    bool bot = false;
    bool god = false;
    unsigned seed = 0;
    long maxFrames = 0;
    std::string shotDir;
    int shotEvery = 0;
    int startArea = 0;
    int startFloor = 0;
    bool startAtBoss = false;
    // Start with the level and items typical for the start area and floor.
    bool kit = false;
    std::string dumpAudioDir;
    // Style chosen on the command line; empty to use the saved one.
    std::string theme;
    // Tick number and key name of each scripted press, for automated runs; headless, a tick is a frame.
    std::vector<std::pair<long, std::string>> presses;
};

// Parses command-line flags. Returns nullopt, after printing usage, for bad input.
std::optional<Options> parseOptions(int argc, char** argv);

// Owns the engine systems and the run, and moves between title, play, pause and end screens.
class Game {
public:
    bool init(const Options& options);
    void shutdown();
    void handleEvent(const SDL_Event& event);
    // Runs logic ticks for the elapsed time and draws a frame. Returns false to quit.
    bool iterate();

private:
    enum class State { Title, Playing, Paused, Dead, Victory };
    enum class MenuItem { NewRun, Resume, Style, Music, Sound, Fullscreen, Title, Quit };
#ifdef __EMSCRIPTEN__
    static constexpr std::array kTitleMenu{MenuItem::NewRun, MenuItem::Style, MenuItem::Music, MenuItem::Sound,
                                           MenuItem::Fullscreen};
    static constexpr std::array kPauseMenu{MenuItem::Resume, MenuItem::Style,      MenuItem::Music,
                                           MenuItem::Sound,  MenuItem::Fullscreen, MenuItem::Title};
#else
    static constexpr std::array kTitleMenu{MenuItem::NewRun, MenuItem::Style,      MenuItem::Music,
                                           MenuItem::Sound,  MenuItem::Fullscreen, MenuItem::Quit};
    static constexpr std::array kPauseMenu{MenuItem::Resume, MenuItem::Style,      MenuItem::Music, MenuItem::Sound,
                                           MenuItem::Fullscreen, MenuItem::Title, MenuItem::Quit};
#endif

    // Choices remembered between runs.
    struct Settings {
        std::string theme;
        bool music = true;
        bool sfx = true;
    };

    void startRun();
    void applyKit();
    void startFloor(Area area, int floor);
    void advanceFloor();
    void runTick();
    void tick(const Input& input);
    void tickPlaying(const Input& input);
    void tickPaused(const Input& input);
    std::optional<MenuItem> tickMenu(const Input& input, std::span<const MenuItem> items);
    bool adjustMenuItem(MenuItem item, int step);
    void cycleTheme(int step);
    void setMusic(bool on);
    void setSfx(bool on);
    void loadSettings();
    void saveSettings() const;
    std::string menuLabel(MenuItem item) const;
    void draw();
    void drawTitle();
    void drawPause();
    void drawMenu(std::span<const MenuItem> items, float top, float alpha = 1);
    void drawEndScreen(bool victory);
    void drawSummary(float y, float alpha);
    void saveFrame();
    void setState(State state);

    Options options_;
    Gfx gfx_;
    Theme theme_;
    TextRenderer text_;
    Audio audio_;
    InputSystem input_;
    Rng rng_;
    RoomLibrary library_;
    std::optional<Hud> hud_;
    std::optional<Services> services_;
    Player player_;
    std::unique_ptr<World> world_;
    Bot bot_;

    State state_ = State::Title;
    Area area_ = Area::Sea;
    int floor_ = 0;
    bool showStats_ = false;
    bool showMap_ = false;
    int menuIndex_ = 0;
    Settings settings_;
    float stateTime_ = 0;
    float fade_ = 0;
    Uint64 lastTicks_ = 0;
    double accumulator_ = 0;
    long frame_ = 0;
    long tick_ = 0;
    bool quit_ = false;
    bool textStarted_ = false;
    bool shotFailed_ = false;
};

}  // namespace hh
