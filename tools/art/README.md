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
ambient hades 96 88 128
ambient ocean 110 130 150
ambient forest 120 130 110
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
  (shades are faded by the engine). `shot.orb` must be neutral white to grey: it is multiplied
  by a colour.

## Anchors

| Sprites | Anchor |
|---|---|
| Hero, Hermes | The ground point between the feet |
| Enemies, bosses | Centre of the body box (the collision box listed below) |
| `scylla.*` | Bottom centre: the waterline she rises through |
| `hydra.head` | Bottom centre: the base of the neck |
| Standing props | Bottom centre of the footprint |
| Floor props, tiles, UI, screens | Top left (0, 0) |
| Doors, decals, emblem, shots, effects, pickups, items | Centre (shots: centre of the bright core) |
| `fx.slash` | Left middle: the hero's centre, with the arc bulging right |

## The cast

Body is the collision box in pixels; the art is larger and overlaps it.

### Hero

A mortal Greek warrior out for revenge on Poseidon: short dark hair, red chiton, bronze greaves
and bracers, a short sword (xiphos) at the hip. About 22 px wide and 34 px tall inside 48x48 cells.

| Sprite | Frames |
|---|---|
| `hero.idle.{down,side,up}` | 2: breathing |
| `hero.walk.{down,side,up}` | 4: walk cycle |
| `hero.cast.{down,side,up}` | 2: wind-up, then hand thrust out with a white-gold spark (it must suit all three flame colours) |
| `hero.slash.{down,side,up}` | 2: sword drawn back, then swung through |
| `hero.kneel` | 1: on one knee, head bowed |
| `hero.dead` | 1: lying on the ground |
| `hero.itemget` | 1: facing down, both arms raised overhead |
| `npc.hermes` | 2: idle. Shopkeeper: winged hat and sandals, caduceus, traveller's cloak |

### Regular enemies

| Sprite | Body | What it is |
|---|---|---|
| `shade.float` 4, `shade.swoop` 2 | 18x24 | A shade of the dead: hooded, tattered, cold grey-violet, two points of light for eyes. Swoop: stretched forward, claws out |
| `shade.forest.*` | 18x24 | The same shade wound with ivy and moss, green-grey |
| `ker.fly` 4, `ker.lunge` 2 | 16x24 | A Ker, winged death-spirit: dark feathered wings, pale face, claws, ragged dark robe. Fly: wingbeat. Lunge: diving with claws forward |
| `spartos.pile` 1 | 24x8 | A heap of bones with a bronze helmet and round shield |
| `spartos.rise` 3, `spartos.walk` 4, `spartos.lunge` 1 | 16x26 | A Spartos, skeleton hoplite sown from dragon's teeth: crested bronze helmet, round shield, spear. Rise: climbing out of the ground. Lunge: spear thrust |
| `bird.fly` 4, `bird.dive` 1 | 20x18 | A Stymphalian bird: stout, dark, with a bronze beak and bronze-edged feathers. Dive: wings swept back |
| `nephele.idle` 2, `nephele.cast` 2 | 18x22 | A cloud nymph: pale figure whose lower body is a drift of cloud. Cast: arms raised around a bright orb |
| `tripod.roll` 4, `tripod.plant` 2, `tripod.exposed` 1 | 24x24 rolling, 36x36 planted | A tripod of Hephaestus: bronze cauldron on three wheeled legs with a glowing core. Roll: trundling along. Plant: legs splayed, bristling with bolts, core bright. Exposed: vents open, core dim and smoking |
| `urchin.*` | as tripod | The same creature in the Ocean: a sea urchin. Plant: spines fully out. Exposed: spines drawn in, soft body showing |
| `jelly.pulse` 4 | 20x26 | A glowing jellyfish; the bell contracts and opens |

### Bosses

