P='/home/user/ntraholic-vita-port/README.md'
s=open(P).read()
def sub(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
sub('''This is version 2. New in it: menus made for the Vita, the game's phone and windows drawn again in full sharpness, a character that walks with the left stick and stays sharp at every zoom, touch for everything, a hints app and a stocks app on the phone, saves that survive a power cut, and enough speed for 60 pictures per second (`SPEED.md` has the measurements).
''','''This is version 3. New since version 1: menus made for the Vita, the game's phone and windows drawn again in full sharpness, a character that walks with the left stick and stays sharp at every zoom, touch and animations everywhere, eleven new apps on the phone, weather, flower boxes and a cat, saves that survive a power cut, and enough speed for 60 pictures per second (`SPEED.md` has the measurements).
''')
sub('''**If you had version 1:** delete everything in `ux0:data/ntraholic` except the folder `save`, then copy the new data. App and data belong together, the new app does not start with the old data. Your saves stay usable.
''','''**If you had version 1:** delete everything in `ux0:data/ntraholic` except the folder `save`, then copy the new data. App and data belong together, the new app does not start with the old data. Your saves stay usable.

**If you had version 2:** install the new VPK over the old app. The data stays as it is.
''')
a=s.index('| Touch | Tap the floor to walk there'); b=s.index('**Stories**')
s=s[:a]+'''| Touch | Tap the floor to walk there, tap a thing to use it. Rest a finger on the floor and the character follows it. Drag to look around, pinch to zoom |
| Phone, by touch | Lift it out of its corner, push it down to put it away |
| Upper edge | Pull it down for the quick panel: loudness, saving, photos, names, night light, pause |

'''+s[b:]
sub('| L, or pull down | Story log, with voices |\n| ○ | Hides the text |','| L, or pull down | Story log, with voices |\n| ○, or push up | Hides the text |\n| Upper edge | Pull it down for loudness, log, night light, settings, pause |')
sub('| Touch | Tap, drag lists and sliders. A tap beside the phone puts it away |','| Touch | Tap, drag lists and sliders, swipe from page to page. A swipe from the left edge goes back. A tap beside the phone puts it away |\n| Resting finger | On a save: delete it or bring the old one back. On an app of the phone: says what it is |')
a=s.index('## Made for the Vita'); b=s.index('## What is different from the PC version')
s=s[:a]+'''## Made for the Vita

None of this is in the PC version.

**Moving and touching**

- **The left stick walks the character** through the rooms, the street and the inn, around the furniture. The PC game only has it standing there. *Settings, Controls* can turn the stick back into a pointer.
- **Tap to walk.** The character finds its own way to the spot or thing you tap.
- **Names and prompts.** What can be used says what it is and which button uses it. SELECT, or the eye beside the clock, names everything at once.
- **Quick panel** behind the upper edge, with sliders for everything, music and voices.
- **Lists, pages and sliders follow the finger**, with momentum, and small things can be hit from beside.
- **Thumb buttons** on the screen in the minigames, and steering that follows stick or finger directly.
- **Rear touch pad** to look around or to read on, and **tilting** to look. Both are off until you switch them on.

**Saving**

- **Continue** on the title screen goes straight on where you stopped.
- **Automatic saves** at home, with the day before kept as well. Every save shows a picture, day, money and played time. An overwritten or deleted save can be brought back.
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
- **Trophies** lists 36 goals.

**New in the game's world**

- **Weather** over the street, the balcony and the ride: sun, breeze, rain, storm and fog. Nobody likes to deliver in the rain, so rides pay more then.
- **Flower boxes on the balcony** for six kinds of plants. Water them, pull the weeds, then sell or eat what grows.
- **A cat** that visits the balcony. It can be fed, stroked and played with, and may bring you something.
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

'''+s[b:]
sub("All functions of the originals are still there. The gallery is still the game's own window.","All functions of the originals are still there. The gallery is still the game's own window, unchanged.")
open(P,'w').write(s)
