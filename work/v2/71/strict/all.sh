#!/bin/bash
# the strict mode over everything: special scripts, tours, random input, every story, replay and chat; then a part with a collection in the middle of the scripts' work
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export GC_EVERY=10
{ ls $S/v2/70/as/*.txt; ls $S/v2/71/leak/{places,tour1,tour2,tour3}.txt; ls $S/v2/70/tw/*.txt; } | T=1500 xargs -P4 -I{} bash v2/71/strict/script.sh {}; echo "scripts done $(date +%H:%M)"
{ cat v2/60/reg_real.lst; sed 's/^/2 chat /' v2/60/chatnames.txt; } | xargs -P4 -I{} bash v2/71/strict/one.sh $S/buildasan/ntraholic "{}"; echo "stories done $(date +%H:%M)"
X=_strict B=$S/buildasan/ntraholic ASAN_OPTIONS=detect_leaks=0:detect_stack_use_after_return=0 T=1500 bash hands.sh 9000 A:2:1201 A:1:1202 A:7:1203 A:0:1204 A:3:1205 A:5:1206 A:6:1207 N2:2:1208 N3:2:1209 B:2:1210 C:7:1211 D:1:1212 > v2/71/strict/hands.txt 2>&1; echo "random done $(date +%H:%M)"
export GC_EVERY=60 GC_ALLOC=3000 O=$S/v2/71/strict/mid; mkdir -p $O; ls $S/v2/70/as/{bar1,battle0,guide,innhome,ride1,shop,trip,walk1,places,open1}.txt | T=1500 xargs -P4 -I{} bash v2/71/strict/script.sh {}
awk 'NR%6==1' v2/60/reg_real.lst | xargs -P4 -I{} bash v2/71/strict/one.sh $S/buildasan/ntraholic "{}"; echo "end $(date +%H:%M)"
