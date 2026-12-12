#include "core/music.h"

#include <algorithm>
#include <cctype>
#include <cstdio>
#include <map>
#include <utility>

namespace hh {

namespace {

constexpr int kVoicesPerChannel = 8;
constexpr int kCoefInterval = 32;
constexpr float kDefaultVelocity = 0.7f;
constexpr float kAccentVelocity = 1.0f;
constexpr float kSoftVelocity = 0.42f;
constexpr float kVelocityJitter = 0.06f;
constexpr float kDrumPitchJitter = 0.02f;
constexpr float kGateFraction = 0.92f;
constexpr float kLegatoGateFraction = 1.04f;
constexpr float kSilence = 1e-4f;
constexpr float kDrumSilence = 3e-3f;
constexpr float kPluckSilence = 3e-4f;
constexpr float kSubSilence = 3e-4f;
constexpr float kFadeSeconds = 0.6f;
constexpr float kEnableFadeSeconds = 0.3f;
constexpr float kReverbRoom = 0.86f;
constexpr float kReverbDamp = 0.35f;
constexpr float kReverbReturn = 0.9f;
constexpr float kDecayTail = 4.f;
constexpr float kDcBlock = 0.9993f;

enum class Kind : uint8_t { Pluck, Sub, Bell, Drum };

// Sound parameters of one instrument.
struct Preset {
    Kind kind = Kind::Sub;
    float level = 0.5f;
    float brightness = 0.5f;
    float ringT60 = 2.f;
    float releaseT60 = 0.4f;
    int oscs = 1;
    float detuneCents = 0;
    float pulseMix = 0;
    float pulseWidth = 0.5f;
    float noise = 0;
    float cutoff = 1000;
    float keyTrack = 0;
    float envCutoff = 0;
    float q = 0.7f;
    float attack = 0.01f;
    float decay = 0.2f;
    float sustain = 1;
    float release = 0.2f;
    float vibRate = 0;
    float vibCents = 0;
    float vibDelay = 0;
    float lfoRate = 0;
    float lfoCutoff = 0;
    float fmRatio = 0;
    float fmIndex = 0;
    float fmDecay = 0.2f;
    bool legato = false;
};

// Presets in Instrument order: lyre, kithara, aulos, horn, drone, pad, bell, drum.
constexpr Preset kPresets[] = {
    {.kind = Kind::Pluck, .level = 0.55f, .brightness = 0.62f, .ringT60 = 2.6f, .releaseT60 = 0.6f},
    {.kind = Kind::Pluck, .level = 0.6f, .brightness = 0.42f, .ringT60 = 3.2f, .releaseT60 = 0.7f},
    {.kind = Kind::Sub, .level = 0.42f, .oscs = 2, .detuneCents = 5, .pulseMix = 0.45f, .pulseWidth = 0.32f,
     .noise = 0.05f, .cutoff = 500, .keyTrack = 2.2f, .envCutoff = 1400, .q = 0.9f, .attack = 0.035f,
     .decay = 0.25f, .sustain = 0.8f, .release = 0.12f, .vibRate = 5.3f, .vibCents = 16, .vibDelay = 0.22f},
    {.kind = Kind::Sub, .level = 0.42f, .oscs = 2, .detuneCents = 7, .pulseMix = 0.15f, .noise = 0.01f,
     .cutoff = 300, .keyTrack = 1.4f, .envCutoff = 1600, .q = 0.75f, .attack = 0.07f, .decay = 0.45f,
     .sustain = 0.75f, .release = 0.25f, .vibRate = 4.6f, .vibCents = 8, .vibDelay = 0.35f},
    {.kind = Kind::Sub, .level = 0.36f, .oscs = 2, .detuneCents = 6, .cutoff = 260, .keyTrack = 0.9f,
     .q = 1.1f, .attack = 1.8f, .decay = 1, .sustain = 1, .release = 2.5f, .lfoRate = 0.11f, .lfoCutoff = 0.35f,
     .legato = true},
    {.kind = Kind::Sub, .level = 0.26f, .oscs = 2, .detuneCents = 9, .cutoff = 600, .keyTrack = 0.6f,
     .q = 0.7f, .attack = 1.2f, .decay = 1, .sustain = 1, .release = 2.2f, .lfoRate = 0.07f, .lfoCutoff = 0.2f,
     .legato = true},
    {.kind = Kind::Bell, .level = 0.32f, .attack = 0.002f, .decay = 0.9f, .sustain = 0, .release = 0.4f,
     .fmRatio = 3.5f, .fmIndex = 2.2f, .fmDecay = 0.18f},
    {.kind = Kind::Drum, .level = 0.7f},
};
static_assert(std::size(kPresets) == static_cast<size_t>(Instrument::Drum) + 1);

// One frame-drum stroke: a pitched body with a falling bend plus band-passed noise.
struct DrumDef {
    char symbol;
    float hz, bend, bendTime, bodyTime, body;
    float noiseHz, noiseQ, noiseTime, noise;
    float jingleHz;
};

constexpr DrumDef kDrums[] = {
    {'D', 72, 1.2f, 0.03f, 0.30f, 1.0f, 300, 0.8f, 0.06f, 0.35f, 0},
    {'T', 330, 0.6f, 0.01f, 0.07f, 0.45f, 2600, 1.2f, 0.05f, 0.6f, 0},
    {'K', 200, 0.3f, 0.01f, 0.04f, 0.2f, 1500, 1.5f, 0.035f, 0.5f, 0},
    {'R', 52, 1.5f, 0.05f, 0.55f, 1.0f, 180, 0.7f, 0.2f, 0.5f, 0},
    {'S', 0, 0, 0.01f, 0.01f, 0, 7000, 2.5f, 0.12f, 0.45f, 38},
};

const Preset& preset(Instrument instrument) { return kPresets[static_cast<size_t>(instrument)]; }

int floorDiv(int a, int b) { return a >= 0 ? a / b : -((-a + b - 1) / b); }

// One note or drum stroke of a pattern, in steps.
struct Event {
    int start = 0;
    int length = 1;
    int degree = 0;
    int accidental = 0;
    int drum = -1;
    float velocity = kDefaultVelocity;
};

struct Pattern {
    int length = 0;
    std::vector<Event> events;
};

struct Section {
    int steps = 0;
    int shift = 0;
    std::array<const Pattern*, kMusicChannels> patterns{};
};

}  // namespace

// A parsed composition, ready for the sequencer.
struct Song {
    const SongDef* def = nullptr;
    std::vector<Section> sections;
    std::vector<std::unique_ptr<Pattern>> store;
    double samplesPerStep = 0;
    int totalSteps = 0;
};

namespace {

int gParseErrors = 0;

// Reports a mistake in a song's note text.
void parseError(const SongDef& song, const char* text, const char* at, const char* what) {
    ++gParseErrors;
    std::fprintf(stderr, "music: %s: %s at offset %d of \"%.40s\"\n", song.name, what,
                 static_cast<int>(at - text), text);
}

// Parses one pattern of note text, stretching every duration by scale.
std::unique_ptr<Pattern> parsePattern(const SongDef& song, const char* text, int scale, bool drums) {
    auto pattern = std::make_unique<Pattern>();
    const char* s = text;
    int step = 0;
    size_t groupBegin = 0, groupEnd = 0;

    auto parseLength = [&]() {
        int n = 1;
        if (*s == ':') {
            ++s;
            n = 0;
            while (std::isdigit(static_cast<unsigned char>(*s))) n = n * 10 + (*s++ - '0');
            if (n <= 0) {
                parseError(song, text, s, "bad length");
                n = 1;
            }
        }
        return n * scale;
    };
    auto parseNote = [&](Event& e) {
        if (drums) {
            for (int i = 0; i < static_cast<int>(std::size(kDrums)); ++i) {
                if (kDrums[i].symbol == *s) e.drum = i;
            }
            if (e.drum < 0) parseError(song, text, s, "unknown drum");
            if (*s) ++s;
            return;
        }
        if (*s == '#') e.accidental = 1, ++s;
        else if (*s == 'b') e.accidental = -1, ++s;
        if (*s < '1' || *s > '7') {
            parseError(song, text, s, "expected a degree 1-7");
            if (*s) ++s;
            return;
        }
        e.degree = *s++ - '1';
        while (*s == '\'' || *s == ',') e.degree += (*s++ == '\'') ? 7 : -7;
    };

    while (*s) {
        if (std::isspace(static_cast<unsigned char>(*s))) {
            ++s;
            continue;
        }
        float velocity = kDefaultVelocity;
        if (*s == '!') velocity = kAccentVelocity, ++s;
        else if (*s == '?') velocity = kSoftVelocity, ++s;

        if (*s == '.') {
            ++s;
            step += parseLength();
            groupBegin = groupEnd = pattern->events.size();
            continue;
        }
        if (*s == '-') {
            ++s;
            for (size_t i = groupBegin; i < groupEnd; ++i) pattern->events[i].length += scale;
            step += scale;
            continue;
        }

        size_t first = pattern->events.size();
        if (*s == '[') {
            ++s;
            while (*s && *s != ']') {
                if (std::isspace(static_cast<unsigned char>(*s))) {
                    ++s;
                    continue;
                }
                pattern->events.emplace_back();
                parseNote(pattern->events.back());
            }
            if (*s == ']') ++s;
            else parseError(song, text, s, "unclosed chord");
        } else {
            pattern->events.emplace_back();
            parseNote(pattern->events.back());
        }
        int length = parseLength();
        for (size_t i = first; i < pattern->events.size(); ++i) {
            pattern->events[i].start = step;
            pattern->events[i].length = length;
            pattern->events[i].velocity = velocity;
        }
        groupBegin = first;
        groupEnd = pattern->events.size();
        step += length;
    }
    pattern->length = step;
    return pattern;
}

// Parses every pattern of a song and lays out its sections.
Song buildSong(const SongDef& def) {
    Song song;
    song.def = &def;
    song.samplesPerStep = kSampleRate * 60.0 / (def.bpm * def.stepsPerBeat);
    std::map<std::pair<const char*, int>, const Pattern*> parsed;
    for (const SectionDef& sd : def.sections) {
        Section section;
        section.steps = sd.bars * def.stepsPerBar;
        section.shift = sd.shift;
        for (int ch = 0; ch < kMusicChannels; ++ch) {
            const Part& part = sd.parts[ch];
            if (!part.notes) continue;
            auto key = std::make_pair(part.notes, part.scale);
            auto found = parsed.find(key);
            if (found == parsed.end()) {
                bool drums = def.channels[ch].instrument == Instrument::Drum;
                song.store.push_back(parsePattern(def, part.notes, part.scale, drums));
                found = parsed.emplace(key, song.store.back().get()).first;
            }
            const Pattern* p = found->second;
            if (p->length <= 0 || p->length % def.stepsPerBar != 0 ||
                (section.steps % p->length != 0 && p->length % section.steps != 0)) {
                parseError(def, part.notes, part.notes, "pattern length does not fit the bars");
                continue;
            }
            section.patterns[ch] = p;
        }
        song.totalSteps += section.steps;
        song.sections.push_back(section);
    }
    return song;
}

// All compositions, parsed once.
const std::array<Song, kTrackCount>& songs() {
    static const std::array<Song, kTrackCount> all = [] {
        std::array<Song, kTrackCount> built;
        for (int i = 0; i < kTrackCount; ++i) built[i] = buildSong(songDef(static_cast<Track>(i)));
        return built;
    }();
    return all;
}

// A sounding note on one channel, whatever the instrument.
struct Voice {
    enum class Stage : uint8_t { Attack, Decay, Release };

