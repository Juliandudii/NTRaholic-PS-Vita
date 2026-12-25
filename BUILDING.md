# How the port works, and how to build and test it

You only need this file to change the port. To play, see `README.md`.

## How it works

The PC game is a Unity 2020.3 game with its C# code in ordinary DLLs. The port has four parts:

| Part | What it does | Where |
|---|---|---|
| Translator | Reads the game's DLLs and writes C++. Only code the game can reach is translated, together with the parts of Unity's C# libraries, Live2D, Spine, Ink, DOTween and TextMeshPro that it uses | `port/il2c/` |
| Runtime | What C# needs to run: garbage collector, strings, exceptions, number formatting | `port/runtime/` |
| Engine | What Unity's native side did: scenes, sprites, interface, text, animation, sound, touch, saves | `port/engine/` |
| Converter | Shrinks the pictures and sounds of the PC game, 5.6 GB to 324 MB | `converter/convert.py` |

The Vita compiler builds the first three into one program. Graphics go through vitaGL. Nothing from the game is stored in `port/`: the translated code is made from your DLLs during the build, and changed sentences are kept as single replaced words.

`port/engine/`:

| Files | Job |
|---|---|
| `loop`, `objects`, `classes`, `sfile`, `unity_types` | Frame loop, scenes, coroutines, objects, reading Unity's files |
| `transform`, `ui`, `text` | Positions, interface layout, fonts |
| `gfx`, `tex`, `render`, `post`, `shaders.h` | Materials, picture loading, drawing, vignette and colours |
| `moc3`, `live2d`, `anim` | Live2D models, animation clips, timelines |
| `audio`, `phys2d`, `misc` | Sound, physics of the minigames, particles and other small things |
| `pad`, `input` | The Vita's controls. `pad.cpp` decides what each button does in each situation |
| `tailor` | Everything changed to fit the Vita: words, button pictures, help page, larger phone, pointer speed |

`port/vita/main.cpp` holds the rest of the console side: start, memory, log files and error screens.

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

The result is `port/build/ntraholic.vpk`. A second folder name after the game's chooses another place. After a change in `engine/`, `runtime/` or `vita/`, `cmake --build build/vita` is enough.

Only needed when you change these things:

| To change | Edit | Then run |
|---|---|---|
| Words and button guides | `art/make_texts.py` | `python art/make_texts.py` |
| Button pictures, controls page | `art/vector.py`, `art/pixel.py` | `python art/make_pack.py` |
| LiveArea pictures | `vita/art/livearea_sheet.png` | `python vita/make_livearea.py` |
| Manual | `vita/make_manual.py` | `python vita/make_manual.py` |
| Characters in the fonts | `data/glyphs.txt` or the texts | `python assets/make_fonts.py`; its first lines list the arguments |
| Unity classes the engine reads | `assets/gen_readers.py` | `python assets/gen_readers.py` |

The sheet has a second icon without the logo. It is saved as `vita/art/icon_without_logo.png`. To use it, copy it over `vita/sce_sys/icon0.png` and build again.

## Test without a console

**Linux build.** Fast, with pictures and a bot. It needs g++ 13, EGL, GLESv2 and the development packages of FreeType and Vorbis.

```
cd port/host
make -j4 GEN=../build/gen/cpp OUT=../build/host
../build/host/ntraholic <converted data> --save <empty folder> --scene 0 --frames 600 --script <list> --shots <folder>
```

A list has one command per line, starting with the frame: `60 click 960 865`, `300 pad +cross`, `400 shot name`, `500 bot story <name>`, `500 bot monkey 7`. `main.cpp` and `bot.cpp` contain the full set.

**Simulated console.** This is the closest check without hardware. It links the object files of the VPK and the real vitaGL with stand-ins for Sony's system functions, the graphics chip and the shader compiler, and runs them with `qemu-arm`. `port/sim/input.py` explains the input list. The stand-ins refuse what the console would refuse, such as badly aligned memory, too much memory, wrong picture formats or drawing without settings.

```
port/sim/build.sh port/build
port/sim/run.sh port/build <converted data> <input list> 600 <new folder>
```

### What was tested, and the results

| Check | Result |
|---|---|
| 29 pictures from the menu, home, story, save page, balcony, market, both minigames and the hot spring: Linux build against simulated console | On average at most 1.2 of 255 brightness steps apart |
| All 91 main stories and 14 replays from start to end | All finish. 104 of them ran on the simulated console, `story6` on the Linux build, because it needs a special starting point |
| All 48 phone chats on the simulated console | No errors. 46 logs match the Linux build line by line, the other two pick their answers at random |
| Random tapping, up to 60,000 frames a run, on the Linux, ARM and simulated builds | No crash |
| Story engine against the game's original DLL, 155 stories | Same output |
| Live2D: 4,300 poses of model parts against the positions stored in the game | All match |
| Save, load, and load after a power cut while saving | Works |
| Start without data, with missing or shortened files, without `libshacccg.suprx`, with a broken shader | Clear message on the screen |
| Converter with a wrong folder and with another version of the game | Clear message, nothing is written |
| `build.sh` from an empty folder | Same program as the one tested, except for the build time in it |

What these tests can't show: speed, loading times, real memory use, Sony's shader compiler, and anything the real system does differently from its documentation. The game was never compared side by side with the running PC version either, only with its files.

## Test on a real Vita

Start with the game and `log.txt`. Its `[speed]` lines show the frame rate and the time per frame for each scene.

For more, these tools fit this port. All of them need your Vita connected to your own PC:

| Tool | Use it for |
|---|---|
| [vita-agent-use](https://github.com/shoui520/vita-agent-use) | Lets Claude on your PC install the VPK, press buttons, take screenshots, and read logs and crash files. Needs firmware 3.65 |
| [psp2-tooling](https://github.com/Grarak/psp2-tooling) | Shows where processor and graphics time goes. Tested by its author on a PCH-2000 with 3.65 and Ensō only. It needs Sony's DevKit modules, which you must get yourself |
| `ntraholic.elf` in this folder | The program with its function names, for reading crash files of exactly this `ntraholic.vpk` |

If a scene is too slow, look first at the number of draws in the `[speed]` line, then at the second camera pictures in home and hot spring, and at the size of the picture cache (`g_texBudget` in `vita/main.cpp`).
