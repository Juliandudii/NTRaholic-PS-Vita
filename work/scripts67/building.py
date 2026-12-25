f='/tmp/claude-0/s/686048721286/scratchpad/v2/new/BUILDING_new.md'; s=open(f).read()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
sub("| `weather`, `ride`, `money`, `balcony`, `arcade`, `capsules`, `lucky`, `music` | One file for each: forecast, gear and weather in the ride, Gear and Bank, flower boxes and cat, arcade games, capsule machine, scratch card, record player |",
"| `weather`, `ride`, `money`, `balcony`, `arcade`, `capsules`, `lucky`, `music` | One file for each: weather and forecast, gear and weather in the ride, Gear and Bank, flower boxes and cat, arcade games, capsule machine, scratch card, record player |\n| `pins.h` | Written by `art/make_pack.py`: which pixel of a drawing touches the ground or the railing, so that the engine can put it into the scene |")
sub("`port/vita/main.cpp` holds the rest of the console side: start, memory, log files and error screens.","`port/vita/main.cpp` holds the rest of the console side: start, memory, log files and error screens. `port/vita/trophy.cpp` hands won trophies to the console, if the plugin NoTrpDrm lets it.")
sub("### Files in the data folder\n","""### The port's own drawings

Title, settings, pause and saves have a look of their own. Everything new inside the game has to pass as part of the game, so it follows rules that were measured in the game's sprites:

- **Pixels.** Drawn on the grid of the sprites, with hard edges and a dark line one pixel wide, two to four flat tones for each material, no gradients. `art/sprite.py` has the tools and the palettes. A finished drawing goes through `converter/redraw.py` like the sprites themselves, so its lines get the same strength at the same size.
- **Place.** The rooms are seen from above, where a line goes one pixel down for two to the side. Whatever lies on a floor or table is half as high as it is wide. Things that stand or hang somewhere are drawn for exactly that spot: slope, contact and a small hard shadow, light from the upper left, and the size they have beside their neighbours. On the balcony 1 cm along the railing is 1.93 pixels to the side and 0.97 up or down, and 1 cm of height is 2.36 pixels. `art/solid.py` turns simple bodies into such drawings, for example the cat's poses.
- **Letters and frames.** The windows use the game's letters (Liberation Sans, which has the widths of Arial) and its frames with stepped corners. New apps look like the phone's own: flat head bar, white rows, square picture frames.

| File in `port/art/` | Draws |
|---|---|
| `outdoors.py`, `cat.py` | Flower boxes, plants, watering can, cat |
| `props.py`, `tabletop.py` | Capsule machine, record player, town, fog, bank, scratch card, coins |
| `goods.py` | Signs, trophies, gear, crops, the 24 figures, weather, app tiles, hearts and confetti |
| `games.py`, `pixel.py` | Arcade games, the keys on the screen |
| `skin.py`, `vector.py`, `brush.py` | Phone, shop and story parts drawn again after the game's own, menu art, brush strokes |

### Files in the data folder
""")
sub("| The port's own drawings | `art/skin.py` (phone, signs, tiles), `art/toys.py` (gear, plants, cat, capsules), `art/vector.py`, `art/pixel.py` (buttons), `art/brush.py` (brush strokes) | `python art/make_pack.py` |",
"| The port's own drawings | the files in `art/`, see above | `python art/make_pack.py`, which writes `tailor/port.pack` and `engine/pins.h` |\n| Trophies | table `TR` in `engine/life.cpp`, their pictures in `art/goods.py` | `python art/make_trophies.py`, which writes the pack for the console. Numbers of trophies must not change any more once somebody has won them |")
sub("| `call Class.Method`, `show <object>`, `hide <object>` | Calls something of the game, switches an object on or off |","| `call Class.Method`, `show <object>`, `hide <object>` | Calls something of the game, switches an object on or off |\n| `bot rest <n>` | The robot that plays a story keeps its hands off for n pictures |")
sub("| `SKY=2`, `CAT=1`, `ARCADE=80` | Weather (0 sunny, 1 breezy, 2 rain, 3 storm, 4 fog); the cat is there; a robot plays the arcade games, from 0 (badly) to 100 (well) |","| `SKY=2`, `CAT=1`, `ARCADE=80`, `TROPHIES=1` | Weather (0 sunny, 1 breezy, 2 rain, 3 storm, 4 fog); the cat is there; a robot plays the arcade games, from 0 (badly) to 100 (well); the console takes trophies |")
sub("The log has marks for tests: `[black]` and `[load]` for the loading screen, `[gc]` and `[heap]` for the memory of C#.","The log has marks for tests: `[black]` and `[load]` for the loading screen, `[gc]` and `[heap]` for the memory of C#. `litter` in the list makes 41 MB of garbage, to see the next clean-up. `SIM_TROPHIES` says how the console treats trophies: 0 as without the plugin, 1 as with it, 2 as with it when the setup window fails. The stand-in checks the trophy pack strictly: sums, order, size and colour depth of every picture, points.")
open(f,'w').write(s)