| Sprite | Body | What it is |
|---|---|---|
| `cerberus.idle` 4, `.bark` 2, `.charge` 2, `.stunned` 2, `.howl` 1 | 60x60 | Three-headed black hound seen from the front, ember eyes. Bark: all jaws open. Charge: galloping, heads low. Stunned: slumped. Howl: heads raised |
| `scylla.idle` 2, `.attack` 2 | 60x80 | Sea-monster woman rising from the water, ringed with snapping heads on long necks. The frame's bottom edge is the waterline; the engine hides the frame from the bottom up while she sinks |
| `charybdis.spin` 4 | 60x60 | A whirlpool seen from above with a toothed maw at its centre, lying flat on the floor |
| `hydra.body` 2 | 110x60 | The coiled body with a broad hump along the top where the necks join. No heads |
| `hydra.head` 3 | - | A neck rising straight up to a serpent head: idle, mouth open spitting, severed stump at half height. The engine draws up to seven, fanned out and rotated about the base, along the body's hump about 30 px above the body anchor |
| `poseidon.idle` 2, `.cast` 2, `.storm` 1 | 56x80 | Towering bearded sea god with crown and trident, robes ending in swirling water. Cast: trident thrust forward. Storm: trident raised overhead |

### Shots and effects

| Sprite | What it is |
|---|---|
| `shot.phlegethon`, `shot.lethe`, `shot.acheron` 4 each | Flame bolts flying right, bright core at the right, tail to the left: orange fire, blue-white frost, magenta soul-fire |
| `shot.orb` 2 | Neutral orb, tinted by the engine |
| `shot.spike` 1 | Small spike or caltrop, drawn spinning |
| `shot.feather` 1 | Bronze feather dart pointing right |
| `fx.shadow` 1 | Ground shadow, stretched to fit each creature |
| `fx.portal` 8 | Swirling gateway |
| `fx.light` 1 | White radial light, opaque centre to transparent edge in a few hard steps |
| `fx.slash` 3 | Sword swoosh: thin, full, fading |

### Pickups, items and interface

- `pickup.heart` 2 (pulse), `pickup.coin` 4 (a spinning obol), `pickup.base` 1 (stone slab an item sits on).
- `items` 21 frames in `ItemId` order: Minor Health Potion, Major Health Potion, Draught of the
  Fates, Minor Constitution, Constitution, Major Constitution, Sandals of Hermes, Ember of Power,
  Blaze of Power, Kindling Trinket, Kindling Charm, Twin Flames, Piercing Embers, Aegis, Ichor,
  Wings of Icarus, Touch of Midas, Edge of Ares, Breath of Boreas, Forge of Hephaestus, Water of
  the Styx. Health potions red, constitution green, relics each distinct.
- `ui.panel` 24x24 nine-slice with 8 px borders. `ui.bar` 24x10 frame with 8 px end caps and a
  see-through interior; the engine draws the fill underneath.
- `ui.flames` 3 frames in `FireType` order (Phlegethon, Lethe, Acheron). `ui.select` 20x20
  frame drawn around the chosen flame. `ui.heart`, `ui.coin` 10x10. `ui.cursor` 8x8 pointing right.
- `screen.title`: illustration with the title "Hell or Highwater" lettered in the upper half;
  keep y 270..384 calm for the menu. `screen.dead`, `screen.victory`: backdrops without text;
  keep y 110..270 calm for the summary.

### Props

Standing props list the footprint (collision box on the ground) their base must cover; the
anchor is the bottom centre of that box.

| Sprite | Footprint | What it is |
|---|---|---|
| `prop.statue` 4 (by area) | 38x24 | Hades: a winged Fury. Ocean: a sunken, coral-crusted column. Forest: an overgrown herm. Olympus: a marble Nike |
| `prop.chest` 2 | 58x32 | Great chest, closed and open |
| `prop.chest.small` 2 | 29x18 | Small coffer, closed and open |
| `prop.bush` 1 | 69x40 | Dense thicket |
| `prop.pine` 1 | 33x22 | Cypress or stone pine; the crown overhangs the footprint |
| `prop.rock` 4 (by area) | 32x22 | Boulder |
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
(`hades`, `ocean`, `forest`, `olympus`) provides:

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

- Hades: charcoal and violet stone, oxblood, embers. Emblem: the three-headed hound.
- Ocean: a flooded sea cave and sunken temple; wet teal stone, shells, coral. Emblem: a whirlpool.
- Forest: packed earth and grass among overgrown ruins; walls are thicket and mossy stone.
  Emblem: a coiled serpent.
- Olympus: white and gold marble, cloud, meander trim. Emblem: trident and crown.

## Adding a theme

Copy the structure of an existing theme package, replace `palette.py`, redraw the sprites, and
run `build.py` then `check.py`. The game lists every folder in `resources/themes` under
Style in the title and pause menus. While a theme is unfinished, set `HH_THEMES_DIR` to a scratch
folder so the scripts write there and the game does not offer it.
