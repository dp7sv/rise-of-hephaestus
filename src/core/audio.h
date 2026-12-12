#pragma once

#include <SDL3/SDL.h>

#include <memory>
#include <string>

#include "core/music.h"
#include "core/sfx.h"

namespace hh {

// Synthesised sound effects, footsteps and music mixed into one output stream.
// Every call is a no-op when no device is available.
class Audio {
public:
    Audio();
    ~Audio();
    Audio(const Audio&) = delete;
    Audio& operator=(const Audio&) = delete;

    bool init();
    void shutdown();

    void play(Sfx sfx, float gain = 1);
    // Crossfades to a track unless it is already the one playing.
    void playMusic(Track track);
    void stopMusic();
    void setWalking(bool walking);

    void setSfxEnabled(bool on);
    void setMusicEnabled(bool on);
    bool sfxEnabled() const { return sfxOn_; }
    bool musicEnabled() const { return musicOn_; }

private:
    struct Engine;

    static void SDLCALL feed(void* userdata, SDL_AudioStream* stream, int additional, int total);

    SDL_AudioDeviceID device_ = 0;
    SDL_AudioStream* stream_ = nullptr;
    std::unique_ptr<Engine> engine_;
    bool sfxOn_ = true;
    bool musicOn_ = true;
    bool walking_ = false;
};

// Renders every track and effect to 16-bit stereo WAV files in a folder, with no device.
bool dumpAudio(const std::string& dir);

}  // namespace hh
