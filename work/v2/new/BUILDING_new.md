# How the port works, and how to build and test it

You only need this file to change the port. To play, see `README.md`.

## How it works

The PC game is a Unity 2020.3 game with its C# code in ordinary DLLs. The port has four parts:

| Part | What it does | Where |
|---|---|---|
| Translator | Reads the game's DLLs and writes C++. Only code the game can reach is translated, together with the parts of Unity's C# libraries, Live2D, Spine, Ink, DOTween and TextMeshPro that it uses | `port/il2c/` |
| Runtime | What C# needs to run: garbage collector, strings, exceptions, number formatting | `port/runtime/` |
| Engine | What Unity's native side did, and everything that is new on the Vita: menus, phone, walking, saves | `port/engine/` |
| Converter | Brings pictures and sounds of the PC game to the size the Vita needs, 5.6 GB to 365 MB | `converter/` |

The Vita compiler builds the first three into one program. Graphics go through vitaGL. Nothing from the game is stored in `port/`: the translated code is made from your DLLs during the build, and changed sentences are kept as single replaced words.

### The engine

| Files in `port/engine/` | Job |
|---|---|
| `loop`, `objects`, `classes`, `sfile`, `unity_types` | Frame loop, scenes, coroutines, objects, reading Unity's files |
| `transform`, `ui`, `text` | Positions, interface layout, the game's own texts |
| `gfx`, `render`, `post`, `shaders.h` | Materials, drawing, vignette and colours |
| `tex`, `space.h`, `unlz4.h` | Pictures: which size of them, what is loaded ahead, the picture memory, unpacking |
| `moc3`, `live2d`, `anim`, `fast.h`, `figures.h` | Live2D models, animation clips, timelines, the loops over many points, which parts of a figure need not be drawn |
| `audio`, `phys2d`, `misc` | Sound, physics of the minigames, particles and other small things |
| `pad`, `input`, `controls` | The Vita's controls. `pad.cpp` decides what each button does in each situation, `controls.cpp` draws the page about it |
| `vui`, `app`, `pages` | The port's own menus: drawing and touch, open pages and settings, the pages from title to statistics |
| `skin`, `home`, `phone`, `apps`, `games`, `story` | The game's interface drawn again: display and corner signs, phone and windows, Hints and Stocks, minigames, story box and log |
| `quick`, `fx` | The panel behind the upper edge; hearts, coins and confetti that fly over the screen |
| `life` | What the new apps have in common: numbers kept with a save, daily tasks, trophies, morning report, and the list of the apps |
| `weather`, `ride`, `money`, `balcony`, `arcade`, `capsules`, `lucky`, `music` | One file for each: weather and forecast, gear and weather in the ride, Gear and Bank, flower boxes and cat, arcade games, capsule machine, scratch card, record player |
| `pins.h` | Written by `art/make_pack.py`: which pixel of a drawing touches the ground or the railing, so that the engine can put it into the scene |
| `walk` | The character walks and runs: floors, furniture, finding a way, what stands in front of what |
| `land` | The painted surroundings of the balcony, the flat, the night market and the inn: which squares are needed, where rain can land, how far the camera may go |
| `fixes` | What was wrong in the game itself: events of the trip, pace of the chats, scripts and hit areas in the battle. The rules of the ride are in `ride`, saving on the trip in `app` |
| `photo` | Photo mode |
| `disk` | Saves and settings: written by a thread of their own, checked, never half |
| `tailor` | Everything changed in the game to fit the Vita: words, button pictures, guides |

`port/vita/main.cpp` holds the rest of the console side: start, memory, log files and error screens. `port/vita/trophy.cpp` hands won trophies to the console, if the plugin NoTrpDrm lets it.

**The game's own menus still exist.** They are only not drawn. The port reads texts and numbers from them and presses their buttons, so every rule stays the game's own (`home.cpp`, table `WIN`).

### Pictures

