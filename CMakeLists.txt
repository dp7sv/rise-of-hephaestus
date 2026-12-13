cmake_minimum_required(VERSION 3.25)
project(RiseOfHephaestus VERSION 2.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
  set(CMAKE_BUILD_TYPE Release)
endif()

option(HH_SANITIZE "Build with AddressSanitizer and UBSan" OFF)

find_package(SDL3 REQUIRED CONFIG)
find_package(SDL3_image REQUIRED CONFIG)
find_package(SDL3_ttf REQUIRED CONFIG)

add_library(hh_options INTERFACE)
target_compile_options(hh_options INTERFACE -Wall -Wextra -Wshadow -Wnon-virtual-dtor)
target_include_directories(hh_options INTERFACE src)
if(HH_SANITIZE)
  target_compile_options(hh_options INTERFACE -fsanitize=address,undefined -fno-omit-frame-pointer)
  target_link_options(hh_options INTERFACE -fsanitize=address,undefined)
endif()

# Game rules that do not touch SDL, shared with the tests.
add_library(hh_logic STATIC
  src/game/dungeon.cpp
  src/game/roomdata.cpp
  src/game/items.cpp
)
target_link_libraries(hh_logic PUBLIC hh_options)

add_executable(hephaestus
  src/main.cpp
  src/core/gfx.cpp
  src/core/text.cpp
  src/core/audio.cpp
  src/core/music.cpp
  src/core/sfx.cpp
  src/core/synth.cpp
  src/core/tracks.cpp
  src/core/input.cpp
  src/game/assets.cpp
  src/game/bot.cpp
  src/game/boss.cpp
  src/game/enemy.cpp
  src/game/game.cpp
  src/game/hud.cpp
  src/game/player.cpp
  src/game/theme.cpp
  src/game/world.cpp
)
target_link_libraries(hephaestus PRIVATE
  hh_logic SDL3::SDL3 SDL3_image::SDL3_image SDL3_ttf::SDL3_ttf)
target_compile_definitions(hephaestus PRIVATE
  HH_SOURCE_RESOURCE_DIR="${CMAKE_SOURCE_DIR}/resources")

enable_testing()
add_executable(hh_tests tests/tests.cpp)
target_link_libraries(hh_tests PRIVATE hh_logic)
target_compile_definitions(hh_tests PRIVATE
  HH_SOURCE_RESOURCE_DIR="${CMAKE_SOURCE_DIR}/resources")
add_test(NAME logic COMMAND hh_tests)

# Checks every installed theme against src/game/sprites.def.
find_package(Python3 COMPONENTS Interpreter QUIET)
if(Python3_Interpreter_FOUND)
  add_test(NAME themes
    COMMAND sh -c "for dir in resources/themes/*/; do \"$0\" tools/art/check.py \"$(basename \"$dir\")\" || exit 1; done"
            ${Python3_EXECUTABLE}
    WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})
endif()
