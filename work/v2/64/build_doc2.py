f='/tmp/claude-0/s/686048721286/scratchpad/v2/new/BUILDING_new.md'; s=open(f,encoding='utf-8').read()
a=s.index('| Check | Result |\n|---|---|\n| All 91 main stories'); b=s.index('What these tests can\'t show:')
t='''| Check | Result |
|---|---|
| All 91 main stories (in three places) and 14 replays (in two) from start to end, and all 48 phone chats: 349 runs against the records of version 1 | The same course in every run, with the same messages of the game |
| Kept picture: painted a second time in full and compared pixel by pixel, in all 117 stories and replays in their real places and in 266 test lists for menus, phone, windows, minigames, places and saves | @STAND@ |
| Figures: 863 pictures of these stories against a build with the simpler calculation | 847 are the same. In 16 at most 14 pixels at an edge differ, by up to 5 of 255 brightness steps |
| 30 pictures on the simulated console against the Linux build | @PAIRS@ |
| Random use of buttons, sticks, both touch pads and tilting: 12 × 12,000 pictures on the Linux build, 12 × 8,000 on the simulated console | @HANDS@ |
| All 117 stories and replays on the simulated console | Nothing refused, always at least 14 MB of graphics memory and 28 of 72 MB for C++ free |
| 266 test lists and all 301 stories and replays with AddressSanitizer | No memory error |
| Saving: an interruption at each step, 88 in all, 400 damaged files, full and removed memory card, saves of version 1 | The old or the new save is always complete |
| Unpacking: all 9,791 stored pictures, and 9,207 damaged ones | All right. The damaged ones never lead to an access outside of the memory |
| Story engine against the game's original DLL, 155 stories | Same output |
| Live2D: 4,300 poses of model parts against the positions stored in the game, on x86 and ARM | All match |
| Walking: 13,700 spots in three places, each reached from the door | 99.7 % reached. The others lie behind furniture |
| Sharpness: stored pixels for each pixel of the screen, everything in every place at every zoom | 1.0 to 1.5 |
| Start without data, with missing or shortened files, without `libshacccg.suprx`, with a broken shader | Clear message on the screen |
| Converter with a wrong folder and with another version of the game | Clear message, nothing is written |
| `build.sh` from an empty folder | @BUILD@ |

'''
s=s[:a]+t+s[b:]; open(f,'w',encoding='utf-8').write(s); print(s.count('@'))
