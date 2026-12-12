#include "core/audio.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <filesystem>
#include <vector>

namespace hh {

namespace {

constexpr SDL_AudioSpec kMixSpec{SDL_AUDIO_F32, 2, kSampleRate};
constexpr int kFrameBytes = 2 * sizeof(float);
constexpr int kSfxVoices = 24;
constexpr int kBlockFrames = 512;
constexpr float kStepsGain = 0.28f;
constexpr float kStepsFadeSeconds = 0.04f;
constexpr float kStealFadeSeconds = 0.006f;
constexpr float kLimitThreshold = 0.89f;
constexpr float kLimitReleaseSeconds = 0.15f;
constexpr double kDumpSeconds = 90;
constexpr double kDumpTailSeconds = 2.5;
constexpr int kDumpChunkFrames = 4096;
constexpr int kDumpStepLoops = 4;

// Writes interleaved stereo float samples as a 16-bit PCM WAV file; refuses non-finite samples.
bool writeWav(const std::string& path, const std::vector<float>& stereo) {
    for (float s : stereo) {
        if (!std::isfinite(s)) {
            std::fprintf(stderr, "dump-audio: non-finite sample in %s\n", path.c_str());
            return false;
        }
    }
    std::FILE* f = std::fopen(path.c_str(), "wb");
    if (!f) return false;
    auto u32 = [&](uint32_t v) {
        uint8_t b[4] = {uint8_t(v), uint8_t(v >> 8), uint8_t(v >> 16), uint8_t(v >> 24)};
        std::fwrite(b, 1, 4, f);
    };
    auto u16 = [&](uint16_t v) {
        uint8_t b[2] = {uint8_t(v), uint8_t(v >> 8)};
        std::fwrite(b, 1, 2, f);
    };
    uint32_t dataBytes = static_cast<uint32_t>(stereo.size() * sizeof(int16_t));
    std::fwrite("RIFF", 1, 4, f);
    u32(36 + dataBytes);
    std::fwrite("WAVEfmt ", 1, 8, f);
    u32(16);
    u16(1);
    u16(2);
    u32(kSampleRate);
    u32(kSampleRate * 4);
    u16(4);
    u16(16);
    std::fwrite("data", 1, 4, f);
    u32(dataBytes);
    std::vector<int16_t> pcm(stereo.size());
    for (size_t i = 0; i < stereo.size(); ++i) {
        float s = std::clamp(stereo[i], -1.f, 1.f);
        pcm[i] = static_cast<int16_t>(std::lround(s * 32767.f));
    }
    for (int16_t s : pcm) u16(static_cast<uint16_t>(s));
    return std::fclose(f) == 0;
}

}  // namespace

// Mixer state shared with the audio thread; guarded by the output stream's lock.
struct Audio::Engine {
    struct Voice {
        const std::vector<float>* clip = nullptr;
        double pos = 0;
        float rate = 1;
        float gain = 0;
        int fade = -1;
        uint32_t age = 0;
        Sfx sfx = Sfx::Count;
    };

    Engine() : rng(static_cast<uint32_t>(SDL_GetPerformanceCounter())) {
        for (int i = 0; i < kSfxCount; ++i) clips[i] = renderSfx(static_cast<Sfx>(i));
        steps = renderFootsteps();
    }

    // Starts an effect on a free voice, fading out the oldest copy if it is playing too often.
    void start(Sfx sfx, float gain) {
        const std::vector<float>& clip = clips[static_cast<size_t>(sfx)];
        if (clip.empty()) return;
        Voice* free = nullptr;
        Voice* oldestSame = nullptr;
        int same = 0;
        for (Voice& v : voices) {
            if (!v.clip) {
                if (!free) free = &v;
                continue;
            }
            if (v.sfx == sfx && v.fade < 0) {
                ++same;
                if (!oldestSame || v.age < oldestSame->age) oldestSame = &v;
            }
        }
        if (!free) return;
        if (oldestSame && same >= sfxMaxVoices(sfx)) oldestSame->fade = stealFade;
        *free = {&clip, 0, 1 + sfxPitchSpread(sfx) * rng.bipolar(), gain, -1, ++age, sfx};
    }

