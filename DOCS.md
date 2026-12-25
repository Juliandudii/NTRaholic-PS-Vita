# Sources and facts about the Vita

For anyone who works on the port. **●** read in full, **◐** read in part, **○** only seen as a search result. The homebrew projects change quickly, so check a page before you rely on a detail.

## Sources

### Playing and installing

| Page | Use it for | |
|---|---|:-:|
| [Installing libshacccg](https://consolemods.org/wiki/Vita:Installing_Libshacccg.suprx) | The shader compiler every vitaGL program needs | ○ |
| [VitaShell](https://github.com/henkaku/VitaShell) | Installing the VPK, copying files | ○ |
| [Ntraholic on itch.io](https://tira123321.itch.io/ntraholic) | The developer's page, where to ask for permission | ◐ |

### Building

| Page | Use it for | |
|---|---|:-:|
| [VitaSDK](https://github.com/vitasdk) and its [package installer](https://github.com/vitasdk/vdpm) | Compiler, libraries, VPK tools | ◐ |
| [vitaGL](https://github.com/Rinnegatamante/vitaGL) | The graphics library. Its source is the best documentation | ◐ |
| [Graphics API](https://docs.vitasdk.org/group__SceGxmUser.html) and [its constants](https://docs.vitasdk.org/gxm_8h_source.html) | What vitaGL is built on: picture formats and limits | ○ |
| [Memory API](https://docs.vitasdk.org/group__SceSysmemUser.html), [memory budget](https://vita-rust.github.io/book/dev/mem.html), [param.sfo](https://www.psdevwiki.com/vita/PARAM.SFO) | How much memory a program gets, and how to ask for more | ○ |
| [Developing for the Vita](https://gl33ntwine.com/posts/develop-for-vita/) | General introduction | ○ |
| [Porting wiki](https://metalsyntax.github.io/psvita-porting-wiki/) | Porting guides, among them [LiveArea and VPK](https://metalsyntax.github.io/psvita-porting-wiki/10-livearea-and-vpk-packaging/) | ● |
| [template.xml](https://www.psdevwiki.com/vita/Template.xml), [LiveArea Designer](https://github.com/robin994/LiveAreaDesigner) | Layout and picture sizes of the start screen | ◐ |

### Pictures

| Page | Use it for | |
|---|---|:-:|
| [vitaGL, textures.c](https://github.com/rinnegatamante/vitagl/blob/master/source/textures.c) | How it stores pictures with a palette | ◐ |
| [bgda-vita](https://github.com/Nevak/bgda-vita/commit/354393f0c7bf461142f30e661a5fb473f9f716b3), [isle-portable](https://git.mattkc.com/isledecomp/isle-portable/src/commit/fb1d596704b6133384df5419ee09929da47de101/miniwin/src/d3drm/backends/gxm/gxm_renderer.cpp), [Vita3K issue 97](https://github.com/Vita3K/Vita3K/issues/97), [Vita_Doom](https://github.com/rsn8887/Vita_Doom/commit/77f7e012539d150c891988f30a50d843fc1b09f2) | Other programs that use palettes. The first two show that the chip smooths such pictures after it has looked up the colours, so they look like full-colour ones | ○ |
| [VitaShell, io_process.c](https://raw.githubusercontent.com/TheOfficialFloW/VitaShell/master/io_process.c) | Handing a photo over to the Photos app | ◐ |

### Speed

| Page | Use it for | |
|---|---|:-:|
| [Radical, vita-engine.md](https://github.com/xob0t/radical/blob/main/docs/vita-engine.md) | What draws, drawing targets and full-screen layers cost on a real console | ◐ |
| [vita_cpu_tweaks](https://github.com/devnoname120/vita_cpu_tweaks) | Speed of memory and caches, measured on a retail Vita | ◐ |
| [CoreMark](https://github.com/eembc/coremark) and its [list of results](https://www.eembc.org/coremark/scores.php), [NVIDIA on the Tegra 2](https://www.nvidia.com/content/pdf/tegra_white_papers/benefits-of-multi-core-cpus-in-mobile-devices_ver1.2.pdf) | How fast real Cortex-A9 processors are, to check the model | ○ |
| ARM's manual of the Cortex-A9: [preload instructions](https://support.arm.com/documentation/100511/0401/level-1-memory-system/data-prefetching/the-pld-instruction), [automatic preloading](https://support.arm.com/documentation/100511/0401/level-1-memory-system/data-prefetching/data-prefetching), [the whole manual](https://documentation-service.arm.com/static/5e8e2ab9fd977155116a7035) | What happens while data is on its way from memory | ◐ |
| [Paper about the Cortex-A9](https://crm-en.ics.org.ru/uploads/crmissues/crm_2015_3/15732.pdf) | How long its instructions take | ○ |
| [VitaSDK's packages](https://github.com/vitasdk/packages) | libvita2d has shaders that Sony's compiler made. Their instructions can be counted | ◐ |
| [Vita memory cards](https://gameranx.com/updates/id/5352/article/just-how-fast-are-the-vita-s-memory-cards-anywar/), [SD2Vita](https://nostos.pages.dev/guides/ps-vita-proprietary-memory-and-sd2vita-logic) | How fast cards are read | ○ |

### Testing on a real Vita

| Page | Use it for | |
|---|---|:-:|
| [vita-agent-use](https://github.com/shoui520/vita-agent-use) | Lets an AI agent on your PC install, play and read logs | ● |
| [psp2-tooling](https://github.com/Grarak/psp2-tooling) | Profiles of processor and graphics chip | ● |
| [Vita3K](https://github.com/Vita3K/Vita3K), its [quick start](https://vita3k.org/quickstart.html) | Emulator with its own copy of the Vita's system. A test version of this port runs in it, `BUILDING.md` says how | ◐ |
| [NVIDIA's Cg toolkit 3.1](https://developer.download.nvidia.com/cg/Cg_3.1/Cg-3.1_April2012_x86_64.tgz) | A second compiler for the port's 34 shaders. It finds mistakes in them without a console | ◐ |

### Parts of the game

| Page | Use it for | |
|---|---|:-:|
| [Live2D's supported platforms](https://docs.live2d.com/en/cubism-sdk-manual/platform/) | No Vita version exists, so the port has its own evaluator | ○ |
| [Noto CJK](https://github.com/notofonts/noto-cjk) | The Chinese, Japanese and Korean font, OFL 1.1 licence | ○ |
| [UnityPy](https://github.com/K0lb3/UnityPy) | Reading the game's files in the converter's helper scripts | ◐ |
| [Protest Revolution](https://www.npmjs.com/package/@fontsource/protest-revolution), [Zen Maru Gothic](https://www.npmjs.com/package/@fontsource/zen-maru-gothic), [Phosphor](https://www.npmjs.com/package/@phosphor-icons/core) | Fonts and icons of the menus. The first two are under OFL 1.1, the icons under MIT | ● |

### Trophies on the Vita

| Page | Use it for | |
|---|---|:-:|
| [NoTrpDrm](https://github.com/Rinnegatamante/NoTrpDrm) | The plugin that lets homebrew add trophies: what it needs, how a program uses it | ● |
| [Vita TRP Builder](https://www.gamebrew.org/wiki/Vita_TRP_Builder) | What belongs into a trophy pack, picture sizes | ◐ |
| [World of Goo for the Vita](https://github.com/rinnegatamante/goo_vita/blob/main/loader/trophies.c), [Katana ZERO's notes](https://github.com/xob0t/katana-zero-vita/blob/main/docs/trophies.md) | How other ports set trophies up and unlock them | ◐ |
| [TROPHY.TRP](https://www.psdevwiki.com/ps3/TROPHY.TRP), [trophy files](https://www.psdevwiki.com/ps3/Trophy_files), [RPCS3's reader](https://github.com/RPCS3/rpcs3/blob/master/rpcs3/Loader/TRP.h) | How the pack is built, byte by byte | ◐ |

### Walkthroughs used for the Hints app

Only to find out where players get stuck. Every hint was then checked in the game's code and written anew. All ○: [1](https://nemunemugame.com/kouryakuntraholicchihonetorarekeikaku/), [2](https://tanabo-doujin.com/articles/ntraholic-guide-skills-events/), [3](https://sweetdoujin.com/en/works/ntr-addict-netorare-plan), [4](https://www.doureview.com/blog-entry-371.html), [5](https://h-ero-game.com/archives/29752/ntraholic/), [6](https://www.doyo.cn/article/506156), [7](https://matimesan.com/archives/18657314.html), [8](https://doujingames.jp/archives/4009), [comments on itch.io](https://tira123321.itch.io/ntraholic/comments), player threads [1](https://www.north-plus.net/simple/index.php?t1705176.html=) and [2](https://bbs.imoutolove.me/simple/index.php?t1494676.html=). The guide on xmodhub.com describes things that the game doesn't have.

### Players' reports used for the repairs

To find out what bothers people in the original. Each point was then looked up in the game's code, and only what was really wrong in this version was changed. The first three Steam pages and the comments on itch.io ◐, the rest ○.

- Steam: [saving and the ending](https://steamcommunity.com/app/3412290/discussions/0/690870129356990972/), [discussions](https://steamcommunity.com/app/3412290/discussions/), [reviews](https://steamcommunity.com/app/3412290/reviews/?browsefilter=toprated), [negative reviews](https://steamcommunity.com/app/3412290/negativereviews/?browsefilter=toprated), [news](https://steamcommunity.com/app/3412290/allnews/)
- [Comments on itch.io](https://tira123321.itch.io/ntraholic/comments)
- Lists of changes and announcements: [version 2.2.1](https://gameupdatenotifier.com/g/ntraholic/v/2-2-1), [apology and plans](https://gamehypes.com/news/apology-and-development-update)
- Reviews: [1](https://h-otoku.com/review/netori/netori-gendai/ntraholic/), [2](https://moon-is-tsuki.com/chiho-ntraholic/), [3](https://game.udn.com/game/story/122088/6925162), [4](https://bbs.imoutolove.me/simple/index.php?t1704785_2.html=), [5](https://r18hgame.com/h-games/ntraholic/)

### Other ways to bring .NET and Unity games to the Vita

The port uses none of these, but they are good reading: [Radical](https://github.com/xob0t/radical) ◐, [vita-port-kit](https://github.com/xob0t/vita-port-kit) ◐, [celeste-vita](https://github.com/bomberfish/celeste-vita) ◐, [VitaMonoLoader](https://github.com/GrapheneCt/VitaMonoLoader) ○.

## Facts to keep at hand

**The console**

| | |
|---|---|
| Processor | 4 Cortex-A9 cores at up to 444 MHz, 3 usable by a game |
| Threads | A thread may be at most 32 steps above or 31 below the usual priority. Asking for more is refused |
| Screen | 960×544, 60 pictures a second, never more. The game's 16:9 picture is 960×540, so the port leaves two black rows above and two below |
| Memory | 512 MiB main and 128 MiB video. A program gets 256 and 112 by default, and 365 main with `ATTRIBUTE2=12` in `param.sfo`, which the port uses |
| Graphics chip | SGX543MP4+ at 222 MHz: up to 8 picture reads and 16 instructions in each cycle |
| Pictures | At most 4096 pixels a side. DXT1, DXT5 and palettes with 16 or 256 colours work. DXT needs sides that are powers of two, palettes don't. A palette must start at a multiple of 64 bytes |
| Not possible | Reading the screen while drawing on it. The port draws into a picture of its own and copies that |
| LiveArea pictures | 8-bit PNG with a palette, not interlaced: background 840×500, start gate 280×158, icon 128×128, start picture 960×544. Others end in installation error 0x8010113D |

**vitaGL**

| | |
|---|---|
| `glGetUniformLocation` | Gives negative numbers for settings that exist. Only -1 means "missing" |
| Settings of a shader | Are only handed over when one of them changed, when the program changes, or after a frame. The port sends them again for each new drawing target and each mask |
| Shaders | Written in Cg here, compiled at every start by `libshacccg.suprx` |

**What things cost on a console**, as measured by the author of Radical for that engine. This port has never run on one.

| | |
|---|---|
| One full-screen sprite layer | 0.58–0.79 ms of graphics time |
| The same with uncompressed pictures that are too large | 0.59 ms at 1.9 stored pixels for each pixel of the screen, 1.98 ms at 3.8, 6.83 ms at 7.5 |
| One draw call | About 22 µs of processor time in that engine, 15.6–18.1 µs of it for the calls to the graphics library |
| Switching to another off-screen picture | About 150 µs of processor time |

**Trophies**

| | |
|---|---|
| Without the plugin | Setting up fails with 0x8055160C or 0x80551617. The port then stays silent |
| The pack | `sce_sys/trophy/<id>_00/TROPHY.TRP`: two lists as text, one 320×176 picture for the set and one of 240×240 for each trophy, all 8-bit PNG with a palette |
| Platinum | Trophy 0. The console gives it by itself when all others are won |
| Numbers | A trophy keeps its number for ever, because the console saves only the number |

**Memory cards**

| | |
|---|---|
| Sony's own cards | 6.3–7.6 MB/s when reading |
| microSD in an adapter (SD2Vita) | 20–30 MB/s, a less certain figure |
