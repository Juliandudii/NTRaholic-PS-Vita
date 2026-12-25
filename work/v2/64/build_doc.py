f='/tmp/claude-0/s/686048721286/scratchpad/v2/new/BUILDING_new.md'; s=open(f,encoding='utf-8').read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
one("| `moc3`, `live2d`, `anim`, `fast.h`, `solid.h` | Live2D models, animation clips, timelines, the loops over many points |","| `moc3`, `live2d`, `anim`, `fast.h`, `figures.h` | Live2D models, animation clips, timelines, the loops over many points, which parts of a figure need not be drawn |")
one("- **Memory.** The port divides","""- **Kept picture.** `render.cpp` keeps the finished picture of a room or story and compares the list of drawings with the one before. Only the rectangle that changed is painted again. The result is the same to the last bit (`STANDCHECK` below tests that).
- **Memory.** The port divides""")
one("| Which parts of a figure hide others | | `python art/make_solid.py <textures.pack> <recordings>` |","| Which parts of a figure hide others, or are mostly empty | | `python art/make_parts.py <textures.pack> <recordings>`, which writes `engine/figures.h` |")
one("| `ORDER`, `DENS`, `SOLID`, `LETTERS` | Record what the scripts of the table above need |","""| `ORDER`, `DENS`, `PARTS`, `LETTERS` | Record what the scripts of the table above need |
| `STANDCHECK=<n>` | Every n-th picture is painted a second time without the kept picture, and both are compared pixel by pixel. `SIZE=4` does that in a quarter of the width and height, `NOSTAND=1` switches the kept picture off |
| `PIXELS=<file>`, `PIXLIST=<picture>` | Counts the work of the console's graphics chip for every picture, or lists each drawing of one picture. Needs a build with `make NOGL=1`, which draws nothing and is therefore fast |""")
one("| `moc_test`, `vis_test`, `read_test`, `dump` | Live2D models, hidden parts, reading of Unity's files |","""| `moc_test <models> <files with positions>` | Live2D models against the positions that are stored in the game |
| `moc_twin <models> <poses>` | Two builds of the Live2D code against each other in random poses. `OLD=<folder>` names the older one. In a build for ARM without it: the vector unit against plain code |
| `vis_test`, `read_test`, `dump` | Hidden parts, reading of Unity's files |""")
one("`SPEED.md` describes how the time of processor and graphics chip is measured with it.","""### Time on the console

`port/sim/timing/` has a model of the Vita's processor as a plug-in for the emulator, and a count of the graphics chip's work. The first script builds the emulator, the second one times a stretch of the game:

```
port/sim/timing/build.sh <source of QEMU 8.2.2> <folder for the tools>
port/sim/timing/time.sh <folder for the tools> port/build <converted data> <new folder> 500 560 "20 load 2" <folder with a save>
```

A table of the functions that cost the most follows with `LINES_OF_FUNCTIONS=40`. `MODEL=",who=<function>"` also names the functions that call it. `SPEED.md` has the results and explains how far they can be trusted.""")
one("| 251 test lists for menus","| @LISTS@ test lists for menus")
open(f,'w',encoding='utf-8').write(s); print(len(s))
