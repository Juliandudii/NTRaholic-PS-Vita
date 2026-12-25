import sys
F='/tmp/claude-0/s/686048721286/scratchpad/v2/new/BUILDING_new.md'
s=open(F).read()
def sub(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
sub("| `skin`, `home`, `phone`, `apps`, `games`, `story` | The game's interface drawn again: display and corner signs, phone and windows, Hints and Stocks, minigames, story box and log |\n",
"| `skin`, `home`, `phone`, `apps`, `games`, `story` | The game's interface drawn again: display and corner signs, phone and windows, Hints and Stocks, minigames, story box and log |\n"
"| `quick`, `fx` | The panel behind the upper edge; hearts, coins and confetti that fly over the screen |\n"
"| `life` | What the new apps have in common: numbers kept with a save, daily tasks, trophies, morning report, and the list of the apps |\n"
"| `weather`, `ride`, `money`, `balcony`, `arcade`, `capsules`, `lucky`, `music` | One file for each: forecast, gear and weather in the ride, Gear and Bank, flower boxes and cat, arcade games, capsule machine, scratch card, record player |\n")
sub("After a change in `engine/`, `runtime/` or `vita/`, `cmake --build build/vita` is enough. After adding a file, run `./build.sh` again: only it looks for new files.",
"After a change in `engine/`, `runtime/` or `vita/`, `cmake --build build/vita` is enough. It also finds new files.")
sub("| The port's own drawings | `art/skin.py` (phone, signs), `art/vector.py`, `art/pixel.py` (buttons), `art/brush.py` (brush strokes) |",
"| The port's own drawings | `art/skin.py` (phone, signs, tiles), `art/toys.py` (gear, plants, cat, capsules), `art/vector.py`, `art/pixel.py` (buttons), `art/brush.py` (brush strokes) |")
sub("| Texts, fonts or sizes in the menus | `art/letters.txt` (which letters of the game's own texts) | `python art/make_letters.py`, so that the letters are drawn beforehand |",
"| Texts, fonts or sizes in the menus | | `python art/make_letters.py <test program> <data> <recordings>`, so that the letters are drawn beforehand. The recordings come from the test program with `LETTERS=<file>`, see below |")
sub("| `call Class.Method`, `show <object>`, `hide <object>` | Calls something of the game, switches an object on or off |\n",
"| `call Class.Method`, `show <object>`, `hide <object>` | Calls something of the game, switches an object on or off |\n"
"| `app weather`, `report`, `feat <what> <n>`, `more <what> <numbers>`, `life`, `music` | The new apps: opens one (`weather`, `tasks`, `trophies`, `gear`, `bank`, `arcade`, `capsule`, `lucky`, `music`) or the morning report, counts something for tasks and trophies, sets what the port keeps with a save, writes all of it into the log |\n")
sub("| `GAME_SEED`, `CLOCK`, `POWER`,","| `SKY=2`, `CAT=1`, `ARCADE=80` | Weather (0 sunny, 1 breezy, 2 rain, 3 storm, 4 fog); the cat is there; a robot plays the arcade games, from 0 (badly) to 100 (well) |\n| `GAME_SEED`, `CLOCK`, `POWER`,")
sub('`SIM_BOT="20 load 2;500 pad triangle"` plays with commands of the lists above.','`SIM_BOT="20 load 2;500 pad triangle"` plays with commands of the lists above, and `port/sim/simscript.py <list>` turns a whole list into it.')
open(F,'w').write(s)
