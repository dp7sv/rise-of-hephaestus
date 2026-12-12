#pragma once

#include <algorithm>
#include <cmath>
#include <numbers>
#include <random>

namespace hh {

inline constexpr float kPi = std::numbers::pi_v<float>;

struct Vec2 {
    float x = 0, y = 0;

    constexpr Vec2 operator+(Vec2 o) const { return {x + o.x, y + o.y}; }
    constexpr Vec2 operator-(Vec2 o) const { return {x - o.x, y - o.y}; }
    constexpr Vec2 operator*(float s) const { return {x * s, y * s}; }
    constexpr Vec2 operator/(float s) const { return {x / s, y / s}; }
    constexpr Vec2 operator-() const { return {-x, -y}; }
    constexpr Vec2& operator+=(Vec2 o) { x += o.x; y += o.y; return *this; }
    constexpr Vec2& operator-=(Vec2 o) { x -= o.x; y -= o.y; return *this; }
    constexpr Vec2& operator*=(float s) { x *= s; y *= s; return *this; }
    constexpr bool operator==(const Vec2&) const = default;
};

inline float length(Vec2 v) { return std::sqrt(v.x * v.x + v.y * v.y); }
inline float distance(Vec2 a, Vec2 b) { return length(b - a); }
constexpr float dot(Vec2 a, Vec2 b) { return a.x * b.x + a.y * b.y; }

// Returns v scaled to unit length, or zero for a zero vector.
inline Vec2 normalized(Vec2 v) {
    float len = length(v);
    return len > 1e-5f ? v / len : Vec2{};
}

inline Vec2 fromAngle(float radians) { return {std::cos(radians), std::sin(radians)}; }
inline float angleOf(Vec2 v) { return std::atan2(v.y, v.x); }
inline Vec2 rotated(Vec2 v, float radians) {
    float c = std::cos(radians), s = std::sin(radians);
    return {v.x * c - v.y * s, v.x * s + v.y * c};
}

constexpr float lerp(float a, float b, float t) { return a + (b - a) * t; }
constexpr Vec2 lerp(Vec2 a, Vec2 b, float t) { return a + (b - a) * t; }

// Moves v toward target by at most step.
constexpr float approach(float v, float target, float step) {
    return v < target ? std::min(v + step, target) : std::max(v - step, target);
}

// Smallest signed difference between two angles, in (-pi, pi].
inline float angleDelta(float from, float to) {
    float d = std::fmod(to - from, 2 * kPi);
    if (d > kPi) d -= 2 * kPi;
    if (d <= -kPi) d += 2 * kPi;
    return d;
}

struct Rect {
    float x = 0, y = 0, w = 0, h = 0;

    constexpr float left() const { return x; }
    constexpr float right() const { return x + w; }
    constexpr float top() const { return y; }
    constexpr float bottom() const { return y + h; }
    constexpr Vec2 center() const { return {x + w / 2, y + h / 2}; }
    constexpr Vec2 size() const { return {w, h}; }
    constexpr Rect moved(Vec2 d) const { return {x + d.x, y + d.y, w, h}; }
    constexpr Rect grown(float m) const { return {x - m, y - m, w + 2 * m, h + 2 * m}; }
    constexpr bool contains(Vec2 p) const {
        return p.x >= x && p.x < x + w && p.y >= y && p.y < y + h;
    }
    constexpr bool overlaps(const Rect& o) const {
        return x < o.x + o.w && o.x < x + w && y < o.y + o.h && o.y < y + h;
    }
    static constexpr Rect centered(Vec2 c, Vec2 size) {
        return {c.x - size.x / 2, c.y - size.y / 2, size.x, size.y};
    }
};

// True when a circle touches an axis-aligned rectangle.
constexpr bool circleOverlapsRect(Vec2 c, float r, const Rect& rect) {
    float nx = std::clamp(c.x, rect.left(), rect.right());
    float ny = std::clamp(c.y, rect.top(), rect.bottom());
    float dx = c.x - nx, dy = c.y - ny;
    return dx * dx + dy * dy <= r * r;
}

// Seeded random source shared by generation and gameplay.
class Rng {
public:
    explicit Rng(unsigned seed = 1) : engine_(seed) {}

    void seed(unsigned s) { engine_.seed(s); }
    int range(int lo, int hi) { return std::uniform_int_distribution<int>(lo, hi)(engine_); }
    float real(float lo = 0, float hi = 1) {
        return std::uniform_real_distribution<float>(lo, hi)(engine_);
    }
    bool chance(float p) { return real() < p; }
    Vec2 direction() { return fromAngle(real(0, 2 * kPi)); }
    std::mt19937& engine() { return engine_; }

private:
    std::mt19937 engine_;
};

}  // namespace hh