    bool on = false;
    Stage stage = Stage::Attack;
    int key = 0;
    uint32_t age = 0;
    float amp = 0;
    float hz = 0;
    double gate = 0;
    float env = 0;
    float attackStep = 1;
    float decayMul = 0;
    float releaseMul = 0;
    float filterEnv = 0;
    float filterEnvMul = 0;
    std::array<float, 3> phase{};
    std::array<float, 3> detune{1, 1, 1};
    std::array<float, 3> dt{};
    float vibPhase = 0;
    float lfoPhase = 0;
    int sinceOn = 0;
    int coefCountdown = 0;
    Svf filter;
    float bodyPhase = 0, bodyEnv = 0, bodyMul = 0, bend = 0, bendMul = 0, noiseEnv = 0, noiseMul = 0;
    float jinglePhase = 0;
    float modPhase = 0, index = 0, indexMul = 0;
    Pluck pluck;
};

}  // namespace

// Steps through a song, triggering voices on six channels and mixing them.
class Sequencer {
public:
    // Starts a song from its first step with every voice silenced.
    void start(const Song* song) {
        song_ = song;
        section_ = 0;
        step_ = 0;
        untilStep_ = 0;
        done_ = false;
        cursors_.fill(0);
        for (auto& channel : voices_) {
            for (Voice& v : channel) v.on = false;
        }
    }

