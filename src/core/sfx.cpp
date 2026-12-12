#include "core/sfx.h"

#include <algorithm>
#include <cmath>
#include <cstdint>

#include "core/synth.h"

namespace hh {

namespace {

constexpr float kRate = static_cast<float>(kSampleRate);
constexpr float kEndFade = 0.005f;
constexpr float kCrackleLength = 0.0015f;
constexpr float kDcBlock = 0.9979f;
constexpr float kSfxReverbRoom = 0.8f;
constexpr float kSfxReverbDamp = 0.45f;
constexpr float kSilence = 1e-4f;
constexpr int kNoiseCoefInterval = 32;
constexpr float kDefaultSpread = 0.04f;
constexpr float kMusicalSpread = 0.015f;
constexpr float kMenuSpread = 0.01f;
constexpr int kDefaultMaxVoices = 3;
constexpr float kStepInterval = 0.32f;

enum class Wave { Sine, Triangle, Saw, Square };
enum class Band { Low, Mid, High };

// A swept oscillator: exponential pitch sweep, attack, then exponential decay
// (or a (1-p)^2 fade when decay is 0), with optional low-pass, vibrato and growl.
struct Osc {
    Wave wave = Wave::Sine;
    float start = 0, dur = 0.1f;
    float from = 440, to = 440;
    float gain = 0.5f;
    float attack = 0.003f;
    float decay = 0;
    float lowpass = 0;
    float vibHz = 0, vibDepth = 0;
    float am = 0, amHz = 0;
};

// A noise burst through a swept state-variable filter, shaped like Osc.
struct Noise {
    float start = 0, dur = 0.1f;
    Band band = Band::Mid;
    float from = 1000, to = 1000;
    float q = 1;
    float gain = 0.5f;
    float attack = 0.002f;
    float decay = 0;
    float am = 0, amHz = 0;
};

// Accumulates layers of an effect into a mono buffer, then finishes it to stereo.
class Builder {
public:
    Builder(float seconds, uint32_t seed)
        : mono_(static_cast<size_t>(seconds * kRate), 0.f), rng_(seed) {}

    void osc(const Osc& o) {
        int first = static_cast<int>(o.start * kRate);
        int count = static_cast<int>(o.dur * kRate);
        float phase = 0;
        Svf lp;
        if (o.lowpass > 0) lp.set(o.lowpass, 0.7f);
        for (int i = 0; i < count && first + i < size(); ++i) {
            float t = static_cast<float>(i) / kRate;
            float p = static_cast<float>(i) / static_cast<float>(count);
            float hz = o.from * std::pow(o.to / o.from, p);
            if (o.vibDepth > 0) hz *= 1 + o.vibDepth * std::sin(kTwoPi * o.vibHz * t);
            float dt = hz / kRate;
            float s = 0;
            switch (o.wave) {
                case Wave::Sine: s = std::sin(kTwoPi * phase); break;
                case Wave::Triangle: s = 1 - 4 * std::fabs(phase - 0.5f); break;
                case Wave::Saw: s = blepSaw(phase, dt); break;
                case Wave::Square: s = blepPulse(phase, dt, 0.5f); break;
            }
            phase += dt;
            if (phase >= 1) phase -= 1;
            if (o.lowpass > 0) {
                lp.tick(s);
                s = lp.low;
            }
            float am = o.am > 0 ? 1 - o.am * 0.5f * (1 + std::sin(kTwoPi * o.amHz * t)) : 1.f;
            mono_[first + i] += s * o.gain * am * envelope(t, o.dur, o.attack, o.decay);
        }
    }

    void noise(const Noise& n) {
        int first = static_cast<int>(n.start * kRate);
        int count = static_cast<int>(n.dur * kRate);
        Svf filter;
        for (int i = 0; i < count && first + i < size(); ++i) {
            float t = static_cast<float>(i) / kRate;
            float p = static_cast<float>(i) / static_cast<float>(count);
            if (i % kNoiseCoefInterval == 0) filter.set(n.from * std::pow(n.to / n.from, p), n.q);
            filter.tick(rng_.bipolar());
            float s = n.band == Band::Low ? filter.low : n.band == Band::Mid ? filter.band : filter.high;
            float am = n.am > 0 ? 1 - n.am * 0.5f * (1 + std::sin(kTwoPi * n.amHz * t)) : 1.f;
            mono_[first + i] += s * n.gain * am * envelope(t, n.dur, n.attack, n.decay);
        }
    }

