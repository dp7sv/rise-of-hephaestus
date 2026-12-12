#pragma once

#include <SDL3/SDL.h>

#include <set>

#include "core/math.h"

namespace hh {

// One logic tick's worth of player intent, from keyboard or gamepad.
struct Input {
    Vec2 move;
    Vec2 aim;
    bool melee = false;
    bool dodge = false;
    bool interact = false;
    bool cycleFire = false;
    int selectFire = -1;
    bool map = false;
    bool stats = false;
    bool pause = false;
    bool confirm = false;
    bool back = false;
    bool menuUp = false;
    bool menuDown = false;
    bool menuLeft = false;
    bool menuRight = false;
    bool toggleSfx = false;
    bool toggleMusic = false;
    bool fullscreen = false;
    bool devKill = false;
    bool devNextFloor = false;
    bool devHitboxes = false;
    bool devGod = false;
    bool devBoss = false;
};

// Collects SDL events and turns them into Input once per logic tick.
class InputSystem {
public:
    void handleEvent(const SDL_Event& event);
    // Returns the current input. Press edges are reported once, then cleared.
    Input sample();
    void shutdown();

private:
    bool pressed(SDL_Scancode code) const { return keysPressed_.contains(code); }
    bool padPressed(SDL_GamepadButton button) const { return padPressed_.contains(button); }
    float axis(SDL_GamepadAxis axis) const;

    std::set<SDL_Scancode> keysPressed_;
    std::set<int> padPressed_;
    SDL_Gamepad* pad_ = nullptr;
    bool leftTriggerHeld_ = false;
};

}  // namespace hh
