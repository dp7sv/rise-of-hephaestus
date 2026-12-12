#include "core/music.h"

namespace hh {

namespace {

using enum Instrument;

// The main theme: a rising fifth that sighs back down. Title states it in Aeolian, Olympus
// in Lydian, the final boss in Phrygian dominant and the victory in Ionian.
constexpr const char* kMotif =
    "1:2 5:3 6 5:2  4 3 2 3 1:4  3:2 4 5 6:2 5 4  5:2 4 3 2:4 "
    "1:2 5:3 6 5:2  4 3 2 3 1:2 5,:2  6,:2 7, 1 2:2 3 2  1:6 .:2";

constexpr const char* kArpI = "1 5 1' 3' 5' 3' 1' 5";
constexpr const char* kDrone15 = "[1 5]:16";

// Chord arpeggios over i iv VI v i iv VI i (I IV vi V ... in a major mode).
constexpr const char* kArpCadence =
    "1 5 1' 3' 5' 3' 1' 5  4, 1 4 6 1' 6 4 1  6, 3 6 1' 3' 1' 6 3  5, 2 5 7 2' 7 5 2 "
    "1 5 1' 3' 5' 3' 1' 5  4, 1 4 6 1' 6 4 1  6, 3 6 1' 3' 1' 6 3  1 5 1' 3' 5' 3' 1' 5";

// --- Title: A Aeolian, slow and mournful.
constexpr const char* kTitleArpIntro = "1 5 1' 3' 5' 3' 1' 5  6, 3 6 1' 3' 1' 6 3";
constexpr const char* kTitleArpB =
    "3 7 3' 5' 7' 5' 3' 7  7, 4 7 2' 4' 2' 7 4  4, 1 4 6 1' 6 4 1  5, 2 5 7 2' 7 5 2 "
    "6, 3 6 1' 3' 1' 6 3  3 7 3' 5' 7' 5' 3' 7  4, 1 4 6 1' 6 4 1  5, 2 5 #7 2' #7 5 2";
constexpr const char* kTitleMelB =
    "3:3 2 1:2 7,:2  2:4 7,:4  1:3 7, 6,:2 4,:2  5,:6 .:2 "
    "6,:3 1 3:2 1:2  5:4 3:4  4:3 3 2:2 1:2  2:4 #7,:4";
constexpr const char* kTitlePadB =
    "[3 5 7]:8 [7, 2 4]:8 [4 6 1']:8 [5 7 2']:8 [6, 1 3]:8 [3 5 7]:8 [4 6 1']:8 [5 #7 2']:8";
constexpr const char* kTitleHalf = "1:4 5:4 4,:4 1:4 6,:4 3:4 1:8";
constexpr const char* kTitlePadEnd = "[1 3 5]:8 [4 6 1']:8 [6, 1 3]:8 [1 3 5]:8";
constexpr const char* kTitleMotifEnd = "1:2 5:3 6 5:2  4 3 2 3 1:4  6,:2 7, 1 2:2 3 2  1:8";

constexpr SectionDef kTitleSections[] = {
    {2, 0, {{{}, {kTitleArpIntro}, {kDrone15}, {}, {}, {}}}},
    {8, 0, {{{kMotif}, {kArpCadence}, {kDrone15}, {}, {}, {}}}},
    {8, 0, {{{kTitleMelB}, {kTitleArpB}, {kDrone15}, {kTitlePadB}, {}, {"?D:16"}}}},
    {4, 0, {{{}, {kTitleHalf}, {kDrone15}, {kTitlePadEnd}, {kTitleMotifEnd}, {}}}},
    {2, 0, {{{}, {kArpI}, {kDrone15}, {}, {}, {}}}},
};

// --- Hades: E Phrygian, sparse, a low drone and a distant drum.
constexpr const char* kHadesOst = "1:3 2:3 1:2 .:4 5,:2 1:2";
constexpr const char* kHadesDrum = "D:6 ?T ?T .:8";
constexpr const char* kHadesMel =
    "5:4 6:2 5:2  4:3 3 2:4  3:2 4:2 5:4  .:8  1':4 7:2 6:2  5:3 6 5:4  4:2 3:2 2:2 3:2  1:8";
constexpr const char* kHadesOstB = "1:2 b5,:2 .:4 2:2 1:2 .:4";
constexpr const char* kHadesPad = "[1 3 b5]:16 [2 4 6]:16";
constexpr const char* kHadesBell = ".:8 ?1':8 .:8 ?b5:8";

constexpr SectionDef kHadesSections[] = {
    {4, 0, {{{}, {kHadesOst}, {kDrone15}, {}, {kHadesDrum}, {}}}},
    {8, 0, {{{kHadesMel}, {kHadesOst}, {kDrone15}, {}, {kHadesDrum}, {}}}},
    {4, 0, {{{}, {kHadesOstB}, {"[1 b5]:32"}, {kHadesPad}, {kHadesDrum}, {kHadesBell}}}},
    {2, 0, {{{}, {}, {kDrone15}, {}, {"D:16"}, {}}}},
};

// --- Ocean: D Dorian in a rolling 6/8 of lyre arpeggios.
constexpr const char* kOceanArpIntro = "1 5 1' 3' 1' 5  1 5 1' 3' 1' 5  4, 1 4 6 4 1  4, 1 4 6 4 1";
constexpr const char* kOceanArpA =
    "1 5 1' 3' 1' 5  1 5 1' 3' 1' 5  1 5 1' 3' 1' 5  5, 2 5 7 5 2 "
    "4, 1 4 6 4 1  1 5 1' 3' 1' 5  7, 4 7 2' 7 4  1 5 1' 3' 1' 5";
constexpr const char* kOceanArpB =
    "3 7 3' 5' 3' 7  4, 1 4 6 4 1  5, 2 5 7 5 2  7, 4 7 2' 7 4 "
    "3 7 3' 5' 3' 7  7, 4 7 2' 7 4  4, 1 4 6 4 1  5, 2 5 7 5 2";
constexpr const char* kOceanMelA = "5:3 6:2 5  4:2 3 2:3  1:2 2 3:2 4  5:6  6:3 7:2 6  5:2 4 3:3  2:2 3 4:2 2  1:6";
constexpr const char* kOceanMelB =
    "3':3 2':2 1'  7:3 6:3  5:2 6 7:2 1'  2':6  3':3 4':2 3'  2':2 1' 7:3  6:2 7 1':2 6  5:6";
constexpr const char* kOceanCounter = "3:12 2:12 1:12 2:6 1:6";
constexpr const char* kOceanPadIntro = "[1 3 5]:12 [4 6 1']:12";
constexpr const char* kOceanPadA = "[1 3 5]:18 [5, 7, 2]:6 [4 6 1']:6 [1 3 5]:6 [7, 2 4]:6 [1 3 5]:6";
constexpr const char* kOceanPadB =
    "[3 5 7]:6 [4 6 1']:6 [5 7 2']:6 [7, 2 4]:6 [3 5 7]:6 [7, 2 4]:6 [4 6 1']:6 [5 7 2']:6";
constexpr const char* kOceanDrone = "[1 5]:12";
constexpr const char* kOceanDrumIntro = "?S:6 ?S:3 ?S:3";
constexpr const char* kOceanDrumA = "D:2 ?S ?S:2 ?S  ?T:2 ?S ?S:2 ?S";
constexpr const char* kOceanDrumB = "D:3 ?T:3 ?D:2 ?T ?T:3";

constexpr SectionDef kOceanSections[] = {
    {4, 0, {{{kOceanArpIntro}, {}, {}, {kOceanPadIntro}, {kOceanDrone}, {kOceanDrumIntro}}}},
    {8, 0, {{{kOceanArpA}, {}, {kOceanMelA}, {kOceanPadA}, {kOceanDrone}, {kOceanDrumA}}}},
    {8, 0, {{{kOceanArpB}, {kOceanMelB}, {}, {kOceanPadB}, {kOceanDrone}, {kOceanDrumB}}}},
    {8, 0, {{{kOceanArpA}, {kOceanMelA}, {kOceanCounter}, {kOceanPadA}, {kOceanDrone}, {kOceanDrumB}}}},
    {4, 0, {{{kOceanArpIntro}, {}, {}, {kOceanPadIntro}, {kOceanDrone}, {}}}},
};

// --- Forest: G Mixolydian, lighter, with a borrowed flat sixth for unease.
constexpr const char* kForestOstIntro = "1 . 5 1' 3' . 5 .  7, . 4 7 2' . 4 .";
constexpr const char* kForestOst =
    "1 . 5 1' 3' . 5 .  1 . 5 1' 3' . 5 .  7, . 4 7 2' . 4 .  1 . 5 1' 3' . 5 . "
    "4, . 1 4 6 . 1 .  1 . 5 1' 3' . 5 .  7, . 4 7 2' . 4 .  1 . 5 1' 3' . 5 .";
constexpr const char* kForestMelA =
    "5 6 5 4 3:2 1:2  2 3 4 2 5:4  5 6 7 6 5 4 3 4  5:6 .:2 "
    "1' 7 6 5 6:2 4:2  5 4 3 2 3:4  4 3 2 1 7, 1 2 7,  1:6 .:2";
constexpr const char* kForestMelB =
    "5:3 b6 5:4  4:3 b3 1:4  1':3 7 6:2 5:2  5:6 .:2 "
    "1':3 7 b6:2 5:2  b3:3 4 b6:4  4 3 4 5 6 5 4 3  2:8";
constexpr const char* kForestPadB = "[1 3 5]:8 [b6, 1 b3]:8 [4 6 1']:8 [5 7 2']:8";
constexpr const char* kForestCounter = ".:4 5:2 3:2 .:4 4:2 2:2 .:4 5:2 3:2 .:4 1:4";
constexpr const char* kForestDrumIntro = "?D . ?T . ?K . ?T .";
constexpr const char* kForestDrumA = "D . T ?T K . T ?K";
constexpr const char* kForestDrumB = "?D:4 .:2 ?K ?K";

constexpr SectionDef kForestSections[] = {
    {2, 0, {{{}, {kForestOstIntro}, {kDrone15}, {}, {kForestDrumIntro}, {}}}},
    {8, 0, {{{kForestMelA}, {kForestOst}, {kDrone15}, {}, {kForestDrumA}, {}}}},
    {8, 0, {{{kForestMelB}, {}, {kDrone15}, {kForestPadB}, {kForestDrumB}, {}}}},
    {8, 0, {{{kForestMelA}, {kForestOst}, {kDrone15}, {}, {kForestDrumA}, {kForestCounter}}}},
    {4, 0, {{{}, {kForestOstIntro}, {kDrone15}, {}, {kForestDrumIntro}, {}}}},
};

// --- Olympus: D Lydian, the theme returns on horns over wide chords.
constexpr const char* kOlyArpA =
    "1 5 1' 3' 5' 3' 1' 5  2 6 2' 4' 6' 4' 2' 6  6, 3 6 1' 3' 1' 6 3  5, 2 5 7 2' 7 5 2 "
    "1 5 1' 3' 5' 3' 1' 5  2 6 2' 4' 6' 4' 2' 6  6, 3 6 1' 3' 1' 6 3  1 5 1' 3' 5' 3' 1' 5";
constexpr const char* kOlyArpB =
    "6, 3 6 1' 3' 1' 6 3  5, 2 5 7 2' 7 5 2  2 6 2' 4' 6' 4' 2' 6  1 5 1' 3' 5' 3' 1' 5 "
    "6, 3 6 1' 3' 1' 6 3  5, 2 5 7 2' 7 5 2  2 6 2' 4' 6' 4' 2' 6  5, 2 5 7 2' 7 5 2";
constexpr const char* kOlyPadA =
    "[1 3 5]:8 [2 4 6]:8 [6, 1 3]:8 [5, 7, 2]:8 [1 3 5]:8 [2 4 6]:8 [6, 1 3]:8 [1 3 5]:8";
constexpr const char* kOlyPadB =
    "[6, 1 3]:8 [5, 7, 2]:8 [2 4 6]:8 [1 3 5]:8 [6, 1 3]:8 [5, 7, 2]:8 [2 4 6]:8 [5, 7, 2]:8";
constexpr const char* kOlyHornB = "3:8 2:8 2:8 1:8 3:8 2:8 4:8 5,:8";
constexpr const char* kOlyBellA = "?5':16 ?4':16 ?3':16 ?1':16";
constexpr const char* kOlyBellB =
    "3':3 2' 1':2 6:2  7:4 5:4  6:3 5 4:2 2:2  1':6 .:2 "
    "3':3 4' 5':2 3':2  2':4 7:4  6:3 7 1':2 2':2  2':4 5:4";
constexpr const char* kOlyRoll = "?D ?D ?D ?D ?D ?D ?D ?D D ?D D ?D D D D D";
constexpr const char* kOlyDrumA = "R:4 ?T ?T D:2 ?T:2 ?T:2 R:2 ?T ?T";
constexpr const char* kOlyDrumB = "?D:8 ?T:4 ?T:4";
constexpr const char* kOlyDrumPeak = "R:2 T T D:2 T T R:2 T K D T T T";
constexpr const char* kOlyDrone = "[1 5]:16";

constexpr SectionDef kOlympusSections[] = {
    {2, 0, {{{}, {}, {"[1 3 5]:16"}, {"?5':8 ?3':8"}, {kOlyRoll}, {kOlyDrone}}}},
    {8, 0, {{{kMotif}, {kOlyArpA}, {kOlyPadA}, {kOlyBellA}, {kOlyDrumA}, {kOlyDrone}}}},
    {8, 0, {{{kOlyHornB}, {kOlyArpB}, {kOlyPadB}, {kOlyBellB}, {kOlyDrumB}, {kOlyDrone}}}},
    {4, 0, {{{kMotif}, {kOlyArpA}, {kOlyPadA}, {kOlyBellA}, {kOlyDrumPeak}, {kOlyDrone}}}},
    {2, 0, {{{}, {}, {"[1 3 5]:16"}, {"?1':4 ?5:4 ?3:4 ?2:4"}, {"R:16"}, {kOlyDrone}}}},
};

// --- Boss: E Phrygian dominant, driving sixteenth-note drums.
constexpr const char* kBossDrumIntro = "R:4 R:4 R:4 R:2 T T  R:4 R:4 R:2 R:2 T T T T";
constexpr const char* kBossDrum = "!D . T ?K D . T ?K !D D T ?K D . !T T";
constexpr const char* kBossDrumHalf = "R:8 ?T:4 ?T:4";
constexpr const char* kBossFill = "!D . T K D . T K !D D T K D . T T  !R . T T R . T T R R T T R T T T";
constexpr const char* kBossOst = "1:2 1 2 1:2 1 3 2:2 1 2 1 7,:2 1";
constexpr const char* kBossRiffA = "5:2 6 5 4 3:3 2:2 1:4 .:2  1 2 3 4 5:2 6:2 5 4 3 2 1:4";
constexpr const char* kBossRiffB = "1':3 7 6:2 5:2 6 5 4 3 2:4  3:2 2 1 7,:2 1:2 2:4 1:4";
constexpr const char* kBossSlow = "5:16 6:8 5:8 4:16 3:16 2:16 3:8 2:8 1:32";
constexpr const char* kBossStabs = "[1 3 5]:2 .:6 [1 3 5]:2 .:2 [2 4 6]:4  [1 3 5]:2 .:14";
constexpr const char* kBossPad = "[1 3 5]:32 [2 4 6]:32";

constexpr SectionDef kBossSections[] = {
    {4, 0, {{{}, {}, {kDrone15}, {}, {kBossDrumIntro}, {}}}},
    {8, 0, {{{}, {kBossOst}, {kDrone15}, {}, {kBossDrum}, {}}}},
    {8, 0, {{{kBossRiffA}, {kBossOst}, {kDrone15}, {kBossStabs}, {kBossDrum}, {}}}},
    {8, 3, {{{kBossRiffB}, {kBossOst}, {kDrone15}, {}, {kBossDrum}, {kBossPad}}}},
    {8, 0, {{{kBossSlow}, {kBossOst}, {kDrone15}, {}, {kBossDrumHalf}, {kBossPad}}}},
    {8, 0, {{{kBossRiffA}, {kBossOst}, {kDrone15}, {kBossStabs}, {kBossDrum}, {kBossPad}}}},
    {4, 0, {{{}, {kBossOst}, {kDrone15}, {}, {kBossFill}, {}}}},
};

// --- Final boss: the theme in E Phrygian dominant, low horns over heavy drums.
constexpr const char* kFinalOst = "1 1 5, 1 2 1 5, 1 1 1 5, 1 3 2 1 7,";
constexpr const char* kFinalDrum = "!R . T K D T T K !R . T K D D T T";
constexpr const char* kFinalDrumBreak = "R:8 T:4 T T T T";
constexpr const char* kFinalRiff = "1' 7 6 5 6 5 4 3 4 3 2 1 2:2 7,:2  1:2 3 4 5:2 6 5 4:2 3 2 1:4";

constexpr SectionDef kFinalSections[] = {
    {4, 0, {{{}, {}, {kFinalOst}, {kDrone15}, {kBossDrumIntro}, {}}}},
    {8, 0, {{{kMotif, 2}, {}, {kFinalOst}, {kDrone15}, {kFinalDrum}, {}}}},
    {8, 0, {{{kBossStabs}, {kFinalRiff}, {kFinalOst}, {kDrone15}, {kFinalDrum}, {kBossPad}}}},
    {8, 0, {{{}, {kMotif, 2}, {}, {kDrone15}, {kFinalDrumBreak}, {kBossPad}}}},
    {8, 0, {{{kMotif, 2}, {kMotif, 2}, {kFinalOst}, {kDrone15}, {kFinalDrum}, {kBossPad}}}},
    {4, 0, {{{}, {}, {kFinalOst}, {kDrone15}, {kBossFill}, {}}}},
};

// --- Victory: D Ionian, the theme resolved and at rest.
constexpr const char* kVictoryIntro = "1 5 1' 3' 5' 3' 1' 5  4, 1 4 6 1' 6 4 1";
constexpr const char* kVictoryBell = "?3':8 ?2':8 ?1':8 ?5:8";
constexpr const char* kVictoryHorn = "[1 3]:8 [4 6]:8 [6, 1]:8 [5, 7,]:8";
constexpr const char* kVictoryPadB = "[1 3 5]:8 [4 6 1']:8 [6, 1 3]:8 [5, 7, 2]:8";
constexpr const char* kVictoryEnd = "1 5 1' 3' 5' 3' 1' 5 1:8";

constexpr SectionDef kVictorySections[] = {
    {2, 0, {{{}, {kVictoryIntro}, {"[1 3 5]:16"}, {}, {kDrone15}, {}}}},
    {8, 0, {{{kMotif}, {kArpCadence}, {kOlyPadA}, {}, {kDrone15}, {}}}},
    {4, 0, {{{}, {kArpCadence}, {kVictoryPadB}, {kVictoryBell}, {kDrone15}, {kVictoryHorn}}}},
    {2, 0, {{{"[1 5]:16"}, {kVictoryEnd}, {"[1 3 5]:16"}, {"?1':16"}, {kDrone15}, {}}}},
};

// --- Game over: a short lament in A Aeolian that does not loop.
constexpr SectionDef kGameOverSections[] = {
    {4, 0, {{{"5:2 6 5 4:2 3:2  2:2 3 2 1:4  4:3 3 2:2 7,:2  1:8"}, {"1:8 4,:8 5,:8 1:8"},
             {"[1 3 5]:8 [4 6 1']:8 [5 7 2']:8 [1 3 5]:8"}, {"[1 5]:32"}, {"D:32"}, {}}}},
};

constexpr SongDef kSongs[] = {
    {"title", 57, mode::aeolian, 66, 2, 8, 0.94f, true,
     {{{Lyre, 1, 0.6f, 0.15f, 0.35f}, {Kithara, -1, 0.42f, -0.2f, 0.3f}, {Drone, -1, 0.18f, 0, 0.25f},
       {Pad, 0, 0.2f, 0, 0.5f}, {Aulos, 1, 0.3f, -0.3f, 0.55f}, {Drum, 0, 0.3f, 0, 0.5f}}},
     kTitleSections},
    {"hades", 52, mode::phrygian, 54, 2, 8, 0.79f, true,
     {{{Aulos, 1, 0.4f, 0.2f, 0.55f}, {Kithara, -1, 0.45f, -0.15f, 0.35f}, {Drone, -1, 0.28f, 0, 0.3f},
       {Pad, 0, 0.2f, 0, 0.6f}, {Drum, 0, 0.5f, 0, 0.6f}, {Bell, 1, 0.1f, 0.3f, 0.8f}}},
     kHadesSections},
    {"ocean", 50, mode::dorian, 56, 3, 6, 0.82f, true,
     {{{Lyre, 0, 0.36f, -0.2f, 0.4f}, {Lyre, 1, 0.42f, 0.25f, 0.45f}, {Aulos, 1, 0.36f, 0.1f, 0.5f},
       {Pad, 0, 0.2f, 0, 0.6f}, {Drone, -1, 0.2f, 0, 0.3f}, {Drum, 0, 0.35f, 0, 0.45f}}},
     kOceanSections},
    {"forest", 55, mode::mixolydian, 92, 2, 8, 0.89f, true,
     {{{Aulos, 1, 0.38f, 0.15f, 0.4f}, {Kithara, -1, 0.38f, -0.2f, 0.3f}, {Drone, -1, 0.18f, 0, 0.3f},
       {Pad, 0, 0.18f, 0, 0.6f}, {Drum, 0, 0.38f, 0, 0.3f}, {Lyre, 1, 0.3f, -0.35f, 0.45f}}},
     kForestSections},
    {"olympus", 50, mode::lydian, 72, 2, 8, 0.73f, true,
     {{{Horn, 1, 0.38f, 0, 0.45f}, {Kithara, 0, 0.34f, -0.25f, 0.4f}, {Pad, 0, 0.2f, 0, 0.6f},
       {Bell, 1, 0.12f, 0.35f, 0.7f}, {Drum, 0, 0.45f, 0, 0.4f}, {Drone, -1, 0.2f, 0, 0.3f}}},
     kOlympusSections},
    {"boss", 52, mode::phrygianDominant, 144, 4, 16, 0.5f, true,
     {{{Aulos, 1, 0.36f, 0.15f, 0.3f}, {Kithara, -1, 0.4f, -0.15f, 0.2f}, {Drone, -1, 0.22f, 0, 0.2f},
       {Horn, 0, 0.32f, 0, 0.35f}, {Drum, 0, 0.55f, 0, 0.25f}, {Pad, 0, 0.16f, 0, 0.5f}}},
     kBossSections},
    {"finalboss", 52, mode::phrygianDominant, 138, 4, 16, 0.45f, true,
     {{{Horn, 0, 0.4f, 0, 0.35f}, {Aulos, 1, 0.3f, 0.2f, 0.35f}, {Kithara, -1, 0.38f, -0.2f, 0.2f},
       {Drone, -1, 0.22f, 0, 0.2f}, {Drum, 0, 0.6f, 0, 0.25f}, {Pad, 0, 0.16f, 0, 0.5f}}},
     kFinalSections},
    {"victory", 50, mode::ionian, 60, 2, 8, 0.94f, true,
     {{{Lyre, 1, 0.45f, 0.1f, 0.45f}, {Kithara, 0, 0.34f, -0.2f, 0.4f}, {Pad, 0, 0.2f, 0, 0.6f},
       {Bell, 1, 0.12f, 0.3f, 0.7f}, {Drone, -1, 0.16f, 0, 0.3f}, {Horn, 0, 0.22f, 0, 0.5f}}},
     kVictorySections},
    {"gameover", 57, mode::aeolian, 56, 2, 8, 1.1f, false,
     {{{Lyre, 1, 0.5f, 0.1f, 0.45f}, {Kithara, -1, 0.4f, -0.2f, 0.35f}, {Pad, 0, 0.2f, 0, 0.6f},
       {Drone, -1, 0.22f, 0, 0.3f}, {Drum, 0, 0.4f, 0, 0.6f}, {}}},
     kGameOverSections},
};
static_assert(std::size(kSongs) == kTrackCount);

}  // namespace

const SongDef& songDef(Track track) { return kSongs[static_cast<int>(track)]; }

}  // namespace hh
