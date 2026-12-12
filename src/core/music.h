#pragma once

#include <array>
#include <cstdint>
#include <memory>
#include <span>
#include <vector>

#include "core/synth.h"

namespace hh {

enum class Track { Title, Hades, Ocean, Forest, Olympus, Boss, FinalBoss, Victory, GameOver, Count };

inline constexpr int kTrackCount = static_cast<int>(Track::Count);

// Lower-case name of a track, used for dump file names.
const char* trackName(Track track);

enum class Instrument : uint8_t { Lyre, Kithara, Aulos, Horn, Drone, Pad, Bell, Drum };

inline constexpr int kMusicChannels = 6;

// Semitone offsets of the seven steps of a mode.
using Mode = std::array<int, 7>;

namespace mode {
inline constexpr Mode ionian{0, 2, 4, 5, 7, 9, 11};
inline constexpr Mode dorian{0, 2, 3, 5, 7, 9, 10};
inline constexpr Mode phrygian{0, 1, 3, 5, 7, 8, 10};
inline constexpr Mode lydian{0, 2, 4, 6, 7, 9, 11};
inline constexpr Mode mixolydian{0, 2, 4, 5, 7, 9, 10};
inline constexpr Mode aeolian{0, 2, 3, 5, 7, 8, 10};
inline constexpr Mode locrian{0, 1, 3, 5, 6, 8, 10};
inline constexpr Mode phrygianDominant{0, 1, 4, 5, 7, 8, 10};
}  // namespace mode

// One instrument slot of a song: its sound, register, level, stereo position and reverb send.
struct ChannelDef {
    Instrument instrument = Instrument::Lyre;
    int octave = 0;
    float gain = 0;
    float pan = 0;
    float send = 0;
};

// A pattern in note text plus a factor that stretches its durations.
//
// Note text is a list of events, each one step long unless followed by ":n" steps.
// A note is a scale degree 1-7 with optional '#' or 'b' before it and any number of
// ' (octave up) or , (octave down) after it. "[1 3 5]" is a chord, "." a rest and "-"
// lengthens the previous event by a step. A leading '!' accents an event and '?'
// softens it. Drum channels use D (low), T (high), K (slap), R (deep) and S (rattle).
struct Part {
    const char* notes = nullptr;
    int scale = 1;
};

// A run of bars in which each channel loops its own pattern, shifted by some scale degrees.
struct SectionDef {
    int bars = 0;
    int shift = 0;
    std::array<Part, kMusicChannels> parts{};
};

// A whole composition: key, mode, tempo, level, instruments and sections.
struct SongDef {
    const char* name;
    int root;
    Mode mode;
    float bpm;
    int stepsPerBeat;
    int stepsPerBar;
    float gain;
    bool loops;
    std::array<ChannelDef, kMusicChannels> channels;
    std::span<const SectionDef> sections;
};

// The composition for a track; defined in tracks.cpp.
const SongDef& songDef(Track track);

// Length of one pass through a track, in seconds.
double songSeconds(Track track);

// Number of mistakes found while parsing the compositions' note text.
int musicParseErrors();

class Sequencer;

// Plays tracks through two sequencer slots so a change of track crossfades, with one
// shared reverb. Not thread-safe: the owner serialises calls with the render thread.
class MusicPlayer {
public:
    MusicPlayer();
    ~MusicPlayer();
    MusicPlayer(const MusicPlayer&) = delete;
    MusicPlayer& operator=(const MusicPlayer&) = delete;

    // Fades to a track; Track::Count fades to silence. Asking for the current track does nothing.
    void play(Track track);
    // Starts a track at full level with no fade and no leftover state.
    void startNow(Track track);
    // Fades all music out or back in, or switches at once when nothing is audible; playback is frozen while fully muted.
    void setEnabled(bool on);
    // Adds the music bus for a number of frames to interleaved stereo samples.
    void render(float* stereo, int frames);
    // True once a non-looping track has ended and rung out.
    bool finished() const;

private:
    static constexpr int kBlock = 256;

    struct Slot {
        std::unique_ptr<Sequencer> seq;
        Track track = Track::Count;
        float gain = 0;
    };

    void renderBlock(float* stereo, int frames);

    std::array<Slot, 2> slots_;
    Reverb reverb_;
    Track wanted_ = Track::Count;
    bool enabled_ = true;
    float enable_ = 1;
    std::array<float, kBlock * 2> dry_{};
    std::array<float, kBlock> send_{};
    std::array<float, 2> dcIn_{};
    std::array<float, 2> dcOut_{};
};

}  // namespace hh