    // True once a non-looping song has played through and every voice is quiet.
    bool finished() const {
        if (!done_) return false;
        for (const auto& channel : voices_) {
            for (const Voice& v : channel) {
                if (v.on) return false;
            }
        }
        return true;
    }

    // Writes n frames of dry stereo and mono reverb send.
    void render(float* dry, float* send, int n) {
        std::fill(dry, dry + n * 2, 0.f);
        std::fill(send, send + n, 0.f);
        if (!song_) return;
        int done = 0;
        while (done < n) {
            if (untilStep_ <= 0) {
                advance();
                untilStep_ += song_->samplesPerStep;
            }
            int chunk = std::min(n - done, static_cast<int>(std::ceil(untilStep_)));
            mix(dry + done * 2, send + done, chunk);
            untilStep_ -= chunk;
            done += chunk;
        }
    }

private:
    static constexpr int kChunk = 256;

    // Triggers the events that start on the current step and moves to the next one.
    void advance() {
        if (done_) return;
        const SongDef& def = *song_->def;
        const Section& section = song_->sections[section_];
        for (int ch = 0; ch < kMusicChannels; ++ch) {
            const Pattern* p = section.patterns[ch];
            if (!p) continue;
            int local = step_ % p->length;
            if (local == 0) cursors_[ch] = 0;
            while (cursors_[ch] < p->events.size() && p->events[cursors_[ch]].start == local) {
                trigger(ch, p->events[cursors_[ch]], section.shift, def);
                ++cursors_[ch];
            }
        }
        if (++step_ >= section.steps) {
            step_ = 0;
            cursors_.fill(0);
            if (++section_ >= static_cast<int>(song_->sections.size())) {
                section_ = 0;
                done_ = !def.loops;
                if (done_) releaseAll();
            }
        }
    }

