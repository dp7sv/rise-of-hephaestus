# Art pipeline

All art is drawn by Python scripts (Pillow only) and written to `resources/themes/<theme>/`.
The game never runs these scripts; the generated PNG and atlas files are checked in.

```
python3 tools/art/build.py <theme>          # regenerate a theme
python3 tools/art/check.py <theme>          # verify it against src/game/sprites.def
python3 tools/art/preview.py <theme> out.png [name-prefix]   # labelled contact sheet at 3x
```

## Layout

- `hhart/` shared helpers: ASCII-grid sprites, palettes, atlas writer, sprite list parser.
- `<theme>/` one package per theme. `build.py` imports every module in it that has a
  `build(out_dir)` function. `palette.py` holds the theme's only colours.
- `samples/` the three style mock-ups the themes grew from.

## What a theme is

A folder `resources/themes/<theme>/` with:

- `theme.cfg`
- any number of `*.png` sheets, each with a `*.atlas` text file beside it

### Atlas files

One sprite per line; `#` starts a comment.

```
# name           image      x  y   w  h  ax ay frames fps
hero.walk.down   hero.png   0  96  48 48 24 40 4      8
```

Frames run left to right from (x, y), each w x h pixels. (ax, ay) is the anchor inside a frame.
`fps` is the playback rate for looping animations and 0 for stills and variant sets.
`src/game/sprites.def` lists every name with its required frame count and nominal size and
anchor. A theme may use other sizes and anchors, but must provide at least the listed frames.

### theme.cfg

```
title Dark Mythic
lighting 1
ambient sea 110 130 150
ambient lemnos 96 88 128
ambient etna 128 88 76
ambient road 120 130 110
ambient olympus 200 200 215
color text 236 228 210
```

`lighting 1` darkens each room to its ambient colour and lets fire, doors and shots light it.
`backing r g b [a]` (optional) draws that colour 1 px around attack warning lines and rings, for
themes with light floors.
Colour names: text, textDim, title, accent, panelFill, health, healthBack, xp, boss, bossTrail,
coin, mapRoom, mapCurrent, mapUnseen, mapLink, dim. A fourth number sets alpha.

## Rules for every theme

- The screen is 512x384, drawn with nearest-neighbour scaling. One screen pixel is one art pixel.
- Light comes from the top left. Side views face right; the game mirrors them.
- Characters need a readable silhouette at 1x against their area's floor.
- No text in sprites except the lettering on the title screen.
- Everything is original design.
- The engine tints, fades and flashes sprites, so do not bake in hit flashes or transparency
  (wisps are faded by the engine). `shot.orb` must be neutral white to grey: it is multiplied
  by a colour.

## Anchors

| Sprites | Anchor |
|---|---|
| Hero, Hermes | The ground point between the feet |
| Enemies, bosses | Centre of the body box (the collision box listed below) |
| `ketos.*` | Bottom centre: the waterline it rises through |
| `typhon.head` | Bottom centre: the base of the neck |
| Standing props | Bottom centre of the footprint |
| Floor props, tiles, UI, screens | Top left (0, 0) |
| Doors, decals, emblem, shots, effects, pickups, items | Centre (shots: centre of the bright core) |
| `fx.slash` | Left middle: the hero's centre, with the arc bulging right |

## The cast

Body is the collision box in pixels; the art is larger and overlaps it.

### Hero

Hephaestus, the smith god: broad shoulders and strong arms, a lame leg, short dark beard, a leather
apron over a smith's tunic, a hammer in place of a sword. He throws fire from his hand, and his dash
is a short flight on his winged chair. About 22 px wide and 34 px tall inside 48x48 cells.

