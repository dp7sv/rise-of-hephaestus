#pragma once

#include <string>

namespace hh {

// Text kept between sessions under a name: a file in the user's preferences folder, or the browser's
// local storage in the web build. Loading returns an empty string when nothing is stored.
std::string loadStored(const std::string& name);
void saveStored(const std::string& name, const std::string& text);

}  // namespace hh
