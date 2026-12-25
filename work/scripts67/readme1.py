f='/home/user/ntraholic-vita-port/README.md'; s=open(f).read()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
sub("Your saves stay usable.\n\n**If you had version 2:** install the new VPK over the old app. The data stays as it is.\n","""Your saves stay usable.

**If you had version 2:** install the new VPK over the old app. The data stays as it is.

### Trophies on the Vita itself (optional)

The 36 goals of the *Trophies* app can also appear in the Vita's own trophy list, with a platinum trophy for all of them. The Vita only accepts trophies of homebrew if the plugin [NoTrpDrm](https://github.com/Rinnegatamante/NoTrpDrm) by Rinnegatamante is active. It is made for the firmwares 3.60, 3.65, 3.67 and 3.68. NoNpDrm is a different plugin and doesn't do this.

1. Copy `NoTrpDrm.suprx` to `ur0:tai/`.
2. Open `ur0:tai/config.txt` and add the line `ur0:tai/NoTrpDrm.suprx` below the line `*main`. If your Vita uses `ux0:tai/config.txt`, change that file instead.
3. Restart the Vita.

At its next start the port sets up its trophies once and hands over everything you have already won. *Settings, System, Vita trophies* shows whether it worked. If the setup went wrong, switch that setting off and on again to repeat it.

Without the plugin nothing is missing in the game: the trophies stay in the phone's app, and no error appears. The trophies are for your own console only. **Don't synchronise them with the PlayStation Network**, because Sony doesn't know this trophy set.
""")
sub("- **Trophies** lists 36 goals.\n","- **Trophies** is a cabinet for 36 goals, in bronze, silver and gold. With a plugin they appear on the Vita itself, too (see [above](#trophies-on-the-vita-itself-optional)).\n")
sub("- **Flower boxes on the balcony** for six kinds of plants. Water them, pull the weeds, then sell or eat what grows.\n- **A cat** that visits the balcony. It can be fed, stroked and played with, and may bring you something.\n","- **Flower boxes on the balcony**, hooked to the railing, for six kinds of plants. Tap one and the view comes closer. Water it with the can on your finger, pull the weeds, then sell or eat what grows.\n- **A cat** that sits on the railing on some days. It can be fed, stroked and played with, and may bring you something.\n")
sub("None of this is in the PC version.\n","None of this is in the PC version. Everything new inside the game is drawn like the game: as pixel art on the grid of its sprites, in their colours, with the game's letters and window frames.\n")
sub("So are the photo export, the rear touch pad,","So are the trophies, the photo export, the rear touch pad,")
open(f,'w').write(s)
