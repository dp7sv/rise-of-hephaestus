#include "core/input.h"

namespace hh {

namespace {

constexpr float kStickDeadzone = 0.3f;
constexpr float kTriggerThreshold = 0.4f;

}  // namespace

void InputSystem::handleEvent(const SDL_Event& event) {
    switch (event.type) {
        case SDL_EVENT_KEY_DOWN:
            if (!event.key.repeat) keysPressed_.insert(event.key.scancode);
            break;
        case SDL_EVENT_GAMEPAD_BUTTON_DOWN:
            padPressed_.insert(event.gbutton.button);
            break;
        case SDL_EVENT_GAMEPAD_ADDED:
            if (!pad_) pad_ = SDL_OpenGamepad(event.gdevice.which);
            break;
        case SDL_EVENT_GAMEPAD_REMOVED:
            if (pad_ && SDL_GetGamepadID(pad_) == event.gdevice.which) {
                SDL_CloseGamepad(pad_);
                pad_ = nullptr;
            }
            break;
        default:
            break;
    }
}

void InputSystem::shutdown() {
    if (pad_) SDL_CloseGamepad(pad_);
    pad_ = nullptr;
}

float InputSystem::axis(SDL_GamepadAxis a) const {
    return pad_ ? SDL_GetGamepadAxis(pad_, a) / 32767.f : 0.f;
}

Input InputSystem::sample() {
    Input in;
    const bool* keys = SDL_GetKeyboardState(nullptr);
    auto held = [&](SDL_Scancode code) { return keys[code]; };
    auto padHeld = [&](SDL_GamepadButton button) { return pad_ && SDL_GetGamepadButton(pad_, button); };

    Vec2 move{static_cast<float>(held(SDL_SCANCODE_D)) - static_cast<float>(held(SDL_SCANCODE_A)),
              static_cast<float>(held(SDL_SCANCODE_S)) - static_cast<float>(held(SDL_SCANCODE_W))};
    move.x += static_cast<float>(padHeld(SDL_GAMEPAD_BUTTON_DPAD_RIGHT)) -
              static_cast<float>(padHeld(SDL_GAMEPAD_BUTTON_DPAD_LEFT));
    move.y += static_cast<float>(padHeld(SDL_GAMEPAD_BUTTON_DPAD_DOWN)) -
              static_cast<float>(padHeld(SDL_GAMEPAD_BUTTON_DPAD_UP));
    Vec2 leftStick{axis(SDL_GAMEPAD_AXIS_LEFTX), axis(SDL_GAMEPAD_AXIS_LEFTY)};
    if (length(leftStick) > kStickDeadzone) move += leftStick;
    in.move = length(move) > 1 ? normalized(move) : move;

    Vec2 aim{static_cast<float>(held(SDL_SCANCODE_RIGHT)) - static_cast<float>(held(SDL_SCANCODE_LEFT)),
             static_cast<float>(held(SDL_SCANCODE_DOWN)) - static_cast<float>(held(SDL_SCANCODE_UP))};
    Vec2 rightStick{axis(SDL_GAMEPAD_AXIS_RIGHTX), axis(SDL_GAMEPAD_AXIS_RIGHTY)};
    if (length(rightStick) > kStickDeadzone + 0.15f) aim = rightStick;
    in.aim = normalized(aim);

    bool leftTrigger = axis(SDL_GAMEPAD_AXIS_LEFT_TRIGGER) > kTriggerThreshold;
    in.melee = held(SDL_SCANCODE_SPACE) || padHeld(SDL_GAMEPAD_BUTTON_WEST) ||
               axis(SDL_GAMEPAD_AXIS_RIGHT_TRIGGER) > kTriggerThreshold;
    in.dodge = pressed(SDL_SCANCODE_LSHIFT) || pressed(SDL_SCANCODE_RSHIFT) ||
               padPressed(SDL_GAMEPAD_BUTTON_EAST) || (leftTrigger && !leftTriggerHeld_);
    leftTriggerHeld_ = leftTrigger;

    in.interact = pressed(SDL_SCANCODE_E) || padPressed(SDL_GAMEPAD_BUTTON_SOUTH);
    in.cycleFire = pressed(SDL_SCANCODE_Q) || padPressed(SDL_GAMEPAD_BUTTON_NORTH) ||
                   padPressed(SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER);
    if (pressed(SDL_SCANCODE_1)) in.selectFire = 0;
    if (pressed(SDL_SCANCODE_2)) in.selectFire = 1;
    if (pressed(SDL_SCANCODE_3)) in.selectFire = 2;
    in.map = pressed(SDL_SCANCODE_M) || padPressed(SDL_GAMEPAD_BUTTON_BACK);
    in.stats = pressed(SDL_SCANCODE_I) || pressed(SDL_SCANCODE_TAB) ||
               padPressed(SDL_GAMEPAD_BUTTON_LEFT_SHOULDER);
    in.pause = pressed(SDL_SCANCODE_P) || pressed(SDL_SCANCODE_ESCAPE) || padPressed(SDL_GAMEPAD_BUTTON_START);
    in.confirm = pressed(SDL_SCANCODE_RETURN) || pressed(SDL_SCANCODE_SPACE) ||
                 padPressed(SDL_GAMEPAD_BUTTON_SOUTH) || padPressed(SDL_GAMEPAD_BUTTON_START);
    in.back = pressed(SDL_SCANCODE_ESCAPE) || padPressed(SDL_GAMEPAD_BUTTON_EAST);
    in.menuUp = pressed(SDL_SCANCODE_W) || pressed(SDL_SCANCODE_UP) || padPressed(SDL_GAMEPAD_BUTTON_DPAD_UP);
    in.menuDown = pressed(SDL_SCANCODE_S) || pressed(SDL_SCANCODE_DOWN) ||
                  padPressed(SDL_GAMEPAD_BUTTON_DPAD_DOWN);
    in.menuLeft = pressed(SDL_SCANCODE_A) || pressed(SDL_SCANCODE_LEFT) || padPressed(SDL_GAMEPAD_BUTTON_DPAD_LEFT);
    in.menuRight = pressed(SDL_SCANCODE_D) || pressed(SDL_SCANCODE_RIGHT) ||
                   padPressed(SDL_GAMEPAD_BUTTON_DPAD_RIGHT);
    in.toggleSfx = pressed(SDL_SCANCODE_T);
    in.toggleMusic = pressed(SDL_SCANCODE_Y);
    in.fullscreen = pressed(SDL_SCANCODE_F11);
    in.devKill = pressed(SDL_SCANCODE_F1);
    in.devNextFloor = pressed(SDL_SCANCODE_F2);
    in.devHitboxes = pressed(SDL_SCANCODE_F3);
    in.devGod = pressed(SDL_SCANCODE_F4);
    in.devBoss = pressed(SDL_SCANCODE_F5);

    keysPressed_.clear();
    padPressed_.clear();
    return in;
}

}  // namespace hh
