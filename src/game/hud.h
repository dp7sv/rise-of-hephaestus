#pragma once

#include <deque>
#include <string>

#include "core/gfx.h"
#include "core/text.h"
#include "game/theme.h"

namespace hh {

class World;

// Text styles shared by the interface: the pixel font at 8 and 16, and the small mono font.
TextStyle uiText(Color color, Align align = Align::Left);
TextStyle uiLarge(Color color, Align align = Align::Left);
TextStyle uiSmall(Color color, Align align = Align::Left);

// Everything drawn over the world: bars, minimap, speech, banners and panels.
class Hud {
public:
    Hud(Gfx& gfx, TextRenderer& text, const Theme& theme) : gfx_(gfx), text_(text), theme_(theme) {}

    // Clears speech and banners for a new run.
    void reset();
    // Queues a line of the hero's speech.
    void say(std::string line);
    // Shows a large title for a few seconds.
    void banner(std::string title, std::string subtitle = {});
    void update(float dt);
    // Draws the in-game overlay. The stats panel and full map are optional layers.
    void draw(World& world, bool showStats, bool showMap);

private:
    void drawBars(World& world);
    void drawFlames(World& world);
    void drawMinimap(World& world, Rect area, float cellW, float cellH, bool legend);
    void drawBossBar(World& world);
    void drawSpeech(bool top);
    void drawBanner();
    void drawPickupPrompt(World& world);
    void drawControlHints(World& world);
    void drawStatsPanel(World& world);
    void drawFullMap(World& world);
    void drawPanel(Rect r, float alpha = 1);
    void drawBar(Rect r, float fill, Color fillColor, float trail = -1, Color trailColor = {});
    void drawIcon(SpriteId id, int frame, Vec2 topLeft, float alpha = 1);
    float cornerOpacity(World& world, Rect panel, int slot);
    Color color(ThemeColor c) const { return theme_.color(c); }

    Gfx& gfx_;
    TextRenderer& text_;
    const Theme& theme_;
    std::deque<std::string> lines_;
    float lineTimer_ = 0;
    std::string bannerTitle_, bannerSubtitle_;
    float bannerTimer_ = 0;
    float time_ = 0;
    float bossTrail_ = -1;
    float cornerFade_[3] = {1, 1, 1};
    float sinceDraw_ = 0;
    float drawDt_ = 0;
};

}  // namespace hh
