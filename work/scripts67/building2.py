f='/tmp/claude-0/s/686048721286/scratchpad/v2/new/BUILDING_new.md'; s=open(f).read()
a="so its lines get the same strength at the same size.\n"; assert s.count(a)==1
s=s.replace(a,a+"- **Distance.** What stands or flies outdoors is stored in six sizes, each two thirds of the one before (`DOTS` in `art/make_pack.py`). `scene_sprite` in `engine/gfx.cpp` picks the smallest one that is large enough. Rain, petals and fog are placed in the scene, not on the screen, and move with its camera.\n")
open(f,'w').write(s)
