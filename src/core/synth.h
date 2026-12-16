#pragma once

#include <array>
#include <cmath>
#include <cstdint>
#include <vector>

#include "core/math.h"

namespace hh {

inline constexpr int kSampleRate = 44100;
inline constexpr float kTwoPi = 2 * kPi;

// Frequency in hertz of a MIDI note number.
inline float midiToHz(float note) { return 440.f * std::exp2((note - 69.f) / 12.f); }

// Per-sample multiplier that decays a value to 1/e over a time in seconds.
inline float decayCoef(float seconds) {
    return seconds <= 0 ? 0.f : std::exp(-1.f / (seconds * kSampleRate));
}

// Small xorshift generator for noise and per-play variation, independent of the game's RNG.
class SynthRng {
public:
    explicit SynthRng(uint32_t seed = 0x9e3779b9u) : state_(seed ? seed : 1u) {}
    uint32_t next() {
        state_ ^= state_ << 13;
        state_ ^= state_ >> 17;
        state_ ^= state_ << 5;
        return state_;
    }
    // Uniform in [0, 1).
    float unit() { return static_cast<float>(next() >> 8) * (1.f / 16777216.f); }
    // Uniform in [-1, 1).
    float bipolar() { return unit() * 2.f - 1.f; }
    float range(float lo, float hi) { return lo + (hi - lo) * unit(); }

private:
    uint32_t state_;
};

// Fast sine of a phase given in cycles, accurate to about 0.1%.
inline float fastSin(float cycles) {
    float u = 2.f * (cycles - std::floor(cycles)) - 1.f;
    float s = 4.f * u * (1.f - std::fabs(u));
    return -(s + 0.225f * (s * std::fabs(s) - s));
}

// PolyBLEP residual that smooths a unit step at phase 0; t is the phase, dt the increment.
inline float polyBlep(float t, float dt) {
    if (t < dt) {
        t /= dt;
        return t + t - t * t - 1.f;
    }
    if (t > 1.f - dt) {
        t = (t - 1.f) / dt;
        return t * t + t + t + 1.f;
    }
    return 0.f;
}

// Band-limited sawtooth in [-1, 1] at phase t in [0, 1).
inline float blepSaw(float t, float dt) { return 2.f * t - 1.f - polyBlep(t, dt); }

// Band-limited pulse of duty cycle w at phase t in [0, 1), with its DC removed.
inline float blepPulse(float t, float dt, float w) {
    float v = t < w ? 1.f : -1.f;
    float shifted = t - w;
    if (shifted < 0) shifted += 1.f;
    return v + polyBlep(t, dt) - polyBlep(shifted, dt) + 1.f - 2.f * w;
}

// One-pole low-pass filter; hp() returns the complementary high-pass.
struct OnePole {
    float z = 0;
    float a = 1;
    void setCutoff(float hz) { a = 1.f - std::exp(-kTwoPi * hz / kSampleRate); }
    float lp(float x) { return z += a * (x - z); }
    float hp(float x) { return x - lp(x); }
};

// Topology-preserving state-variable filter with low, band and high outputs.
struct Svf {
    float ic1 = 0, ic2 = 0;
    float a1 = 1, a2 = 0, a3 = 0, k = 1;
    float low = 0, band = 0, high = 0;

    void set(float hz, float q);
    void tick(float x) {
        float v3 = x - ic2;
        float v1 = a1 * ic1 + a2 * v3;
        float v2 = ic2 + a2 * ic1 + a3 * v3;
        ic1 = 2 * v1 - ic1;
        ic2 = 2 * v2 - ic2;
        low = v2;
        band = v1;
        high = x - k * v1 - v2;
    }
    void reset() { ic1 = ic2 = low = band = high = 0; }
};

// Karplus-Strong plucked string with a fractional delay line.
class Pluck {
public:
    static constexpr int kSize = 2048;

    // Fills the line with filtered noise; brightness in (0, 1] sets the excitation's colour.
    void start(float hz, float brightness, float amp, float t60, SynthRng& rng);
    // Sets the time for the string to fall by 60 dB.
    void setDecay(float t60);
    float tick() {
        float readPos = static_cast<float>(write_) - delay_;
        int i0 = static_cast<int>(std::floor(readPos));
        float frac = readPos - static_cast<float>(i0);
        float a = buf_[i0 & kMask];
        float b = buf_[(i0 + 1) & kMask];
        float y = a + (b - a) * frac;
        float out = gain_ * 0.5f * (y + last_);
        last_ = y;
        buf_[write_] = out;
        write_ = (write_ + 1) & kMask;
        float mag = std::fabs(out);
        level_ = mag > level_ ? mag : level_ * kLevelFall;
        return out;
    }
    // Recent peak level, for deciding when the string has died away.
    float level() const { return level_; }

private:
    static constexpr int kMask = kSize - 1;
    static constexpr float kLevelFall = 0.9995f;

    std::array<float, kSize> buf_{};
    int write_ = 0;
    float delay_ = 100;
    float gain_ = 0.99f;
    float last_ = 0;
    float hz_ = 220;
    float level_ = 0;
};

// Freeverb-style stereo reverb: eight damped combs and four all-passes per side.
class Reverb {
public:
    Reverb();
    // Room size in [0, 1] sets the tail length; damping in [0, 1] darkens it.
    void set(float roomSize, float damping);
    void clear();
    // Feeds n mono samples and adds the wet stereo output to l and r.
    void process(const float* in, float* l, float* r, int n);

private:
    static constexpr int kMaxBlock = 256;

    struct Comb {
        std::vector<float> buf;
        int pos = 0;
        float store = 0;
    };
    struct Allpass {
        std::vector<float> buf;
        int pos = 0;
    };

    void processBlock(const float* in, float* l, float* r, int n);
    static void comb(Comb& c, const float* x, float* acc, int n, float feedback, float damp);
    static void allpass(Allpass& a, float* x, int n);

    std::array<Comb, 8> combL_, combR_;
    std::array<Allpass, 4> apL_, apR_;
    float feedback_ = 0.84f;
    float damp_ = 0.3f;
};

// Turns on flush-to-zero and denormals-are-zero for the current thread while in scope.
class DenormalGuard {
public:
    DenormalGuard();
    ~DenormalGuard();
    DenormalGuard(const DenormalGuard&) = delete;
    DenormalGuard& operator=(const DenormalGuard&) = delete;

private:
    [[maybe_unused]] unsigned saved_ = 0;
};

}  // namespace hh
