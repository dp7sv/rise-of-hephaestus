#include "core/storage.h"

#include <SDL3/SDL.h>

#ifdef __EMSCRIPTEN__
#include <emscripten.h>

#include <cstdlib>
#else
#include <filesystem>
#include <fstream>
#include <sstream>
#endif

namespace hh {

namespace {

constexpr const char* kPrefApp = "hephaestus";

#ifdef __EMSCRIPTEN__

// clang-format off
EM_JS(char*, webLoad, (const char* key), {
    try {
        return stringToNewUTF8(localStorage.getItem(UTF8ToString(key)) || "");
    } catch (e) {
        return stringToNewUTF8("");
    }
});

EM_JS(void, webSave, (const char* key, const char* text), {
    try {
        localStorage.setItem(UTF8ToString(key), UTF8ToString(text));
    } catch (e) {}
});
// clang-format on

std::string webKey(const std::string& name) { return std::string(kPrefApp) + "." + name; }

#else

constexpr const char* kPrefOrg = "";

// Full path of a stored file in the user's preferences folder, or empty when there is none.
std::string storedPath(const std::string& name) {
    char* base = SDL_GetPrefPath(kPrefOrg, kPrefApp);
    if (!base) return {};
    std::string path = std::string(base) + name;
    SDL_free(base);
    return path;
}

#endif

}  // namespace

#ifdef __EMSCRIPTEN__

std::string loadStored(const std::string& name) {
    char* text = webLoad(webKey(name).c_str());
    std::string result = text ? text : "";
    std::free(text);
    return result;
}

void saveStored(const std::string& name, const std::string& text) { webSave(webKey(name).c_str(), text.c_str()); }

#else

std::string loadStored(const std::string& name) {
    std::ifstream in(storedPath(name));
    std::ostringstream text;
    text << in.rdbuf();
    return text.str();
}

// Writes through a temporary copy so a failed write leaves the old file intact.
void saveStored(const std::string& name, const std::string& text) {
    std::string path = storedPath(name);
    if (path.empty()) return;
    std::string temp = path + ".tmp";
    {
        std::ofstream out(temp, std::ios::trunc);
        out << text;
        out.close();
        if (!out) {
            SDL_Log("Could not write %s", temp.c_str());
            return;
        }
    }
    std::error_code ec;
    std::filesystem::rename(temp, path, ec);
    if (ec) SDL_Log("Could not save %s: %s", path.c_str(), ec.message().c_str());
}

#endif

}  // namespace hh
