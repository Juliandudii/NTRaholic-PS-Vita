# What's in the PC game

Background for anyone who changes the port. Lines marked **Port** say what became of it on the Vita.

These figures come from reading the shipped files of the Windows build: 199 files, 5.63 GB. Their SHA-256 hashes are in `data/build_pins.csv`. This document covers code, formats and sizes only, not the story or the art. "MB" means million bytes, "MiB" means 1,048,576 bytes.

## 1. Engine and build

| | |
|---|---|
| Engine | Unity 2020.3.25f1, Windows x64, **Mono** (not IL2CPP) |
| Rendering | Built-in render pipeline, gamma colour, all cameras orthographic, 1920×1080 design at 16:9 |
| Frame rate | Asks for 60 fps. A search of its 110 per-frame methods found no logic that counts frames, so 30 fps should play at the right speed |
| Data files | 21 Unity files, format 22, without type information (normal for a release build) |
| Garbage collector | Incremental, 3 ms slices |
| Middleware in use | Live2D Cubism 4, Spine 4.1, Ink (story scripts), I2 Localization, DOTween, TextMeshPro, Timeline, Cinemachine, Post-processing v2, Steamworks.NET |
| Shipped but unused | Fungus with its Lua interpreter (about 66,000 decompiled lines), a login panel, a Patreon button, SDK sample code |

Mono is good news. The game's C# code ships as ordinary DLLs, so it can be compiled for another processor without first being recovered from a native binary.

**Port:** the DLLs are translated to C++. Middleware in use is translated along with the game, except Unity's own native side, the Live2D core library and Steam.

## 2. Where the space goes

| Part | Size |
|---|---:|
| Texture data (`.resS`) | 5,251 MB |
| Audio (`.resource`) | 193 MB |
| Scenes, prefabs, sprites, animation, story | 113 MB |
| 142 managed DLLs | 26 MB |
| Unity player, Mono runtime, plugins, other | 42 MB |

There are no video files.

**Port:** 364 MB. Pictures take 182 MB of it, sounds 130 MB, scenes and stories 51 MB.

## 3. Scenes

| # | Scene | Objects in file | Switched off at load | Live2D models | Textures it references | Textures in use at load | Sprite layers at load, in full screens |
|--:|---|--:|--:|--:|--:|--:|--:|
| 0 | menu | 2,655 | 29% | 1 | not listed in the build | 32 MB | 0 (all UI) |
| 1 | nightmarket | 4,752 | 86% | 0 | 1,134 MB | 107 MB | 3.3 |
| 2 | **home** | **45,718** | 96% | 25 | **2,224 MB** | **411 MB** | **13.8** |
| 3 | balcony | 877 | 72% | 0 | 208 MB | 22 MB | 4.6 |
| 4 | switch_scene | 508 | 87% | 0 | 27 MB | 1 MB | 0 |
| 5 | delivery (minigame) | 2,113 | 90% | 0 | 7 MB | 4 MB | 0 |
| 6 | galaxy_battle (minigame) | 598 | 65% | 0 | 140 MB | 9 MB | 0 |
| 7 | **hot_spring** | **15,672** | 93% | 6 | **1,320 MB** | 108 MB | 6.0 |

Two scenes hold nearly all the difficulty. **Home** and **hot spring** keep almost everything they might ever need inside the scene file, switched off. Unity on a PC can afford that, a Vita can't.

**Port:** the home scene has 20,066 objects, because one object per Live2D model replaces the thousands of single meshes. The port knows which pictures each place, each story and the phone will show, and loads them before they are needed.

Scenes change with a plain `SceneManager.LoadScene`. The game code never unloads assets in any other way. It uses `Resources.Load` for stories, backgrounds, audio folders and minigame prefabs.

## 4. Code

- 445 of the game's script classes are attached to objects. Together they have 3,099 methods and 76 coroutines.
- Following every call from those scripts reaches 14,787 methods, 649 different Unity engine calls (`data/engine_calls.csv`) and 72 native functions (`data/native_imports.csv`). The scan counts too much rather than too little, but it can't see functions Unity calls by itself, such as mouse events.
- The native functions belong to only two libraries: 32 to the Live2D core and 40 to Steam.
- Dynamic code generation appears only in the unused Lua interpreter, so compiling ahead of time is possible once that is removed.
- Slow habits: `GameObject.Find` every frame, 227 `FindObjectOfType` sites, and log messages written during play.

## 5. Textures

3,538 textures, 5,257 MB. Every one was decoded and measured (`data/textures.csv`).

