#pragma once

#include <vector>

namespace hh {

enum class Sfx {
    Fireball, Hurt, EnemyHit, EnemyDie, Pickup, Coin, Dash, Slash, Door, LevelUp, Chest, Roar,
    Thunder, Portal, Deny, Freeze, Heal, Warn, Death, Block, FireFrost, FireSoul, BossDie,
    MenuMove, MenuSelect, Count
};

inline constexpr int kSfxCount = static_cast<int>(Sfx::Count);

// Lower-case name of an effect, used for dump file names.
const char* sfxName(Sfx sfx);

// Synthesises an effect as interleaved stereo samples at kSampleRate.
std::vector<float> renderSfx(Sfx sfx);

// Synthesises a seamless loop of two soft footsteps as interleaved stereo samples.
std::vector<float> renderFootsteps();

// How far a play of this effect may vary in pitch, as a fraction.
float sfxPitchSpread(Sfx sfx);

// Most copies of this effect that may sound at once.
int sfxMaxVoices(Sfx sfx);

}  // namespace hh
