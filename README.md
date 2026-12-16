# The Rise of Hephaestus

A twin-stick roguelike. Hera throws her lame son Hephaestus off Olympus. He falls into the sea, grows up
at Thetis's fire in her sea cave, becomes a smith on Lemnos, works the forge on Etna above the pinned
monster Typhon, takes the road home with Dionysus while Ares tries to drag him back, and climbs to
Olympus, where Hera sits trapped on the golden throne he sent her.

Five areas (the Sea Cave, Lemnos, Etna, the Vineyard Road, Olympus), two floors each. Every floor is a
freshly generated grid of rooms; the second floor of each area ends in a boss: Ketos, Talos, Typhon,
Ares and Hera. Death ends the run.

Play it in the browser at <https://dp7sv.github.io/rise-of-hephaestus/>.

## Build

Needs a C++23 compiler (GCC 14 or newer), CMake 3.25+, Ninja and SDL3. On Debian 13:

    sudo apt install cmake ninja-build libsdl3-dev libsdl3-image-dev libsdl3-ttf-dev

Then:

    cmake --preset release
    cmake --build --preset release
    ./build/release/hephaestus

The `debug` preset builds with AddressSanitizer and UBSan. `ctest --preset release` runs the logic
tests (floor generator, room parser, items).

### Browser build

