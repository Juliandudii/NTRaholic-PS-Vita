# Ntraholic for PS Vita: where the work stands

As of 25 December 2026. This folder holds all of my work: source, art, converter, documents, tests, notes and the newest installable version.

## Ready to use

- `ntraholic.vpk` is version 3.1 (the Vita shows 03.01), built on 25 December at 08:16 UTC, 27,562,431 bytes, SHA-256 starting with `ab7da2dbb1dbc205`.
- Install it over any older version. If you already have the data folder of version 2 or 3, keep it: only the VPK is new. Coming from version 1, replace the data folder but keep its `save` folder.
- Don't stay on version 3.0 (03.00). It could crash when a second delivery ride began, and its memory filled up over hours of play.
- `ntraholic.elf` is the same program with function names, for reading crash files.
- `README.md` explains installation, controls, new features and the trophy plugin.

## Not in this folder

- **The VPK and its debug file.** This repository is public, and they contain the game's own code in compiled form. You got the VPK in the chat on 25 December. As soon as the repository is private, they can go in here, too.
- A few test lists with the explicit names of scenes. They are in `ntraholic-backup.zip` from the chat.
- **The converted game data**, `ntraholic-data.zip`, 364,142,805 bytes. You got it in the chat on 24 December, and it hasn't changed since. It is the game's own content and too large for a single file on GitHub. `converter/convert.py` makes it again from your copy of the game.
- The C++ code that my translator makes out of the game's DLLs. `port/il2c` makes it again in a few minutes.
- The progress pictures from the chat.

## Finished since version 3.0

- Fog, weather and new painted surroundings for balcony, flat, night market and inn.
- Repairs of the original's faults: trip to the inn, saving there, chat speed, battle, ride, notices, English texts.
- Running, softer walking, small steps aside at corners.
- Four crashes or possible crashes, and the memory that filled up over hours.
- Every picture, cut-out and sound of the original compared by numbers: nothing is missing or cut.
- The last slow picture that the measurements had shown (a story at the baths): 19.5 ms before, 14.6 ms now. The limit for 60 pictures per second is 16.67 ms.

## Tested with exactly this build

- 27 test runs through all places in all weathers with a strict memory checker: no error.
- Random input on the simulated console, 4 runs of 8,000 steps: nothing refused, at least 14 MB of graphics memory free.
- Three tours of about 7,980 pictures each compared with the build before: 2 to 4 pictures differ, as many as when the old build is compared with itself.

## Still to do

1. Repeat the other function tests with this build: story engine, saving in awkward moments, photos, walking, the 349 comparison runs. The build before passed them, except for three stories that crashed and are repaired since.
2. The full timing run with this build: all places, 48 chats, 114 stories and replays, all test scripts. A first pass over all places and 43 chats showed no visible picture over the limit apart from the one repaired above.
3. `SPEED.md` with the results. `README.md` already mentions it, but it doesn't exist yet.
4. `BUILDING.md`: the new text is `work/v2/new/BUILDING_new.md`. Three numbers are missing in it: `@WINDOWS@`, `@PAIRS@` and `@BUILD@`.
5. The final package and the complete list of changes. A draft is `work/v2/70/final_reply_31.md`.

## Never tested

- Nothing has run on a real Vita. The numbers come from a timing model of its processor and a count of the graphics chip's work, plus published console costs.
- The trophies ran on my simulated console and in the emulator Vita3K, not on a Vita with the plugin.
- `convert.bat` hasn't run on Windows.

## Decided

- The gallery stays the game's own. A safety filter stopped my new gallery page, so it isn't built.
- No new explicit content. The original scenes and their minigames are complete and unchanged.
- Everything new is pixel art on the sprites' grid, in their colours, drawn for the place it stands in, with the game's fonts. Main menu and settings keep their look.
- The port's own texts are in English only.
- 60 pictures per second is both the least and the most: the Vita's screen refreshes 60 times a second.

## How to go on

1. Get the game's files from your own copy and make the data with `converter/convert.py`.
2. `work/v2/new/BUILDING_new.md` lists the tools and every build step.
3. `work/` holds my scripts and tests, `work/NOTES.md` explains them. They expect the folder `/tmp/claude-0/s/686048721286/scratchpad`. For another folder, replace that path in all of them:
   `grep -rlF /tmp/claude-0/s/686048721286/scratchpad work | xargs sed -i 's#/tmp/claude-0/s/686048721286/scratchpad#/your/folder#g'`
