#include "core/synth.h"

#include <algorithm>

#if defined(__SSE__) || defined(__x86_64__)
#include <xmmintrin.h>
#define HH_HAVE_MXCSR 1
#endif

namespace hh {

namespace {

constexpr std::array<int, 8> kCombLengths = {1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617};
constexpr std::array<int, 4> kAllpassLengths = {556, 441, 341, 225};
constexpr int kStereoSpread = 23;
constexpr float kReverbInputGain = 0.015f;
constexpr float kRoomScale = 0.28f;
constexpr float kRoomOffset = 0.7f;
constexpr float kMaxFilterHz = 18000.f;
constexpr float kMinFilterHz = 15.f;
constexpr float kPluckRms = 0.45f;
[[maybe_unused]] constexpr unsigned kFlushDenormals = 0x8040;

}  // namespace

void Svf::set(float hz, float q) {
    hz = std::clamp(hz, kMinFilterHz, kMaxFilterHz);
    float g = std::tan(kPi * hz / kSampleRate);
    k = 1.f / std::max(q, 0.05f);
    a1 = 1.f / (1.f + g * (g + k));
    a2 = g * a1;
    a3 = g * a2;
}

void Pluck::start(float hz, float brightness, float amp, float t60, SynthRng& rng) {
    hz_ = hz;
    delay_ = std::clamp(kSampleRate / hz - 0.5f, 2.f, static_cast<float>(kSize - 3));
    int length = static_cast<int>(std::ceil(delay_)) + 2;
    float z = 0, sum = 0;
    for (int i = 0; i < length; ++i) {
        z += brightness * (rng.bipolar() - z);
        buf_[(write_ - length + i) & kMask] = z;
        sum += z;
    }
    float mean = sum / static_cast<float>(length);
    float energy = 0;
    for (int i = 0; i < length; ++i) {
        float& s = buf_[(write_ - length + i) & kMask];
        s -= mean;
        energy += s * s;
    }
    float rms = std::sqrt(energy / static_cast<float>(length));
    float scale = rms > 1e-6f ? amp * kPluckRms / rms : 0.f;
    for (int i = 0; i < length; ++i) buf_[(write_ - length + i) & kMask] *= scale;
    last_ = 0;
    level_ = amp;
    setDecay(t60);
}

void Pluck::setDecay(float t60) {
    gain_ = std::pow(0.001f, 1.f / (hz_ * std::max(t60, 0.01f)));
}

Reverb::Reverb() {
    for (size_t i = 0; i < kCombLengths.size(); ++i) {
        combL_[i].buf.assign(kCombLengths[i], 0.f);
        combR_[i].buf.assign(kCombLengths[i] + kStereoSpread, 0.f);
    }
    for (size_t i = 0; i < kAllpassLengths.size(); ++i) {
        apL_[i].buf.assign(kAllpassLengths[i], 0.f);
        apR_[i].buf.assign(kAllpassLengths[i] + kStereoSpread, 0.f);
    }
}

void Reverb::set(float roomSize, float damping) {
    feedback_ = roomSize * kRoomScale + kRoomOffset;
    damp_ = damping;
}

void Reverb::clear() {
    for (auto* combs : {&combL_, &combR_}) {
        for (Comb& c : *combs) {
            std::fill(c.buf.begin(), c.buf.end(), 0.f);
            c.store = 0;
        }
    }
    for (auto* aps : {&apL_, &apR_}) {
        for (Allpass& a : *aps) std::fill(a.buf.begin(), a.buf.end(), 0.f);
    }
}

void Reverb::comb(Comb& c, const float* x, float* acc, int n, float feedback, float damp) {
    float* buf = c.buf.data();
    int length = static_cast<int>(c.buf.size());
    float store = c.store;
    int pos = c.pos;
    for (int i = 0; i < n;) {
        int m = std::min(n - i, length - pos);
        for (int k = 0; k < m; ++k) {
            float out = buf[pos + k];
            store = out * (1 - damp) + store * damp;
            buf[pos + k] = x[i + k] + store * feedback;
            acc[i + k] += out;
        }
        pos += m;
        if (pos == length) pos = 0;
        i += m;
    }
    c.store = store;
    c.pos = pos;
}

void Reverb::allpass(Allpass& a, float* x, int n) {
    float* buf = a.buf.data();
    int length = static_cast<int>(a.buf.size());
    int pos = a.pos;
    for (int i = 0; i < n;) {
        int m = std::min(n - i, length - pos);
        for (int k = 0; k < m; ++k) {
            float held = buf[pos + k];
            buf[pos + k] = x[i + k] + held * 0.5f;
            x[i + k] = held - x[i + k];
        }
        pos += m;
        if (pos == length) pos = 0;
        i += m;
    }
    a.pos = pos;
}

void Reverb::process(const float* in, float* l, float* r, int n) {
    while (n > 0) {
        int m = std::min(n, kMaxBlock);
        processBlock(in, l, r, m);
        in += m;
        l += m;
        r += m;
        n -= m;
    }
}

void Reverb::processBlock(const float* in, float* l, float* r, int n) {
    std::array<float, kMaxBlock> x, outL{}, outR{};
    for (int i = 0; i < n; ++i) x[i] = in[i] * kReverbInputGain;
    for (size_t i = 0; i < combL_.size(); ++i) {
        comb(combL_[i], x.data(), outL.data(), n, feedback_, damp_);
        comb(combR_[i], x.data(), outR.data(), n, feedback_, damp_);
    }
    for (size_t i = 0; i < apL_.size(); ++i) {
        allpass(apL_[i], outL.data(), n);
        allpass(apR_[i], outR.data(), n);
    }
    for (int i = 0; i < n; ++i) {
        l[i] += outL[i];
        r[i] += outR[i];
    }
}

DenormalGuard::DenormalGuard() {
#ifdef HH_HAVE_MXCSR
    saved_ = _mm_getcsr();
    _mm_setcsr(saved_ | kFlushDenormals);
#endif
}

DenormalGuard::~DenormalGuard() {
#ifdef HH_HAVE_MXCSR
    _mm_setcsr(saved_);
#endif
}

}  // namespace hh
