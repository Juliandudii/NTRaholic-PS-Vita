# 60 pictures a second

**Everything you can see runs at 60 pictures a second in the calculation, with room to spare.** All 117 stories and replays and all 48 chats were played through, {total} pictures. The slowest visible one takes the processor {slow} ms, and 16.7 are allowed. The heaviest place, the phone, takes the graphics chip {top} ms.

This is a calculation with cautious numbers. The port has never run on a real Vita. [Check it on yours](#check-it-on-your-vita) takes a minute.

60 is the least I aimed for, and it is also the most a Vita can show: its screen takes a new picture 60 times a second, never more. Lighter places can't run faster than that. The time they have left protects them against dips.

## What has to be true

1. The processor prepares each picture in less than 16.7 ms.
2. The graphics chip draws it in less than 16.7 ms. Both work side by side: while the chip draws one picture, the processor prepares the next.
3. The game never has to stop for a picture that is still on the memory card.

## Every place

![The heaviest picture of each place against the limit](speed.png)

Milliseconds for each picture on average, and for the heaviest one in brackets.

{table}

- **Processor:** the game's code, the engine and vitaGL on a model of the Vita's Cortex-A9 at 444 MHz.
- **With Sony's library:** the model can't see inside the system. 18.1 µs for each draw and 159 µs for each drawing target are added, the highest values [measured on a real console](https://github.com/xob0t/radical/blob/main/docs/vita-engine.md).
- **Graphics chip:** a count of every pixel of every layer.
- **At the highest price:** the same layers at 0.79 ms for each full screen, again the highest value from a real console. A plain layer took 0.58 ms there.

## Every story, replay and chat

| | |
|---|--:|
| Pictures, in {runs} runs | {total} |
| Visible ones, without black screens and changes of place | {visible} |
| Average, processor | {avg} ms |
| Slowest visible one, processor | {slow} ms |
| Average with Sony's library, always at the most draws of the whole run | {lavg} ms |
| Slowest visible one, counted the same way | {lslow} ms |
| Below 12 ms, counted the same way | {under12} % |

What counts in the end is whether the screen gets a new picture at every refresh. All measured pictures were played against the console's display, once for each of three speeds of the graphics chip. The slowest is the price of the heaviest place, as if every picture were like that one.

| Graphics chip, for every picture | Refreshes without a new picture |
|---|--:|
| 10 ms | {m10} |
| 12.7 ms | {m12} |
| 14.7 ms | {m14} |

Longer pauses are hidden on purpose. A change of place takes about half a second behind a black screen, and C# cleans up its memory (69 ms) only there.

## Waiting for pictures

A background thread loads pictures before they are needed. It follows lists that were recorded while the game played itself: one for each story, each place and the phone. A clock in the test program checked every picture. It read 7 MB from the card and unpacked 100 MB each second, and got no time for anything else.

| | Screen pictures | That waited at all | Longest wait |
|---|--:|--:|--:|
| 117 stories and replays, 3 texts a second | 7,020,000 | 40 | 4.5 ms |
| The same, 1 text a second | 7,020,000 | 41 | 10.9 ms |
| 48 chats | 192,000 | 0 | 0 ms |
| 273 tests of menus, phone, places and minigames | 275,127 | 172 | 10.4 ms |
| Stories on a much slower card and processor (4 MB/s, 60 MB/s) | 7,020,000 | 54 | 20.3 ms, twice |

With two pictures in the queue, a single wait of up to about 18 ms does not show on the screen.

## How the times were found

**The program.** The object files of `ntraholic.vpk` itself, together with the real vitaGL. Only Sony's system functions are replaced by stand-ins.

**The processor.** An emulator hands every instruction to a model of the Cortex-A9 (`port/sim/timing/a9.cpp`): two instructions a cycle, reordering, branch prediction, 32 KB caches, 2 MB second cache, slow writes to graphics memory. Two checks against real hardware:

| | Model, cautious setting used here | Real |
|---|--:|--:|
| CoreMark for each MHz | 3.07 | 3.23 (i.MX 6), 2.9 (Tegra 2) |
| Time to reach memory and caches | 1.2 to 1.8 times longer than on the Vita | [Measured on a retail Vita](https://github.com/devnoname120/vita_cpu_tweaks) |

**The graphics chip.** An SGX543MP4+ at 222 MHz does 8 picture reads and 16 instructions in each cycle. The stand-in counts the pixels of each layer and each shader. Instructions for each shader are taken high: a plain layer costs 0.88 ms in this count and 0.58 ms on a real console. Stored pictures have at most 1.5 pixels for each pixel of the screen, because pictures that are too large make this chip slow.

**The background thread.** 100 MB/s for unpacking comes from the same model, which gives 110. Sony's memory cards read [6.3 to 7.6 MB/s](https://gameranx.com/updates/id/5352/article/just-how-fast-are-the-vita-s-memory-cards-anywar/). About 95 MB of the packed pictures wait in main memory, and everything the stories and places need is among them.

## What made the difference

Processor, milliseconds on average, heaviest in brackets. *Before* is the new version 2 before the work on its speed.

{before}

The largest steps:

- Only what is visible gets prepared: interface, text lines, figures, clip areas. Unchanged parts are kept from the picture before.
- Figures and animation tables get ready in small steps after a change of place, not when they first appear.
- A division of its own. The Vita's processor has no instruction for it, and C# checks each one.
- All letters are drawn beforehand and come with the app.
- A picture memory of its own. vitaGL cleared and searched memory for each new picture, which was the 38 ms hitch when zooming at home. Now it is {zhome} ms.
- Pictures are unpacked in small pieces straight into graphics memory, 2.3 times faster than before.
- Smaller sizes for everything that is seen from far away, and palettes with a quarter of the data.
- The longest wait for a picture in a story went from 53.7 to 4.5 ms.

## What this can't show

- How the real system divides its time between the game and its own tasks.
- What happens when processor and graphics chip want the memory at the same moment.
- Loading times of a real card in a real Vita. The first start and changes of place may take longer than here.

If a place does dip on your Vita, the log below says which one, and *Settings > Display > Pictures per second* has a steady 30.

## Check it on your Vita

1. In the game, hold L and R and press SELECT. The top of the screen now shows pictures per second, how long the processor worked on average and at most, and how many refreshes went without a new picture since you switched it on.
2. Play for a while, then copy `ux0:data/ntraholic/log.txt` to your PC with VitaShell.
3. Look at the `[speed]` lines, one every ten seconds:

| In the line | Means |
|---|---|
| `59.9 pictures/s` | The frame rate. 59.9 is a perfect value |
| `ms of work on average`, `at most` | The processor's part |
| `over 16 ms` | How many pictures took longer than one refresh |
| `waited n times for a picture` | A picture came too late from the card |
| `unpacked n MB of pictures in n ms` | Speed of the background thread, 100 MB/s was assumed |

## Repeat the calculation

`BUILDING.md` explains the simulated console. `port/sim/timing/build.sh` builds the emulator with the model, `port/sim/timing/time.sh` times any stretch of the game:

```
port/sim/timing/build.sh <source of QEMU 8.2.2> <folder for the tools>
port/sim/timing/time.sh <folder for the tools> port/build <converted data> <new folder> 500 560 "20 load 2" <folder with a save>
```
