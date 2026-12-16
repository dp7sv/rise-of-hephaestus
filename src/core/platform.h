#pragma once

namespace hh {

// True in the browser build, where the page owns quitting and storage.
#ifdef __EMSCRIPTEN__
inline constexpr bool kWeb = true;
#else
inline constexpr bool kWeb = false;
#endif

}  // namespace hh