    // Puts every held note into its release.
    void releaseAll() {
        for (int ch = 0; ch < kMusicChannels; ++ch) {
            for (Voice& v : voices_[ch]) {
                if (v.on) v.gate = 0;
            }
        }
    }

    // Picks a voice for a new note: the same pitch on legato channels, else a free or the oldest one.
    Voice& allocate(int ch, int key, bool legato, bool& retrigger) {
        auto& pool = voices_[ch];
        retrigger = true;
        if (legato) {
            for (Voice& v : pool) {
                if (v.on && v.key == key) {
                    retrigger = false;
                    return v;
                }
            }
        }
        for (Voice& v : pool) {
            if (!v.on) return v;
        }
        Voice* oldest = &pool[0];
        for (Voice& v : pool) {
            bool better = (v.stage == Voice::Stage::Release) > (oldest->stage == Voice::Stage::Release) ||
                          ((v.stage == Voice::Stage::Release) == (oldest->stage == Voice::Stage::Release) &&
                           v.age < oldest->age);
            if (better) oldest = &v;
        }
        return *oldest;
    }

    // Starts the voice for one event.
    void trigger(int ch, const Event& e, int shift, const SongDef& def) {
        const ChannelDef& cd = def.channels[ch];
        const Preset& pr = preset(cd.instrument);
        float velocity = e.velocity * (1 + kVelocityJitter * rng_.bipolar());
        double gate = e.length * song_->samplesPerStep * (pr.legato ? kLegatoGateFraction : kGateFraction);

        if (pr.kind == Kind::Drum) {
            if (e.drum < 0) return;
            bool unused = false;
            Voice& v = allocate(ch, 1000 + e.drum, false, unused);
            startDrum(v, kDrums[e.drum], velocity);
            v.key = 1000 + e.drum;
            v.age = ++age_;
            return;
        }

        int index = e.degree + shift;
        int octave = floorDiv(index, 7);
        int semis = def.mode[index - octave * 7] + 12 * octave + e.accidental;
        int key = def.root + 12 * cd.octave + semis;
        bool retrigger = true;
        Voice& v = allocate(ch, key, pr.legato, retrigger);
        v.gate = gate;
        v.age = ++age_;
        if (!retrigger) {
            if (v.stage == Voice::Stage::Release) v.stage = Voice::Stage::Attack;
            return;
        }
        v.on = true;
        v.key = key;
        v.hz = midiToHz(static_cast<float>(key));
        v.amp = velocity * pr.level;
        v.stage = Voice::Stage::Attack;
        v.sinceOn = 0;
        v.coefCountdown = 0;
        switch (pr.kind) {
            case Kind::Pluck:
                v.pluck.start(v.hz, pr.brightness * (0.85f + 0.3f * velocity), 1.f, pr.ringT60, rng_);
                break;
            case Kind::Sub:
                v.env = 0;
                v.attackStep = 1.f / std::max(1.f, pr.attack * kSampleRate);
                v.decayMul = decayCoef(pr.decay / kDecayTail);
                v.releaseMul = decayCoef(pr.release / kDecayTail);
                v.filterEnv = 1;
                v.filterEnvMul = decayCoef(pr.decay);
                v.filter.reset();
                for (int o = 0; o < pr.oscs; ++o) {
                    float cents = pr.oscs > 1 ? pr.detuneCents * (2.f * o / (pr.oscs - 1) - 1.f) : 0.f;
                    v.detune[o] = std::exp2(cents / 1200.f);
                    v.phase[o] = rng_.unit();
                }
                v.vibPhase = 0;
                v.lfoPhase = rng_.unit();
                break;
            case Kind::Bell:
                v.env = 0;
                v.attackStep = 1.f / std::max(1.f, pr.attack * kSampleRate);
                v.decayMul = decayCoef(pr.decay);
                v.releaseMul = decayCoef(pr.release / kDecayTail);
                v.phase[0] = 0;
                v.modPhase = 0;
                v.index = pr.fmIndex;
                v.indexMul = decayCoef(pr.fmDecay);
                break;
            case Kind::Drum:
                break;
        }
    }

