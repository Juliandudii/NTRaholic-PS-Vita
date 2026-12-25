#!/bin/bash
# final.sh: the whole proof for 60 pictures a second with the finished build: heavy moments, zooming, the graphics chip, then every story, replay and chat
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; o=$S/v2/62; mkdir -p $o/all
T=400 ./heavy.sh .f > $o/heavy.txt 2>&1; echo "heavy done $(date +%H:%M)"
./scripts61/zoomset.sh time .f > $o/zoomtime.txt 2>&1; ./scripts61/zoomset.sh pix .f > $o/zoompix.txt 2>&1; echo "zoom done $(date +%H:%M)"
T=300 PAR=4 ./pixset.sh > $o/pix.txt 2>&1; echo "chip done $(date +%H:%M)"
FR=2600 T=400 PAR=4 ./chattimes.sh $o/all $(cat v2/60/chatnames.txt) > $o/chats.txt 2>&1; echo "chats done $(date +%H:%M)"
PAR=4 ./scripts61/realtimes.sh $o/all < v2/60/reg_real.lst > $o/stories.txt 2>&1; echo "stories done $(date +%H:%M)"