    // Mixes music, effects and footsteps into interleaved stereo, then limits the peaks.
    void render(float* mix, int frames) {
        std::fill(mix, mix + frames * 2, 0.f);
        music.render(mix, frames);

        for (Voice& v : voices) {
            if (!v.clip) continue;
            const float* c = v.clip->data();
            size_t clipFrames = v.clip->size() / 2;
            for (int i = 0; i < frames; ++i) {
                size_t idx = static_cast<size_t>(v.pos);
                if (idx + 1 >= clipFrames) {
                    v.clip = nullptr;
                    break;
                }
                float g = v.gain;
                if (v.fade >= 0) {
                    g *= static_cast<float>(v.fade) / static_cast<float>(stealFade);
                    if (--v.fade < 0) {
                        v.clip = nullptr;
                        break;
                    }
                }
                float f = static_cast<float>(v.pos - static_cast<double>(idx));
                float l = c[idx * 2] + (c[idx * 2 + 2] - c[idx * 2]) * f;
                float r = c[idx * 2 + 1] + (c[idx * 2 + 3] - c[idx * 2 + 1]) * f;
                mix[i * 2] += l * g;
                mix[i * 2 + 1] += r * g;
                v.pos += v.rate;
            }
        }

        if (stepGain > 0 || stepTarget > 0) {
            size_t stepFrames = steps.size() / 2;
            float stepRamp = kStepsGain / (kStepsFadeSeconds * kSampleRate);
            for (int i = 0; i < frames; ++i) {
                stepGain = stepTarget > stepGain ? std::min(stepTarget, stepGain + stepRamp)
                                                 : std::max(stepTarget, stepGain - stepRamp);
                mix[i * 2] += steps[stepPos * 2] * stepGain;
                mix[i * 2 + 1] += steps[stepPos * 2 + 1] * stepGain;
                if (++stepPos >= stepFrames) stepPos = 0;
            }
        }

        for (int i = 0; i < frames; ++i) {
            float peak = std::max(std::fabs(mix[i * 2]), std::fabs(mix[i * 2 + 1]));
            limitEnv = std::max(peak, limitEnv * limitRelease);
            float g = limitEnv > kLimitThreshold ? kLimitThreshold / limitEnv : 1.f;
            mix[i * 2] *= g;
            mix[i * 2 + 1] *= g;
        }
    }