    // Starts a drum stroke.
    void startDrum(Voice& v, const DrumDef& d, float velocity) {
        v.on = true;
        v.stage = Voice::Stage::Decay;
        v.amp = velocity * preset(Instrument::Drum).level;
        v.hz = d.hz * (1 + kDrumPitchJitter * rng_.bipolar());
        v.bodyPhase = 0;
        v.bodyEnv = d.body;
        v.bodyMul = decayCoef(d.bodyTime);
        v.bend = d.bend;
        v.bendMul = decayCoef(d.bendTime);
        v.noiseEnv = d.noise;
        v.noiseMul = decayCoef(d.noiseTime);
        v.jinglePhase = 0;
        v.dt[0] = d.jingleHz / kSampleRate;
        v.filter.reset();
        v.filter.set(d.noiseHz * (1 + kDrumPitchJitter * rng_.bipolar()), d.noiseQ);
    }

    // Renders one voice into a mono buffer; returns false when it falls silent.
    bool renderVoice(Voice& v, const Preset& pr, float* out, int n) {
        switch (pr.kind) {
            case Kind::Pluck: return renderPluck(v, pr, out, n);
            case Kind::Sub: return renderSub(v, pr, out, n);
            case Kind::Bell: return renderBell(v, pr, out, n);
            case Kind::Drum: return renderDrum(v, out, n);
        }
        return false;
    }

    bool renderPluck(Voice& v, const Preset& pr, float* out, int n) {
        for (int i = 0; i < n; ++i) {
            if (v.stage != Voice::Stage::Release && --v.gate <= 0) {
                v.stage = Voice::Stage::Release;
                v.pluck.setDecay(pr.releaseT60);
            }
            out[i] = v.pluck.tick() * v.amp;
        }
        return v.pluck.level() > kPluckSilence;
    }