    void pluck(float start, float hz, float gain, float brightness, float t60, float dur) {
        Pluck string;
        string.start(hz, brightness, 1.f, t60, rng_);
        int first = static_cast<int>(start * kRate);
        int count = static_cast<int>(dur * kRate);
        for (int i = 0; i < count && first + i < size(); ++i) {
            float t = static_cast<float>(i) / kRate;
            mono_[first + i] += string.tick() * gain * envelope(t, dur, 0, 0, true);
        }
    }

    void bell(float start, float hz, float gain, float ratio, float index, float decay, float dur) {
        int first = static_cast<int>(start * kRate);
        int count = static_cast<int>(dur * kRate);
        float carrier = 0, mod = 0;
        for (int i = 0; i < count && first + i < size(); ++i) {
            float t = static_cast<float>(i) / kRate;
            float idx = index * std::exp(-t / (decay * 0.5f));
            float s = std::sin(kTwoPi * carrier + idx * std::sin(kTwoPi * mod));
            carrier += hz / kRate;
            mod += hz * ratio / kRate;
            carrier -= std::floor(carrier);
            mod -= std::floor(mod);
            mono_[first + i] += s * gain * envelope(t, dur, 0.001f, decay);
        }
    }

    void crackle(float start, float dur, int count, float gain, float highpass) {
        int length = static_cast<int>(kCrackleLength * kRate);
        for (int k = 0; k < count; ++k) {
            int first = static_cast<int>((start + dur * std::pow(rng_.unit(), 1.5f)) * kRate);
            float amp = gain * (0.4f + 0.6f * rng_.unit());
            OnePole hp;
            hp.setCutoff(highpass);
            for (int i = 0; i < length && first + i < size(); ++i) {
                float fade = 1 - static_cast<float>(i) / static_cast<float>(length);
                mono_[first + i] += hp.hp(rng_.bipolar()) * amp * fade;
            }
        }
    }

    // Adds an optional reverb tail, removes DC, spreads to stereo and scales to a peak.
    std::vector<float> finish(float peak, float wet = 0, float tail = 0) {
        mono_.resize(mono_.size() + static_cast<size_t>(tail * kRate), 0.f);
        size_t frames = mono_.size();
        std::vector<float> out(frames * 2);
        std::vector<float> wetL(frames, 0.f), wetR(frames, 0.f);
        if (wet > 0) {
            Reverb reverb;
            reverb.set(kSfxReverbRoom, kSfxReverbDamp);
            reverb.process(mono_.data(), wetL.data(), wetR.data(), static_cast<int>(frames));
        }
        for (size_t i = 0; i < frames; ++i) {
            out[i * 2] = mono_[i] + wetL[i] * wet;
            out[i * 2 + 1] = mono_[i] + wetR[i] * wet;
        }
        float x1 = 0, y1 = 0;
        for (int ch = 0; ch < 2; ++ch) {
            x1 = y1 = 0;
            for (size_t i = 0; i < frames; ++i) {
                float x = out[i * 2 + ch];
                float y = x - x1 + kDcBlock * y1;
                x1 = x;
                y1 = y;
                out[i * 2 + ch] = y;
            }
        }
        float maxAbs = 0;
        for (float s : out) maxAbs = std::max(maxAbs, std::fabs(s));
        float scale = maxAbs > 0 ? peak / maxAbs : 0.f;
        size_t fade = static_cast<size_t>(kEndFade * kRate);
        for (size_t i = 0; i < frames; ++i) {
            float f = i + fade > frames ? static_cast<float>(frames - i) / static_cast<float>(fade) : 1.f;
            out[i * 2] *= scale * f;
            out[i * 2 + 1] *= scale * f;
        }
        size_t last = frames;
        while (last > 0 && std::fabs(out[last * 2 - 2]) < kSilence && std::fabs(out[last * 2 - 1]) < kSilence) --last;
        out.resize(last * 2);
        return out;
    }

private:
    int size() const { return static_cast<int>(mono_.size()); }

    // Attack ramp, decay shape and a short fade so every layer ends at zero.
    static float envelope(float t, float dur, float attack, float decay, bool flat = false) {
        float a = attack > 0 ? std::min(1.f, t / attack) : 1.f;
        float p = t / dur;
        float d = flat ? 1.f : decay > 0 ? std::exp(-t / decay) : (1 - p) * (1 - p);
        float end = std::clamp((dur - t) / (flat ? dur * 0.25f : kEndFade), 0.f, 1.f);
        return a * d * end;
    }

