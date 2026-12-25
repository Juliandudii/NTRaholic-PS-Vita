#!/bin/bash
# final3.sh <part>...: the whole proof for 60 pictures a second with the finished program. Every part can be started again: finished runs are skipped
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export BIN=$S/simf4 ARTDIR=$S/simf4/tailor SIM_PIX=2; o=$S/v2/68; mkdir -p $o/all $o/scripts $o/win $o/hands; P=${PAR:-4}
for part in "$@"; do case $part in
  places) T=300 ./profset.sh .y > $o/places.txt 2>&1; T=600 ./heavy.sh .y > $o/heavy.txt 2>&1; ./scripts61/zoomset.sh time .y > $o/zoomtime.txt 2>&1;;
  chats) FR=2600 T=400 PAR=$P ./scripts67/final/chattimes.sh $o/all $(cat v2/60/chatnames.txt) >> $o/chats.txt 2>&1;;
  stories) PAR=$P ./scripts67/final/realtimes.sh $o/all < v2/60/reg_real.lst >> $o/stories.txt 2>&1;;
  scripts) PAR=$P SV=$S/sv_A ./scripts67/scripttimes.sh simf4 v2/68/scripts < v2/64/t3.lst >> $o/scripts.txt 2>&1;;
  new) PAR=$P SV=$S/sv_T ./scripts67/scripttimes.sh simf4 v2/68/scripts5 < v2/65/r5.lst >> $o/new5.txt 2>&1; cat v2/67/r6.lst v2/67/wx.lst > $o/r6.lst; PAR=$P SV=$S/sv_T ./scripts67/scripttimes.sh simf4 v2/68/scripts6 < $o/r6.lst >> $o/new6.txt 2>&1;;
esac; echo "$part done $(date +%H:%M)"; done
