#pragma once

#include <algorithm>

namespace hh {

// The smith's cycle: Forge heats a foe, Quench shocks the heat out of it and may leave it brittle,
// and the hammer shatters what is brittle and staggers lesser foes.
inline constexpr int kHeatMax = 5;
inline constexpr float kHeatHold = 4;
inline constexpr float kShockPerHeat = 0.6f;
inline constexpr int kBrittleHeat = 3;
inline constexpr float kBrittleTime = 4;
inline constexpr float kShatterScale = 2;
inline constexpr float kTemperMark = 2;
inline constexpr int kTongsHeat = 2;
inline constexpr float kHammerStagger = 0.6f;

// Heat after one Forge hit, capped at kHeatMax.
constexpr int heatAfterForge(int heat, bool tongs) { return std::min(kHeatMax, heat + (tongs ? kTongsHeat : 1)); }

// Bonus damage of a thermal shock that releases `heat`.
constexpr float shockDamage(int heat, float power) { return static_cast<float>(heat) * kShockPerHeat * power; }

// True when a shock releasing `heat` leaves the foe brittle.
constexpr bool shockMakesBrittle(int heat) { return heat >= kBrittleHeat; }

// Damage of a hammer blow, doubled against a brittle foe.
constexpr float hammerDamage(float damage, bool brittle) { return brittle ? damage * kShatterScale : damage; }

}  // namespace hh
