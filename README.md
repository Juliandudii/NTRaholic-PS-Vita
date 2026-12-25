# Ntraholic for PS Vita

A native port of the PC game. The game's own C# code is translated to C++ and runs on a small engine written for this one game. There is no Unity and no emulation inside.

This is version 3.1. New since version 1: menus made for the Vita, the game's phone and windows drawn again in full sharpness, a character that walks and runs with the left stick and stays sharp at every zoom, touch and animations everywhere, eleven new apps on the phone, painted surroundings behind the rooms, weather, flower boxes and a cat, repairs for what players complained about in the original, saves that survive a power cut, and enough speed for 60 pictures per second (`SPEED.md` has the measurements).

**It has not run on a real Vita yet.** Everything was tested on a Linux build and on a simulated console, because no Vita was connected while this was made. The app also ran in the emulator Vita3K, with a stand-in for the graphics chip. Your first start is the real test. If something fails, `log.txt` shows where (see [below](#if-something-goes-wrong)).

**In the repository on GitHub,** the finished VPK and the converted data are in the folder `game/`, packed with a password; `game/README.md` explains how to unpack them. `STATUS.md` says where the work stands and how to go on developing.

## Install

You need:

- a PS Vita or PS TV with HENkaku or Ensō, with **Enable Unsafe Homebrew** switched on in the HENkaku settings
- VitaShell
- about 400 MB of free space on the memory card

1. **Shader compiler.** The game needs `ur0:data/libshacccg.suprx`. If other vitaGL homebrew already works on your Vita, you have it. If not, the homebrew app ShaRKBR33D installs it.
2. **App.** Copy `ntraholic.vpk` to the Vita and install it with VitaShell.
3. **Data.** Copy the folder `ntraholic` to `ux0:data/`, so that `ux0:data/ntraholic/textures.pack` exists. The next section explains where the folder comes from.
4. Start Ntraholic. The heart in the start picture fills up while the graphics are prepared.

The data can also be on `uma0:`, `imc0:`, `xmc0:`, `grw0:` or `ur0:`, always in `data/ntraholic`.

**If you had version 1:** delete everything in `ux0:data/ntraholic` except the folder `save`, then copy the new data. App and data belong together, the new app does not start with the old data. Your saves stay usable.

**If you had version 2 or 3:** install the new VPK over the old app. The data stays as it is. Don't stay on these versions: they could crash when a second delivery ride began, and sometimes when a new figure was loaded. Their memory also filled up slowly over hours of play.

### Trophies on the Vita itself (optional)

The 36 goals of the *Trophies* app can also appear in the Vita's own trophy list, with a platinum trophy for all of them. The Vita only accepts trophies of homebrew if the plugin [NoTrpDrm](https://github.com/Rinnegatamante/NoTrpDrm) by Rinnegatamante is active. It is made for the firmwares 3.60, 3.65, 3.67 and 3.68. NoNpDrm is a different plugin and doesn't do this.

1. Copy `NoTrpDrm.suprx` to `ur0:tai/`.
2. Open `ur0:tai/config.txt` and add the line `ur0:tai/NoTrpDrm.suprx` below the line `*main`. If your Vita uses `ux0:tai/config.txt`, change that file instead.
3. Restart the Vita.

At its next start the port sets up its trophies once and hands over everything you have already won. *Settings, System, Vita trophies* shows whether it worked. If the setup went wrong, switch that setting off and on again to repeat it.

Without the plugin nothing is missing in the game: the trophies stay in the phone's app, and no error appears. The trophies are for your own console only. **Don't synchronise them with the PlayStation Network**, because Sony doesn't know this trophy set.

## Where the data comes from

The converter makes it from your own copy of the PC game. It only reads the game's files.

- **Windows:** install [Python 3](https://www.python.org/downloads/), then drop the game's folder (the one with `Ntraholic.exe`) on `converter/convert.bat`.
- **Linux:** `converter/convert.sh "<folder of the game>"`

Both create a folder named `ntraholic` next to the converter, 364 MB in size. That takes a while, because many drawings are drawn again in the sizes the Vita needs: 15 to 30 minutes on a PC with four cores. The converter checks that your game is the version the port was made for, and stops if it isn't.

## Controls

Buttons and touch work side by side at any time. The hints on the screen show whichever you used last. The same overview, with a drawing of the console, is under *Settings, Controls, Button overview* and in the pause menu.

**Rooms and streets**

| | |
|---|---|
| Left stick | Walks, and runs when you push it all the way |
| ✕ | Uses what is nearby. The name of it is shown |
| D-pad | Chooses a thing in the room, ✕ then goes there and uses it |
| Right stick | Looks around |
| L and R | Zoom out, zoom in |
| △ | Phone |
| □ | Your things |
| ○ | Back |
| SELECT | Shows the names of everything you can use |
| START | Pause |
| Touch | Tap the floor to walk there, far away to run. Tap a thing to use it. Rest a finger on the floor and the character follows it. Drag to look around, pinch to zoom |
| Phone, by touch | Lift it out of its corner, push it down to put it away |
| Upper edge | Pull it down for the quick panel: loudness, saving, photos, names, night light, pause |

**Stories**

| | |
|---|---|
| ✕ or a tap | Next line |
| R or □, or a resting finger | Fast-forward |
| △ | Auto-read |
| L, or pull down | Story log, with voices |
| ○, or push up | Hides the text |
| Upper edge | Pull it down for loudness, log, night light, settings, pause |

**Menus and phone**

| | |
|---|---|
| D-pad or left stick | Moves |
| ✕, ○ | Chooses, goes back |
| L and R | Section before, next section |
| Right stick | Scrolls |
| Touch | Tap, drag lists and sliders, swipe from page to page. A swipe from the left edge goes back. A tap beside the phone puts it away |
| Resting finger | On a save: delete it or bring the old one back. On an app of the phone: says what it is |

**Minigames**

| | |
|---|---|
| Delivery | ✕ or a tap jumps, ○ faster, △ dashes for 5 parcels |
| Battle | Left stick, D-pad or a dragging finger steers. L, R or ✕ shoots, with a finger on the screen it shoots by itself |
| Arrows | D-pad, left stick, the four buttons, or the arrows on the screen |
| Left and right in turn | L and R, or the left and right half of the screen |
| Rope | Left stick, L and R, or a sliding finger |
| Balcony | ✕ or a tap |

On consoles that confirm with ○, the buttons ✕ and ○ change places everywhere, in the guides too.

## Made for the Vita

None of this is in the PC version. Everything new inside the game is drawn like the game: as pixel art on the grid of its sprites, in their colours, with the game's letters and window frames.

**Moving and touching**

- **The left stick walks the character** through the rooms, the street and the inn, around the furniture. All the way pushed, it runs. The PC game only has it standing there. *Settings, Controls* can turn the stick back into a pointer.
- **Tap to walk.** The character finds its own way to the spot or thing you tap.
- **Names and prompts.** What can be used says what it is and which button uses it. SELECT, or the eye beside the clock, names everything at once.
- **Quick panel** behind the upper edge, with sliders for everything, music and voices.
- **Lists, pages and sliders follow the finger**, with momentum, and small things can be hit from beside.
- **Thumb buttons** on the screen in the minigames, and steering that follows stick or finger directly.
- **Rear touch pad** to look around or to read on, and **tilting** to look. Both are off until you switch them on.

**Saving**

- **Continue** on the title screen goes straight on where you stopped.
- **Automatic saves** at home and at the inn, with the day before kept as well. Every save shows a picture, day, money and played time. An overwritten or deleted save can be brought back.
- **Saves that can't break.** A save is written beside the old one, read back and compared, and only then takes its place. If the power goes off in between, the old save is still complete. Every save carries a checksum: a damaged one is noticed, and the one before it is used.

**New apps on the phone** (swipe to the second and third page)

- **Hints** knows how far you are and gives a hint in steps, from a small nudge to the exact way, only when you ask. It also explains money, energy, suspicion, the week and the skills. If you stay at the same spot for days, a dot on the phone reminds you of it. *Settings, System* can switch that off.
- **Stocks** is a second way to earn. Six firms from the game's world, prices that change four times a day, news that is sometimes only half the truth, and a small payment every Sunday. Buying blindly loses money.
- **Weather** shows how it looks outside, and a forecast that is less sure the further it goes. A tap on the sign beside the day opens it.
- **Tasks** are three small things to do every day, for a little money. Finished days fill a stamp card.
- **Bank** pays 3 % on savings every Sunday, 8 or 20 % on money you lock away for one or two weeks, and lends up to $500 for a week.
- **Gear** has six improvements for the deliveries. They really change the ride.
- **Arcade** has three games, Parcel Tower, Fox Trail and Coin Merge, with records and a cash prize for one of them each day.
- **Capsules** is a machine whose crank you turn with a finger. 24 little figures in four series, and one of them can hang on the phone.
- **Lucky** sells one scratch card a day. Rub the silver off with a finger.
- **Music** is a record player for home, with 15 tunes of the game. A tune unlocks when you have heard it in the game.
- **Trophies** is a cabinet for 36 goals, in bronze, silver and gold. With a plugin they appear on the Vita itself, too (see [above](#trophies-on-the-vita-itself-optional)).

**New in the game's world**

- **Surroundings.** In the PC version a blurred photo lies behind the rooms, taken from the front, while the rooms are drawn at an angle. Now there is a painted neighbourhood in the same perspective: garden, cherry tree, streets and houses around the flat and its balcony, an old quarter with a shrine and a canal around the night market, a garden with a pond, a wooded hill and a river around the inn. It changes with the time of day, and the view stops where it ends.
- **Weather** over all of that and over the ride: sun, breeze, rain, storm and fog. It belongs to the place: drops land on open ground, on the railing and on the water of the baths, petals get smaller when you zoom out, and fog lies as a thin veil over the distance. Rooms stay dry. Nobody likes to deliver in the rain, so rides pay more then.
- **Flower boxes on the balcony**, hooked to the railing, for six kinds of plants. Tap one and the view comes closer. Water it with the can on your finger, pull the weeds, then sell or eat what grows.
- **A cat** that sits on the railing on some days. It can be fed, stroked and played with, and may bring you something.
- **Order of the day** for the delivery ride: bring a number of parcels, or finish without an accident, and there is extra pay.
- **Morning report:** a page with the weather, the plants, the bank and the tasks of the day. *Settings, System* can switch it off.
- **A rebuilt backdrop** for the delivery ride: an endless city in several depths, at full sharpness.

**Comfort**

- **Pause anywhere**, even in the middle of a story or a minigame, with a short 3, 2, 1 before a minigame goes on. A minigame also pauses by itself when the console comes back from standby.
- **Story log** with the voices, **auto-read**, **fast-forward**, and a view without any text.
- **Text** in three sizes, four speeds, and with a lighter or darker background.
- **Photo mode** from the pause menu: hides the display, moves and enlarges the view, and saves the picture to the Photos app.
- **Planner and statistics:** what is coming up on which day, and what you have done so far.
- **Everything you own** on one page, with what it is for.
- **60 or 30 pictures per second**, night light, real clock and battery in the corner, a warning when the battery is low, and separate volumes for music, voices and menu sounds.
- **Less motion** in *Settings, Display* switches all the animations of the menus off.

Hold L and R and press SELECT to show the frame rate.

## What is different from the PC version

- **The interface is drawn again.** Title, settings, saves and pause have a look of their own. The phone, shop, dialogs, status display and minigame pages keep the game's colours, shapes and icons, in full sharpness for this screen. All functions of the originals are still there. The gallery is still the game's own window, unchanged.
- **Pictures are stored at the size in which they are seen**, about 1.2 stored pixels for each pixel of the screen, so that everything looks equally sharp. Nothing is stretched. The figures and many room parts are drawn again from their outlines, with more pixels and unbroken lines, and exist in several sizes. The port always shows the one that fits the zoom.
- **Settings:** "Screen Resolution" is gone, because the Vita has only one.
- **PC saves can't be used.** The port writes its own format to `ux0:data/ntraholic/save`.
- **No Steam and no internet.** Play time is counted on the console, so the ending that needs 120 minutes still unlocks.
- **Simpler effects:** the vignette and the colours of the home scene are there, bloom and film grain are not.
- **Guides** show the Vita's buttons and what you do with them on the Vita.
- **One line of a replay** now says the same as the story it repeats ("in university" instead of "in high school").

- **Nothing is left out or covered up.** All 3,538 pictures, 1,094 sounds and 134,525 objects of the game are in the data. `converter/check.py` compares them with your PC game.

## What was wrong in the PC version and is repaired

Players' comments and the game's own code show what went wrong. The scenes and their minigames are exactly as they were. These things around them have changed:

- **Delivery ride.** A bump used to cost the courier's place for good, so beginners never got home. Now the courier works the way back, stands further left at high speed so that you see more of the road, and can't fly out of the picture any more. A dash slips past everything for a moment. Speed and pay are the same. A robot that reacts like a beginner got home in none of 30 rides before, and in 8 of 30 now.
- **Chat.** Messages come almost twice as fast, and ✕ or a tap brings the next one at once.
- **The trip to the inn.** You can save in your own room there, and loading brings you back there. Before, it led home and straight into the wrong ending. The departure waits for you instead of being possible on one single day, and turning back time no longer leads to days without end. What you missed comes later.
- **Battle.** Some enemies fell and shot twice as fast as they should. Only the middle of your ship counts as hit now, and hearts are easier to catch.
- **Notices and talks** of an earlier game are no longer missing or blocked in a new or loaded one.
- **English texts.** 95 misspelled words and 75 clumsy sentences are corrected. The guide and the shop show the finished texts instead of a first draft.

Your copy is a newer version of the game, in which the developer had already repaired other things that players mention, for example the counters and the marks in the shop.

## If something goes wrong

The port writes `ux0:data/ntraholic/log.txt` and keeps the log of the start before as `log_before.txt`. Every ten seconds it adds a `[speed]` line with frame rate, times, memory and number of draws.

| What you see | What to do |
|---|---|
| "The game's data is missing", "is incomplete" or "doesn't fit this version" | Copy the folder `ntraholic` again, completely. The message names the files |
| "libshacccg.suprx is missing" | Install it with ShaRKBR33D |
| "The game can't draw" | Install libshacccg again and restart the console. If it stays, look at the end of `log.txt` |
| Pictures with wrong colours or stripes | Hold L while the game starts. That turns on *Compatible pictures* (Settings › System), which stores them in the simplest format; nothing is left out |
| The app can't be installed or doesn't start | Switch on Enable Unsafe Homebrew |
| "Saving failed" | The memory card is probably full. The save from before is still there |
| "... was damaged" | The message says what was used instead, usually the save before it. "Damaged" in the list means that neither could be read |
| A crash (C2-12828-1) | Keep `log.txt` and the newest `psp2core` file from `ux0:data/`. They show where it happened |

## Known limits

- **Not tried on a console:** speed, loading times and memory use are measured on models and stand-ins. So are the trophies, the photo export, the rear touch pad, tilting and the battery display, which depend on real hardware. If left and right are the wrong way round somewhere, switch that setting off and tell me.
- **A short black pause** when you change the place or start a story is normal. The next pictures are read then, as on the PC.
- **Not every comment online could be checked** in the game. The ones above were.
- The converter was tested on Linux. `convert.bat` was not tried on Windows, but all the packages it installs exist for Windows with Python 3.10 to 3.14.
- The port's own texts are in English only. The game's other four languages still work for the stories, but the new menus stay English.

## What is in this folder

| | |
|---|---|
| `ntraholic.vpk` | The app |
| `ntraholic.elf` | The same program with function names, only for reading crash files |
| `converter/` | Makes the data folder from the PC game, and checks that everything is in it |
| `CHANGES.md` | Every change, up to version 3.1 |
| `SPEED.md` | Why the port reaches 60 pictures per second: how it was measured, and the results |
| `BUILDING.md` | How the port works, how to build and test it |
| `ANALYSIS.md` | What the PC game consists of |
| `DOCS.md` | Sources and facts about the Vita |
| `port/` | All source code. It contains no files of the game |
| `data/` | Tables from the analysis: textures, sounds, scenes, shaders, file hashes |

## Before you share it

`ntraholic.vpk` and `ntraholic.elf` contain the game's own code, and the data folder contains its art and sound. Keep them to yourself unless the game's developer agrees. The source code and the converter contain neither. Don't share `libshacccg.suprx`, it belongs to Sony.