- **Size.** `converter/pictures.tsv` says how large each picture is stored. The numbers come from measurements: the test program plays the game and writes down how many pixels of a picture lie under one pixel of the screen. The rule is 1 to 1.5 stored pixels for each one on the screen. What can be seen from different distances exists in up to six sizes, each two thirds of the one before, and `tex.cpp` takes the one that fits.
- **Colours.** 256 or 16 colours per picture, multiplied by their opacity, so that soft edges have no fringes. `converter/redraw.py` draws flat pictures again from their outlines, `pictures.py` enlarges and shrinks the others.
- **Order.** `port/tailor/order.bin` knows which pictures a story, a place or the phone shows, in which order, and with which text. `tex.cpp` loads them ahead. `converter/first.tsv` puts the pictures that are needed soonest at the beginning of the pack; that part stays packed in main memory, as much as fits (about 95 MB).
- **Kept picture.** `render.cpp` keeps the finished picture of a room or story and compares the list of drawings with the one before. Only the rectangle that changed is painted again. The result is the same to the last bit (`STANDCHECK` below tests that).
- **Stories.** The game names a story one second before it opens, behind a black screen. The port uses that second: `story_ahead` in `tailor.cpp` reads the voices and takes the text apart in small steps, so that the first picture isn't late.
- **Memory.** The port divides about 109 MB of graphics memory itself (`space.h`). The background thread unpacks straight into it. vitaGL only gets a tiny picture whose description is pointed to the real one. With the setting *Compatible pictures* all of that is off, and vitaGL gets plain pictures.

### The port's own drawings

Title, settings, pause and saves have a look of their own. Everything new inside the game has to pass as part of the game, so it follows rules that were measured in the game's sprites:

- **Pixels.** Drawn on the grid of the sprites, with hard edges and a dark line one pixel wide, two to four flat tones for each material, no gradients. `art/sprite.py` has the tools and the palettes. A finished drawing goes through `converter/redraw.py` like the sprites themselves, so its lines get the same strength at the same size.
- **Distance.** What stands or flies outdoors is stored in six sizes, each two thirds of the one before (`DOTS` in `art/make_pack.py`). `scene_sprite` in `engine/gfx.cpp` picks the smallest one that is large enough. Rain, petals and fog are placed in the scene, not on the screen, and move with its camera.
- **Place.** The rooms are seen from above, where a line goes one pixel down for two to the side. Whatever lies on a floor or table is half as high as it is wide. Things that stand or hang somewhere are drawn for exactly that spot: slope, contact and a small hard shadow, light from the upper left, and the size they have beside their neighbours. On the balcony 1 cm along the railing is 1.93 pixels to the side and 0.97 up or down, and 1 cm of height is 2.36 pixels. `art/solid.py` turns simple bodies into such drawings, for example the cat's poses.
- **Letters and frames.** The windows use the game's letters (Liberation Sans, which has the widths of Arial) and its frames with stepped corners. New apps look like the phone's own: flat head bar, white rows, square picture frames.

| File in `port/art/` | Draws |
|---|---|
| `outdoors.py`, `cat.py` | Flower boxes, plants, watering can, cat |
| `props.py`, `tabletop.py` | Capsule machine, record player, town, fog, bank, scratch card, coins |
| `goods.py` | Signs, trophies, gear, crops, the 24 figures, weather, app tiles, hearts and confetti |
| `games.py`, `pixel.py` | Arcade games, the keys on the screen |
| `skin.py`, `vector.py`, `brush.py` | Phone, shop and story parts drawn again after the game's own, menu art, brush strokes |

### The surroundings

In the PC game a blurred photo, taken from the front, lies behind rooms that are drawn at an angle. The port has drawn surroundings instead, in the same view as the rooms.

- **One world in centimetres.** x goes down to the right, y down to the left, z up. `art/land.py` turns that into pixels with the numbers above and shades walls, roofs and ground. The game's own rooms were measured first, so they stand exactly where a house of that shape has them. Balcony and flat share one apartment house. All rooms and both baths of the inn are parts of one wing, and the program shows it with the upper floor cut open, or with its roof while the baths are on.
- **Times of day.** Each pixel holds a number for its material. Morning, afternoon, evening and night are four lists of colours for the same drawing, plus lamps and lit windows. The night market has two of them, the inn is always at night like in the game.
- **Squares.** `art/make_land.py` paints the world in up to six sizes, cuts it into squares of 256 pixels with a border of one, gives each as few colours as it needs, and writes `tailor/land.pack`. The program keeps only the squares of the present place in memory (9.3 MB at most). The background thread reads them, and those next to the picture are unpacked before the camera gets there. If one is missing after all, it is read at once, so there is never a hole.
- **What the pack also knows:** where the ground is open, so that rain lands there; which part of the picture the house covers, so that fog lies behind it and gets thinner towards its foot; how far the camera may go.
- **The bar** opens inside its own street: `land_frame` collects the street's sprites, and `render.cpp` draws them darkened below the room.