    bool renderSub(Voice& v, const Preset& pr, float* __restrict out, int n) {
        const float vibStep = kTwoPi * pr.vibRate * kCoefInterval / kSampleRate;
        const float lfoStep = kTwoPi * pr.lfoRate * kCoefInterval / kSampleRate;
        const int vibDelay = std::max(1, static_cast<int>(pr.vibDelay * kSampleRate));
        const int oscs = pr.oscs;
        const float invOscs = 1.f / static_cast<float>(oscs);
        const float pulseMix = pr.pulseMix, sawMix = 1 - pr.pulseMix, width = pr.pulseWidth;
        const float noise = pr.noise, sustain = pr.sustain, amp = v.amp;
        const float attackStep = v.attackStep, decayMul = v.decayMul, releaseMul = v.releaseMul;
        const float filterEnvMul = v.filterEnvMul;
        std::array<float, 3> phase = v.phase;
        float env = v.env, filterEnv = v.filterEnv;
        double gate = v.gate;
        Voice::Stage stage = v.stage;
        Svf filter = v.filter;

        int i = 0;
        while (i < n) {
            if (v.coefCountdown <= 0) {
                v.coefCountdown = kCoefInterval;
                float depth = pr.vibCents * std::clamp(static_cast<float>(v.sinceOn - vibDelay) / vibDelay, 0.f, 1.f);
                float bendRatio = std::exp2(depth * std::sin(v.vibPhase) / 1200.f);
                v.vibPhase = std::fmod(v.vibPhase + vibStep, kTwoPi);
                v.lfoPhase = std::fmod(v.lfoPhase + lfoStep, kTwoPi);
                for (int o = 0; o < oscs; ++o) v.dt[o] = v.hz * v.detune[o] * bendRatio / kSampleRate;
                float cutoff = (pr.cutoff + pr.keyTrack * v.hz + pr.envCutoff * filterEnv) *
                               (1 + pr.lfoCutoff * std::sin(v.lfoPhase));
                filter.set(cutoff, pr.q);
            }
            int m = std::min(n - i, v.coefCountdown);
            const std::array<float, 3> dt = v.dt;
            for (int end = i + m; i < end; ++i) {
                float s = 0;
                for (int o = 0; o < oscs; ++o) {
                    float t = phase[o];
                    if (sawMix > 0) s += blepSaw(t, dt[o]) * sawMix;
                    if (pulseMix > 0) s += blepPulse(t, dt[o], width) * pulseMix;
                    t += dt[o];
                    phase[o] = t >= 1 ? t - 1 : t;
                }
                s *= invOscs;
                if (noise > 0) s += noise * rng_.bipolar();
                filter.tick(s);

                if (stage != Voice::Stage::Release && --gate <= 0) stage = Voice::Stage::Release;
                if (stage == Voice::Stage::Attack) {
                    env += attackStep;
                    if (env >= 1) {
                        env = 1;
                        stage = Voice::Stage::Decay;
                    }
                } else if (stage == Voice::Stage::Decay) {
                    env = sustain + (env - sustain) * decayMul;
                } else {
                    env *= releaseMul;
                }
                filterEnv *= filterEnvMul;
                out[i] = filter.low * env * amp;
            }
            v.coefCountdown -= m;
            v.sinceOn = std::min(v.sinceOn + m, 2 * vibDelay);
        }

        v.phase = phase;
        v.env = env;
        v.filterEnv = filterEnv;
        v.gate = gate;
        v.stage = stage;
        v.filter = filter;
        return stage != Voice::Stage::Release || env > kSubSilence;
    }