    std::array<std::vector<float>, kSfxCount> clips;
    std::vector<float> steps;
    std::array<Voice, kSfxVoices> voices{};
    uint32_t age = 0;
    int stealFade = static_cast<int>(kStealFadeSeconds * kSampleRate);
    size_t stepPos = 0;
    float stepGain = 0;
    float stepTarget = 0;
    MusicPlayer music;
    float limitEnv = 0;
    float limitRelease = decayCoef(kLimitReleaseSeconds);
    SynthRng rng;
    std::array<float, kBlockFrames * 2> out{};
};

Audio::Audio() = default;
Audio::~Audio() { shutdown(); }

void SDLCALL Audio::feed(void* userdata, SDL_AudioStream* stream, int additional, int) {
    auto* engine = static_cast<Engine*>(userdata);
    DenormalGuard guard;
    int frames = (additional + kFrameBytes - 1) / kFrameBytes;
    while (frames > 0) {
        int n = std::min(frames, kBlockFrames);
        engine->render(engine->out.data(), n);
        SDL_PutAudioStreamData(stream, engine->out.data(), n * kFrameBytes);
        frames -= n;
    }
}

bool Audio::init() {
    if (!SDL_InitSubSystem(SDL_INIT_AUDIO)) return false;
    device_ = SDL_OpenAudioDevice(SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK, &kMixSpec);
    if (!device_) {
        SDL_Log("No audio device, running silent: %s", SDL_GetError());
        return false;
    }
    engine_ = std::make_unique<Engine>();
    engine_->music.setEnabled(musicOn_);
    stream_ = SDL_CreateAudioStream(&kMixSpec, nullptr);
    if (!stream_ || !SDL_SetAudioStreamGetCallback(stream_, feed, engine_.get()) ||
        !SDL_BindAudioStream(device_, stream_)) {
        SDL_Log("Could not start the audio stream: %s", SDL_GetError());
        shutdown();
        return false;
    }
    return true;
}

void Audio::shutdown() {
    if (stream_) SDL_DestroyAudioStream(stream_);
    stream_ = nullptr;
    if (device_) SDL_CloseAudioDevice(device_);
    device_ = 0;
    engine_.reset();
}

void Audio::play(Sfx sfx, float gain) {
    if (!stream_ || !sfxOn_) return;
    SDL_LockAudioStream(stream_);
    engine_->start(sfx, gain);
    SDL_UnlockAudioStream(stream_);
}

void Audio::playMusic(Track track) {
    if (!stream_) return;
    SDL_LockAudioStream(stream_);
    engine_->music.play(track);
    SDL_UnlockAudioStream(stream_);
}

void Audio::stopMusic() { playMusic(Track::Count); }

void Audio::setWalking(bool walking) {
    if (!stream_ || walking == walking_) return;
    walking_ = walking;
    SDL_LockAudioStream(stream_);
    engine_->stepTarget = walking && sfxOn_ ? kStepsGain : 0.f;
    if (walking && engine_->stepGain <= 0) {
        engine_->stepPos = 0;
        engine_->stepGain = engine_->stepTarget;
    }
    SDL_UnlockAudioStream(stream_);
}

void Audio::setSfxEnabled(bool on) {
    sfxOn_ = on;
    if (!stream_) return;
    SDL_LockAudioStream(stream_);
    engine_->stepTarget = walking_ && on ? kStepsGain : 0.f;
    if (!on) {
        for (Engine::Voice& v : engine_->voices) {
            if (v.clip && v.fade < 0) v.fade = engine_->stealFade;
        }
    }
    SDL_UnlockAudioStream(stream_);
}

void Audio::setMusicEnabled(bool on) {
    musicOn_ = on;
    if (!stream_) return;
    SDL_LockAudioStream(stream_);
    engine_->music.setEnabled(on);
    SDL_UnlockAudioStream(stream_);
}

bool dumpAudio(const std::string& dir) {
    namespace fs = std::filesystem;
    std::error_code ec;
    fs::create_directories(dir, ec);
    if (ec) {
        std::fprintf(stderr, "dump-audio: could not create %s: %s\n", dir.c_str(), ec.message().c_str());
        return false;
    }
    if (musicParseErrors() > 0) {
        std::fprintf(stderr, "dump-audio: %d errors in the compositions\n", musicParseErrors());
        return false;
    }
    DenormalGuard guard;
    std::FILE* manifest = std::fopen((fs::path(dir) / "manifest.txt").string().c_str(), "w");
    if (!manifest) return false;
    bool ok = true;
    auto write = [&](const std::string& name, const std::vector<float>& samples) {
        if (!writeWav((fs::path(dir) / name).string(), samples)) {
            std::fprintf(stderr, "dump-audio: could not write %s\n", name.c_str());
            ok = false;
        }
    };

    for (int i = 0; i < kSfxCount; ++i) {
        std::string name = std::string("sfx_") + sfxName(static_cast<Sfx>(i)) + ".wav";
        write(name, renderSfx(static_cast<Sfx>(i)));
        std::fprintf(manifest, "%s sfx\n", name.c_str());
    }
    std::vector<float> loop = renderFootsteps();
    std::vector<float> steps;
    for (int i = 0; i < kDumpStepLoops; ++i) steps.insert(steps.end(), loop.begin(), loop.end());
    write("sfx_footsteps.wav", steps);
    std::fprintf(manifest, "sfx_footsteps.wav sfx\n");

    MusicPlayer player;
    double totalMs = 0, totalSeconds = 0;
    for (int t = 0; t < kTrackCount; ++t) {
        Track track = static_cast<Track>(t);
        player.startNow(track);
        std::vector<float> samples;
        std::vector<float> chunk(kDumpChunkFrames * 2);
        long maxFrames = static_cast<long>(kDumpSeconds * kSampleRate);
        long tailFrames = -1;
        double ms = 0;
        while (static_cast<long>(samples.size() / 2) < maxFrames && tailFrames != 0) {
            int n = kDumpChunkFrames;
            if (tailFrames > 0) n = static_cast<int>(std::min<long>(n, tailFrames));
            std::fill(chunk.begin(), chunk.end(), 0.f);
            std::clock_t begin = std::clock();
            player.render(chunk.data(), n);
            ms += static_cast<double>(std::clock() - begin) * 1000.0 / CLOCKS_PER_SEC;
            samples.insert(samples.end(), chunk.begin(), chunk.begin() + n * 2);
            if (tailFrames > 0) tailFrames -= n;
            else if (tailFrames < 0 && player.finished()) tailFrames = static_cast<long>(kDumpTailSeconds * kSampleRate);
        }
        double seconds = static_cast<double>(samples.size() / 2) / kSampleRate;
        totalMs += ms;
        totalSeconds += seconds;
        std::string name = std::string("track_") + trackName(track) + ".wav";
        write(name, samples);
        bool loops = songDef(track).loops;
        std::fprintf(manifest, "%s track %s %.4f %.3f\n", name.c_str(), loops ? "loop" : "once", songSeconds(track),
                     ms / seconds);
        std::printf("%-22s %5.1f s rendered, loop %5.1f s, %.2f ms per second of audio\n", name.c_str(), seconds,
                    songSeconds(track), ms / seconds);
    }
    std::fclose(manifest);
    std::printf("music synthesis: %.2f ms per second of audio (%.2f%% of one core)\n", totalMs / totalSeconds,
                totalMs / totalSeconds / 10.0);
    return ok;
}

}  // namespace hh