| Format on PC | Count | Size |
|---|--:|--:|
| RGBA32, uncompressed | 2,544 | 3,609 MB |
| RGB24, uncompressed | 322 | 832 MB |
| DXT5 | 423 | 696 MB |
| DXT1 | 166 | 110 MB |
| Alpha8 (fonts) | 81 | 7 MB |
| BC7 | 2 | 2 MB |

- 84% of the data is uncompressed, and 51% of all pixels are fully transparent.
- 3,241 textures don't have power-of-two sides. The Vita needs power-of-two sides for compressed textures.
- Four are larger than the Vita's limit of 4096 pixels a side. One of them, 8192×8192 uncompressed, is 268 MB by itself.
- 83 textures are pixel art with sharp (point) filtering. They should keep their size.

**Port:** the converter makes one file, `textures.pack`, with 3,707 pictures. The 26 missing ones are empty in the game. Six sheets are cut into their sprites, and two views of the main character are new. `data/textures.csv` lists every picture before and after.

| | On the Vita |
|---|---|
| Size | 1 to 1.5 stored pixels for each pixel of the screen. How large a picture gets on the screen was measured in the running game (`converter/pictures.tsv`) |
| Seen from different distances | 1,747 pictures exist in two to six sizes, each two thirds of the one before |
| Flat drawings, 736 of them | Drawn again from their outlines, so that lines stay clean and never get thinner than the screen can show |
| Everything else | Enlarged with a filter that follows edges, or shrunk |
| Colours | A palette of 256 colours for each picture, or 16 where that is enough. Fonts keep their single channel, and 201 tiny pictures stay uncompressed |
| Soft edges | Colours are stored multiplied by their opacity, so no light or dark fringe appears |
| Solid parts | Stay completely solid, although a palette has only 256 entries. In six painted backgrounds the PC version has tiny see-through spots, which are filled |
| Largest side | 4096 pixels |

All sizes together take 1,307 MB unpacked and 182 MB in the file. Palettes replaced the DXT pictures of the port's first version: DXT works in blocks of 4×4 pixels, which showed on thin lines, and it needs sides that are powers of two.

## 6. Live2D characters

This was the hardest part of the port.

- 64 model instances built from 20 model files (moc3 version 3). `data/live2d_models.csv` lists 19 of them. The 20th is the menu's model, 166 drawable meshes.
- Per model: 46–258 drawable meshes, 4,500–18,900 vertices, 46–144 parameters, 1–4 textures, and 3–82 meshes that are clipped by a mask.
- The maths runs in `Live2DCubismCore.dll`, a closed Windows library. Live2D's platform list has no Vita version.
- The masks are drawn through Unity's `CommandBuffer`.
- 53 of the 64 models also use Live2D's physics for hair and cloth, with up to 19 chains and 183 points each. That part is plain C#.
- The motion-fade and expression controllers do nothing in this game: their lists are empty on every model that has them.

**Half of the heavy scenes is Live2D meshes, and they can be left out.** Each drawable is a separate object with five components and a mesh.

| File | Objects | Of which Live2D meshes |
|---|--:|--:|
| home scene | 45,718 | 22,975 (50%) |
| hot spring scene | 15,672 | 7,201 (46%) |
| `resources.assets` (prefabs) | 56,910 | 30,696 (54%) |
| menu scene | 2,655 | 1,164 (44%) |

I checked whether anything depends on them. None of the 807 animation clips drives one. No script in the scenes refers to one. All 8,844 use default tint and depth, and only 10 have a hand-set order. (In the prefabs, 5 byte patterns look like references. Four are inside binary model data, so they are probably chance.) They hold nothing the model file doesn't already contain, apart from their texture links and those 10 order values. 

**Port:** `port/engine/moc3.cpp` does the closed library's work and was written for this port. One renderer per model replaces all of its mesh objects, and all masks of a frame share one picture. Models are made ready in small steps after a scene has loaded. Parts that others hide completely are not drawn.

## 7. Other animation

- Spine: 7 skeletons (version 4.1), up to 138 bones. The runtime is plain C#, so it compiles along with the game.
- 807 animation clips, 278 controllers with 645 states. No blend trees. 300 clips only swap sprites. The only scripts attached to states are 23 copies of Live2D's motion-fade script, which does nothing here (section 6).
- 45 timelines, made almost entirely of plain animation tracks, and 3 Cinemachine cameras. DOTween handles the rest.

## 8. Shaders, cameras and effects

