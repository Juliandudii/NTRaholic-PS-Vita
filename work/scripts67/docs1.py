f='/home/user/ntraholic-vita-port/DOCS.md'; s=open(f).read()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
sub("### Walkthroughs used for the Hints app\n","""### Trophies on the Vita

| Page | Use it for | |
|---|---|:-:|
| [NoTrpDrm](https://github.com/Rinnegatamante/NoTrpDrm) | The plugin that lets homebrew add trophies: what it needs, how a program uses it | ● |
| [Vita TRP Builder](https://www.gamebrew.org/wiki/Vita_TRP_Builder) | What belongs into a trophy pack, picture sizes | ◐ |
| [World of Goo for the Vita](https://github.com/rinnegatamante/goo_vita/blob/main/loader/trophies.c), [Katana ZERO's notes](https://github.com/xob0t/katana-zero-vita/blob/main/docs/trophies.md) | How other ports set trophies up and unlock them | ◐ |
| [TROPHY.TRP](https://www.psdevwiki.com/ps3/TROPHY.TRP), [trophy files](https://www.psdevwiki.com/ps3/Trophy_files), [RPCS3's reader](https://github.com/RPCS3/rpcs3/blob/master/rpcs3/Loader/TRP.h) | How the pack is built, byte by byte | ◐ |

### Walkthroughs used for the Hints app
""")
sub("**Memory cards**\n","""**Trophies**

| | |
|---|---|
| Without the plugin | Setting up fails with 0x8055160C or 0x80551617. The port then stays silent |
| The pack | `sce_sys/trophy/<id>_00/TROPHY.TRP`: two lists as text, one 320×176 picture for the set and one of 240×240 for each trophy, all 8-bit PNG with a palette |
| Platinum | Trophy 0. The console gives it by itself when all others are won |
| Numbers | A trophy keeps its number for ever, because the console saves only the number |

**Memory cards**
""")
open(f,'w').write(s)
