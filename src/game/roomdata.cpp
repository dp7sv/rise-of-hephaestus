#include "game/roomdata.h"

#include <algorithm>
#include <cctype>
#include <charconv>
#include <format>
#include <fstream>
#include <sstream>
#include <unordered_set>

namespace hh {

namespace {

constexpr std::array<std::string_view, static_cast<size_t>(PropKind::Count)> kPropNames = {
    "statue", "chest", "small_chest", "lava_tiny", "lava_small", "lava_medium", "lava_large", "water",
    "pit",    "bush",  "pine",        "rock",      "trunk",      "torch"};

constexpr std::array<std::string_view, static_cast<size_t>(EnemyKind::Count)> kEnemyNames = {
    "wisp", "jelly", "bird", "nephele", "tripod", "gadfly", "spartos", "automaton", "bull", "crab"};

constexpr std::array<std::string_view, kAreaCount> kAreaFiles = {"sea", "lemnos", "etna", "road", "olympus"};

struct KindName {
    RoomKind kind;
    std::string_view name;
};

constexpr std::array<KindName, 5> kRoomKinds = {{{RoomKind::Start, "start"},
                                                 {RoomKind::Combat, "combat"},
                                                 {RoomKind::Treasure, "treasure"},
                                                 {RoomKind::Shop, "shop"},
                                                 {RoomKind::Portal, "portal"}}};

// Index of a name in a table, or -1.
template <size_t N>
int indexOf(const std::array<std::string_view, N>& table, std::string_view name) {
    for (size_t i = 0; i < N; ++i)
        if (table[i] == name) return static_cast<int>(i);
    return -1;
}

// Splits a line into whitespace separated words, dropping a trailing # comment.
std::vector<std::string_view> words(std::string_view line) {
    if (size_t hash = line.find('#'); hash != std::string_view::npos) line = line.substr(0, hash);
    std::vector<std::string_view> out;
    size_t i = 0;
    while (i < line.size()) {
        while (i < line.size() && std::isspace(static_cast<unsigned char>(line[i]))) ++i;
        size_t begin = i;
        while (i < line.size() && !std::isspace(static_cast<unsigned char>(line[i]))) ++i;
        if (i > begin) out.push_back(line.substr(begin, i - begin));
    }
    return out;
}

std::optional<float> parseNumber(std::string_view s) {
    float v = 0;
    auto [end, ec] = std::from_chars(s.data(), s.data() + s.size(), v);
    if (ec != std::errc{} || end != s.data() + s.size()) return std::nullopt;
    return v;
}

// Parses the "x y" words of a positioned statement.
std::expected<Vec2, std::string> parsePosition(const std::vector<std::string_view>& w) {
    if (w.size() != 3) return std::unexpected(std::format("'{}' needs an x and a y", w[0]));
    auto x = parseNumber(w[1]);
    auto y = parseNumber(w[2]);
    if (!x) return std::unexpected(std::format("bad number '{}'", w[1]));
    if (!y) return std::unexpected(std::format("bad number '{}'", w[2]));
    return Vec2{*x, *y};
}

// Applies one statement to the template list, or describes what is wrong with it.
std::expected<void, std::string> parseStatement(const std::vector<std::string_view>& w,
                                                std::vector<RoomTemplate>& rooms,
                                                std::unordered_set<std::string_view>& names) {
    if (w[0] == "room") {
        if (w.size() != 3) return std::unexpected("expected 'room <name> <kind>'");
        auto kind = std::ranges::find(kRoomKinds, w[2], &KindName::name);
        if (kind == kRoomKinds.end()) return std::unexpected(std::format("unknown room kind '{}'", w[2]));
        if (!names.insert(w[1]).second) return std::unexpected(std::format("duplicate room name '{}'", w[1]));
        rooms.push_back({std::string(w[1]), kind->kind, {}, {}, std::nullopt, false});
        return {};
    }
    if (rooms.empty()) return std::unexpected(std::format("'{}' before the first room", w[0]));
    RoomTemplate& room = rooms.back();

    if (w[0] == "storm") {
        if (w.size() != 1) return std::unexpected("'storm' takes no arguments");
        room.storm = true;
        return {};
    }
    auto prop = propFromName(w[0]);
    auto enemy = enemyFromName(w[0]);
    if (w[0] != "portal" && !prop && !enemy) return std::unexpected(std::format("unknown word '{}'", w[0]));

    auto pos = parsePosition(w);
    if (!pos) return std::unexpected(pos.error());
    if (w[0] == "portal") room.portal = *pos;
    else if (prop) room.props.push_back({*prop, *pos});
    else room.enemies.push_back({*enemy, *pos});
    return {};
}

}  // namespace

std::string_view propName(PropKind kind) { return kPropNames[static_cast<size_t>(kind)]; }

std::string_view enemyName(EnemyKind kind) { return kEnemyNames[static_cast<size_t>(kind)]; }

std::optional<PropKind> propFromName(std::string_view name) {
    int i = indexOf(kPropNames, name);
    if (i < 0) return std::nullopt;
    return static_cast<PropKind>(i);
}

std::optional<EnemyKind> enemyFromName(std::string_view name) {
    int i = indexOf(kEnemyNames, name);
    if (i < 0) return std::nullopt;
    return static_cast<EnemyKind>(i);
}

std::string_view areaFileName(Area area) { return kAreaFiles[static_cast<size_t>(area)]; }

std::expected<std::vector<RoomTemplate>, std::string> parseRooms(std::string_view text) {
    std::vector<RoomTemplate> rooms;
    std::unordered_set<std::string_view> names;
    int lineNo = 0;
    while (!text.empty()) {
        size_t nl = text.find('\n');
        std::string_view line = text.substr(0, nl);
        text = nl == std::string_view::npos ? std::string_view{} : text.substr(nl + 1);
        ++lineNo;

        auto w = words(line);
        if (w.empty()) continue;
        if (auto ok = parseStatement(w, rooms, names); !ok)
            return std::unexpected(std::format("line {}: {}", lineNo, ok.error()));
    }
    return rooms;
}

std::expected<void, std::string> RoomLibrary::load(const std::string& resourceDir) {
    std::array<std::vector<RoomTemplate>, kAreaCount> loaded;
    for (int a = 0; a < kAreaCount; ++a) {
        std::string path = resourceDir + "/rooms/" + std::string(areaFileName(static_cast<Area>(a))) + ".rooms";
        std::ifstream file(path, std::ios::binary);
        if (!file) return std::unexpected(std::format("missing room file {}", path));
        std::ostringstream text;
        text << file.rdbuf();

        auto rooms = parseRooms(text.str());
        if (!rooms) return std::unexpected(std::format("{}: {}", path, rooms.error()));
        for (const KindName& k : kRoomKinds) {
            if (std::ranges::none_of(*rooms, [&](const RoomTemplate& t) { return t.kind == k.kind; }))
                return std::unexpected(std::format("{}: no {} room", path, k.name));
        }
        for (const RoomTemplate& t : *rooms) {
            if (t.kind == RoomKind::Portal && !t.portal)
                return std::unexpected(std::format("{}: portal room {} has no portal", path, t.name));
        }
        loaded[a] = std::move(*rooms);
    }
    areas_ = std::move(loaded);
    return {};
}

const RoomTemplate* RoomLibrary::pick(Area area, RoomKind kind, Rng& rng) const {
    std::vector<const RoomTemplate*> matches;
    for (const RoomTemplate& t : rooms(area))
        if (t.kind == kind) matches.push_back(&t);
    if (matches.empty()) return nullptr;
    return matches[rng.range(0, static_cast<int>(matches.size()) - 1)];
}

}  // namespace hh
