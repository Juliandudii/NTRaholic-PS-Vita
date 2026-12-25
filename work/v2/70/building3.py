p='/tmp/claude-0/s/686048721286/scratchpad/v2/new/BUILDING_new.md'; s=open(p).read()
def sub(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
sub('| `walk` | The character walks: floors, furniture, finding a way, what stands in front of what |','| `walk` | The character walks and runs: floors, furniture, finding a way, what stands in front of what |\n| `land` | The painted surroundings of the balcony, the flat, the night market and the inn: which squares are needed, where rain can land, how far the camera may go |\n| `fixes` | What was wrong in the game itself: events of the trip, pace of the chats, scripts and hit areas in the battle. The rules of the ride are in `ride`, saving on the trip in `app` |')
sub('- **Memory.** The port divides about 109 MB','- **Stories.** The game names a story one second before it opens, behind a black screen. The port uses that second: `story_ahead` in `tailor.cpp` reads the voices and takes the text apart in small steps, so that the first picture isn\'t late.\n- **Memory.** The port divides about 109 MB')
sub('### Files in the data folder','''### The surroundings

In the PC game a blurred photo, taken from the front, lies behind rooms that are drawn at an angle. The port has drawn surroundings instead, in the same view as the rooms.

- **One world in centimetres.** x goes down to the right, y down to the left, z up. `art/land.py` turns that into pixels with the numbers above and shades walls, roofs and ground. The game's own rooms were measured first, so they stand exactly where a house of that shape has them. Balcony and flat share one apartment house. All rooms and both baths of the inn are parts of one wing, and the program shows it with the upper floor cut open, or with its roof while the baths are on.
- **Times of day.** Each pixel holds a number for its material. Morning, afternoon, evening and night are four lists of colours for the same drawing, plus lamps and lit windows. The night market has two of them, the inn is always at night like in the game.
- **Squares.** `art/make_land.py` paints the world in up to six sizes, cuts it into squares of 256 pixels with a border of one, gives each as few colours as it needs, and writes `tailor/land.pack`. The program keeps only the squares of the present place in memory (9.3 MB at most). The background thread reads them, and those next to the picture are unpacked before the camera gets there. If one is missing after all, it is read at once, so there is never a hole.
- **What the pack also knows:** where the ground is open, so that rain lands there; which part of the picture the house covers, so that fog lies behind it and gets thinner towards its foot; how far the camera may go.
- **The bar** opens inside its own street: `land_frame` collects the street's sprites, and `render.cpp` draws them darkened below the room.

| File in `port/art/` | Draws |
|---|---|
| `land.py`, `yard.py` | The tools: ground, walls, roofs, windows, plants, cars, people\'s things |
| `block.py` | Balcony and flat: apartment house, garden, streets, neighbours |
| `market.py` | Night market: old quarter, shrine, canal |
| `inn.py` | Inn: wing with veranda, garden, hill, river |
| `hidden.npz` | Where the game's own rooms cover the drawing for good, one bit for each pixel. Nothing is painted there |

### Files in the data folder''')
sub('| `files.txt` | Names and sizes. The app compares them at the start |','| `files.txt` | Names and sizes. The app compares them at the start |\n\n`converter/check.py <game> <converted folder>` compares all of it with the PC game: every object, picture, cut-out and sound. It decodes the pictures with another library than the converter does.')
sub('| Trophies | table `TR`','| The surroundings of a place | `art/block.py`, `art/market.py`, `art/inn.py`; each shows a part when started alone | `python art/make_land.py`, which writes `tailor/land.pack`. About 25 minutes the first time, then only what has changed |\n| Slips in the English texts | `art/typos.tsv`, `GRAMMAR` in `art/make_texts.py` | `python art/make_texts.py` |\n| Trophies | table `TR`')
sub('| `bot rest <n>` | The robot that plays a story keeps its hands off for n pictures |','| `bot rest <n>` | The robot that plays a story keeps its hands off for n pictures |\n| `bot read`, `bot trip` | Reads every story that starts by itself; `trip` also goes to bed at the inn whenever nothing goes on |\n| `rider <late> <miss> <dash at x> <seed> <rides>` | A robot rides: it reacts so many seconds late and misses by up to so many units. One line for each ride |\n| `fighter <late> <miss> <seed> <battles> <level> [1]` | The same for battles |\n| `cam <x> <y> <size>`, `cam off` | Holds the camera |\n| `now`, `shapes`, `near` | State of notices, trip and chat; every hit area beside the size of its drawing; what stands near the character |')
sub('| `GAME_SEED`, `CLOCK`','| `FIXES_OFF=1`, `RIDE_OLD=1` | The rules of the original: trip, chat, battle; ride |\n| `NOGRADE=1`, `CLEAR=ff00ff` | Without the game\'s colour effect; colour behind everything |\n| `GAME_SEED`, `CLOCK`')
sub('### Time on the console','''The same program also runs in the emulator [Vita3K](https://vita3k.org), which has its own copy of the system. `port/sim/emu.sh <build folder>` makes a version for it in which only the graphics chip and the shader compiler are stand-ins, because Sony's shader compiler doesn't come with the emulator. It shows whether start, files, sound, controls, threads and trophies work with a system that somebody else wrote.

### Time on the console''')
open(p,'w').write(s); print(len(s.split('\n')))