- 43 shaders ship and few matter. `data/shaders.csv` lists each one in use and what replaces it in the port. `data/shader_interfaces.csv` lists the inputs and blend modes of the important ones.
- Live2D uses 2 shaders, Spine 1, and the layers of a Photoshop import plug-in 2. Nearly everything else uses Unity's standard sprite, UI and text shaders.
- That plug-in accounts for 344 sprites. 326 of them only need ordinary blend modes. **18 read the screen behind them** (4 in the home scene, 14 in the hot spring).
- Home has an active colour-grading effect: saturation +15, contrast +5 and a curve. Eleven of the 14 effect profiles are just a vignette.
- The home and hot spring scenes also draw one character through a second camera into an off-screen image. The largest two such images are 1920×1080 with 2× anti-aliasing.

**Port:** 16 small shaders in `port/engine/shaders.h` replace all of these. The Vita can't read the screen while drawing, so sprites that need it get a copy of the picture drawn so far. The vignettes and the colours of the home scene are drawn, bloom and film grain are not.

## 9. Interface, text and languages

- 3,371 images, 1,402 text fields, 954 buttons, 33 canvases.
- **1,025 of the text fields use Unity's built-in Arial**, which a Vita doesn't have.
- Five languages: English, Traditional and Simplified Chinese, Japanese, Korean. The text uses 5,068 different characters (`data/glyphs.txt`). The 26 fonts in the game cover Latin letters only, so on PC the rest comes from Windows.
- On the Vita's screen, most text is at least 16 pixels tall. 48 of the 1,123 fields in the scenes fall under 10 pixels.

**Port:** menus, phone, windows, minigame pages and the story box are drawn again for 960×544, with the open fonts Protest Revolution and Zen Maru Gothic and Phosphor icons. Where the game's own texts remain, Liberation Sans, which has the same letter widths as Arial, and Noto Sans CJK replace the fonts of Windows. Both are cut down to the characters in `data/glyphs.txt`.

## 10. Audio

1,094 clips, 3.4 hours, 193 MB, nearly all Vorbis. 1,090 are set to unpack fully into memory when loaded, which would take about 1.7 GB for the whole set. Details in `data/audio.csv`.

**Port:** sounds stay compressed in `sounds.pack` (Ogg Vorbis) and are unpacked while they play.

## 11. Input

The game is built for a mouse. The counts cover scripts that are attached to objects.

| Input | Used for |
|---|---|
| Move, left click | Nearly everything: 93 press and release handlers on scene objects, plus the interface buttons |
| Hover | 40 enter and exit handlers on scene objects, 26 interface scripts, 89 places that change the cursor picture |
| Right click | Pan the view, cancel, and one bar where left and right clicks alternate |
| Mouse wheel | Zoom in idle views |
| Space | Advance or fast-forward the story, and actions in both minigames |
| W A S D, arrow keys | The shooter, and one key-sequence minigame |
| Escape | Quit |

**Port:** `port/engine/pad.cpp` maps the Vita's controls to all of these, `walk.cpp` lets the left stick move the character, and a finger reaches everything the mouse did. `README.md` has the tables.

## 12. Saves, Steam and network

- Saves use .NET's `BinaryFormatter`: one `ntrN.dontdeletethisdata` file per slot, plus a settings file.
- Steam is used for one number, the total play time. An ending button opens once it reaches 120 minutes, and one of the endings sets it that far at once. If the Steam library is missing the game quits.
- The login panel and the Patreon button are inactive in the shipped menu. The game needs no network.

**Port:** its own save format, written so that a save is always either the old one or the new one and never half of it (`disk.cpp`). Play time is counted on the console. No Steam and no network.

## 13. Physics

2D only and light: the two minigames use boxes and rigid bodies. One particle system, one sprite mask and one trail in the whole game.

**Port:** a small physics step in `port/engine/phys2d.cpp`.

## 14. How this was measured, and its limits

- Data files were read with UnityPy, code was decompiled with ILSpy, and calls were traced with a small tool built on Mono.Cecil. The PC game itself was never started.
- "At load" means the state stored in the scene file. What a scene shows an hour into play can be heavier, so treat those columns as a floor.
- The port's numbers come from the Linux build and the simulated console described in `BUILDING.md`, not from a real Vita.

What the port needs at most, measured there:

| | |
|---|---|
| Draws in one frame | 124 |
| C++ objects, sound and files | 64 MB of 80 MB, all stories in one go |
| C# objects | 34 MB of 72 MB |
| Pictures that one frame needs | 79 MB in stories and 103 MB close up at home, of 109 MB |

`SPEED.md` has the times.
