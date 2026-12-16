#include "game/hud.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <format>

#include "game/assets.h"
#include "game/player.h"
#include "game/smith.h"
#include "game/world.h"

namespace hh {

namespace {

constexpr float kScreenW = Gfx::kWidth;
constexpr float kScreenH = Gfx::kHeight;

constexpr float kPanelBorder = 8;
constexpr float kPad = 6;
constexpr float kBarCap = 8;
constexpr float kBarH = 10;
constexpr Vec2 kBarInset{2, 2};
constexpr float kLineH = 10;
constexpr float kSmallLineH = 9;

constexpr Rect kBarsPanel{4, 4, 140, 50};
constexpr Vec2 kHeartIcon{10, 10};
constexpr Rect kHealthBar{23, 10, 55, kBarH};
constexpr Vec2 kHealthText{138, 11};
constexpr Rect kEssenceStrip{25, 21, 51, 2};
constexpr Vec2 kLevelText{10, 26};
constexpr Rect kXpBar{56, 25, 82, kBarH};
constexpr Vec2 kCoinIcon{10, 38};
constexpr Vec2 kCoinText{24, 39};

constexpr Rect kFlamePanel{4, 320, 92, 58};
constexpr float kFlameX0 = 12;
constexpr float kFlameSpacing = 24;
constexpr float kFlameY = 328;
constexpr float kSelectInset = 2;
constexpr float kFlameKeyY = 348;
constexpr Vec2 kFlameName{10, 361};
constexpr float kUnselectedFlameAlpha = 0.55f;

constexpr float kMiniCellW = 9;
constexpr float kMiniCellH = 7;
constexpr float kMiniMargin = 9;
constexpr float kMiniFrame = 5;
constexpr float kBigCellW = 36;
constexpr float kBigCellH = 27;
constexpr float kBigMapTop = 84;
constexpr float kBigMarkerScale = 3;
constexpr float kLegendMarkerScale = 2;
constexpr Rect kBigMapPanel{64, 40, 384, 310};
constexpr float kBlinkPeriod = 0.8f;
constexpr float kBlinkOn = 0.5f;

constexpr float kBossBarW = 300;
constexpr float kBossBarY = 364;
constexpr float kBossNameY = 351;
constexpr float kBossTrailRate = 2.5f;
constexpr Vec2 kBossPip{4, 4};
constexpr float kBossPipGap = 2;
constexpr Color kBossHeat{255, 130, 40, 255};
constexpr Color kBossCold{80, 50, 35, 255};
constexpr Color kBossBrittle{205, 230, 255, 255};

constexpr float kSpeechW = 304;
constexpr float kSpeechPad = 9;
constexpr float kSpeechBottomGap = 6;
constexpr float kSpeechTopY = 60;
constexpr float kSpeechMinH = 30;
constexpr float kSpeechSize = 11;
constexpr float kRevealRate = 45;
constexpr float kHoldPerChar = 0.055f;
constexpr float kMinHold = 2.5f;
constexpr float kSpeechFade = 0.3f;
constexpr size_t kMaxQueuedLines = 8;

constexpr float kCoverMargin = 6;
constexpr Vec2 kCoverHero{30, 50};
constexpr float kCoveredOpacity = 0.25f;
constexpr float kCoverRate = 5;

constexpr float kBannerTime = 2.8f;
constexpr float kBannerFadeIn = 0.4f;
constexpr float kBannerFadeOut = 0.7f;
constexpr float kBannerY = 120;
constexpr float kBannerSubY = 142;

constexpr float kPromptGap = 16;
constexpr float kPromptPad = 8;
constexpr float kPromptIconGap = 4;
constexpr float kPromptMinW = 120;
constexpr float kPromptMaxW = 232;
constexpr Color kCannotAfford{235, 90, 80, 255};
constexpr int kHeartPickupHeal = 2;

constexpr Rect kStatsPanel{20, 16, 472, 352};
constexpr float kStatsTitleY = 30;
constexpr float kStatsRowY = 56;
constexpr float kStatsRowH = 13;
constexpr int kStatsColumns = 4;
constexpr float kStatsColW = 110;
constexpr float kItemsHeadY = 90;
constexpr float kItemsTop = 104;
constexpr float kItemRowH = 20;
constexpr int kItemRowsPerColumn = 11;
constexpr float kItemColW = 220;
constexpr float kCompactRowH = 17;
constexpr int kCompactRowsPerColumn = 13;
constexpr int kCompactColumns = 3;
constexpr float kCompactColW = 150;
constexpr float kCompactCountRight = 144;
constexpr float kCompactTextDrop = 4;
constexpr float kSpentAlpha = 0.35f;
constexpr float kItemTextX = 20;
constexpr float kItemCountRight = 212;

constexpr float kHintAlpha = 0.45f;
constexpr std::array<float, 2> kHintColumns{204, 308};
constexpr float kHintTop = 236;
constexpr float kHintRow = 12;
constexpr std::array<std::array<const char*, 4>, 2> kHints{{
    {"WASD: move", "Arrows: flames", "Space: hammer", "Shift: dash"},
    {"1 2 3 / Q: flame", "E: take", "M: map", "Tab: stats"},
}};
constexpr const char* kCycleHint = "Forge heats, Quench shocks, the hammer shatters";
constexpr float kCycleHintGap = 6;

// A room kind's map marker: a 3x3 pixel pattern, read row by row from the top-left bit.
struct KindMarker {
    RoomKind kind;
    const char* name;
    unsigned pattern;
    ThemeColor color;
};

constexpr std::array<KindMarker, 5> kMarkers{{
    {RoomKind::Start, "Start", 0b111'111'111, ThemeColor::Text},
    {RoomKind::Treasure, "Treasure", 0b111'101'111, ThemeColor::Coin},
    {RoomKind::Shop, "Shop", 0b010'111'010, ThemeColor::Coin},
    {RoomKind::Portal, "Portal", 0b010'101'010, ThemeColor::Xp},
    {RoomKind::Boss, "Boss", 0b101'010'101, ThemeColor::Boss},
}};

// The marker of a room kind, or null for plain rooms.
const KindMarker* markerFor(RoomKind kind) {
    for (const KindMarker& m : kMarkers) {
        if (m.kind == kind) return &m;
    }
    return nullptr;
}

// Draws a 3x3 marker pattern centred on a point, each cell `scale` pixels wide.
void drawMarker(Gfx& gfx, unsigned pattern, Vec2 center, float scale, Color color) {
    Vec2 origin{std::round(center.x - 1.5f * scale), std::round(center.y - 1.5f * scale)};
    for (int i = 0; i < 9; ++i) {
        if (!(pattern & (1u << (8 - i)))) continue;
        gfx.fillRect({origin.x + (i % 3) * scale, origin.y + (i / 3) * scale, scale, scale}, color);
    }
}

// Seconds a line of speech stays up, including its reveal.
float lineDuration(const std::string& line) {
    float chars = static_cast<float>(line.size());
    return chars / kRevealRate + std::max(kMinHold, chars * kHoldPerChar);
}

// Formats seconds as m:ss.
std::string clockText(float seconds) {
    int total = static_cast<int>(seconds);
    return std::format("{}:{:02}", total / 60, total % 60);
}

}  // namespace

TextStyle uiText(Color color, Align align) { return {.size = 8, .color = color, .align = align}; }

TextStyle uiLarge(Color color, Align align) { return {.size = 16, .color = color, .align = align}; }

TextStyle uiSmall(Color color, Align align) {
    return {.size = 8, .color = color, .align = align, .font = FontId::Mono};
}

void Hud::reset() {
    lines_.clear();
    lineTimer_ = 0;
    bannerTitle_.clear();
    bannerSubtitle_.clear();
    bannerTimer_ = 0;
    time_ = 0;
    bossTrail_ = -1;
}

void Hud::say(std::string line) {
    if (line.empty()) return;
    if (lines_.empty()) lineTimer_ = 0;
    lines_.push_back(std::move(line));
    if (lines_.size() > kMaxQueuedLines) lines_.erase(lines_.begin() + 1);
}

void Hud::banner(std::string title, std::string subtitle) {
    bannerTitle_ = std::move(title);
    bannerSubtitle_ = std::move(subtitle);
    bannerTimer_ = 0;
}

void Hud::update(float dt) {
    time_ += dt;
    sinceDraw_ += dt;
    if (!lines_.empty()) {
        lineTimer_ += dt;
        if (lineTimer_ >= lineDuration(lines_.front())) {
            lines_.pop_front();
            lineTimer_ = 0;
        }
    }
    if (!bannerTitle_.empty()) {
        bannerTimer_ += dt;
        if (bannerTimer_ >= kBannerTime) {
            bannerTitle_.clear();
            bannerSubtitle_.clear();
            bannerTimer_ = 0;
        }
    }
}

void Hud::draw(World& world, bool showStats, bool showMap) {
    drawDt_ = sinceDraw_;
    sinceDraw_ = 0;
    drawControlHints(world);
    Rect mini{kScreenW - kMiniMargin - kGridSize * kMiniCellW, kMiniMargin, kGridSize * kMiniCellW,
              kGridSize * kMiniCellH};

    gfx_.setOpacity(cornerOpacity(world, kBarsPanel, 0));
    drawBars(world);
    gfx_.setOpacity(cornerOpacity(world, kFlamePanel, 1));
    drawFlames(world);
    gfx_.setOpacity(cornerOpacity(world, mini.grown(kMiniFrame), 2));
    drawPanel(mini.grown(kMiniFrame));
    drawMinimap(world, mini, kMiniCellW, kMiniCellH, false);
    gfx_.setOpacity(1);

    drawPickupPrompt(world);
    drawBossBar(world);
    drawSpeech(world.boss() != nullptr);
    drawBanner();
    if (showStats) drawStatsPanel(world);
    if (showMap) drawFullMap(world);
}

// Eases a corner panel towards see-through while the hero or a living enemy is underneath it.
float Hud::cornerOpacity(World& world, Rect panel, int slot) {
    Rect area = panel.grown(kCoverMargin).moved(world.camera());
    const Room& room = world.room();
    bool covered = Rect::centered(world.player().center(), kCoverHero).overlaps(area);
    for (const auto& enemy : room.enemies) covered = covered || (!enemy->dead && enemy->body().overlaps(area));
    cornerFade_[slot] = approach(cornerFade_[slot], covered ? kCoveredOpacity : 1.f, kCoverRate * drawDt_);
    return cornerFade_[slot];
}

// The theme's panel stretched over a rectangle as a nine-slice.
void Hud::drawPanel(Rect r, float alpha) {
    theme_.drawPanel(gfx_, SpriteId::UiPanel, r, kPanelBorder, Color{}.faded(alpha));
}

// A bar filled to a fraction over the theme's bar back, framed by the theme's bar sprite with fixed end caps.
// An optional trail fraction is drawn behind the fill in its own colour.
void Hud::drawBar(Rect r, float fill, Color fillColor, float trail, Color trailColor) {
    Rect inner{r.x + kBarInset.x, r.y + kBarInset.y, r.w - 2 * kBarInset.x, r.h - 2 * kBarInset.y};
    gfx_.fillRect(inner, color(ThemeColor::HealthBack));
    auto part = [&](float f, Color c) {
        float w = std::floor(inner.w * std::clamp(f, 0.f, 1.f));
        if (w > 0) gfx_.fillRect({inner.x, inner.y, w, inner.h}, c);
    };
    if (trail >= 0) part(trail, trailColor);
    part(fill, fillColor);

    Sprite frame = theme_.frame(SpriteId::UiBar);
    const Rect& s = frame.src;
    float cap = std::min({kBarCap, s.w / 2, r.w / 2});
    float srcCap = std::min(kBarCap, s.w / 2);
    gfx_.draw({frame.tex, {s.x, s.y, srcCap, s.h}}, {r.x, r.y, cap, r.h});
    gfx_.draw({frame.tex, {s.x + srcCap, s.y, s.w - 2 * srcCap, s.h}}, {r.x + cap, r.y, r.w - 2 * cap, r.h});
    gfx_.draw({frame.tex, {s.x + s.w - srcCap, s.y, srcCap, s.h}}, {r.right() - cap, r.y, cap, r.h});
}

// An interface sprite at its natural size with its top-left on a point.
void Hud::drawIcon(SpriteId id, int frame, Vec2 topLeft, float alpha) {
    Vec2 size = theme_.size(id);
    theme_.drawRect(gfx_, id, frame, {std::round(topLeft.x), std::round(topLeft.y), size.x, size.y},
                    {.tint = Color{}.faded(alpha)});
}

// Health with its essence strip, level and experience, and the coin count, top-left.
void Hud::drawBars(World& world) {
    const PlayerStats& s = world.player().stats;
    drawPanel(kBarsPanel);

    drawIcon(SpriteId::UiHeart, 0, kHeartIcon);
    drawBar(kHealthBar, static_cast<float>(s.hp) / std::max(1, s.maxHp), color(ThemeColor::Health));
    text_.draw(std::format("{}/{}", std::max(0, s.hp), s.maxHp), kHealthText,
               uiText(color(ThemeColor::Text), Align::Right));
    gfx_.fillRect(kEssenceStrip, color(ThemeColor::HealthBack));
    float essence = std::clamp(static_cast<float>(s.essence) / kEssencePerHeal, 0.f, 1.f);
    float essenceW = std::floor(kEssenceStrip.w * essence);
    if (essenceW > 0) {
        gfx_.fillRect({kEssenceStrip.x, kEssenceStrip.y, essenceW, kEssenceStrip.h}, fireColor(FireType::Temper));
    }

    text_.draw(std::format("LV {}", s.level), kLevelText, uiText(color(ThemeColor::Text)));
    drawBar(kXpBar, static_cast<float>(s.xp) / std::max(1, s.xpNeeded), color(ThemeColor::Xp));

    drawIcon(SpriteId::UiCoin, 0, kCoinIcon);
    text_.draw(std::to_string(s.coins), kCoinText, uiText(color(ThemeColor::Coin)));
}

// The three flame icons with the selected one framed, their keys and the flame's name, bottom-left.
void Hud::drawFlames(World& world) {
    FireType current = world.player().fire;
    drawPanel(kFlamePanel);
    Vec2 iconSize = theme_.size(SpriteId::UiFlames);
    for (int i = 0; i < 3; ++i) {
        bool selected = static_cast<FireType>(i) == current;
        Vec2 at{kFlameX0 + i * kFlameSpacing, kFlameY};
        drawIcon(SpriteId::UiFlames, i, at, selected ? 1 : kUnselectedFlameAlpha);
        if (selected) drawIcon(SpriteId::UiSelect, 0, at - Vec2{kSelectInset, kSelectInset});
        Color key = color(selected ? ThemeColor::Text : ThemeColor::TextDim);
        text_.draw(std::to_string(i + 1), {at.x + iconSize.x / 2, kFlameKeyY}, uiSmall(key, Align::Center));
    }
    text_.draw(fireName(current), kFlameName, uiText(fireColor(current)));
}

// Draws the rooms seen so far into a grid rectangle, with an optional legend and title.
void Hud::drawMinimap(World& world, Rect area, float cellW, float cellH, bool legend) {
    const std::vector<Room>& rooms = world.rooms();
    float gap = std::max(1.f, std::floor(cellW * 0.08f));
    float markerScale = legend ? kBigMarkerScale : 1;
    bool thread = world.player().stats.has(ItemId::AriadneThread);
    auto shown = [&](int i) {
        return i >= 0 && i < static_cast<int>(rooms.size()) && (thread || rooms[i].visited || rooms[i].seen);
    };
    auto roomRect = [&](const Room& r) {
        return Rect{area.x + r.cell.x * cellW + gap, area.y + r.cell.y * cellH + gap, r.span * cellW - 2 * gap,
                    r.span * cellH - 2 * gap};
    };

    Color linkColor = color(ThemeColor::MapLink);
    for (size_t i = 0; i < rooms.size(); ++i) {
        const Room& r = rooms[i];
        if (!shown(static_cast<int>(i))) continue;
        for (const Door& d : r.doors) {
            if (!shown(d.target)) continue;
            float cx = std::round(d.cellOrigin.x / kRoomW), cy = std::round(d.cellOrigin.y / kRoomH);
            Rect cell{area.x + cx * cellW, area.y + cy * cellH, cellW, cellH};
            float along = std::max(2.f, std::round(std::min(cellW, cellH) * 0.3f));
            float thick = gap * 2 + 1;
            Vec2 mid = cell.center();
            Rect link;
            switch (d.side) {
                case Dir::North: link = Rect::centered({mid.x, cell.top()}, {along, thick}); break;
                case Dir::South: link = Rect::centered({mid.x, cell.bottom()}, {along, thick}); break;
                case Dir::East: link = Rect::centered({cell.right(), mid.y}, {thick, along}); break;
                case Dir::West: link = Rect::centered({cell.left(), mid.y}, {thick, along}); break;
            }
            gfx_.fillRect(link, linkColor);
        }
    }

    bool blinkOn = std::fmod(time_, kBlinkPeriod) < kBlinkOn;
    for (size_t i = 0; i < rooms.size(); ++i) {
        const Room& r = rooms[i];
        if (!shown(static_cast<int>(i))) continue;
        Rect rr = roomRect(r);
        bool current = static_cast<int>(i) == world.currentRoom();
        if (!r.visited) {
            gfx_.fillRect(rr, color(ThemeColor::MapUnseen));
            gfx_.strokeRect(rr, linkColor);
            const KindMarker* m = markerFor(r.kind);
            bool guided = r.kind == RoomKind::Shop || r.kind == RoomKind::Treasure || r.kind == RoomKind::Boss;
            if (thread && m && guided) drawMarker(gfx_, m->pattern, rr.center(), markerScale, color(m->color));
            continue;
        }
        gfx_.fillRect(rr, color(current ? ThemeColor::MapCurrent : ThemeColor::MapRoom));
        if (const KindMarker* m = markerFor(r.kind)) {
            Color c = color(current ? ThemeColor::PanelFill : m->color);
            c.a = 255;
            drawMarker(gfx_, m->pattern, rr.center(), markerScale, c);
        }
        if (current && blinkOn) {
            gfx_.strokeRect(rr.grown(1), color(ThemeColor::Text));
            if (legend) gfx_.strokeRect(rr.grown(2), color(ThemeColor::Text));
        }
    }

    if (!legend) return;
    const AreaDef& def = areaDef(world.area());
    text_.draw(std::format("{} - Floor {}", def.name, world.floor() + 1), {kScreenW / 2, kBigMapPanel.y + 14},
               uiLarge(color(ThemeColor::Title), Align::Center));

    constexpr float kSwatch = 3 * kLegendMarkerScale, kSwatchGap = 4, kEntryGap = 14;
    TextStyle label = uiSmall(color(ThemeColor::Text));
    float total = 0;
    for (const KindMarker& m : kMarkers) total += kSwatch + kSwatchGap + text_.measure(m.name, label).x + kEntryGap;
    float x = std::round((kScreenW - (total - kEntryGap)) / 2);
    float y = area.bottom() + 12;
    for (const KindMarker& m : kMarkers) {
        drawMarker(gfx_, m.pattern, {x + kSwatch / 2, y + 4}, kLegendMarkerScale, color(m.color));
        x += kSwatch + kSwatchGap;
        x += text_.draw(m.name, {x, y}, label).x + kEntryGap;
    }
    text_.draw("M / Esc: close", {kScreenW / 2, y + 16}, uiSmall(color(ThemeColor::TextDim), Align::Center));
}

// The big map in a panel over the dimmed game.
void Hud::drawFullMap(World& world) {
    gfx_.fillRect({0, 0, kScreenW, kScreenH}, color(ThemeColor::Dim));
    drawPanel(kBigMapPanel);
    Rect area{std::round((kScreenW - kGridSize * kBigCellW) / 2), kBigMapTop, kGridSize * kBigCellW,
              kGridSize * kBigCellH};
    drawMinimap(world, area, kBigCellW, kBigCellH, true);
}

// The boss's name and health along the bottom centre, with an eased trail.
void Hud::drawBossBar(World& world) {
    Enemy* boss = world.boss();
    if (!boss) {
        bossTrail_ = -1;
        return;
    }
    float fill = std::clamp(boss->hp / std::max(1.f, boss->maxHp), 0.f, 1.f);
    if (bossTrail_ < 0 || bossTrail_ < fill) bossTrail_ = fill;
    bossTrail_ += (fill - bossTrail_) * (1 - std::exp(-kBossTrailRate * drawDt_));

    Rect bar{std::round((kScreenW - kBossBarW) / 2), kBossBarY, kBossBarW, kBarH};
    drawPanel({bar.x - kPad - 2, kBossNameY - kPad - 1, bar.w + 2 * kPad + 4, bar.bottom() - kBossNameY + 2 * kPad + 2});
    text_.draw(boss->name, {kScreenW / 2, kBossNameY}, uiText(color(ThemeColor::Text), Align::Center));
    drawBar(bar, fill, color(ThemeColor::Boss), bossTrail_, color(ThemeColor::BossTrail));

    float pipY = kBossNameY + 2;
    for (int i = 0; i < kHeatMax; ++i) {
        Rect pip{bar.right() - (kHeatMax - i) * (kBossPip.x + kBossPipGap), pipY, kBossPip.x, kBossPip.y};
        gfx_.fillRect(pip, i < boss->heat ? kBossHeat : kBossCold);
    }
    if (boss->brittle > 0 && std::fmod(time_, kBlinkPeriod) < kBlinkOn * 1.5f) {
        text_.draw("Brittle", {bar.x, kBossNameY}, uiSmall(kBossBrittle));
    }
}

// The current line of speech, revealed a character at a time.
void Hud::drawSpeech(bool top) {
    if (lines_.empty()) return;
    const std::string& line = lines_.front();
    TextStyle s{.size = kSpeechSize, .color = color(ThemeColor::Text), .font = FontId::Mono};
    s.wrap = kSpeechW - 2 * kSpeechPad;

    float remaining = lineDuration(line) - lineTimer_;
    float alpha = std::clamp(std::min(lineTimer_, remaining) / kSpeechFade, 0.f, 1.f);
    size_t shownChars = std::min(line.size(), static_cast<size_t>(lineTimer_ * kRevealRate));

    float h = std::max(kSpeechMinH, std::ceil(text_.measure(line, s).y) + 2 * kSpeechPad);
    float y = top ? kSpeechTopY : kScreenH - kSpeechBottomGap - h;
    Rect panel{std::round((kScreenW - kSpeechW) / 2), y, kSpeechW, h};
    drawPanel(panel, alpha);
    if (shownChars == 0) return;
    s.color = s.color.faded(alpha);
    text_.draw(std::string_view(line).substr(0, shownChars), {panel.x + kSpeechPad, panel.y + kSpeechPad}, s);
}

// The large title and subtitle on a dimmed band, faded in and out.
void Hud::drawBanner() {
    if (bannerTitle_.empty()) return;
    float fade = std::min(bannerTimer_ / kBannerFadeIn, (kBannerTime - bannerTimer_) / kBannerFadeOut);
    float alpha = std::clamp(fade, 0.f, 1.f);
    float bottom = bannerSubtitle_.empty() ? kBannerY + 24 : kBannerSubY + 16;
    gfx_.fillRect({0, kBannerY - 10, kScreenW, bottom - kBannerY + 10}, color(ThemeColor::Dim).faded(alpha));
    text_.draw(bannerTitle_, {kScreenW / 2, kBannerY}, uiLarge(color(ThemeColor::Title).faded(alpha), Align::Center));
    if (!bannerSubtitle_.empty()) {
        text_.draw(bannerSubtitle_, {kScreenW / 2, kBannerSubY},
                   uiText(color(ThemeColor::TextDim).faded(alpha), Align::Center));
    }
}

// Icon, name, effect, flavour line, price and key of the pickup the hero stands next to.
void Hud::drawPickupPrompt(World& world) {
    const Pickup* p = world.focusedPickup();
    if (!p || p->kind == Pickup::Kind::Coin) return;

    bool item = p->kind == Pickup::Kind::Item;
    std::string name = "Heart";
    std::string effect = std::format("Restores {} health", kHeartPickupHeal);
    std::string flavour;
    Color nameColor = itemClassColor(ItemClass::Potion);
    if (item) {
        const ItemDef& def = itemDef(p->item);
        name = def.name;
        effect = def.effect;
        flavour = def.line;
        nameColor = itemClassColor(def.cls);
    }
    SpriteId iconId = item ? SpriteId::Items : SpriteId::UiHeart;
    int iconFrame = item ? static_cast<int>(p->item) : 0;
    Vec2 iconSize = theme_.size(iconId);
    bool afford = world.player().stats.coins >= p->price;
    std::string price = p->price > 0 ? std::to_string(p->price) : std::string("Free");
    std::string action = p->price > 0 ? "E: buy" : "E: take";

    TextStyle nameStyle = uiText(nameColor);
    TextStyle effectStyle = uiSmall(color(ThemeColor::Text));
    TextStyle flavourStyle = uiSmall(color(ThemeColor::TextDim));
    TextStyle priceStyle = uiText(p->price == 0 ? color(ThemeColor::TextDim)
                                  : afford      ? color(ThemeColor::Coin)
                                                : kCannotAfford);
    TextStyle actionStyle = uiText(color(ThemeColor::Accent), Align::Right);
    Vec2 coinSize = theme_.size(SpriteId::UiCoin);

    float textX = iconSize.x + kPromptIconGap;
    float priceW = (p->price > 0 ? coinSize.x + 3 : 0) + text_.measure(price, priceStyle).x;
    float contentW = std::max({textX + text_.measure(name, nameStyle).x, textX + text_.measure(effect, effectStyle).x,
                               priceW + 12 + text_.measure(action, actionStyle).x, kPromptMinW - 2 * kPromptPad});
    float w = std::ceil(std::min(contentW + 2 * kPromptPad, kPromptMaxW));
    flavourStyle.wrap = w - 2 * kPromptPad;
    float headH = std::max(iconSize.y, kLineH + kSmallLineH);
    float flavourH = flavour.empty() ? 0 : std::ceil(text_.measure(flavour, flavourStyle).y) + 4;
    float h = kPromptPad + headH + 4 + flavourH + kLineH + kPromptPad;

    Vec2 at = p->pos - world.camera();
    float cx = std::clamp(at.x, w / 2 + 2, kScreenW - w / 2 - 2);
    float y = std::clamp(at.y - kPromptGap - h, 2.f, kScreenH - h - 2);
    Rect panel{std::round(cx - w / 2), std::round(y), w, std::ceil(h)};
    drawPanel(panel);

    float x = panel.x + kPromptPad;
    float ty = panel.y + kPromptPad;
    drawIcon(iconId, iconFrame, {x, ty + std::floor((headH - iconSize.y) / 2)});
    text_.draw(name, {x + textX, ty}, nameStyle);
    text_.draw(effect, {x + textX, ty + kLineH}, effectStyle);
    ty += headH + 4;
    if (!flavour.empty()) {
        text_.draw(flavour, {x, ty}, flavourStyle);
        ty += flavourH;
    }
    float px = x;
    if (p->price > 0) {
        drawIcon(SpriteId::UiCoin, 0, {px, ty - 1});
        px += coinSize.x + 3;
    }
    text_.draw(price, {px, ty}, priceStyle);
    text_.draw(action, {panel.right() - kPromptPad, ty}, actionStyle);
}

// Faint control reminders on the floor of the very first room.
void Hud::drawControlHints(World& world) {
    const Room& room = world.room();
    if (world.area() != Area::Sea || world.floor() != 0 || room.kind != RoomKind::Start) return;
    Vec2 origin = Vec2{room.bounds.x, room.bounds.y} - world.camera();
    TextStyle s = uiSmall(color(ThemeColor::Text).faded(kHintAlpha), Align::Center);
    s.shadow = false;
    for (size_t col = 0; col < kHints.size(); ++col) {
        for (size_t row = 0; row < kHints[col].size(); ++row) {
            text_.draw(kHints[col][row], origin + Vec2{kHintColumns[col], kHintTop + row * kHintRow}, s);
        }
    }
    float centre = (kHintColumns[0] + kHintColumns[1]) / 2;
    float below = kHintTop + kHints[0].size() * kHintRow + kCycleHintGap;
    text_.draw(kCycleHint, origin + Vec2{centre, below}, s);
}

// A large panel with the hero's attributes and every item owned, in two columns.
void Hud::drawStatsPanel(World& world) {
    const PlayerStats& s = world.player().stats;
    gfx_.fillRect({0, 0, kScreenW, kScreenH}, color(ThemeColor::Dim));
    drawPanel(kStatsPanel);
    float left = kStatsPanel.x + 2 * kPad;
    text_.draw("Modifiers", {kScreenW / 2, kStatsTitleY}, uiLarge(color(ThemeColor::Title), Align::Center));

    const std::array<std::pair<const char*, std::string>, 8> rows{{
        {"Health", std::format("{}/{}", std::max(0, s.hp), s.maxHp)},
        {"Damage", std::format("{:.1f}", s.damage)},
        {"Attack speed", std::format("{:.1f}", s.fireRate)},
        {"Speed", std::format("{:.0f}", s.moveSpeed)},
        {"Level", std::to_string(s.level)},
        {"Coins", std::to_string(s.coins)},
        {"Kills", std::to_string(s.kills)},
        {"Time", clockText(s.time)},
    }};
    TextStyle label = uiSmall(color(ThemeColor::TextDim));
    TextStyle value = uiText(color(ThemeColor::Text), Align::Right);
    for (size_t i = 0; i < rows.size(); ++i) {
        float x = left + static_cast<float>(i % kStatsColumns) * kStatsColW;
        float y = kStatsRowY + static_cast<float>(i / kStatsColumns) * kStatsRowH;
        text_.draw(rows[i].first, {x, y + 1}, label);
        text_.draw(rows[i].second, {x + kStatsColW - 2 * kPad, y}, value);
    }

    text_.draw("Items", {left, kItemsHeadY}, uiText(color(ThemeColor::Accent)));
    TextStyle count = uiText(color(ThemeColor::Text), Align::Right);
    text_.draw("Tab / Esc: close", {kScreenW / 2, kStatsPanel.bottom() - 2 * kPad - 4},
               uiSmall(color(ThemeColor::TextDim), Align::Center));
    int owned = static_cast<int>(std::ranges::count_if(s.items, [](int n) { return n > 0; }));
    bool compact = owned > kItemRowsPerColumn * 2;
    int perColumn = compact ? kCompactRowsPerColumn : kItemRowsPerColumn;
    float rowH = compact ? kCompactRowH : kItemRowH;
    float colW = compact ? kCompactColW : kItemColW;
    float countRight = compact ? kCompactCountRight : kItemCountRight;
    int shown = 0;
    for (size_t i = 0; i < kItemCount && shown < perColumn * (compact ? kCompactColumns : 2); ++i) {
        int n = s.items[i];
        if (n <= 0) continue;
        auto id = static_cast<ItemId>(i);
        const ItemDef& def = itemDef(id);
        float alpha = id == ItemId::StolenFire && s.fireSpent ? kSpentAlpha : 1.f;
        float x = left + static_cast<float>(shown / perColumn) * colW;
        float y = kItemsTop + static_cast<float>(shown % perColumn) * rowH;
        drawIcon(SpriteId::Items, static_cast<int>(i), {x, y}, alpha);
        Color nameColor = itemClassColor(def.cls).faded(alpha);
        if (compact) {
            text_.draw(def.name, {x + kItemTextX, y + kCompactTextDrop}, uiSmall(nameColor));
            if (n > 1) text_.draw(std::format("x{}", n), {x + countRight, y + kCompactTextDrop}, count);
        } else {
            text_.draw(def.name, {x + kItemTextX, y}, uiText(nameColor));
            text_.draw(def.effect, {x + kItemTextX, y + kLineH}, uiSmall(color(ThemeColor::TextDim).faded(alpha)));
            if (n > 1) text_.draw(std::format("x{}", n), {x + countRight, y}, count);
        }
        ++shown;
    }
    if (shown == 0) text_.draw("None yet", {left, kItemsTop}, uiSmall(color(ThemeColor::TextDim)));
}

}  // namespace hh