| Sprite | Frames |
|---|---|
| `hero.idle.{down,side,up}` | 2: breathing |
| `hero.walk.{down,side,up}` | 4: walk cycle, favouring the lame leg |
| `hero.cast.{down,side,up}` | 2: wind-up, then hand thrust out with a white-gold spark (it must suit all three flame colours) |
| `hero.slash.{down,side,up}` | 2: hammer drawn back, then swung through |
| `hero.dash.{down,side,up}` | 2: seated on the winged chair, wings spread, then swept back |
| `hero.kneel` | 1: on one knee, head bowed |
| `hero.dead` | 1: lying on the ground |
| `hero.itemget` | 1: facing down, both arms raised overhead |
| `npc.hermes` | 2: idle. Shopkeeper: winged hat and sandals, caduceus, traveller's cloak |

### Regular enemies

| Sprite | Body | What it is |
|---|---|---|
| `wisp.float` 4, `wisp.swoop` 2 | 18x24 | A wisp, a forge spirit: a flickering hooded flame with two bright eyes. Swoop: stretched forward, licking out |
| `gadfly.fly` 4, `gadfly.lunge` 2 | 16x24 | Hera's gadfly: a fat stinging fly the size of a dog, glassy wings, barbed tail. Fly: wingbeat. Lunge: diving sting first |
| `spartos.pile` 1 | 24x8 | A heap of bones with a bronze helmet and round shield |
| `spartos.rise` 3, `spartos.walk` 4, `spartos.lunge` 1 | 16x26 | A Spartos, sown man of Ares: skeleton hoplite with crested bronze helmet, round shield, spear. Rise: climbing out of the ground. Lunge: spear thrust |
| `automaton.pile` 1, `.rise` 3, `.walk` 4, `.lunge` 1 | as spartos | A bronze automaton from the forge: a heap of scrap plates and gears that clanks together, walks stiffly and lunges with a blade arm |
| `bird.fly` 4, `bird.dive` 1 | 20x18 | A bird of Ares: stout, dark, with a bronze beak and bronze-edged feathers. Dive: wings swept back |
| `nephele.idle` 2, `nephele.cast` 2 | 18x22 | A cloud nymph: pale figure whose lower body is a drift of cloud. Cast: arms raised around a bright orb |
| `tripod.roll` 4, `tripod.plant` 2, `tripod.exposed` 1 | 24x24 rolling, 36x36 planted | A bronze tripod: cauldron on three wheeled legs with a glowing core. Roll: trundling along. Plant: legs splayed, bristling with bolts, core bright. Exposed: vents open, core dim and smoking |
| `urchin.*` | as tripod | The same creature in the Sea Cave: a sea urchin. Plant: spines fully out. Exposed: spines drawn in, soft body showing |
| `jelly.pulse` 4 | 20x26 | A glowing jellyfish; the bell contracts and opens |
| `crab.walk` 4 | 26x16 | A low, armoured sea crab, side view facing right, wide shell and two big claws; walk: legs scuttling sideways |
| `crab.snap` 2 | 26x16 | The crab attacking: claws raised high and open (warning), then claws snapped shut forward |
| `bull.walk` 4, `bull.charge` 2, `bull.breath` 2 | 28x22 | A bronze bull with glowing seams, side view facing right. Walk: plodding and pawing. Charge: head down, galloping. Breath: braced, jaws open, fire in the throat |

### Bosses

| Sprite | Body | What it is |
|---|---|---|
| `ketos.idle` 2, `.attack` 2 | 60x80 | Ketos, a sea monster rising from the water: long jaws, finned crest, coils. The frame's bottom edge is the waterline; the engine hides the frame from the bottom up while it sinks |
| `whirlpool.spin` 4 | 60x60 | A whirlpool seen from above with a toothed maw at its centre, lying flat on the floor |
| `talos.idle` 4, `.throw` 2, `.charge` 2, `.stunned` 2, `.call` 1 | 60x60 | Talos, the bronze giant, seen from the front, with a single glowing vein down to the heel. Throw: hurling molten bronze. Charge: running head down. Stunned: slumped on one knee, heel showing. Call: arm raised, summoning automatons |
| `typhon.body` 2 | 110x60 | Typhon's coiled body with a broad hump along the top where the necks join. No heads |
| `typhon.head` 3 | - | A neck rising straight up to a serpent head: idle, mouth open spitting, severed stump at half height. The engine draws up to seven, fanned out and rotated about the base, along the body's hump about 30 px above the body anchor |
| `ares.idle` 2, `.walk` 4, `.thrust` 2, `.rush` 2, `.throw` 2, `.stunned` 2 | 48x76 | Ares on foot: crested helmet, round shield, spear, red cloak. Thrust: spear drawn back, then driven forward. Rush: crouched behind the shield. Throw: arm back, then spear released. Stunned: off balance, shield down |
| `hera.idle` 2, `.cast` 2, `.storm` 1 | 56x80 | Hera bound to a golden throne, crowned, with a sceptre; she never stands. Cast: sceptre thrust forward. Storm: sceptre raised overhead |

