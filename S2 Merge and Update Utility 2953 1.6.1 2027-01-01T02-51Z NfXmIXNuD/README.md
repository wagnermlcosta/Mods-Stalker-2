# S2 Merge & Update Utility (S2MUU) by v3fish

Conflict resolver and outdated mod updater for S.T.A.L.K.E.R. 2: Heart of Chornobyl. Finds every cfg conflict between
your mods, lets you pick who wins, merges it all into one pak, and brings outdated mods up to the current game.
Your own mods are never changed.

## Requirements

- Windows 10 or 11, 64-bit
- S.T.A.L.K.E.R. 2 (Steam, Epic, GOG or Xbox). Mods go in `Stalker2\Content\Paks\~mods` as usual; Steam Workshop mods
  are found automatically.

## Install

1. Put `S2MUU.exe` anywhere you like, the game folder included. Not inside `~mods`: the app keeps its data next to the
   exe, and a mod manager would keep reporting changes there.
2. Run it. The game folder is found automatically; if not, pick it when asked.
3. Windows SmartScreen may warn on first run because the exe is not signed. Choose "More info", then "Run anyway".

## Use

1. Start S2MUU. It scans `~mods` and the Workshop on its own and shows conflicts, outdated mods and problems.
   The Issues page also warns when two blueprint mods (mods that change game logic) may clash over the same keys or
   controls, even when they share no file (Shared input).
2. Home says whether anything needs merging. Conflicts shows who wins what, in the game's real load order.
3. The priority list sets the order: drag a mod up to change who wins, or use Force Priority Mods (or the bolt button
   on one mod) to let the list decide every conflict. Auto-Merge Settings keeps settings a mod adds that another mod's
   rewrite would drop. The Advanced Editor goes one level deeper,
   with every conflicting setting on one screen, the game's value next to each mod's, and a click to pick the winner.
   Source View shows each mod's file next to the game's, line by line, with the final result.
4. Merge & Install writes one pak into the `~mods\~S2MUU` folder, next to your mods, which stay untouched. Keep them
   installed: the merged pak only holds the fixes and needs them. Nothing else in the game is changed.
5. After installing, removing or updating mods (Steam Workshop too), the app asks to rescan. Then merge again.
6. Remove merged mod (menu) deletes the `~mods\~S2MUU` folder.

Language (English, Russian, Ukrainian, Simplified Chinese, Korean) and text size (100% to 150%) are in the bottom bar
or in Settings & About.

## What it writes

- `~mods\~S2MUU`: the merged pak, plus what asset priority needs (with MO2: in MO2's mod or Overwrite folder instead).
- `S2MUU_Files` next to the exe: caches, settings, picks and the log (`S2MUU_Files\logs\S2MUU.log`).
- Nothing else. No registry entries, no downloads.

## Limits

- Only cfg (text) files are merged. Assets (models, animations, textures) can't be merged or updated; in an asset
  conflict the priority list decides which mod wins.
- Updating an outdated mod is a best effort, not a real update: the current game content is kept and only the mod's own
  changes are re-applied. Check the mod's page for a real update. If an updated mod still misbehaves, untick its update
  on the Updates page or remove it; only its author can truly fix it.

## Mod Organizer 2 (MO2)

You need MO2 with a Stalker 2 game plugin (for example "Rudimentary ModOrganizer 2 (MO2) support for Stalker 2" on
Nexus), and `S2MUU.exe` outside MO2's `mods` folder and outside `~mods`.

1. In MO2, open the run dropdown (top right), pick `<Edit...>`, click `+` then "Add from file...", select `S2MUU.exe` and click OK.
2. Always start S2MUU from MO2. That way it sees both your MO2 mods and the ones in `~mods`.
3. Make your changes in S2MUU.
4. Click Merge & Install, then close S2MUU.
5. The merged pak is now under "Overwrite" at the bottom of MO2's mod list. Right-click it, choose "Create Mod", name it something like "S2MUU Merged" and enable it.
6. Launch the game from MO2 as usual.

### Keep in mind (MO2)

- Run S2MUU again from MO2 whenever you add, remove or update mods, and merge again.
- To remove the merged mod, use Remove merged mod in S2MUU, or disable or remove "S2MUU Merged" in MO2.
- Used S2MUU without MO2 before? When started from MO2, it offers to remove that old merged mod from the game folder. Click "Remove and close", start S2MUU again from MO2 and merge.

## Bug reports

Attach `S2MUU_Files\logs\S2MUU.log` and the "Copy diagnostic info" text from the Settings & About window.
Missing Workshop mods: hover "Steam Workshop" on the top bar to see why.

## Credits

- CUE4Parse (Apache 2.0) reads the game and mod archives.
- Oodle (Epic Games) decompresses game files.