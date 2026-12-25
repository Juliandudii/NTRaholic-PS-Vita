# Ntraholic for PS Vita

A native port of a Unity game to the PS Vita: own C#-to-C++ translator, own runtime and engine, vitaGL. Read `STATUS.md` first, then `BUILDING.md`. `work/NOTES.md` has the details about tests, measurements and the game's scenes.

## Rules of this project

- Everything new inside the game is pixel art on the sprites' grid, in their palette (`port/art/sprite.py`), with the game's fonts and window frames. It is drawn for the exact place it stands in: 2:1 view, contact with the ground, small hard shadow, light from the upper left, real size beside its neighbours, sharp at every zoom.
- Title menu and settings keep their look. The gallery stays the game's own.
- 60 pictures per second everywhere, 16.67 ms at most. Measure before and after on the timing model, over whole stories and not only at chosen moments.
- The game's own scenes stay complete and unchanged.
- The port's own texts are English only, short and in plain words.
- Nothing of the game's content goes into `port/` or `converter/`, and none of it unpacked into this repository while it is public.

## Before handing something over

Build for the PC and for the Vita, run the function tests and the memory test (`make strict`), and compare all 349 stories, replays and chats with the version before. `STATUS.md` lists the commands.
