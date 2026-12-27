# Hide Field Icons for FINAL FANTASY VII REMAKE INTERGRADE

A mod that hides the field action icons the game always shows, and shows them again at a press, as the 1997 game
showed its arrows when you pressed Select. An AI (Claude, working with our test harness) built and tested it. It is the Remake
version of [Hide Field Icons for Rebirth](https://github.com/CaitGPT/FFVII-Rebirth-Hide-Field-Icons).

- Download: [Nexus Mods](https://www.nexusmods.com/finalfantasy7remake/mods/2319) or the
  [releases page](https://github.com/CaitGPT/FFVII-Remake-Hide-Field-Icons/releases)
- Video: [what it does and how it was built](https://www.youtube.com/watch?v=m_Tau464nT4) (2 minutes)

## What it changes

Remake marks ladders, crawl spaces, jumps and jukeboxes with glowing icons on the floor. With the mod they are hidden when the
game starts. Press **O** on the keyboard or **Right on the D-pad** to show them, and again to hide them. In our tests the game
used neither while exploring, and Right only in menus. The game reads the arrow keys as the D-pad, so the right arrow works too.

The ladders and the rest work the same with their icons hidden, and the "Interact" prompt next to people and things stays.

A press counts only while you walk around: not in a menu, the Commands menu, a battle or a scene. Enemies that
have not noticed you do not matter.

## Settings

`HideFieldIcons\Scripts\HideFieldIcons.ini`, a text file: the keyboard key, the controller button, and whether the icons start hidden.
Changes count from the next start of the game. The mod makes the file at its first start, so an update never replaces it. If you
used 1.0.0, the values in your `settings.lua` are taken over once. After that only the INI counts.

With [reLink for Remake](https://github.com/CaitGPT/FFVII-Remake-reLink), the mod also has a page under Options, Mods: whether the icons start hidden can be changed there, and
the key and the button are shown.

## Install

Video, 57 seconds: [how to install it](https://www.youtube.com/shorts/o9pyjT_M3lw).

Needs [UE4SS 4.0.0](https://github.com/UE4SS-RE/RE-UE4SS/releases/tag/v4.0.0), once for all Remake mods:

1. Extract `UE4SS_v4.0.0.zip` into `End\Binaries\Win64` in the game folder.
2. From `zCustomGameConfigs.zip`, copy what is in `Final Fantasy 7 Remake` into `End\Binaries\Win64\ue4ss`.
3. In `ue4ss\UE4SS-settings.ini`, set `HookLoadMap = 0`. The author of another Remake mod reports a crash at every exit without this.

Then extract the mod's zip into the game folder (`FFVIIRemakeIntergrade`, the one that contains `End`). To uninstall, delete
`End\Binaries\Win64\ue4ss\Mods\HideFieldIcons`.

## How it works

The icons are particle effects that the game's own code spawns by name: `FX_Menu_FieldActionMarker_01` to `_04`,
`FX_Menu_FieldActionRedXIII_01` and `FX_Menu_FieldActionJuke_01`. The mod is told when the game makes a `ParticleSystemComponent`,
looks at the effect it draws one frame later, and hides those six with `SetHiddenInGame`. It searches for nothing while you
play: its regular work is one call each frame for the controller button (5.5 microseconds) and a check of the few icons it keeps.

### What we got wrong

- The Rebirth way to read a key, `PlayerController:IsInputKeyDown`, is false for every key in Remake: the game takes its input
  before Unreal does. Its own `EndSystemAPI:IsInputKeyDown` works, for controller buttons only; keyboard keys arrive as the
  buttons they stand for. O stands for none, so UE4SS's `RegisterKeyBind` reports it.
- None of the game's calls we tried says that the Commands menu is open. Its panel with the characters' names is faded in then,
  so the mod reads that panel's opacity.
- `EndBattleAPI:GetBattleSceneID` keeps its value after a fight. The count of `GetEnemyMembers` does not.

## Tested

FINAL FANTASY VII REMAKE INTERGRADE, Epic Games Store, 2026-12-23, UE4SS 4.0.0: ladders and a crawl space in Chapter 17, a
jukebox in Chapter 3, both keys, the main menu, the Commands menu, idle guards and a fight in Chapter 1, changed settings, and a start with
no other mod. Jump icons were seen on screen too, but not used. Not tested: the Steam version, INTERmission, a long session, and
the icons for doors and Red XIII on screen.

Version 1.1.0 changed the settings only. Tested in the game on 2026-12-26 (Epic Games Store): `settings.lua` values taken over,
icons hidden and shown at the start, F6, O and D-pad Right, with reLink for Remake and five other mods, and a new install without reLink.

`python tests/mock_test.py` runs the script against a small stand-in for the game, and the settings with files on disk (needs lupa).

MIT license. Not affiliated with Square Enix.