    std::vector<float> mono_;
    SynthRng rng_;
};

std::vector<float> fireball() {
    Builder b(0.2f, 11);
    b.noise({.dur = 0.17f, .band = Band::Mid, .from = 700, .to = 2200, .q = 0.9f, .gain = 0.8f, .attack = 0.012f,
             .decay = 0.05f});
    b.noise({.dur = 0.15f, .band = Band::Low, .from = 600, .to = 300, .q = 0.7f, .gain = 0.5f, .attack = 0.004f,
             .decay = 0.04f});
    b.osc({.dur = 0.1f, .from = 170, .to = 80, .gain = 0.4f, .decay = 0.03f});
    b.crackle(0, 0.16f, 7, 0.5f, 2500);
    return b.finish(0.55f);
}

std::vector<float> fireFrost() {
    Builder b(0.18f, 12);
    b.noise({.dur = 0.16f, .band = Band::High, .from = 3500, .to = 6000, .q = 0.7f, .gain = 0.55f,
             .attack = 0.01f, .decay = 0.04f});
    b.osc({.dur = 0.16f, .from = 2100, .to = 1500, .gain = 0.25f, .attack = 0.002f, .decay = 0.04f});
    b.osc({.dur = 0.14f, .from = 3150, .to = 2300, .gain = 0.15f, .attack = 0.002f, .decay = 0.03f});
    b.crackle(0.02f, 0.12f, 4, 0.25f, 5000);
    return b.finish(0.45f, 0.12f, 0.06f);
}

std::vector<float> fireSoul() {
    Builder b(0.18f, 13);
    b.osc({.wave = Wave::Triangle, .dur = 0.17f, .from = 520, .to = 330, .gain = 0.4f, .attack = 0.015f,
           .decay = 0.06f, .vibHz = 11, .vibDepth = 0.02f});
    b.osc({.wave = Wave::Triangle, .dur = 0.17f, .from = 527, .to = 335, .gain = 0.3f, .attack = 0.015f,
           .decay = 0.06f, .vibHz = 9, .vibDepth = 0.02f});
    b.noise({.dur = 0.15f, .from = 900, .to = 600, .q = 2, .gain = 0.35f, .attack = 0.02f, .decay = 0.05f});
    return b.finish(0.45f, 0.2f, 0.08f);
}

std::vector<float> hurt() {
    Builder b(0.3f, 14);
    b.osc({.dur = 0.14f, .from = 170, .to = 65, .gain = 0.8f, .attack = 0.002f, .decay = 0.05f});
    b.noise({.dur = 0.07f, .from = 1400, .to = 700, .q = 1, .gain = 0.6f, .attack = 0.001f, .decay = 0.02f});
    b.osc({.wave = Wave::Saw, .start = 0.005f, .dur = 0.22f, .from = 230, .to = 130, .gain = 0.35f,
           .attack = 0.01f, .decay = 0.07f, .lowpass = 900});
    return b.finish(0.7f);
}

std::vector<float> enemyHit() {
    Builder b(0.1f, 15);
    b.noise({.dur = 0.06f, .from = 2600, .to = 1200, .q = 1.2f, .gain = 0.7f, .attack = 0.0005f, .decay = 0.015f});
    b.osc({.dur = 0.06f, .from = 320, .to = 140, .gain = 0.6f, .attack = 0.001f, .decay = 0.02f});
    return b.finish(0.55f);
}

std::vector<float> enemyDie() {
    Builder b(0.4f, 16);
    b.osc({.wave = Wave::Saw, .dur = 0.3f, .from = 420, .to = 70, .gain = 0.5f, .decay = 0.09f, .lowpass = 1600});
    b.noise({.dur = 0.3f, .band = Band::Low, .from = 2500, .to = 250, .q = 0.8f, .gain = 0.6f, .decay = 0.07f});
    b.osc({.dur = 0.12f, .from = 120, .to = 50, .gain = 0.6f, .attack = 0.002f, .decay = 0.04f});
    return b.finish(0.6f, 0.1f, 0.15f);
}

std::vector<float> bossDie() {
    Builder b(2.2f, 17);
    b.osc({.dur = 1.8f, .from = 70, .to = 28, .gain = 0.9f, .attack = 0.005f, .decay = 0.5f});
    b.noise({.dur = 1.9f, .band = Band::Low, .from = 900, .to = 120, .q = 0.8f, .gain = 0.8f, .attack = 0.005f,
             .decay = 0.45f, .am = 0.4f, .amHz = 9});
    b.osc({.wave = Wave::Saw, .dur = 1.2f, .from = 140, .to = 45, .gain = 0.4f, .attack = 0.02f, .decay = 0.35f,
           .lowpass = 700, .am = 0.5f, .amHz = 27});
    b.osc({.wave = Wave::Saw, .start = 0.02f, .dur = 1.2f, .from = 143, .to = 46, .gain = 0.3f, .attack = 0.02f,
           .decay = 0.35f, .lowpass = 700, .am = 0.5f, .amHz = 23});
    b.noise({.dur = 0.04f, .band = Band::High, .from = 3000, .to = 3000, .q = 0.7f, .gain = 0.6f,
             .attack = 0.0005f, .decay = 0.01f});
    return b.finish(0.8f, 0.35f, 1.2f);
}

std::vector<float> pickup() {
    Builder b(0.5f, 18);
    b.pluck(0, 659.3f, 0.6f, 0.8f, 0.5f, 0.4f);
    b.pluck(0.06f, 830.6f, 0.6f, 0.8f, 0.5f, 0.4f);
    b.pluck(0.12f, 987.8f, 0.7f, 0.8f, 0.6f, 0.38f);
    b.bell(0.12f, 1975.5f, 0.12f, 2, 1, 0.15f, 0.3f);
    return b.finish(0.55f, 0.2f, 0.2f);
}

std::vector<float> coin() {
    Builder b(0.35f, 19);
    b.bell(0, 987.8f, 0.5f, 2, 1.5f, 0.06f, 0.07f);
    b.bell(0.06f, 1318.5f, 0.6f, 2, 1.5f, 0.12f, 0.25f);
    b.bell(0.06f, 1318.5f * 2.76f, 0.08f, 1, 0, 0.05f, 0.1f);
    return b.finish(0.45f, 0.1f, 0.1f);
}

std::vector<float> dash() {
    Builder b(0.22f, 20);
    b.noise({.dur = 0.2f, .from = 450, .to = 3000, .q = 1.6f, .gain = 0.9f, .attack = 0.06f});
    b.noise({.dur = 0.18f, .band = Band::High, .from = 2000, .to = 5000, .q = 0.7f, .gain = 0.2f, .attack = 0.05f});
    return b.finish(0.45f);
}

std::vector<float> slash() {
    Builder b(0.18f, 21);
    b.noise({.dur = 0.13f, .from = 2500, .to = 6500, .q = 1.8f, .gain = 0.9f, .attack = 0.015f, .decay = 0.035f});
    b.noise({.dur = 0.1f, .band = Band::High, .from = 5000, .to = 5000, .q = 0.7f, .gain = 0.3f, .attack = 0.01f,
             .decay = 0.03f});
    b.osc({.start = 0.01f, .dur = 0.15f, .from = 2900, .to = 2800, .gain = 0.08f, .attack = 0.002f, .decay = 0.04f});
    b.osc({.start = 0.01f, .dur = 0.15f, .from = 4350, .to = 4300, .gain = 0.05f, .attack = 0.002f, .decay = 0.03f});
    return b.finish(0.5f);
}

std::vector<float> door() {
    Builder b(0.5f, 22);
    b.noise({.dur = 0.38f, .band = Band::Low, .from = 380, .to = 220, .q = 1, .gain = 0.8f, .attack = 0.03f,
             .decay = 0.15f, .am = 0.8f, .amHz = 32});
    b.noise({.dur = 0.3f, .from = 1200, .to = 800, .q = 1.5f, .gain = 0.15f, .attack = 0.03f, .decay = 0.1f,
             .am = 0.9f, .amHz = 47});
    b.osc({.start = 0.3f, .dur = 0.2f, .from = 85, .to = 50, .gain = 0.8f, .attack = 0.002f, .decay = 0.06f});
    b.noise({.start = 0.3f, .dur = 0.06f, .band = Band::Low, .from = 500, .to = 300, .q = 0.7f, .gain = 0.5f,
             .attack = 0.001f, .decay = 0.02f});
    return b.finish(0.6f, 0.12f, 0.2f);
}

std::vector<float> levelUp() {
    Builder b(1.0f, 23);
    constexpr float notes[] = {587.3f, 740.0f, 880.0f, 1174.7f};
    for (int i = 0; i < 4; ++i) b.pluck(0.08f * i, notes[i], 0.55f, 0.75f, 1.0f, 0.7f);
    b.bell(0.24f, 1174.7f, 0.25f, 2, 1.2f, 0.5f, 0.7f);
    b.bell(0.24f, 1760.0f, 0.12f, 3, 1, 0.4f, 0.6f);
    b.noise({.start = 0.2f, .dur = 0.6f, .band = Band::High, .from = 6000, .to = 9000, .q = 0.7f, .gain = 0.06f,
             .attack = 0.2f, .decay = 0.25f});
    return b.finish(0.6f, 0.35f, 0.8f);
}

std::vector<float> chest() {
    Builder b(0.9f, 24);
    b.osc({.dur = 0.08f, .from = 140, .to = 90, .gain = 0.6f, .attack = 0.002f, .decay = 0.03f});
    b.noise({.dur = 0.05f, .from = 900, .to = 500, .q = 1.2f, .gain = 0.5f, .attack = 0.001f, .decay = 0.02f});
    b.noise({.start = 0.02f, .dur = 0.18f, .from = 700, .to = 1100, .q = 6, .gain = 0.25f, .attack = 0.02f,
             .decay = 0.08f, .am = 0.9f, .amHz = 60});
    constexpr float notes[] = {440.0f, 554.4f, 659.3f, 880.0f};
    for (int i = 0; i < 4; ++i) b.pluck(0.12f + 0.07f * i, notes[i], 0.5f, 0.75f, 1.2f, 0.55f);
    return b.finish(0.6f, 0.3f, 0.5f);
}

std::vector<float> roar() {
    Builder b(1.1f, 25);
    b.osc({.wave = Wave::Saw, .dur = 0.95f, .from = 100, .to = 55, .gain = 0.6f, .attack = 0.06f, .decay = 0.4f,
           .lowpass = 900, .am = 0.6f, .amHz = 28});
    b.osc({.wave = Wave::Saw, .dur = 0.95f, .from = 103, .to = 56, .gain = 0.5f, .attack = 0.06f, .decay = 0.4f,
           .lowpass = 900, .am = 0.6f, .amHz = 31});
    b.osc({.wave = Wave::Square, .dur = 0.9f, .from = 50, .to = 30, .gain = 0.3f, .attack = 0.05f, .decay = 0.35f,
           .lowpass = 400});
    b.noise({.dur = 0.9f, .from = 500, .to = 250, .q = 1.2f, .gain = 0.5f, .attack = 0.05f, .decay = 0.35f,
             .am = 0.7f, .amHz = 24});
    return b.finish(0.75f, 0.3f, 0.8f);
}

std::vector<float> thunder() {
    Builder b(1.8f, 26);
    b.noise({.dur = 0.05f, .band = Band::High, .from = 2500, .to = 2500, .q = 0.7f, .gain = 1, .attack = 0.0005f,
             .decay = 0.012f});
    b.noise({.start = 0.005f, .dur = 0.25f, .from = 3000, .to = 800, .q = 0.8f, .gain = 0.6f, .decay = 0.06f});
    b.noise({.start = 0.02f, .dur = 1.7f, .band = Band::Low, .from = 260, .to = 90, .q = 0.9f, .gain = 1,
             .attack = 0.03f, .decay = 0.5f, .am = 0.6f, .amHz = 6});
    b.noise({.start = 0.3f, .dur = 1.0f, .band = Band::Low, .from = 180, .to = 80, .q = 0.8f, .gain = 0.6f,
             .attack = 0.1f, .decay = 0.4f, .am = 0.7f, .amHz = 3});
    return b.finish(0.8f, 0.4f, 1.2f);
}

std::vector<float> portal() {
    Builder b(1.1f, 27);
    b.osc({.dur = 0.9f, .from = 220, .to = 880, .gain = 0.4f, .attack = 0.2f, .vibHz = 6, .vibDepth = 0.01f});
    b.osc({.start = 0.05f, .dur = 0.85f, .from = 330, .to = 1320, .gain = 0.3f, .attack = 0.2f, .vibHz = 7,
           .vibDepth = 0.012f});
    b.osc({.wave = Wave::Triangle, .start = 0.1f, .dur = 0.8f, .from = 440, .to = 1760, .gain = 0.15f,
           .attack = 0.2f, .vibHz = 5, .vibDepth = 0.015f});
    b.noise({.dur = 0.9f, .from = 400, .to = 3000, .q = 3, .gain = 0.25f, .attack = 0.3f});
    return b.finish(0.6f, 0.45f, 0.9f);
}

std::vector<float> deny() {
    Builder b(0.3f, 28);
    b.osc({.wave = Wave::Square, .dur = 0.09f, .from = 150, .to = 150, .gain = 0.5f, .decay = 0.04f,
           .lowpass = 900});
    b.osc({.wave = Wave::Square, .start = 0.11f, .dur = 0.15f, .from = 110, .to = 110, .gain = 0.5f,
           .decay = 0.06f, .lowpass = 800});
    return b.finish(0.45f);
}

std::vector<float> freeze() {
    Builder b(0.45f, 29);
    b.osc({.dur = 0.3f, .from = 2400, .to = 1400, .gain = 0.35f, .attack = 0.002f, .decay = 0.08f});
    b.osc({.dur = 0.25f, .from = 3600, .to = 2200, .gain = 0.2f, .attack = 0.002f, .decay = 0.06f});
    b.bell(0, 1800, 0.25f, 1.41f, 2, 0.15f, 0.35f);
    b.crackle(0, 0.25f, 10, 0.5f, 4000);
    b.noise({.dur = 0.3f, .band = Band::High, .from = 5000, .to = 8000, .q = 0.7f, .gain = 0.25f,
             .attack = 0.005f, .decay = 0.08f});
    return b.finish(0.5f, 0.25f, 0.3f);
}

std::vector<float> heal() {
    Builder b(0.8f, 30);
    b.osc({.dur = 0.35f, .from = 523, .to = 659, .gain = 0.4f, .attack = 0.03f, .decay = 0.15f});
    b.osc({.start = 0.12f, .dur = 0.5f, .from = 784, .to = 1047, .gain = 0.4f, .attack = 0.04f, .decay = 0.2f});
    b.bell(0.12f, 1568, 0.12f, 2, 0.8f, 0.3f, 0.5f);
    b.noise({.dur = 0.6f, .band = Band::High, .from = 5000, .to = 9000, .q = 0.7f, .gain = 0.05f, .attack = 0.1f,
             .decay = 0.25f});
    return b.finish(0.5f, 0.35f, 0.5f);
}

std::vector<float> warn() {
    Builder b(0.12f, 31);
    b.osc({.dur = 0.09f, .from = 1050, .to = 900, .gain = 0.5f, .attack = 0.001f, .decay = 0.025f});
    b.osc({.dur = 0.06f, .from = 2100, .to = 1800, .gain = 0.12f, .attack = 0.001f, .decay = 0.015f});
    b.noise({.dur = 0.01f, .band = Band::High, .from = 3000, .to = 3000, .q = 0.7f, .gain = 0.15f,
             .attack = 0.0005f, .decay = 0.003f});
    return b.finish(0.32f);
}

std::vector<float> death() {
    Builder b(2.0f, 32);
    b.pluck(0, 164.8f, 0.7f, 0.5f, 2.5f, 1.6f);
    b.pluck(0, 174.6f, 0.5f, 0.5f, 2.5f, 1.6f);
    b.osc({.wave = Wave::Saw, .dur = 1.2f, .from = 330, .to = 55, .gain = 0.4f, .attack = 0.01f, .decay = 0.4f,
           .lowpass = 1200});
    b.osc({.dur = 0.6f, .from = 90, .to = 40, .gain = 0.7f, .decay = 0.2f});
    b.noise({.dur = 0.6f, .band = Band::Low, .from = 800, .to = 120, .q = 0.7f, .gain = 0.4f, .attack = 0.01f,
             .decay = 0.2f});
    return b.finish(0.75f, 0.4f, 1.0f);
}

std::vector<float> block() {
    Builder b(0.35f, 33);
    b.bell(0, 880, 0.6f, 1.41f, 3, 0.08f, 0.3f);
    b.bell(0, 1412, 0.3f, 1.73f, 2, 0.06f, 0.25f);
    b.noise({.dur = 0.02f, .band = Band::High, .from = 3000, .to = 3000, .q = 0.7f, .gain = 0.6f,
             .attack = 0.0005f, .decay = 0.005f});
    return b.finish(0.55f, 0.12f, 0.15f);
}

std::vector<float> menuMove() {
    Builder b(0.08f, 34);
    b.pluck(0, 1318.5f, 0.6f, 0.6f, 0.15f, 0.07f);
    b.osc({.dur = 0.03f, .from = 880, .to = 860, .gain = 0.2f, .attack = 0.001f, .decay = 0.01f});
    return b.finish(0.3f);
}

std::vector<float> menuSelect() {
    Builder b(0.5f, 35);
    b.pluck(0, 659.3f, 0.6f, 0.7f, 0.7f, 0.4f);
    b.pluck(0.07f, 880.0f, 0.7f, 0.7f, 0.8f, 0.4f);
    return b.finish(0.45f, 0.2f, 0.2f);
}

}  // namespace

const char* sfxName(Sfx sfx) {
    constexpr const char* names[] = {
        "fireball", "hurt",   "enemyhit", "enemydie", "pickup", "coin",      "dash",     "slash",   "door",
        "levelup",  "chest",  "roar",     "thunder",  "portal", "deny",      "freeze",   "heal",    "warn",
        "death",    "block",  "firefrost", "firesoul", "bossdie", "menumove", "menuselect"};
    static_assert(std::size(names) == kSfxCount);
    return names[static_cast<int>(sfx)];
}

std::vector<float> renderSfx(Sfx sfx) {
    switch (sfx) {
        case Sfx::Fireball: return fireball();
        case Sfx::Hurt: return hurt();
        case Sfx::EnemyHit: return enemyHit();
        case Sfx::EnemyDie: return enemyDie();
        case Sfx::Pickup: return pickup();
        case Sfx::Coin: return coin();
        case Sfx::Dash: return dash();
        case Sfx::Slash: return slash();
        case Sfx::Door: return door();
        case Sfx::LevelUp: return levelUp();
        case Sfx::Chest: return chest();
        case Sfx::Roar: return roar();
        case Sfx::Thunder: return thunder();
        case Sfx::Portal: return portal();
        case Sfx::Deny: return deny();
        case Sfx::Freeze: return freeze();
        case Sfx::Heal: return heal();
        case Sfx::Warn: return warn();
        case Sfx::Death: return death();
        case Sfx::Block: return block();
        case Sfx::FireFrost: return fireFrost();
        case Sfx::FireSoul: return fireSoul();
        case Sfx::BossDie: return bossDie();
        case Sfx::MenuMove: return menuMove();
        case Sfx::MenuSelect: return menuSelect();
        case Sfx::Count: break;
    }
    return {};
}

std::vector<float> renderFootsteps() {
    Builder b(2 * kStepInterval, 40);
    auto step = [&](float t, float pitch, float gain) {
        b.osc({.start = t, .dur = 0.07f, .from = 110 * pitch, .to = 55 * pitch, .gain = 0.7f * gain,
               .attack = 0.002f, .decay = 0.018f});
        b.noise({.start = t, .dur = 0.06f, .band = Band::Low, .from = 600 * pitch, .to = 350, .q = 0.7f,
                 .gain = 0.5f * gain, .attack = 0.001f, .decay = 0.015f});
        b.noise({.start = t, .dur = 0.03f, .from = 2200, .to = 1800, .q = 1, .gain = 0.12f * gain,
                 .attack = 0.001f, .decay = 0.006f});
    };
    step(0, 1, 1);
    step(kStepInterval, 0.9f, 0.85f);
    std::vector<float> loop = b.finish(0.5f);
    loop.resize(static_cast<size_t>(2 * kStepInterval * kRate) * 2, 0.f);
    return loop;
}

float sfxPitchSpread(Sfx sfx) {
    switch (sfx) {
        case Sfx::MenuMove:
        case Sfx::MenuSelect: return kMenuSpread;
        case Sfx::Pickup:
        case Sfx::LevelUp:
        case Sfx::Chest:
        case Sfx::Heal:
        case Sfx::Coin: return kMusicalSpread;
        default: return kDefaultSpread;
    }
}

int sfxMaxVoices(Sfx sfx) {
    switch (sfx) {
        case Sfx::Warn:
        case Sfx::Roar:
        case Sfx::Thunder:
        case Sfx::BossDie:
        case Sfx::Death: return 2;
        case Sfx::Coin: return 4;
        default: return kDefaultMaxVoices;
    }
}

}  // namespace hh