    bool renderBell(Voice& v, const Preset& pr, float* out, int n) {
        float carrierStep = v.hz / kSampleRate;
        float modStep = carrierStep * pr.fmRatio;
        for (int i = 0; i < n; ++i) {
            if (v.stage != Voice::Stage::Release && --v.gate <= 0) v.stage = Voice::Stage::Release;
            switch (v.stage) {
                case Voice::Stage::Attack:
                    v.env += v.attackStep;
                    if (v.env >= 1) {
                        v.env = 1;
                        v.stage = Voice::Stage::Decay;
                    }
                    break;
                case Voice::Stage::Decay: v.env *= v.decayMul; break;
                case Voice::Stage::Release: v.env *= v.releaseMul; break;
            }
            v.index *= v.indexMul;
            float mod = fastSin(v.modPhase);
            out[i] = fastSin(v.phase[0] + v.index * mod * (1.f / kTwoPi)) * v.env * v.amp;
            v.phase[0] += carrierStep;
            v.modPhase += modStep;
            if (v.phase[0] >= 1) v.phase[0] -= 1;
            if (v.modPhase >= 1) v.modPhase -= 1;
        }
        return v.stage == Voice::Stage::Attack || v.env > kSilence;
    }

    bool renderDrum(Voice& v, float* out, int n) {
        for (int i = 0; i < n; ++i) {
            float hz = v.hz * (1 + v.bend);
            v.bodyPhase += hz / kSampleRate;
            if (v.bodyPhase >= 1) v.bodyPhase -= 1;
            float body = fastSin(v.bodyPhase) * v.bodyEnv;
            v.filter.tick(rng_.bipolar());
            float noise = v.filter.band * v.noiseEnv;
            if (v.dt[0] > 0) {
                v.jinglePhase += v.dt[0];
                if (v.jinglePhase >= 1) v.jinglePhase -= 1;
                noise *= 0.55f + 0.45f * fastSin(v.jinglePhase);
            }
            out[i] = (body + noise) * v.amp;
            v.bodyEnv *= v.bodyMul;
            v.noiseEnv *= v.noiseMul;
            v.bend *= v.bendMul;
        }
        return v.bodyEnv > kDrumSilence || v.noiseEnv > kDrumSilence;
    }

    // Renders every active voice for a stretch with no step boundary inside it.
    void mix(float* dry, float* send, int n) {
        const SongDef& def = *song_->def;
        while (n > 0) {
            int m = std::min(n, kChunk);
            for (int ch = 0; ch < kMusicChannels; ++ch) {
                const ChannelDef& cd = def.channels[ch];
                const Preset& pr = preset(cd.instrument);
                float angle = (std::clamp(cd.pan, -1.f, 1.f) + 1) * kPi / 4;
                float gain = cd.gain * def.gain;
                float left = std::cos(angle) * gain, right = std::sin(angle) * gain;
                float sendGain = cd.send * def.gain;
                for (Voice& v : voices_[ch]) {
                    if (!v.on) continue;
                    std::array<float, kChunk> voiceOut;
                    v.on = renderVoice(v, pr, voiceOut.data(), m);
                    float* __restrict d = dry;
                    float* __restrict sn = send;
                    for (int i = 0; i < m; ++i) {
                        float s = voiceOut[i];
                        d[i * 2] += s * left;
                        d[i * 2 + 1] += s * right;
                        sn[i] += s * sendGain;
                    }
                }
            }
            dry += m * 2;
            send += m;
            n -= m;
        }
    }

