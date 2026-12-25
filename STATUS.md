# Where the work stands, and how to go on

As of 25 December 2026, version 3.1 (the Vita shows 03.01).

## What is here

| Folder or file | What is in it |
|---|---|
| `port/` | The port: engine, runtime, translator, Vita part, art scripts and finished art, PC test program, simulated console |
| `converter/` | Makes the data folder from the PC game |
| `data/` | Lists of the game's pictures, sounds, shaders and characters |
| `game/` | What belongs to the PC game, packed with a password: the converted data, the finished VPK, the generated and the decompiled code |
| `work/` | Test scripts, measuring scripts, test saves and notes. `work/NOTES.md` explains them |
| `README.md` | Installing and playing |
| `BUILDING.md` | How everything works, what to edit for what, all tests with their results |
| `DOCS.md`, `ANALYSIS.md` | Sources; what the PC game consists of |

Only the PC game itself isn't here (5.3 GB). You need it only to convert its pictures and sounds again, or for `port/build.sh`, which does everything from the PC game to the VPK in one go.

## Go on developing

You need Linux (or WSL). For the PC test program: `sudo apt install g++ make cmake python3 unzip 7zip libegl-dev libgles-dev libfreetype-dev libvorbis-dev`. For the VPK: VitaSDK with the packages that `BUILDING.md` lists. For changes to the translator's rules: the .NET SDK, version 8 or newer.

**1. Unpack the game's part.** It asks for the password and fills the folder `unpacked`.

```
git clone https://github.com/Juliandudii/NTRaholic-PS-Vita
cd NTRaholic-PS-Vita
game/unpack.sh
```

**2. Build the VPK.** The result is `build/vita/ntraholic.vpk`. After a change in `port/engine`, `port/runtime` or `port/vita`, only the last line is needed.

```
export VITASDK=/usr/local/vitasdk PATH=/usr/local/vitasdk/bin:$PATH
cmake -S port/vita -B build/vita -DGEN=$PWD/unpacked/gen/cpp
cmake --build build/vita -j4
```

**3. Run it on the PC.** Much faster for trying something out. `BUILDING.md` lists all commands and settings.

```
unzip unpacked/ntraholic-data.zip -d unpacked
make -C port/host -j4 GEN=$PWD/unpacked/gen/cpp OUT=$PWD/build/host
mkdir -p save shots; printf '300 shot title\n' > list.txt
cd port && ../build/host/ntraholic ../unpacked/ntraholic --save ../save --scene 0 --frames 310 --script ../list.txt --shots ../shots
```

**4. After a change in `il2c/rules.txt` or `il2c/exports.txt`**, make the C++ code again:

```
dotnet build port/il2c -c Release -o build/il2c
u=unpacked/translator-input
dotnet build/il2c/il2c.dll $u/Managed $u/scripts.json $u/named $u/RuntimeInitializeOnLoads.json port/il2c/rules.txt port/il2c/exports.txt unpacked/gen
```

**5. My test tools.** `work/setup.sh ~/ntr-tools` makes a folder in which they run on your machine. The most useful ones, all started inside it:

```
bash hb.sh ntraholic 0 30                               # builds the PC program into build/
bash v2/64/walktest.sh build                            # walking: 12,000 ways in three places
export ST=own_new                                       # all stories and replays, then compared with version 1:
xargs -P4 -L1 ./own1.sh < v2/60/reg.lst
for k in "1story 1" "7story 7" "2story 2" "2replay replay2" "7replay replay7"; do ./cmpown.sh $k; done
```

No line between the lines "... runs compared" means: no difference.

If you go on with Claude, start the session with this repository. `CLAUDE.md` tells it the rules of the project.

## The finished version

- `game/ntraholic-vpk.7z` holds `ntraholic.vpk`: built on 25 December at 10:06 UTC, 27,562,320 bytes, SHA-256 starting with `b86d6fed12926915`.
- Install it over any older version. The data folder of version 2 or 3 stays. Coming from version 1, replace the data folder but keep its `save` folder.
- Don't stay on version 3.0 (03.00). It could crash when a second delivery ride began, and its memory filled up over hours of play.

## Finished since version 3.0

- Fog, weather and new painted surroundings for balcony, flat, night market and inn
- Repairs of the original's faults: trip to the inn, saving there, chat speed, battle, ride, notices, English texts
- Running, softer walking, small steps aside at corners
- Four crashes or possible crashes, and the memory that filled up over hours
- Every picture, cut-out and sound of the original compared by numbers: nothing is missing or cut
- The last slow picture that the measurements had shown for the processor (a story at the baths): 19.5 ms before, 14.6 ms now. The limit for 60 pictures per second is 16.67 ms
- The last ones for the graphics chip (phone apps at home while it storms): 19.2 ms before, 12.2 ms now. The weather rests while a page is open, and a new letter no longer makes the engine paint the whole room again

## Tested with exactly this build

| Test | Result |
|---|---|
| All 349 stories, replays and chats against version 1 | Same course |
| Story engine against the original | 4,477 lines and 299,921 numbers, no difference |
| Walking in three places | 12,000 ways, never into something, never stuck |
| Saving, overwriting, deleting, loading and photos in awkward moments | All right |
| Kept picture against a full repaint: phone apps and every window during a storm | 1,500 pictures, no difference |
| Time for each picture on the model of the Vita's processor, all 114 stories and replays and all 48 chats | 172,909 visible pictures, none over 16.67 ms. Average 3.6 ms, slowest 16.5 ms. No refresh of the screen missed, with a tenth of time to spare |
| The same for 481 test scripts, every window and random input | 315,056 visible pictures, two over the limit (18.5 and 17.8 ms). `SPEED.md` explains them |
| Memory in all stories and chats | At most 60 of 80 MB for the program, 31 of 72 MB for the game's C# objects, nothing refused |
| 30 pictures on the simulated console against the PC program | The scenes are the same. Only messages and cursors that were just moving differ |
| Building from a fresh copy of this repository by the steps above | Works, and the program code is identical |
| Strict memory check in all places and all weathers, with the phone's apps and every window | 38 test scripts and 24,000 steps of random input, no error |
| Work of the graphics chip in all stories, chats and 451 test scripts | 745,761 pictures, two over 16.67 ms (17.0 ms at most), both from a robot that opens windows blindly one after another |

## Still to do

Nothing that I know of. `SPEED.md` has all measurements, `CHANGES.md` the complete list of changes.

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
