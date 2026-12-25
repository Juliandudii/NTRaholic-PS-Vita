# The game's own content

This repository is public, so everything that belongs to the PC game is packed with a password. Its owner has it.

| Archive | What is in it | What it's for |
|---|---|---|
| `ntraholic-data.7z.001` to `.008` | `ntraholic-data.zip`, the converted data folder | Playing and testing |
| `ntraholic-vpk.7z` | `ntraholic.vpk` and `ntraholic.elf` | Installing, reading crash files |
| `ntraholic-code.7z` | `gen`: the C++ code made from the game's DLLs. `translator-input`: the DLLs and lists that the translator reads. `decompiled`: the game's C# code to read. `story-texts`: the story files. `reference-runs`: how all 349 stories, replays and chats ran in version 1 | Changing and building the port without the PC game |

**Linux, macOS, WSL:** `./unpack.sh` asks for the password and puts everything into the folder `unpacked`.

**Windows:** install 7-Zip. Right-click an archive, choose *Extract* and enter the password. For the data, take the file ending in `.001`; 7-Zip finds the other parts by itself.