    const Song* song_ = nullptr;
    int section_ = 0;
    int step_ = 0;
    double untilStep_ = 0;
    bool done_ = false;
    uint32_t age_ = 0;
    std::array<size_t, kMusicChannels> cursors_{};
    std::array<std::array<Voice, kVoicesPerChannel>, kMusicChannels> voices_{};
    SynthRng rng_{0x51ed270bu};
};

const char* trackName(Track track) {
    constexpr const char* names[] = {"title",     "hades",   "ocean",   "forest",  "olympus",
                                     "boss",      "finalboss", "victory", "gameover"};
    static_assert(std::size(names) == kTrackCount);
    return names[static_cast<int>(track)];
}

double songSeconds(Track track) {
    const Song& song = songs()[static_cast<int>(track)];
    return song.totalSteps * song.samplesPerStep / kSampleRate;
}

int musicParseErrors() {
    songs();
    return gParseErrors;
}

MusicPlayer::MusicPlayer() {
    songs();
    for (Slot& slot : slots_) slot.seq = std::make_unique<Sequencer>();
    reverb_.set(kReverbRoom, kReverbDamp);
}

MusicPlayer::~MusicPlayer() = default;

void MusicPlayer::play(Track track) { wanted_ = track; }

void MusicPlayer::startNow(Track track) {
    wanted_ = track;
    reverb_.clear();
    dcIn_ = dcOut_ = {};
    enable_ = enabled_ ? 1.f : 0.f;
    for (Slot& slot : slots_) {
        slot.seq->start(nullptr);
        slot.track = Track::Count;
        slot.gain = 0;
    }
    if (track == Track::Count) return;
    slots_[0].seq->start(&songs()[static_cast<int>(track)]);
    slots_[0].track = track;
    slots_[0].gain = 1;
}

void MusicPlayer::setEnabled(bool on) {
    enabled_ = on;
    bool audible = false;
    for (const Slot& slot : slots_) audible |= slot.gain > 0;
    if (!audible) enable_ = on ? 1.f : 0.f;
}

bool MusicPlayer::finished() const {
    for (const Slot& slot : slots_) {
        if (slot.track == wanted_ && slot.gain > 0) return slot.seq->finished();
    }
    return wanted_ == Track::Count;
}

void MusicPlayer::render(float* stereo, int frames) {
    while (frames > 0) {
        int n = std::min(frames, kBlock);
        renderBlock(stereo, n);
        stereo += n * 2;
        frames -= n;
    }
}

void MusicPlayer::renderBlock(float* stereo, int frames) {
    float enableTarget = enabled_ ? 1.f : 0.f;
    if (enable_ <= 0 && enableTarget <= 0) {
        for (Slot& slot : slots_) {
            if (slot.track != wanted_) slot.gain = 0;
        }
        return;
    }

    bool present = false;
    for (const Slot& slot : slots_) present |= slot.track == wanted_ && slot.gain > 0;
    if (!present && wanted_ != Track::Count) {
        for (Slot& slot : slots_) {
            if (slot.gain <= 0) {
                slot.seq->start(&songs()[static_cast<int>(wanted_)]);
                slot.track = wanted_;
                break;
            }
        }
    }

    std::array<float, kBlock> reverbIn{};
    std::array<float, kBlock * 2> bus{};
    float fadeStep = 1.f / (kFadeSeconds * kSampleRate);
    float* __restrict out = bus.data();
    float* __restrict wetIn = reverbIn.data();
    for (Slot& slot : slots_) {
        float target = slot.track == wanted_ && wanted_ != Track::Count ? 1.f : 0.f;
        float g = slot.gain;
        if (g <= 0 && target <= 0) continue;
        slot.seq->render(dry_.data(), send_.data(), frames);
        const float* __restrict dry = dry_.data();
        const float* __restrict send = send_.data();
        for (int i = 0; i < frames; ++i) {
            if (g != target) g = target > g ? std::min(target, g + fadeStep) : std::max(target, g - fadeStep);
            out[i * 2] += dry[i * 2] * g;
            out[i * 2 + 1] += dry[i * 2 + 1] * g;
            wetIn[i] += send[i] * g;
        }
        slot.gain = g;
    }

    std::array<float, kBlock> wetL{}, wetR{};
    reverb_.process(reverbIn.data(), wetL.data(), wetR.data(), frames);
    float enableStep = 1.f / (kEnableFadeSeconds * kSampleRate);
    float e = enable_;
    float inL = dcIn_[0], inR = dcIn_[1], outL = dcOut_[0], outR = dcOut_[1];
    for (int i = 0; i < frames; ++i) {
        if (e != enableTarget) e = enableTarget > e ? std::min(enableTarget, e + enableStep) : std::max(enableTarget, e - enableStep);
        float l = out[i * 2] + wetL[i] * kReverbReturn;
        float r = out[i * 2 + 1] + wetR[i] * kReverbReturn;
        outL = l - inL + kDcBlock * outL;
        outR = r - inR + kDcBlock * outR;
        inL = l;
        inR = r;
        stereo[i * 2] += outL * e;
        stereo[i * 2 + 1] += outR * e;
    }
    enable_ = e;
    dcIn_ = {inL, inR};
    dcOut_ = {outL, outR};
    if (e <= 0) {
        reverb_.clear();
        dcIn_ = dcOut_ = {};
    }
}

}  // namespace hh
