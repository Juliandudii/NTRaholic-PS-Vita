p='/home/user/ntraholic-vita-port/README.md'; s=open(p).read()
def sub(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
sub("""This is version 3. New since version 1: menus made for the Vita, the game's phone and windows drawn again in full sharpness, a character that walks with the left stick and stays sharp at every zoom, touch and animations everywhere, eleven new apps on the phone, weather, flower boxes and a cat, saves that survive a power cut, and enough speed for 60 pictures per second (`SPEED.md` has the measurements).""",
"""This is version 3.1. New since version 1: menus made for the Vita, the game's phone and windows drawn again in full sharpness, a character that walks and runs with the left stick and stays sharp at every zoom, touch and animations everywhere, eleven new apps on the phone, painted surroundings behind the rooms, weather, flower boxes and a cat, repairs for what players complained about in the original, saves that survive a power cut, and enough speed for 60 pictures per second (`SPEED.md` has the measurements).""")
sub("""**It has not run on a real Vita yet.** Everything was tested on a Linux build and on a simulated console, because no Vita was connected while this was made.""",
"""**It has not run on a real Vita yet.** Everything was tested on a Linux build and on a simulated console, because no Vita was connected while this was made. The app also ran in the emulator Vita3K, with a stand-in for the graphics chip.""")
sub("""**If you had version 2:** install the new VPK over the old app. The data stays as it is.""","""**If you had version 2 or 3:** install the new VPK over the old app. The data stays as it is. Don't stay on 3.0: it could crash when you started a second delivery ride.""")
sub("""| Left stick | Walks |""","""| Left stick | Walks, and runs when you push it all the way |""")
sub("""| Touch | Tap the floor to walk there, tap a thing to use it.""","""| Touch | Tap the floor to walk there, far away to run. Tap a thing to use it.""")
sub("""through the rooms, the street and the inn, around the furniture. The PC game only has it standing there.""","""through the rooms, the street and the inn, around the furniture. All the way pushed, it runs. The PC game only has it standing there.""")
sub("""- **Automatic saves** at home, with the day before kept as well.""","""- **Automatic saves** at home and at the inn, with the day before kept as well.""")
sub("""**New in the game's world**

- **Weather** over the street, the balcony and the ride: sun, breeze, rain, storm and fog. It belongs to the place: drops land on open ground and on the railing, and petals get smaller when you zoom out.""",
"""**New in the game's world**

- **Surroundings.** In the PC version a blurred photo lies behind the rooms, taken from the front, while the rooms are drawn at an angle. Now there is a painted neighbourhood in the same perspective: garden, cherry tree, streets and houses around the flat and its balcony, an old quarter with a shrine and a canal around the night market, a garden with a pond, a wooded hill and a river around the inn. It changes with the time of day, and the view stops where it ends.
- **Weather** over all of that and over the ride: sun, breeze, rain, storm and fog. It belongs to the place: drops land on open ground, on the railing and on the water of the baths, petals get smaller when you zoom out, and fog lies as a thin veil over the distance. Rooms stay dry.""")
sub("""## If something goes wrong

The port writes""","""- **Nothing is left out or covered up.** All 3,538 pictures, 1,094 sounds and 134,525 objects of the game are in the data. `converter/check.py` compares them with your PC game.

## What was wrong in the PC version and is repaired

Players' comments and the game's own code show what went wrong. The scenes and their minigames are exactly as they were. These things around them have changed:

- **Delivery ride.** A bump used to cost the courier's place for good, so beginners never got home. Now the courier works the way back, stands further left at high speed so that you see more of the road, and can't fly out of the picture any more. A dash slips past everything for a moment. Speed and pay are the same. A robot that reacts like a beginner got home in none of 30 rides before, and in 8 of 30 now.
- **Chat.** Messages come almost twice as fast, and ✕ or a tap brings the next one at once.
- **The trip to the inn.** You can save in your own room there, and loading brings you back there. Before, it led home and straight into the wrong ending. The departure waits for you instead of being possible on one single day, and turning back time no longer leads to days without end. What you missed comes later.
- **Battle.** Some enemies fell and shot twice as fast as they should. Only the middle of your ship counts as hit now, and hearts are easier to catch.
- **Notices and talks** of an earlier game are no longer missing or blocked in a new or loaded one.
- **English texts.** About 90 misspelled words and 55 clumsy sentences are corrected.

Your copy is a newer version of the game, in which the developer had already repaired other things that players mention, for example the counters and the marks in the shop.

## If something goes wrong

The port writes""")
sub("""- The converter was tested on Linux.""","""- **Not every comment online could be checked** in the game. The ones above were.
- The converter was tested on Linux.""")
sub("""| `converter/` | Makes the data folder from the PC game |""","""| `converter/` | Makes the data folder from the PC game, and checks that everything is in it |""")
open(p,'w').write(s); print(len(s.split()),'words')
