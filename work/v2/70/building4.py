# fills in the results that are known now; the rest keeps its @NAMES@
p='/tmp/claude-0/s/686048721286/scratchpad/v2/new/BUILDING_new.md'; s=open(p,encoding='utf-8').read()
def sub(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
sub("| 266 test lists and all 301 stories and replays with AddressSanitizer | No memory error |",
"| AddressSanitizer: 497 test lists, all stories and replays in their places, 9 rides, 9 battles, the trip, every place in every weather, @HANDSAS@ of random input | No memory error |\n| Completeness: `converter/check.py` compares all 134,525 objects, 3,538 pictures, 3,486 cut-outs and 1,094 sounds with the PC version | Nothing is missing. With a blackened picture and a sound taken out it reported exactly these two |\n| Robots: 540 rides and 720 battles, by the original's rules and by the new ones | No crash. README and the comments in `engine/ride.cpp` and `engine/fixes.cpp` say what the rules change |\n| The start of the real VPK, and a test version with title, home, weather app and balcony, in the emulator Vita3K | Runs, nothing refused. Trophies appear in the emulator's own list |\n| The 34 shaders with NVIDIA's Cg compiler | No error, no warning |")
sub("| 30 pictures on the simulated console against the Linux build |","| 30 pictures of the interface and the places on the simulated console against the Linux build |")
open(p,'w',encoding='utf-8').write(s); print('ok')
