#define SDL_MAIN_USE_CALLBACKS 1
#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>

#include <memory>
#include <string_view>

#include "game/game.h"

namespace {

// True when the command line asks for the usage text.
bool wantsHelp(int argc, char** argv) {
    for (int i = 1; i < argc; ++i) {
        std::string_view arg = argv[i];
        if (arg == "--help" || arg == "-h") return true;
    }
    return false;
}

}  // namespace

// Parses the flags and starts the game, which SDL then owns through appstate.
SDL_AppResult SDL_AppInit(void** appstate, int argc, char** argv) {
    SDL_SetAppMetadata("The Rise of Hephaestus", "2.0", "com.bodega.hephaestus");
    std::optional<hh::Options> options = hh::parseOptions(argc, argv);
    if (!options) return wantsHelp(argc, argv) ? SDL_APP_SUCCESS : SDL_APP_FAILURE;

    auto game = std::make_unique<hh::Game>();
    hh::Game* raw = game.get();
    *appstate = game.release();
    return raw->init(*options) ? SDL_APP_CONTINUE : SDL_APP_FAILURE;
}

// Forwards an event to the game; closing the window ends the app.
SDL_AppResult SDL_AppEvent(void* appstate, SDL_Event* event) {
    if (event->type == SDL_EVENT_QUIT) return SDL_APP_SUCCESS;
    static_cast<hh::Game*>(appstate)->handleEvent(*event);
    return SDL_APP_CONTINUE;
}

// Runs one frame of the game.
SDL_AppResult SDL_AppIterate(void* appstate) {
    return static_cast<hh::Game*>(appstate)->iterate() ? SDL_APP_CONTINUE : SDL_APP_SUCCESS;
}

// Shuts the game down and frees it.
void SDL_AppQuit(void* appstate, SDL_AppResult) {
    std::unique_ptr<hh::Game> game(static_cast<hh::Game*>(appstate));
    if (game) game->shutdown();
}