### Shots and effects

| Sprite | What it is |
|---|---|
| `shot.forge`, `shot.quench`, `shot.temper` 4 each | Flame bolts flying right, bright core at the right, tail to the left: orange forge fire, blue-white quench, magenta temper |
| `shot.orb` 2 | Neutral orb, tinted by the engine |
| `shot.spike` 1 | Small spike or caltrop, drawn spinning |
| `shot.feather` 1 | Bronze dart pointing right; also Ares's thrown spears |
| `fx.shadow` 1 | Ground shadow, stretched to fit each creature |
| `fx.portal` 8 | Swirling gateway |
| `fx.light` 1 | White radial light, opaque centre to transparent edge in a few hard steps |
| `fx.slash` 3 | Hammer swoosh: thin, full, fading |

### Pickups, items and interface

- `pickup.heart` 2 (pulse), `pickup.coin` 4 (a spinning obol), `pickup.base` 1 (stone slab an item sits on).
- `items` 33 frames in `ItemId` order: Minor Health Potion, Major Health Potion, Draught of the
  Fates, Minor Constitution, Constitution, Major Constitution, Sandals of Hermes, Ember of Power,
  Blaze of Power, Kindling Trinket, Kindling Charm, Twin Flames, Piercing Embers, Aegis, Ichor,
  Wings of Icarus, Touch of Midas, Maul of Brontes, Breath of Boreas, Great Bellows, Water of
  the Styx, then (frames 21 to 32) Smith's Tongs, Brine Trough, Golden Net, Polished Bronze,
  Adamant Anvil, Lodestone, Thread of Ariadne, Stolen Fire, Necklace of Harmonia, Whetstone,
  Ambrosia, Charon's Obol. Health potions red, constitution green, relics each distinct.
  - Smith's Tongs: long iron tongs gripping a glowing bar.
  - Brine Trough: a wooden trough of sea water giving off steam.
  - Golden Net: a fine net of gold links, gathered in a bundle.
  - Polished Bronze: a round mirror-bright bronze disc with a glint.
  - Adamant Anvil: a small dark anvil with a pale, diamond-hard face.
  - Lodestone: a dark rock with iron filings clinging to it.
  - Thread of Ariadne: a ball of red thread with a loose end.
  - Stolen Fire: a fennel stalk with an ember glowing at its tip.
  - Necklace of Harmonia: a gold necklace with a dark, baleful gem.
  - Whetstone: a grey sharpening stone with a bright scratch along it.
  - Ambrosia: a golden honeyed cake or a small gold dish of it, glowing.
  - Charon's Obol: a worn silver coin, darker than the pickup obol.
- `ui.panel` 24x24 nine-slice with 8 px borders. `ui.bar` 24x10 frame with 8 px end caps and a
  see-through interior; the engine draws the fill underneath.
- `ui.flames` 3 frames in `FireType` order (Forge, Quench, Temper). `ui.select` 20x20
  frame drawn around the chosen flame. `ui.heart`, `ui.coin` 10x10. `ui.cursor` 8x8 pointing right.
- `screen.title`: illustration with the title "The Rise of Hephaestus" lettered in the upper half;
  keep y 270..384 calm for the menu. `screen.dead`, `screen.victory`: backdrops without text;
  keep y 110..270 calm for the summary.