| File in `port/art/` | Draws |
|---|---|
| `land.py`, `yard.py` | The tools: ground, walls, roofs, windows, plants, cars, people's things |
| `block.py` | Balcony and flat: apartment house, garden, streets, neighbours |
| `market.py` | Night market: old quarter, shrine, canal |
| `inn.py` | Inn: wing with veranda, garden, hill, river |
| `hidden.npz` | Where the game's own rooms cover the drawing for good, one bit for each pixel. Nothing is painted there |

### Files in the data folder

| File | Content |
|---|---|
| `textures.pack` | "NTXP", version 2: a table with 48 bytes for each picture, then the pictures as LZ4 blocks |
| `objects.pack` | "NTXO", version 1: the game's scene and asset files in LZ4 blocks of 16 KB, without the picture data |
| `sounds.pack` | The sounds as Ogg Vorbis |
| `files.txt` | Names and sizes. The app compares them at the start |

`converter/check.py <game> <converted folder>` compares all of it with the PC game: every object, picture, cut-out and sound. It decodes the pictures with another library than the converter does.

A save is a text-like list of named fields behind the mark "NTRV0001". What the port adds to a save (time, hints, shares, order of the day) is one more field with the name "port". Every written file ends with 20 bytes: "NTXwhole", size, checksum and one number more. `disk.cpp` describes the steps of writing.

## Build

You need Linux with:

- [VitaSDK](https://vitasdk.org) and its packages zlib, libogg, libvorbis, libpng, freetype, bz2, libmathneon, taihen, SceShaccCgExt, vitaShaRK and vitaGL. I used vitaGL commit `a226645`, built with `make NO_DEBUG=1`
- the .NET SDK, version 8 or newer
- CMake
- Python 3 with `pip install UnityPy==1.25.4 TypeTreeGeneratorAPI`
- your copy of the PC game

```
cd port
export VITASDK=/usr/local/vitasdk
./build.sh "<folder of the game>"
```

The result is `port/build/ntraholic.vpk`. A second folder name after the game's chooses another place. After a change in `engine/`, `runtime/` or `vita/`, `cmake --build build/vita` is enough. It also finds new files.

Only needed when you change these things (each script explains itself in its first lines):

| To change | Edit | Then run |
|---|---|---|
| Words and button guides | `art/make_texts.py` | `python art/make_texts.py` |
| The port's own drawings | the files in `art/`, see above | `python art/make_pack.py`, which writes `tailor/port.pack` and `engine/pins.h` |
| The surroundings of a place | `art/block.py`, `art/market.py`, `art/inn.py`; each shows a part when started alone | `python art/make_land.py`, which writes `tailor/land.pack`. The first time takes about a quarter of an hour on four cores. With `LAND_CACHE=<folder>` finished pieces are kept, and only what has changed is painted again |
| Slips in the English texts | `art/typos.tsv`, `GRAMMAR` in `art/make_texts.py` | `python art/make_texts.py` |
| Trophies | table `TR` in `engine/life.cpp`, their pictures in `art/goods.py` | `python art/make_trophies.py`, which writes the pack for the console. Numbers of trophies must not change any more once somebody has won them |
| Fonts of the menus | `art/make_fonts.py` | `python art/make_fonts.py <packages> fonts engine/icons.h` |
| Characters in the game's fonts | `data/glyphs.txt` or the texts | `python assets/make_fonts.py`; its first lines list the arguments |
| Texts, fonts or sizes in the menus | | `python art/make_letters.py <test program> <data> <recordings>`, so that the letters are drawn beforehand. The recordings come from the test program with `LETTERS=<file>`, see below |
| LiveArea pictures | `vita/art/livearea_sheet.png` | `python vita/make_livearea.py` |
| Manual | `vita/make_manual.py` | `python vita/make_manual.py` |
| Size of the pictures | rules in `assets/picture_sizes.py` | `python assets/picture_sizes.py <measurements> ../converter/pictures.tsv`, then convert again |
| What is loaded ahead | | `python art/make_order.py <recordings> <textures.pack>`, then convert again |
| Which parts of a figure hide others, or are mostly empty | | `python art/make_parts.py <textures.pack> <recordings>`, which writes `engine/figures.h` |
| Unity classes the engine reads | `assets/gen_readers.py` | `python assets/gen_readers.py` |
| What the translator leaves out or hands to the engine | `il2c/rules.txt`, `il2c/exports.txt` | `./build.sh` |

The sheet of the LiveArea has a second icon without the logo. It is saved as `vita/art/icon_without_logo.png`. To use it, copy it over `vita/sce_sys/icon0.png` and build again.

## Test without a console

### Linux build

Fast, with pictures and a bot. It needs g++ 13, EGL, GLESv2 and the development packages of FreeType and Vorbis.

```
cd port/host
make -j4 GEN=../build/gen/cpp OUT=../build/host
../build/host/ntraholic <converted data> --save <empty folder> --scene 0 --frames 600 --script <list> --shots <folder>
```

A list has one command per line, starting with the frame. Positions are those of the game, 1920×1080 from the top left.

| Command | Does |
|---|---|
| `pad ok`, `pad +r`, `pad -r`, `stick l 0.5 -1`, `finger 1 960 540`, `finger 1 up`, `rear 0.5 0.5` | Controls of the console: press, hold, let go. `finger 2` is a second one |
| `tap`, `click`, `move`, `key` | Pointer and keys of the PC version |
| `scene 2`, `load 2`, `goto`, `state money 500` | Change of place, load a save, walk to a spot, change a number of the running game |
| `bot story <name>`, `bot replay <name>`, `bot chat 0`, `bot speed 20`, `bot monkey 7`, `bot hands 7`, `bot windows 5` | Plays by itself. `monkey` taps at random, `hands` uses all controls at random, `windows` opens every closed part of the interface of a place once, each for 5 pictures |
| `shot <name>`, `tree <object> <depth>`, `where`, `items`, `list`, `game`, `layers`, `mem` | Picture, objects, pointer, buttons on the page, pictures on the screen, state of the game, what is drawn, memory |
| `call Class.Method`, `show <object>`, `hide <object>` | Calls something of the game, switches an object on or off |
| `bot rest <n>` | The robot that plays a story keeps its hands off for n pictures |
| `bot read`, `bot trip` | Reads every story that starts by itself; `trip` also goes to bed at the inn whenever nothing goes on |
| `rider <late> <miss> <dash at x> <seed> <rides>` | A robot rides: it reacts so many seconds late and misses by up to so many units. One line for each ride |
| `fighter <late> <miss> <seed> <battles> <level> [1]` | The same for battles |
| `cam <x> <y> <size>`, `cam off` | Holds the camera |
| `now`, `shapes`, `near` | State of notices, trip and chat; every hit area beside the size of its drawing; what stands near the character |
| `app weather`, `report`, `feat <what> <n>`, `more <what> <numbers>`, `life`, `music` | The new apps: opens one (`weather`, `tasks`, `trophies`, `gear`, `bank`, `arcade`, `capsule`, `lucky`, `music`) or the morning report, counts something for tasks and trophies, sets what the port keeps with a save, writes all of it into the log |

Settings are environment variables. The useful ones:

| Variable | Does |
|---|---|
| `GAME_FAST=1`, `DRAW_EVERY=<n>` | As fast as possible; draws only every n-th picture, or only those of `shot` |
| `PLAIN=1` | Hides the game's pictures behind grey areas, for working on the interface |
| `SKY=2`, `CAT=1`, `ARCADE=80`, `TROPHIES=1` | Weather (0 sunny, 1 breezy, 2 rain, 3 storm, 4 fog); the cat is there; a robot plays the arcade games, from 0 (badly) to 100 (well); the console takes trophies |
| `FIXES_OFF=1`, `RIDE_OLD=1` | The rules of the original: trip, chat, battle; ride |
| `NOGRADE=1`, `CLEAR=ff00ff` | Without the game's colour effect; colour behind everything |
| `GAME_SEED`, `CLOCK`, `POWER`, `SWAPPED=1`, `OPTS="text_size=2"` | Random numbers, time, battery, console that confirms with ○, settings of the menu |
| `AREA=<MB>` | Size of the picture memory, 111 as on the console |
| `LOADER=100,7`, `SPARE=95` | A clock for the background thread: unpacks 100 MB and reads 7 MB from the card each second, 95 MB of the pack stay in memory. The log then names every picture that would have come too late |
| `ORDER`, `DENS`, `PARTS`, `LETTERS` | Record what the scripts of the table above need |
| `STANDCHECK=<n>` | Every n-th picture is painted a second time without the kept picture, and both are compared pixel by pixel. `SIZE=4` does that in a quarter of the width and height, `NOSTAND=1` switches the kept picture off |
| `PIXELS=<file>`, `PIXLIST=<picture>` | Counts the work of the console's graphics chip for every picture, or lists each drawing of one picture. Needs a build with `make NOGL=1`, which draws nothing and is therefore fast |
| `HASHES=<file>`, `EVERY=<n>` | Writes a check number of every n-th picture and makes all clocks steady. Two builds that draw the same write the same file. `HASHSKIP=x0,y0,x1,y1` leaves out a rectangle, `EVEN=1` only makes the clocks steady |
| `SHAPES=<microseconds>` | How much of a new window is built for one picture, 4000 as on the console. Set it high for `HASHES`, or the first pictures of a window differ |
| `OBJECTS=1` | Names every object that is read, to find those that are read too late |
| `DISK_STOP=<n>` | Ends the program in the n-th step of writing a save |

### Checks of single parts

`make GEN=... OUT=... <OUT>/<name>` in `port/host`:

| Program | Checks |
|---|---|
| `rt_test <story files>` | The story engine against the output of the game's original DLL. Without files: 300,000 random numbers read from text, against the C library |
| `disk_test <folder>` | Writing files with an interruption at every step, and files with damage |
| `space_test <number>` | The division of the picture memory, with 70,000 random pictures |
| `unlz4_test <textures.pack> <number>` | Unpacking of every picture in random pieces, and of damaged data |
| `moc_test <models> <files with positions>` | Live2D models against the positions that are stored in the game |
| `moc_twin <models> <poses>` | Two builds of the Live2D code against each other in random poses. `OLD=<folder>` names the older one. In a build for ARM without it: the vector unit against plain code |
| `vis_test`, `read_test`, `dump` | Hidden parts, reading of Unity's files |

`make GEN=... OUT=<another folder> strict` builds the test program for searching memory mistakes. AddressSanitizer watches the engine, and the memory manager of the C# side locks everything it collects and never hands it out again. Start it with `GC_EVERY=10` to collect every ten pictures, and with `GC_ALLOC=3000` to collect in the middle of the scripts' work as well. Without that a forgotten reference only shows up by chance: in 3 of 349 stories, in the case this was written for.

### Simulated console

This is the closest check without hardware. It links the object files of the VPK and the real vitaGL with stand-ins for Sony's system functions, the graphics chip and the shader compiler, and runs them with `qemu-arm`. `port/sim/input.py` explains the input list. The stand-ins refuse what the console would refuse, such as badly aligned memory, too much memory, wrong picture formats or drawing without settings. `SIM_BOT="20 load 2;500 pad triangle"` plays with commands of the lists above, and `port/sim/simscript.py <list>` turns a whole list into it. The log has marks for tests: `[black]` and `[load]` for the loading screen, `[gc]` and `[heap]` for the memory of C#. `litter` in the list makes 41 MB of garbage, to see the next clean-up. `SIM_TROPHIES` says how the console treats trophies: 0 as without the plugin, 1 as with it, 2 as with it when the setup window fails. The stand-in checks the trophy pack strictly: sums, order, size and colour depth of every picture, points.

```
port/sim/build.sh port/build
port/sim/run.sh port/build <converted data> <input list> 600 <new folder>
```

The same program also runs in the emulator [Vita3K](https://vita3k.org), which has its own copy of the system. `port/sim/emu.sh <build folder>` makes a version for it in which only the graphics chip and the shader compiler are stand-ins, because Sony's shader compiler doesn't come with the emulator. It shows whether start, files, sound, controls, threads and trophies work with a system that somebody else wrote.

### Time on the console

`port/sim/timing/` has a model of the Vita's processor as a plug-in for the emulator, and a count of the graphics chip's work. The first script builds the emulator, the second one times a stretch of the game:

```
port/sim/timing/build.sh <source of QEMU 8.2.2> <folder for the tools>
port/sim/timing/time.sh <folder for the tools> port/build <converted data> <new folder> 500 560 "20 load 2" <folder with a save>
```

A table of the functions that cost the most follows with `LINES_OF_FUNCTIONS=40`. `MODEL=",who=<function>"` also names the functions that call it. `SPEED.md` has the results and explains how far they can be trusted.

### What was tested, and the results

| Check | Result |
|---|---|
| All 91 main stories (in three places) and 14 replays (in two) from start to end, and all 48 phone chats: 349 runs against the records of version 1 | The same course in every run, with the same messages of the game |
| Kept picture: painted a second time in full and compared pixel by pixel, in all 117 stories and replays in their real places and in 266 test lists for menus, phone, windows, minigames, places and saves. With the last changes again: the phone's apps and every window during a storm, 1,500 pictures | More than 72,000 pictures, not one pixel different |
| Interface: every window opened once, 220 in the home, the street and the hot spring. Every picture against a build that lays out texts and shapes the way the original does | No difference in version 2. Not repeated since, because the new art looks different from that build on purpose |
| Collisions in four battles, new against simple calculation | 52,000, all the same to the last bit |
| Figures: 863 pictures of these stories against a build with the simpler calculation | 753 are the same to the last bit. In 94, pixels at edges differ by 1 or 2 of 255 brightness steps, in 16 at most 14 pixels by up to 5 |
| 30 pictures of the interface and the places on the simulated console against the Linux build | Mean difference 0.1 to 2.4 of 255. In three of them it is 5 to 8, because a message or the cursor was still moving at that moment |
| Random use of buttons, sticks, both touch pads and tilting | No crash in 60 runs with 1.58 million pictures on the Linux build. No refusal in 12 runs with 96,000 pictures on the simulated console |
| All 114 stories and replays that the game uses, and all 48 chats, on the simulated console | Nothing refused, always at least 20 of 80 MB for C++ and 41 of 72 MB for C# free |
| AddressSanitizer: 544 test lists, among them 9 rides, 9 battles, the trip and every place in every weather, then all stories and replays in their places, and 144,000 pictures of random input | No memory error |
| The same in the strict mode, where memory that C# no longer uses is locked at once, never handed out again and collected every 10 pictures: 50 test lists, all stories, replays and chats, 108,000 pictures of random input, and 30 runs with collections in the middle of the scripts' work | No access to freed memory |
| Memory over a long time: 10 rounds through three places with every allocation recorded, 45 stories with a change of place each, all 114 stories in one session | 6 KB more after 8 rounds. At most 65 of 80 MB for C++ and 34 of 72 MB for C# |
| Completeness: `converter/check.py` compares all 134,525 objects, 3,538 pictures, 3,486 cut-outs and 1,094 sounds with the PC version | Nothing is missing. With a blackened picture and a sound taken out it reported exactly these two |
| Robots: 540 rides and 720 battles, by the original's rules and by the new ones | No crash. README and the comments in `engine/ride.cpp` and `engine/fixes.cpp` say what the rules change |
| The start of the real VPK, and a test version with title, home, weather app and balcony, in the emulator Vita3K | Runs, nothing refused. Trophies appear in the emulator's own list |
| The 34 shaders with NVIDIA's Cg compiler | No error, no warning |
| Saving: an interruption at each step, 88 in all, 400 damaged files, full and removed memory card, saves of version 1 | The old or the new save is always complete |
| Unpacking: all 9,791 stored pictures, and 9,207 damaged ones | All right. The damaged ones never lead to an access outside of the memory |
| Story engine against the game's original DLL, 155 stories | Same output |
| Numbers read from text by the port's own reader, 452,362 | The same bits as the C library |
| Live2D: 4,300 poses of model parts against the positions stored in the game, on x86 and ARM | All match |
| Walking: 13,700 spots in three places, each reached from the door | 99.7 % reached. The others lie behind furniture |
| Sharpness: stored pixels for each pixel of the screen, everything in every place at every zoom | 1.0 to 1.5 |
| Start without data, with missing or shortened files, without `libshacccg.suprx`, with a broken shader | Clear message on the screen |
| Converter with a wrong folder and with another version of the game | Clear message, nothing is written |
| `build.sh` from an empty folder | Works. Tested with a fresh copy of the repository and the unpacked code instead of the PC game: 14 min 23 s with three jobs while other tests were running. The program code is identical to the delivered one |

What these tests can't show: anything the real system does differently from its documentation. The game was never compared side by side with the running PC version either, only with its files.

## Test on a real Vita

Start with the game and `log.txt`. Its `[speed]` lines show the frame rate, the time for each frame, the memory, how often the game had to wait for a picture, and how fast pictures are unpacked. L + R + SELECT shows the frame rate on the screen.

For more, these tools fit this port. All of them need your Vita connected to your own PC:

| Tool | Use it for |
|---|---|
| [vita-agent-use](https://github.com/shoui520/vita-agent-use) | Lets Claude on your PC install the VPK, press buttons, take screenshots, and read logs and crash files. Needs firmware 3.65 |
| [psp2-tooling](https://github.com/Grarak/psp2-tooling) | Shows where processor and graphics time goes. Tested by its author on a PCH-2000 with 3.65 and Ensō only. It needs Sony's DevKit modules, which you must get yourself |
| `ntraholic.elf` in this folder | The program with its function names, for reading crash files of exactly this `ntraholic.vpk` |
