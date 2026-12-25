#!/bin/bash
# final2.sh: the whole proof for 60 pictures a second with the finished build (simulated console): places, heavy moments, zooming, the graphics chip there, then every chat, story and replay
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; o=$S/v2/64; mkdir -p $o/all; P=${PAR:-4}; export SIM_PIX=2
T=300 ./profset.sh .z > $o/z_places.txt 2>&1; echo "places done $(date +%H:%M)"
T=600 ./heavy.sh .z > $o/z_heavy.txt 2>&1; echo "heavy done $(date +%H:%M)"
./scripts61/zoomset.sh time .z > $o/z_zoomtime.txt 2>&1; SIM_PIX=1 ./scripts61/zoomset.sh pix .z > $o/z_zoompix.txt 2>&1; echo "zoom done $(date +%H:%M)"
SIM_PIX=1 T=300 PAR=$P ./pixset.sh > $o/z_pix.txt 2>&1; echo "chip done $(date +%H:%M)"
FR=2600 T=400 PAR=$P ./chattimes.sh $o/all $(cat v2/60/chatnames.txt) > $o/z_chats.txt 2>&1; echo "chats done $(date +%H:%M)"
PAR=$P ./scripts61/realtimes.sh $o/all < v2/60/reg_real.lst > $o/z_stories.txt 2>&1; echo "stories done $(date +%H:%M)"