The `wasm` preset builds the game as a web page with [Emscripten](https://emscripten.org), which
supplies SDL3 and SDL3_ttf itself. With the Emscripten SDK installed and its environment loaded
(`source ~/emsdk/emsdk_env.sh`):

    cmake --preset wasm
    cmake --build --preset wasm
    python3 -m http.server -d build/wasm 8000

Then open <http://localhost:8000>. The page is `index.html` with `index.js`, `index.wasm` and the
packed resources in `index.data`; those four files are all a web host needs. In the browser the
settings live in local storage, there is no Quit entry, and sound starts with the first key press.

Every push to `master` rebuilds the page and publishes it to GitHub Pages
(`.github/workflows/pages.yml`).

## Controls

| Action            | Keyboard        | Gamepad          |
|-------------------|-----------------|------------------|
| Move              | W A S D         | Left stick, D-pad |
| Aim and fire      | Arrow keys      | Right stick      |
| Hammer            | Space           | X, right trigger |
| Dash (winged chair) | Shift         | B, left trigger  |
| Interact, buy     | E               | A                |
| Switch flame      | Q, 1 2 3        | Y, right bumper  |
| Map               | M               | Back             |
| Stats             | I, Tab          | Left bumper      |
| Pause             | P, Esc          | Start            |
| Sound, music      | T, Y            |                  |
| Fullscreen        | F11             |                  |
| Menus             | W S / arrows to choose, A D / arrows to change, Enter or Space to select | D-pad, A |

The title and pause menus hold **Style**, which switches the art style at once (every folder in
`resources/themes`), and the music and sound toggles. These three choices are saved to
`settings.cfg` in the user data folder (`~/.local/share/hephaestus/` on Linux) and restored at
start-up. `--theme ID` picks a style for one run without saving it; `--headless` runs neither read
nor write the file.

The three flames: **Forge** burns for full damage, **Quench** chills and slows, **Temper** marks a
foe so that killing it soon after gathers essence that heals you.

The smith's cycle: every Forge hit heats a foe (up to five pips, cooling 4 s after the last hit). A
Quench hit on a heated foe is a thermal shock that spends the heat as bonus damage, and three or
more heat leaves the foe brittle for 4 s. A hammer blow on a brittle foe shatters it for double
damage; the swing also smashes enemy shots in its arc and staggers lesser foes for a moment, so
they can neither act nor hurt on touch.

## How it plays

- Doors bar shut while a room has enemies. Clear it to move on.
- Treasure rooms hold a chest: big chests offer a choice of two items, small ones give coins and
  sometimes a potion. Chests and the shop offer only boons and relics, and a boon you already hold
  turns up less often.
- Every floor but the very first has a shop. Coins drop from enemies, and each cleared combat room
  leaves two.
- Bosses are solid: you cannot stand inside one, and touching one throws you back hard. The dash
  still passes through.
- Every attack is telegraphed. The dash passes through shots and over lava, except Hera's wave of
  white-ringed orbs: neither the dash nor the hammer gets past it, only the gap.
- Lava burns, water slows, pits stop anything that walks, bushes burn or cut away, and Olympus
  throws lightning in storm rooms.
- Ketos fights beside two whirlpools at either end of its pool; they take turns dragging you in, so
  you keep crossing the room.
- Talos's bronze turns flames and plain hammer blows. A thermal shock gets through, and while he is
  brittle everything does. He is open at the heel while stunned against a wall; Ares is open after a
  shield rush.
- Typhon is pinned in place and sweeps a cone of fire across the room. He regrows severed heads
  unless the wound is seared with Forge fire.
- Hera cannot leave her throne, and answers anyone who crowds her with a ring that throws them back.

## Developer options

    ./build/release/hephaestus --help

`--dev` turns on F1 (kill room), F2 (next floor), F3 (hitboxes), F4 (god), F5 (boss room).
`--area`, `--floor` and `--boss` start a run somewhere specific. `--kit` gives that start the level
and boons and relics typical for that point of a run (three per area before it, two more at its
boss). `--seed N` makes a run
reproducible. Boss kills are logged with the length of the fight and the hero's health and stats:

    ./build/release/hephaestus --headless --bot --area 2 --boss --kit --seed 3

`--headless --bot` plays the game with no window, for soak tests:

    ./build/debug/hephaestus --headless --bot --seed 7 --frames 20000
    ./build/release/hephaestus --headless --bot --frames 3600 --shots /tmp/shots --shot-every 300

`--dump-audio DIR` renders every music track (its first 90 s, or all of a shorter one) and every
sound effect to 16-bit stereo WAV files in DIR, without opening a window or an audio device, then
exits. `DIR/manifest.txt` lists each file with its loop length and synthesis cost:

    ./build/release/hephaestus --dump-audio /tmp/hh-audio

## Layout

    src/core      window, drawing, text, audio, input, maths
    src/game      dungeon generator, rooms, items, world, player, enemies, bosses, HUD, bot
    tests         logic tests
    resources     themes (the art), fonts and room layouts
    tools/art     the scripts that draw every theme; see tools/art/README.md

`dungeon`, `roomdata` and `items` have no SDL dependency and build as a separate library that the
tests link against.

### Rooms

Rooms live in `resources/rooms/<area>.rooms` (`sea`, `lemnos`, `etna`, `road`, `olympus`) as plain text, in room pixels (512x384 with 16 px
walls). Props are placed by the top-left of their layout box (the sizes are in
`src/game/assets.cpp`), enemies and portals by their centre:

    room ember_corners combat
    lava_small 32 32
    wisp 150 110

Room kinds are `start`, `combat`, `treasure`, `shop` and `portal`. A combat room may add `storm`.
Floors, walls, decals and wall torches are tiled by the game and vary from room to room.
Prop and enemy names are listed in `src/game/roomdata.cpp`; footprints are in `src/game/assets.cpp`.

### Themes

All art comes from `resources/themes/<id>`: sprite sheets with `.atlas` files beside them and a
`theme.cfg` for interface colours and lighting. `src/game/sprites.def` lists every sprite a theme
must provide. The sheets are generated by Python scripts under `tools/art` (Pillow only) and
checked in; `ctest` runs `tools/art/check.py` on every theme.

    python3 tools/art/build.py mythic
    python3 tools/art/check.py mythic

Two themes ship: `mythic` (Dark Mythic, lit rooms) and `pottery` (Greek Pottery, flat colour in the
manner of Attic vase painting). Set `HH_THEMES_DIR` to build or check a theme in another folder.

## Tuning

All sound is synthesised at run time; nothing is loaded from disk. The compositions are note tables in
`src/core/tracks.cpp` (the note format is documented at `Part` in `src/core/music.h`), the instruments are
presets in `src/core/music.cpp` and the sound effects are built in `src/core/sfx.cpp`. Each area's
track is set in the table at the top of `src/game/assets.cpp`. Enemy and
boss numbers sit as named constants above each class in `enemy.cpp` and `boss.cpp`; items are a
table in `items.cpp`; the heat, shock and shatter rules are in `smith.h`.

## History

The Rise of Hephaestus began in 2020 as Hell or Highwater, a mortal's revenge on Poseidon, made as a
group project for a university game design class and written in C++17 on SDL2 with a hand-rolled
display tree. None of that code, art or sound is in this repository.

This version is a rewrite on SDL3. It first kept the old areas, bosses and story, then took the
story of Hephaestus: the areas became five, Scylla and Charybdis became Ketos and the Whirlpool,
Cerberus became Talos, the Hydra became Typhon, Poseidon became a throne-bound Hera, and Ares and the
Bronze Bull were added. What changed in the rewrite and why:

- **Ownership.** The old code mixed `new`, `delete` and `free` and deleted objects while iterating
  over them. Everything is now owned by value or `unique_ptr`, and removals happen at fixed points
  in the tick.
- **Timing.** The old loop busy-waited on `std::clock()` and nested blocking loops for pause, map
  and win screens. The game now runs a fixed 60 Hz tick with one state machine.
- **Collision.** String-id lookups became typed bodies, footprints and hit kinds.
- **Content.** Rooms moved from positional number lists to the named format above. Bosses, the
  shop, item choices, the dodge, the melee swing, the minimap and the death and victory screens are new.
- **Art and sound.** The class project used sprites taken from commercial games and recorded
  music. All art is now original pixel art drawn by the scripts in `tools/art`, in selectable
  styles, and all sound is synthesised.
- **Cast.** Enemies and props that had no place in Greek myth were recast without changing how
  they play. Today the spirit is a gadfly of Hera, the ghost a wisp of the forge, the skeleton a
  Spartos on the Road and Olympus and a bronze automaton on Lemnos and Etna, the wasp a bird of
  Ares, the nymph a Nephele and the urchin a tripod (still a sea urchin in the Sea Cave). Hermes
  keeps the shops.

## Licence

Copyright (C) 2026 dp7sv.

The Rise of Hephaestus is free software: you can redistribute it and modify it under the terms of
the GNU General Public License as published by the Free Software Foundation, either version 3 of
the License or (at your option) any later version. It comes with no warranty. The full text is in
[LICENSE](LICENSE). This covers the code, the art and the scripts that draw it, and the music and
sound.

The two fonts in `resources/fonts` are not mine and stay under the SIL Open Font License; their
notices sit beside them.
