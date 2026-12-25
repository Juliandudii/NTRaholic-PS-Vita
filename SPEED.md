# 60 pictures a second

On the console model, the game holds 60 pictures a second in every place, story, replay and chat. Not one refresh of the screen goes by without a new picture.

This is a calculation with cautious numbers. The port has never run on a real Vita. [Check it on yours](#check-it-on-your-vita) takes a minute.

60 is the least I aimed for, and it is also the most a Vita can show: its screen takes a new picture 60 times a second, never more. Lighter places can't run faster than that. The time they have left protects them against dips.

## What has to be true

1. The processor prepares a picture in 16.7 ms, and the graphics chip draws it in 16.7 ms. Both work side by side: while the chip draws one picture, the processor prepares the next.
2. The game never has to stop for a picture that is still on the memory card.

There is one finished picture in reserve. A single picture may therefore take the processor up to 33.3 ms, minus the time the chip needs for it, before anyone sees a dip. This happens when a new figure appears.

## Every place

![The heaviest picture of each place against the limit](speed.png)

Milliseconds for each picture on average, and for the heaviest one in brackets.

| Place | Processor | with Sony's library | Graphics chip | at the highest price | Draws |
|---|--:|--:|--:|--:|--:|
| Title | 3.7 (3.8) | 4.7 (4.8) | 2.9 (3.2) | 5.2 (5.4) | 40 |
| Settings | 4.1 (4.2) | 5.1 (5.2) | 3.8 (3.8) | 6.0 (6.1) | 39 |
| Home, by day | 6.4 (8.2) | 8.7 (10.4) | 11.0 (11.0) | 12.3 (12.3) | 106 |
| Walking at home | 5.2 (6.9) | 7.2 (9.1) | 8.6 (9.9) | 9.5 (11.1) | 104 |
| Home, evening | 5.9 (7.5) | 8.4 (10.1) | 9.3 (9.4) | 10.5 (10.7) | 105 |
| Home, midnight | 5.3 (7.1) | 7.5 (9.3) | 8.7 (8.7) | 9.9 (9.9) | 104 |
| Phone | 7.6 (7.8) | 9.1 (9.3) | 4.8 (4.8) | 5.2 (5.2) | 68 |
| Night street | 3.6 (3.9) | 4.4 (4.6) | 4.3 (4.4) | 5.0 (5.0) | 32 |
| Balcony | 3.1 (3.6) | 3.4 (3.9) | 0.8 (1.1) | 1.2 (1.6) | 20 |
| Going out | 1.4 (1.7) | 2.0 (2.2) | 5.0 (5.0) | 6.6 (6.7) | 21 |
| Delivery ride | 1.2 (1.6) | 1.7 (2.2) | 3.1 (3.2) | 4.5 (4.7) | 22 |
| Battle | 1.2 (1.7) | 1.6 (2.1) | 3.1 (3.3) | 4.2 (4.4) | 17 |
| Hot spring | 3.6 (3.8) | 5.3 (5.4) | 3.9 (4.0) | 5.6 (5.7) | 74 |
| First story | 4.3 (8.1) | 5.9 (9.9) | 9.7 (11.0) | 10.8 (12.2) | 85 |
| Chat | 2.8 (6.6) | 3.1 (6.9) | 2.2 (2.2) | 3.2 (3.3) | 10 |
| Zooming at home | 5.3 (10.7) | 7.4 (13.8) | 6.8 (10.4) | 7.5 (11.6) | 158 |
| Zooming in the street | 3.0 (4.9) | 3.4 (5.9) | 1.5 (4.1) | 1.9 (5.0) | 50 |
| Zooming on the balcony | 2.0 (3.1) | 2.9 (4.3) | 1.2 (2.8) | 1.7 (3.5) | 65 |
| Zooming at the hot spring | 2.7 (4.9) | 4.0 (6.7) | 2.6 (4.8) | 4.0 (6.9) | 85 |

- **Processor:** the game's code, the engine and vitaGL on a model of the Vita's Cortex-A9 at 444 MHz.
- **With Sony's library:** the model can't see inside the system. 18.1 µs for each draw and 159 µs for each drawing target are added, the highest values [measured on a real console](https://github.com/xob0t/radical/blob/main/docs/vita-engine.md).
- **Graphics chip:** a count of every pixel of every layer.
- **At the highest price:** the same layers at 0.79 ms or more for each full screen, again the highest value from a real console. A plain layer took 0.58 ms there. All sentences about the chip below use this price.

## Every story, replay and chat

All 162 of them were played from start to end on the model, 181,107 pictures. 172,909 of them are visible, the others belong to black screens and changes of place.

| Visible pictures | Average | 99 of 100 below | Slowest | Longer than 16.7 ms |
|---|--:|--:|--:|--:|
| Processor | 3.6 ms | 8.3 ms | 16.5 ms | 0 |
| Processor with Sony's library | 4.3 ms | 9.8 ms | 17.1 ms | 1 |
| Graphics chip | 3.8 ms | 13.0 ms | 16.0 ms | 0 |

What counts in the end is whether the screen gets a new picture at every refresh. So all pictures were played against the console's display, each with its own times of both chips:

| | Refreshes without a new picture |
|---|--:|
| As calculated | 0 |
| If both chips need 10 % longer for everything | 3 |
| If both chips need 20 % longer for everything | 177 |
| If both chips need 30 % longer for everything | 1,335 |
| If both chips need 40 % longer for everything | 3,658 |
| If both chips need 50 % longer for everything | 4,341 |

So there is about a tenth of time to spare before the first dips would show, and they would stay rare: 177 missed refreshes in 172,909 pictures if everything took 20 % longer. The one picture that is over the limit with Sony's library is the first of a story, right after the black screen. The picture in reserve covers it.

The graphics chip's work was counted for more than that: all stories, replays and chats, and 451 tests of menus, phone, apps, places, zooming and minigames. That is 745,761 pictures. **Two are over the limit**, by 0.3 ms at most. Both come from a robot that opens one window after the other faster than anyone can.

## The moments in between

Stories and fixed places don't show everything. A tap on a far spot, a save while walking, a window that opens for the first time: such moments last a single picture. So three more things ran on the model.

| Visible pictures | How many | Average | 99 of 100 below | Slowest | Longer than 16.7 ms |
|---|--:|--:|--:|--:|--:|
| Every window of every place, opened once | 7,211 | 3.3 ms | 9.6 ms | 13.2 ms | 0 |
| 481 tests of menus, phone, apps, places and minigames | 297,782 | 4.1 ms | 8.5 ms | 18.5 ms | 1 |
| Random buttons, sticks and fingers everywhere | 10,063 | 3.1 ms | 7.2 ms | 17.8 ms | 1 |

Two of these pictures are over the limit. In one, the test starts a story in the wrong place, so its pictures weren't loaded ahead. In the other, random play had switched the game to Chinese, and its large font had to be opened. Neither happens when you play in English, and the picture in reserve hides both.

These tests found the stops that mattered most. All of them are fixed:

| The slowest picture | Before | Now |
|---|--:|--:|
| Taking a photo | 394 ms | 9.7 ms |
| Automatic save | 320 ms | 8.4 ms |
| Tapping a far spot to walk there | 143 ms | 8.9 ms |
| A figure that appears at the hot spring | 139 ms | 9.9 ms |
| Two figures collide in the battle | 114 ms | 4.5 ms |
| Opening a window in the street | 45 ms | 11.9 ms |
| Opening a window at the hot spring | 36 ms | 9.1 ms |

**One is left.** C# has to tidy up its memory now and then, which takes 42 ms at home and 32 ms elsewhere. The port does it behind loading screens, and while a menu is open and nothing is touched. If neither happens for about an hour at home, it comes in the middle of the game, and one picture stays a little longer than the others. In the street, the battle and the ride there is hardly anything to tidy up.

**Longer pauses are hidden on purpose.** A change of place needs 0.5 to 1.9 seconds of the processor's time, plus the time of the memory card. The loading screen with the filling heart is there for so long.

## Waiting for pictures

A background thread loads pictures before they are needed. It follows lists that were recorded while the game played itself: one for each story, each place and the phone. A clock in the test program checked every picture. It read 7 MB from the card and unpacked 100 MB each second, and got no time for anything else.

| | Screen pictures | That waited at all | Longest wait |
|---|--:|--:|--:|
| All stories and replays | 6,840,000 | 382 | 10.9 ms |
| The same, with three times as long for each text | 6,840,000 | 410 | 10.9 ms |
| All chats | 192,000 | 240 | 1.7 ms |
| 266 tests of menus, phone, places and minigames | 275,057 | 1,061 | 20.6 ms |
| All stories on a console and a card that are half as fast | 6,840,000 | 379 | 24.2 ms |

With one finished picture in reserve, a single wait of up to about 15 ms does not show on the screen. Most of these waits are shorter than 2 ms. Only the longest ones on the slower console might show. The longest one in the tests comes from the story that was started in the wrong place.

## How the times were found

**The program.** The object files of `ntraholic.vpk` itself, together with the real vitaGL. Only Sony's system functions are replaced by stand-ins.

**The processor.** An emulator hands every instruction to a model of the Cortex-A9 (`port/sim/timing/a9.cpp`): two instructions a cycle, reordering, branch prediction, 32 KB caches, 2 MB second cache, preload instructions as [ARM's manual](https://support.arm.com/documentation/100511/0401/level-1-memory-system/data-prefetching/the-pld-instruction) describes them, slow writes to graphics memory. Two checks against real hardware:

| | Model, cautious setting used here | Real |
|---|--:|--:|
| CoreMark for each MHz | 3.07 | 3.23 (i.MX 6), 2.9 (Tegra 2) |
| Time to reach memory and caches | 1.2 to 1.8 times longer than on the Vita | [Measured on a retail Vita](https://github.com/devnoname120/vita_cpu_tweaks) |

**The graphics chip.** An SGX543MP4+ at 222 MHz does 8 picture reads and 16 instructions in each cycle. The pixels of each layer and each shader are counted. Instructions for each shader are taken high: a plain layer costs 0.88 ms in this count and 0.58 ms on a real console. Stored pictures have at most 1.5 pixels for each pixel of the screen, because pictures that are too large make this chip slow.

**Both together.** The number of drawings of each picture was noted by the simulated console and by the count for the graphics chip, with the same version of the program. In the stories and chats they agree in 93.7 % of the pictures, and in 95.9 % they differ by two drawings at most. So the two times belong to the same picture. In the rooms, the weather is drawn by lot in each run, and rain makes the console paint more.

**The background thread.** 100 MB/s for unpacking comes from the same model, which gives 110. Sony's memory cards read [6.3 to 7.6 MB/s](https://gameranx.com/updates/id/5352/article/just-how-fast-are-the-vita-s-memory-cards-anywar/). About 95 MB of the packed pictures wait in main memory, and everything the stories and places need is among them.

## What made the difference

Processor, milliseconds on average, heaviest in brackets. *Before* is the new version 2 before the work on its speed.

| Place | Before | Now |
|---|--:|--:|
| Title | 7.4 (7.7) | 3.7 (3.8) |
| Settings | 8.2 (8.8) | 4.1 (4.2) |
| Home, by day | 8.5 (12.1) | 6.4 (8.2) |
| Walking at home | 8.4 (12.5) | 5.2 (6.9) |
| Home, evening | 7.9 (11.0) | 5.9 (7.5) |
| Phone | 10.8 (14.8) | 7.6 (7.8) |
| Night street | 4.2 (6.3) | 3.6 (3.9) |
| Balcony | 2.8 (3.7) | 3.1 (3.6) |
| Going out | 2.5 (5.1) | 1.4 (1.7) |
| Delivery ride | 6.8 (31.0) | 1.2 (1.6) |
| Battle | 1.7 (2.9) | 1.2 (1.7) |
| Hot spring | 3.7 (6.0) | 3.6 (3.8) |
| First story | 7.8 (78.6) | 4.3 (8.1) |
| Chat | 3.3 (9.2) | 2.8 (6.6) |

Graphics chip, all stories and replays:

| | Before | Now |
|---|--:|--:|
| Pictures over 16.7 ms | 5,883 of 205,701 | 0 of 178,701 |
| Heaviest picture | 31.6 ms | 16.0 ms |
| Average | 8.8 ms | 3.8 ms |

The largest steps:

- **The finished picture is kept.** Only the rectangle that changed is painted again. A text that is being read costs almost nothing. The weather rests while a page of the phone is open, and new letters no longer count as a change, so the room stays as it is behind the page (19.2 to 12.2 ms during a storm at home).
- **What is hidden is not drawn:** rooms behind a story picture, empty parts of large drawings, parts of a figure that lie behind others.
- **Figures** are worked out in one pass, only as far as they are seen, and their parts are sent as few large drawings instead of many small ones. Everything a new figure needs is prepared in small steps before it appears.
- **Interface:** only visible texts and shapes are prepared, and unchanged ones are kept. A new window is built in portions that fit into a picture, so its last parts may appear a few pictures after the first.
- **Collisions** in the battle look closely only at the parts of two figures that can touch. 52,000 of them gave exactly the same result as before.
- **Less rubbish for C#:** its lists made an object for each comparison. The translator leaves that out now, and the memory fills almost four times more slowly at home.
- **A division of its own.** The Vita's processor has no instruction for it, and C# checks each one.
- **The painted surroundings** are requested square by square, at most 48 ahead for each picture. When the view jumps at the baths, the slowest picture now takes 15 instead of 20 ms.
- **All letters** are drawn beforehand and come with the app.
- **A picture memory of its own.** vitaGL cleared and searched memory for each new picture, which was a 38 ms hitch when zooming at home. Now it is 10.7 ms.
- **Pictures are unpacked in small pieces** straight into graphics memory, 2.3 times faster than before.
- **Smaller sizes** for everything that is seen from far away, and palettes with a quarter of the data.
- The longest wait for a picture in a story went from 53.7 to 4.5 ms.

## What this can't show

- How the real system divides its time between the game and its own tasks.
- What happens when processor and graphics chip want the memory at the same moment.
- Whether a card in a real Vita is slower than the 7 MB/s used here.
- Loading times on a real Vita. The first start and changes of place may take longer than here.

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

`BUILDING.md` has the commands, under *Time on the console*.
