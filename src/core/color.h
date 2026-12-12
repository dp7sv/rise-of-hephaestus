#pragma once

#include <algorithm>
#include <cstdint>

namespace hh {

struct Color {
    std::uint8_t r = 255, g = 255, b = 255, a = 255;

    constexpr Color faded(float f) const {
        return {r, g, b, static_cast<std::uint8_t>(std::clamp(a * f, 0.f, 255.f))};
    }
};

}  // namespace hh
