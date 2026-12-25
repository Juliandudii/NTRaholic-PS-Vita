p='/home/user/ntraholic-vita-port/DOCS.md'; s=open(p,encoding='utf-8').read()
def sub(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
sub("| [Vita3K](https://vita3k.org/quickstart.html) | Emulator for a quick look. Not tried with this port | ○ |\n",
"| [Vita3K](https://github.com/Vita3K/Vita3K), its [quick start](https://vita3k.org/quickstart.html) | Emulator with its own copy of the Vita's system. A test version of this port runs in it, `BUILDING.md` says how | ◐ |\n| [NVIDIA's Cg toolkit 3.1](https://developer.download.nvidia.com/cg/Cg_3.1/Cg-3.1_April2012_x86_64.tgz) | A second compiler for the port's 34 shaders. It finds mistakes in them without a console | ◐ |\n")
sub("### Other ways to bring .NET and Unity games to the Vita\n",
"""### Players' reports used for the repairs

To find out what bothers people in the original. Each point was then looked up in the game's code, and only what was really wrong in this version was changed. The first six ◐, the rest ○.

- Steam: [saving and the ending](https://steamcommunity.com/app/3412290/discussions/0/690870129356990972/), [discussions](https://steamcommunity.com/app/3412290/discussions/), [reviews](https://steamcommunity.com/app/3412290/reviews/?browsefilter=toprated), [negative reviews](https://steamcommunity.com/app/3412290/negativereviews/?browsefilter=toprated), [news](https://steamcommunity.com/app/3412290/allnews/)
- [Comments on itch.io](https://tira123321.itch.io/ntraholic/comments)
- Lists of changes and announcements: [version 2.2.1](https://gameupdatenotifier.com/g/ntraholic/v/2-2-1), [apology and plans](https://gamehypes.com/news/apology-and-development-update)
- Reviews: [1](https://h-otoku.com/review/netori/netori-gendai/ntraholic/), [2](https://moon-is-tsuki.com/chiho-ntraholic/), [3](https://game.udn.com/game/story/122088/6925162), [4](https://bbs.imoutolove.me/simple/index.php?t1704785_2.html=), [5](https://r18hgame.com/h-games/ntraholic/)

### Other ways to bring .NET and Unity games to the Vita
""")
sub("| Screen | 960×544, 60 pictures a second, never more.","| Threads | A thread may be at most 32 steps above or 31 below the usual priority. Asking for more is refused |\n| Screen | 960×544, 60 pictures a second, never more.")
open(p,'w',encoding='utf-8').write(s); print(len(s.split()))