### Props

Standing props list the footprint (collision box on the ground) their base must cover; the
anchor is the bottom centre of that box.

| Sprite | Footprint | What it is |
|---|---|---|
| `prop.statue` 5 (by area) | 38x24 | Sea Cave: a sunken, coral-crusted column. Lemnos: one of Hephaestus' golden handmaidens. Etna: a rough-hewn Cyclops leaning on a sledge. Road: a vine-wound herm. Olympus: a marble Nike |
| `prop.chest` 2 | 58x32 | Great chest, closed and open |
| `prop.chest.small` 2 | 29x18 | Small coffer, closed and open |
| `prop.bush` 1 | 69x40 | Dense thicket |
| `prop.pine` 1 | 33x22 | Cypress or stone pine; the crown overhangs the footprint |
| `prop.rock` 5 (by area) | 32x22 | Boulder |
| `prop.trunk` 1 | 19x19 | Olive stump |
| `prop.brazier` 4 (animation) | 22x15 | Bronze brazier on a fluted column, burning |

Floor props fill a fixed box; the hazard is only the listed rectangle, so the dangerous surface
should match it and the rim should lie outside it.

| Sprite | Box | Hazard rectangle (x0..x1, y0..y1) |
|---|---|---|
| `prop.lava.tiny` 3 | 64x64 | 13..51, 13..48 |
| `prop.lava.small` 3 | 96x96 | 15..81, 13..77 |
| `prop.lava.medium` 3 | 128x128 | 17..111, 14..109 |
| `prop.lava.large` 3 | 160x160 | a ring 16..144, 13..134 around a safe island 51..109, 45..102 |
| `prop.water` 3 | 96x96 | 15..81, 13..77 |
| `prop.pit` 1 | 83x81 | 12..71, 16..66 |

### Area tiles

Rooms are 32x24 tiles of 16 px with walls one tile thick; the boss room is 64x48. Each area
(`sea`, `lemnos`, `etna`, `road`, `olympus`) provides:

| Sprite | What it is |
|---|---|
| `<area>.floor` 8 | Frames 0..3 plain, 4..7 rarer detail. Any frame must tile against any other |
| `<area>.wall.north` 6 | Front face of the top wall. 0..3 plain, 4..5 decorated. Tiles sideways in any order |
| `<area>.wall.south` 3, `<area>.wall.west` 3 | Wall tops seen from above. East is west mirrored |
| `<area>.wall.corner` 4 | NW, NE, SW, SE |
| `<area>.wall.torch` 4 | Animated sconce drawn over a north wall tile |
| `<area>.door.north`, `.south` 2 | 80x16, opaque, replacing the wall under it. Frame 0 open, frame 1 shut |
| `<area>.door.west` 2 | 16x80. East is west mirrored |
| `<area>.decal` 6 | 32x32 floor details on a transparent background |
| `<area>.emblem` 1 | 160x160 floor mosaic for the boss room, kept subtle |

- Sea Cave: the sea cave of Thetis and a sunken temple; wet teal stone, shells, coral, a warm forge
  glow. Emblem: a whirlpool.
- Lemnos: the smithy island; soot-dark stone, bronze fittings, anvils and embers. Emblem: an anvil
  and hammer.
- Etna: the forge inside the volcano; black basalt, cracked with lava, ash. Emblem: Typhon's coils.
- Road: packed earth and vines among roadside ruins; walls are vine-hung stone. Emblem: a thyrsus
  crossed with a wine cup in a ring of vine and ivy.
- Olympus: white and gold marble, cloud, meander trim. Emblem: a throne under a crown, bordered
  with peacock feathers.

## Adding a theme

Copy the structure of an existing theme package, replace `palette.py`, redraw the sprites, and
run `build.py` then `check.py`. The game lists every folder in `resources/themes` under
Style in the title and pause menus. While a theme is unfinished, set `HH_THEMES_DIR` to a scratch
folder so the scripts write there and the game does not offer it.
